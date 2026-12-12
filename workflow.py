"""Durable LangGraph workflow. Agent messages and tool evidence live in the run trace."""
import sqlite3
from typing import TypedDict
from urllib.error import URLError
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from agent_tools import build_order_lookup_tool, request_report_details
from contracts import Clarification, Investigation, Review
from enterprise import alternatives, facts
from risk_agent import clarification_for_match
from roles import (IMPACT, PLAN, RISK, assess_tool, check_lookup_evidence, decide,
                   delay_conflict, plan_tool, request_evidence, rule_risk)
from schemas import OrderMatch


class State(TypedDict, total=False):
    run_id: str
    report: str
    mode: str
    route: str
    status: str
    trace: list[dict]
    match: dict
    investigation: dict
    assessment: dict
    options: list[dict]
    plan: dict
    selected: str
    question: str
    clarifications: int
    replans: int
    excluded: list[str]


def build_graph(db, saver):
    def event(state, sender, recipient, payload, **updates):
        entry = {"from":sender, "to":recipient, "payload":payload}
        return {"trace":[*state["trace"], entry], **updates}

    def agent(state, trace, role, prompt, evidence, tools, rule, guard=None):
        if state["mode"] == "single":
            role = "generalist"
            prompt = ("You are one procurement assistant solving the entire investigation. "
                      "Use the tool for the current decision, use exact IDs, avoid guessing, "
                      "and minimize verified total cost. Make one tool call.")
            evidence = {"prior_handoffs":[x for x in trace if "from" in x], "current":evidence}
        return decide(role,prompt,evidence,tools,state["mode"],rule,trace,guard)

    def guarded(fn):
        def node(state):
            trace = list(state["trace"])
            try:
                return fn({**state, "trace":trace}, trace)
            except (ValueError, TypeError, KeyError, OSError, URLError, sqlite3.Error) as exc:
                trace.append({"from":fn.__name__, "to":"human","error":type(exc).__name__,
                              "detail":str(exc)})
                return {"trace":trace,"status":"escalated","route":"end","question":str(exc)}
        return node

    @guarded
    def risk(state, trace):
        report = state["report"]
        tools = [build_order_lookup_tool(db),request_report_details]
        name, result = agent(state,trace,"risk",RISK,{"report":report},tools,
                             lambda:rule_risk(report,db),lambda calls:check_lookup_evidence(calls,report))
        if name == "request_report_details":
            return event(state,"risk","human",result,question=result,match={},route="clarify",
                         status="needs_clarification")
        match = OrderMatch.model_validate(result)
        question = clarification_for_match(match)
        if question:
            return event(state,"risk","human",result,question=question,match=result,route="clarify",
                         status="needs_clarification")
        msg = Investigation(order_id=match.candidate_order_ids[0],supplier_id=match.supplier_id).model_dump()
        return event(state,"risk","impact",msg,match=result,investigation=msg,route="impact",status="working")

    def clarify(state):
        if state.get("clarifications",0) >= 2:
            return event(state,"risk","human","Clarification limit reached",status="escalated",route="end")
        response = interrupt({"kind":"clarification","question":state["question"],
                              "candidates":state.get("match",{}).get("candidate_order_ids",[])})
        answer = Clarification.model_validate(response).answer.strip()
        updates = {"clarifications":state.get("clarifications",0)+1}
        if not answer:
            raise ValueError("A clarification answer is required")
        match = state.get("match",{})
        if match.get("match_status") == "ambiguous":
            if answer not in match["candidate_order_ids"]:
                raise ValueError("Select one of the displayed purchase orders")
            msg = Investigation(order_id=answer,supplier_id=match["supplier_id"]).model_dump()
            return event(state,"human","impact",{"selected":answer,"handoff":msg},investigation=msg,
                         route="impact",status="working",**updates)
        return event(state,"human","risk",answer,report=state["report"]+"\nClarification: "+answer,
                     route="risk",status="working",**updates)

    @guarded
    def impact_agent(state, trace):
        record = facts(db,state["investigation"]["order_id"])
        conflict = delay_conflict(state["report"],record)
        evidence = {"investigation":state["investigation"],"record":record,"delay_conflict":conflict}
        unavailable = record["revised_day"] is None or conflict
        def verify(calls):
            if unavailable and any(c.get("function",{}).get("name") == "calculate_impact" for c in calls):
                raise ValueError("A verified, consistent ETA is required. Request evidence.")
        name,result = agent(state,trace,"impact",IMPACT,evidence,[assess_tool(record),request_evidence],
                            lambda:("request_evidence",{"reason":"Missing or conflicting ETA"}) if unavailable
                            else ("calculate_impact",{}),verify)
        if name == "request_evidence":
            return event(state,"impact","risk",{"order_id":record["order_id"],"request":result},
                         question=result,route="verify_eta",status="needs_evidence")
        msg = result["message"]
        return event(state,"impact","planner",msg,assessment=msg,route="planner")

    def verify_eta(state):
        # A second read is explicit and traceable; a source without an ETA requires human escalation.
        record = facts(db,state["investigation"]["order_id"])
        if record["revised_day"] is None or delay_conflict(state["report"],record) or state.get("replans",0):
            return event(state,"risk","human",{"question":state["question"],"record":record},
                         route="end",status="escalated")
        return event(state,"risk","impact",{"confirmed_record":record},route="impact",replans=1)

    @guarded
    def planner(state, trace):
        record = facts(db,state["investigation"]["order_id"])
        all_options = alternatives(db,record)
        options = [o for o in all_options if o["option_id"] not in state.get("excluded",[])]
        if not options:
            raise ValueError("No eligible alternatives remain")
        evidence = {"impact":state["assessment"],"options":options}
        name, result = agent(state,trace,"planner",PLAN,evidence,[plan_tool(record,options),request_evidence],
                             lambda:("recommend_option",{"option_id":options[0]["option_id"]}))
        if name == "request_evidence":
            if state.get("replans",0) >= 1:
                return event(state,"planner","human",result,route="end",status="escalated")
            return event(state,"planner","impact",result,replans=1,route="impact")
        return event(state,"planner","human",result,plan=result,options=options,route="review",status="pending_review")

    def review(state):
        response = interrupt({"kind":"review","recommendation":state["plan"],"options":state["options"]})
        decision = Review.model_validate(response)
        chosen = state["plan"]["option_id"]
        if decision.action == "override":
            if decision.option_id not in [o["option_id"] for o in state["options"]]:
                raise ValueError("Override must identify a displayed feasible option")
            chosen = decision.option_id
        elif decision.option_id is not None:
            raise ValueError("Only an override accepts an option ID")
        if decision.action == "reconsider":
            if state.get("replans",0) >= 1:
                return event(state,"human","planner",response,route="end",status="escalated")
            return event(state,"human","planner",response,route="planner",replans=1,
                         excluded=[*state.get("excluded",[]),chosen],status="working")
        if decision.action == "reject":
            return event(state,"human","end",response,status="rejected",route="end")
        return event(state,"human","execution",response,selected=chosen,route="execute",status="approved")

    def execute(state):
        if state["status"] != "approved":
            raise ValueError("Simulation requires an approved decision")
        with db:
            db.execute("INSERT OR IGNORE INTO simulations VALUES (?,?)",(state["run_id"],state["selected"]))
            saved = db.execute("SELECT option_id FROM simulations WHERE run_id=?",(state["run_id"],)).fetchone()[0]
            if saved != state["selected"]:
                raise ValueError("Run already has a different simulated action")
        return event(state,"execution","end",{"simulated":saved},route="end",status="simulated")

    graph = StateGraph(State)
    nodes = {"risk":risk,"clarify":clarify,"impact":impact_agent,"verify_eta":guarded(lambda s,t:verify_eta(s)),
             "planner":planner,"review":review,"execute":execute}
    for name,fn in nodes.items():
        graph.add_node(name,fn)
    graph.add_edge(START,"risk")
    for name, targets in {
        "risk":["clarify","impact","end"],"clarify":["impact","risk","end"],
        "impact":["verify_eta","planner","end"],"verify_eta":["impact","end"],
        "planner":["impact","review","end"],"review":["planner","execute","end"],
        "execute":["end"],
    }.items():
        graph.add_conditional_edges(name,lambda state:state["route"],
                                    {target: END if target=="end" else target for target in targets})
    return graph.compile(checkpointer=saver)

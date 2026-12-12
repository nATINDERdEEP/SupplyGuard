"""Local CLI for an investigation, checkpoint review, and trace export."""
import argparse
from contextlib import closing, contextmanager
import json
from pathlib import Path
import sqlite3
import sys
import uuid
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command
from enterprise import seed
from contracts import validated_reply, validated_review
from workflow import build_graph

DEMO = "Supplier S004 reports a 7-day delay for 2,000 units of product BEARING. Investigate the impact."


@contextmanager
def session(directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(directory/"enterprise.sqlite", check_same_thread=False)) as db:
        seed(db)
        with SqliteSaver.from_conn_string(str(directory/"checkpoints.sqlite")) as saver:
            yield build_graph(db,saver), db


def config(run_id):
    return {"configurable":{"thread_id":run_id}, "recursion_limit":30}


def start(graph, report, mode):
    if mode not in {"multi","single","rules"} or not report.strip() or len(report)>4000:
        raise ValueError("Provide a supported mode and a report between 1 and 4000 characters")
    run_id = str(uuid.uuid4())
    graph.invoke({"run_id":run_id,"report":report,"mode":mode,"trace":[],"status":"working"},config(run_id))
    return run_id


def snapshot(graph, run_id):
    snap = graph.get_state(config(run_id))
    if not snap.values:
        raise ValueError("Unknown run ID")
    pending = [item.value for task in snap.tasks for item in task.interrupts]
    return {"state":snap.values,"pending":pending}


def resume(graph, run_id, decision):
    pending = snapshot(graph,run_id)["pending"]
    if not pending:
        raise ValueError("This run has no pending human decision")
    # Validate before LangGraph journals the resume value for replay.
    prompt = pending[0]
    if prompt["kind"] == "review":
        validated_review(prompt["options"],decision)
    else:
        validated_reply(prompt["candidates"],decision)
    graph.invoke(Command(resume=decision),config(run_id))
    return snapshot(graph,run_id)


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Run the offline demo with: python %(prog)s start --mode rules",
    )
    parser.add_argument("--workspace",default=".runtime",help="Local databases and durable checkpoints")
    sub = parser.add_subparsers(dest="command",required=True)
    new = sub.add_parser("start")
    new.add_argument("--report",default=DEMO)
    new.add_argument("--mode",choices=["multi","single","rules"],default="multi")
    for name in ["show","trace","reply","approve","reject","override","reconsider"]:
        p = sub.add_parser(name)
        p.add_argument("run_id")
        if name in ["reply","override"]:
            p.add_argument("value")
    args = parser.parse_args(sys.argv[1:] or ["--help"])
    with session(args.workspace) as (graph,_):
        if args.command=="start":
            run_id = start(graph,args.report,args.mode)
        else:
            run_id = args.run_id
        data = snapshot(graph,run_id)
        if args.command not in ["start","show","trace"]:
            if not data["pending"]:
                parser.error("This run has no pending human decision")
            kind = data["pending"][0]["kind"]
            if (args.command=="reply") != (kind=="clarification"):
                parser.error(f"Command does not apply to {kind}")
            decision = {"answer":args.value} if kind=="clarification" else {"action":args.command}
            if args.command=="override":
                decision["option_id"]=args.value
            try:
                data = resume(graph,run_id,decision)
            except ValueError as exc:
                parser.error(str(exc))
        if args.command=="trace":
            print(json.dumps(data,indent=2))
        else:
            state = data["state"]
            print(json.dumps({"run_id":run_id,"status":state["status"],"pending":data["pending"],
                              "selected":state.get("selected"),"detail":state.get("question") if
                              state["status"]=="escalated" else None},indent=2))


if __name__=="__main__":
    main()

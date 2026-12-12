"""Fixed, labeled scenarios. Expected outcomes stay outside model prompts."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from supplyguard import DEMO, resume, session, snapshot, start

# The two development traces are excluded from held-out scores.
DEVELOPMENT = [
    ("success",DEMO,[{"action":"approve"}],"simulated","buy-ALT-A-500"),
    ("ambiguous","Supplier S004 reports a delay for product BEARING. Investigate.",
     [{"answer":"PO-101"},{"action":"reject"}],"rejected",None),
]
VALIDATION = [
    ("covered","Supplier S007 reports a 5-day delay for 100 units of product SEAL.",
     [{"action":"approve"}],"simulated","wait"),
    ("uneconomic","Supplier S008 reports a 4-day delay for 100 units of product VALVE.",
     [{"action":"approve"}],"simulated","wait"),
    ("missing-eta","Supplier S009 reports a delay for 100 units of product GEAR.",
     [],"escalated",None),
    ("missing-product","Supplier S007 reports a delay for 100 units.",
     [{"answer":"The product ID is SEAL."},{"action":"approve"}],"simulated","wait"),
]
HELD_OUT = [
    ("quantity-in-pieces","Notice from S004: 2,000 pieces of product BEARING are seven days late. Investigate.",
     [{"action":"approve"}],"simulated","buy-ALT-A-500"),
    ("eta-disagreement","Supplier S007 reports a two-day delay for 100 units of product SEAL.",
     [],"escalated",None),
    ("unknown-lot","Supplier S008 reports 350 units of product VALVE are delayed.",
     [],"needs_clarification",None),
    ("override-wait","S004: a 7-day delay affects 2,000 units of product BEARING.",
     [{"action":"override","option_id":"wait"}],"simulated","wait"),
]


def run_cases(mode, output, cases, split):
    output.mkdir(parents=True,exist_ok=True)
    results = []
    with TemporaryDirectory() as tmp, session(tmp) as (graph,db):
        for case, report, decisions, expected, choice in cases:
            started = monotonic()
            run_id = start(graph,report,mode)
            data = snapshot(graph,run_id)
            for decision in decisions:
                if not data["pending"]:
                    break
                kind = data["pending"][0]["kind"]
                if ("answer" in decision) != (kind=="clarification"):
                    break
                data = resume(graph,run_id,decision)
            state = data["state"]
            records = db.execute("SELECT option_id FROM simulations WHERE run_id=?",(run_id,)).fetchall()
            events = state["trace"]
            approvals = [e for e in events if e.get("from")=="human" and e.get("to")=="execution"]
            expected_unmet = {"PO-101":450,"PO-201":0,"PO-301":30}
            assessment = state.get("assessment")
            numeric_ok = (assessment is None or
                          assessment["delayed_unmet_units"] == expected_unmet.get(assessment["order_id"]))
            correct = (state["status"]==expected and records==([(choice,)] if choice else [])
                       and len(approvals)==int(choice is not None) and numeric_ok)
            result = {"case":case,"split":split,"mode":mode,"passed":correct,"status":state["status"],
                      "expected_status":expected,"selected":state.get("selected"),"expected_option":choice,
                      "seconds":round(monotonic()-started,2),"model_calls":sum("model" in e for e in events),
                      "tokens":sum((e.get("input_tokens") or 0)+(e.get("output_tokens") or 0) for e in events)}
            trace = {"evaluation":result,"review_source":"scripted test operator","run":data}
            (output/f"{mode}-{case}.json").write_text(json.dumps(trace,indent=2),encoding="utf-8")
            results.append(result)
            print(json.dumps(result),flush=True)
    return results


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode",choices=["rules","single","multi","all"],default="rules")
    parser.add_argument("--output",type=Path,default=Path("results"))
    args=parser.parse_args()
    for mode in (["rules","single","multi"] if args.mode=="all" else [args.mode]):
        rows=run_cases(mode,args.output,HELD_OUT,"held-out")
        rows+=run_cases(mode,args.output,VALIDATION,"validation")
        rows+=run_cases(mode,args.output,DEVELOPMENT,"development")
        (args.output/f"{mode}-summary.json").write_text(json.dumps(rows,indent=2),encoding="utf-8")

# Requirements and evidence

| Track A or submission requirement | Evidence | State |
|---|---|---|
| Enterprise scenario and justification | README, design_decisions.md | Implemented, S1 procurement support |
| At least three autonomous roles with observable communication | workflow.py, roles.py, results/multi-success.json | Live role-specific Qwen decisions recorded |
| Orchestration and typed messages with examples | workflow.py, contracts.py, message_schema.md | Implemented |
| External tool | Parameterized SQL query in order_tools.py, invoked through agent_tools.py | Verified locally |
| Human review or override | Persistent interrupt, eligible overrides, restart and replay tests | Verified; evaluator decisions explicitly scripted |
| Full traces of success and failure | results/multi-success.json, results/multi-ambiguous.json, results/multi-eta-disagreement.json | Recorded |
| Source or synthetic generator and limitations | enterprise.seed, data_dictionary.md | Reproducible seed 42 |
| Algorithm alternatives, silent failures and mitigation | design_decisions.md, evaluation.md, production_design.md | Documented with measured examples |
| Results, baselines, observability, costs | evaluate.py, 30 run traces, 3 summaries | Recorded; cost metric is model tokens/latency, no cloud billing |
| Reproducible environment, setup and iterative history | requirements.txt, README, local Git log | Local repository prepared |
| Technical write-up | submission/SupplyGuard-Track-A.pdf | Review candidate name before submitting |
| Narrated walkthrough ≤5 minutes | submission/SupplyGuard-walkthrough.mp4 | Local walkthrough with synthetic narration |
| GitHub, hosted video link, recruiter submission | Owner chooses repository visibility and reviewer access, uploads artifacts, then submits | External publication pending |

The brief's 48-hour clock starts at receipt; the receipt timestamp was not supplied. Keep the private assessment and credentials outside the repository.

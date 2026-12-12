# SupplyGuard AI

A procurement decision-support prototype for **Track A · Scenario S1, Supply Chain Risk and Optimization**. Given a disruption report, three local agent roles identify the affected open order, calculate the cost of a delayed delivery, and compare waiting, expediting and qualified alternate purchases. The manager can approve, reject, override or request reconsideration. Execution writes a simulated receipt.

**Start here:** [60-minute study guide](docs/STUDY_GUIDE.md) · [Narrated walkthrough](submission/SupplyGuard-walkthrough.mp4) · [Clickable walkthrough screens](submission/trace-walkthrough.html) · [Technical write-up](submission/SupplyGuard-Track-A.pdf).

## Reproduce on Windows

Tested with Python 3.12.10, Windows PowerShell, local Ollama 0.40.21 and model `qwen3.5:9b` (installed ID `56671c2ab938`, approximately 6.6 GB). The development GPU reported 16,311 MiB VRAM. The rules demo and automated tests work without an inference server. Run commands from the repository root.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe supplyguard.py start --mode rules
```

The first start generates reproducible synthetic data and checkpoints under `.runtime/`. To run the three live agents, start the local Ollama application or `ollama serve`. Check `ollama list`. If the exact tag is missing, download it with `ollama pull qwen3.5:9b`. No API key is needed. In an activated project environment:

```powershell
.\.venv\Scripts\Activate.ps1
python supplyguard.py start --report "Supplier S004 reports a 7-day delay for 2,000 units of product BEARING."
python supplyguard.py show RUN_ID
python supplyguard.py approve RUN_ID
python supplyguard.py trace RUN_ID
```

Replace `RUN_ID` with the UUID printed by `start`. Use the following commands as alternatives at their respective checkpoints. Each command reloads the saved run; you may close the terminal between commands.

| Command | When to use it |
|---|---|
| `python supplyguard.py reply RUN_ID PO-101` | Select one of the displayed candidate orders. For missing details, pass a quoted text answer instead. |
| `python supplyguard.py override RUN_ID wait` | Approve a different displayed, feasible option. |
| `python supplyguard.py reconsider RUN_ID` | Exclude the current choice and replan once. The next choice requires fresh approval. |
| `python supplyguard.py reject RUN_ID` | End the investigation without a simulation receipt. |
| `python supplyguard.py --workspace .runtime/another-demo start --mode rules` | Start with a separate, fresh dataset and checkpoint store. Use the same workspace option to resume. |

For ambiguity, omit quantity from the S004 report. To see a failure with no action, investigate 100 units of GEAR from S009. Its confirmed revised arrival is missing. Model calls and SQLite errors are observable in the saved state. The app supports one operator per run.

## What the demo shows

The initial 1,200 bearings cover eight days at 150 per day. Day-12 receipt leaves 450 units unmet on days 9–11. Waiting costs INR 225,000. The verified lowest-cost option buys 500 extra units on day 8 for INR 34,500, including freight. The modeled benefit versus waiting is INR 190,500. The original order remains payable under either choice.

## Evaluate and inspect

```powershell
python evaluate.py --mode rules --output .runtime/rules-check
python evaluate.py --mode all --output .runtime/reproduced
```

The second command needs Ollama and runs 30 cases across the three modes. The harness seeds a separate temporary database per mode/split, uses a fresh run ID per case, follows the CLI's approval gate with labeled scripted inputs and exports one JSON trace per run. Repeated model choices and timings may vary. Archived results are in [results/](results/). Four final held-out cases yielded 3/4 for every policy. Read the case-level comparison before interpreting the aggregate. [Evaluation and error analysis](docs/evaluation.md)

## Implementation map

| Component | Files |
|---|---|
| Synthetic source data and business snapshots | [enterprise.py](enterprise.py) · [data dictionary](docs/data_dictionary.md) |
| Existing business tools | [order lookup](order_tools.py) · [inventory and loss](inventory_tools.py) · [option scoring](mitigation_tools.py) |
| Typed contracts and agent tools | [schemas.py](schemas.py) · [contracts.py](contracts.py) · [agent_tools.py](agent_tools.py) |
| Model selection of tools, validation and role prompts | [local_model.py](local_model.py) · [roles.py](roles.py) |
| Routing, approval and durable resume | [workflow.py](workflow.py) · [CLI](supplyguard.py) |
| Regression tests and experiment runner | [tests](test_supplyguard.py) · [evaluation](evaluate.py) |

## Evidence and submission

[Architecture](docs/architecture.md) · [Decision log](docs/design_decisions.md) · [Message examples](docs/message_schema.md) · [Production design](docs/production_design.md) · [Requirements checklist](docs/requirements_matrix.md) · [Interview notes](docs/interview_notes.md) · [Learning progress](docs/learning_progress.md).

[Successful live trace](results/multi-success.json) · [Ambiguity, clarification and rejection](results/multi-ambiguous.json) · [Conflicting ETA and escalation](results/multi-eta-disagreement.json). The video records the local viewer of these saved traces and uses synthetic narration. The candidate-name field in the PDF is editable. The source can also regenerate it via `python submission/make_writeup.py --name "Your Name"` in an authoring environment with ReportLab installed.

Before sending externally, verify candidate attribution and narration, host the video, add its shareable URL to this README, grant the recruiter access to the selected GitHub repository and submit the three requested links/files. The original private assessment is excluded.

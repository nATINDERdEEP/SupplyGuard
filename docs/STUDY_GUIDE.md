# Tomorrow's 60-minute code tour

**Goal:** explain one successful decision, one escalation, and one design choice you would change. Everything below runs locally. Start with the rules mode to step through the business logic, then repeat with Qwen.

| Minutes | Open | Do it yourself | Evidence to look for |
|---|---|---|---|
| 0–8 | README and `supplyguard.py` | Start a rules investigation. Copy its run ID. Read its review prompt and leave it pending. | The quote, residual shortage and additional spend are visible before approval. |
| 8–16 | `order_tools.py`, `schemas.py`, `agent_tools.py` | Follow the supplier/product lookup to its quantity filter. Try a report with two candidates. | Model arguments are ordinary data. The application owns the SQLite connection. Ambiguous means multiple distinct IDs. |
| 16–25 | `inventory_tools.py`, `enterprise.py` | Open the impact tool result in `results/multi-success.json`. Inspect days 8–12. | Stock runs out after day 8. Days 9–11 have 150 units unmet each. The day-12 receipt arrives before consumption. |
| 25–32 | `mitigation_tools.py` and `alternatives` | Compare the alternate supplier's 400- and 500-unit offers. | The 400-unit purchase leaves 50 unmet. The next lot eliminates that penalty and costs less overall. |
| 32–42 | `roles.py`, `workflow.py` | Find a model choice, a forced validation, and a conditional edge. Follow a planner request back to impact. | Role prompts and tool permissions differ. The graph routes on validated outcomes. Each tool call has at most one repair. |
| 42–50 | `supplyguard.py`, `contracts.py` | Resume the pending run with a valid override. Start another and reject. | SQLite checkpoints survive a new Python process. A simulation row appears only on approval or valid override. |
| 50–60 | `evaluate.py`, `docs/evaluation.md` | Inspect the three held-out summaries and explain one failure without opening the answer below. | All three modes scored 3/4. The failed report differed between rules and Qwen. |

## Read one trace

Open `results/multi-success.json`. The top-level evaluation gives the expected outcome and the scripted operator policy. Under `run.state.trace`, entries with `agent` show the prompt/evidence, tool names, proposed arguments, timing, token counts, validation errors or tool result. Entries with `from` and `to` are business handoffs. Follow risk → impact → planner → human → execution. The last entry records a simulated action. Trace messages are observable outputs; no model thinking stream is collected.

## Explain it without the code

Try a ninety-second explanation: a manager reports a delay; the investigator resolves the order; the analyst calculates a counterfactual; the planner ranks feasible actions; the human owns execution. Then demonstrate the alternate path where an ETA conflict prevents a recommendation. Keep the numerical example and the software validation evidence separate when discussing impact.

## Return tomorrow

Start in this folder and say: “Read docs/STUDY_GUIDE.md and docs/learning_progress.md. Quiz me one question at a time. Start with the approval checkpoint.” You can challenge any design choice. The complete implementation now extends beyond the components you personally wrote.

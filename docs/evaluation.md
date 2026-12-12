# Evaluation and observed failures

Run `python evaluate.py --mode all --output .runtime/reproduced`. The archived evidence in `results/` contains 30 runs: ten per mode. Two development scenarios demonstrate successful approval and ambiguity followed by rejection. Four initial validation cases exercise coverage, an uneconomic expedite, a missing ETA, and missing report details. Four additional report/decision cases were reserved for the final comparison. Reports share synthetic enterprise fixtures; this is a scenario holdout, not a holdout of manufacturers or product catalogs.

**Endpoint metric.** A pass requires the expected terminal or waiting status, the expected simulated ledger rows and approval count, and agreement with the hand-calculated delayed shortage when an impact report exists. Clarification is the correct endpoint for an unknown lot. Gold outcomes stay in the external evaluation harness. Scripted decisions emulate a test operator; real CLI runs wait for input. Model-selected arguments and tool results for both LLM modes are genuine local inference.

| Held-out result, one recorded pass | Rules | Generalist | Three roles |
|---|---:|---:|---:|
| Correct outcomes / four reports | 3/4 | 3/4 | 3/4 |
| Median elapsed seconds | 0.01 | 1.91 | 2.04 |
| Model calls, total | 0 | 8 | 9 |
| Input + output tokens, total | 0 | 5,519 | 5,820 |

| Report | Rules | Generalist | Three roles |
|---|---|---|---|
| Quantity expressed as pieces | Escalated; parser missed quantity | Correct order and approved purchase | Correct after one argument repair |
| Report conflicts with recorded ETA | Escalated | Escalated | Escalated |
| Reported lot fits no purchase order | Asked for clarification | Asked for clarification | Asked for clarification |
| Terse S004 report with scripted override | Approved feasible override | Asked for unnecessary clarification | Asked for unnecessary clarification |

**Interpretation.** Rules and both model configurations failed on different wording. A small parser extension could handle “pieces”. Both LLMs asked for identifiers already present in the terse report, so the scripted override never occurred. The fail-closed route protected the ledger at the cost of unnecessary human work. All modes reached the expected outcome on the four validation cases. In the missing-product validation trace, the specialist first proposed an unsupported product; a grounding check rejected it before SQL execution. There is no measured accuracy advantage for the three-role system on these cases.

**Baseline fairness.** All modes use the same lookup, inventory simulator, alternative set, validation, graph stages and scripted human policy. Rules choose actions via a fixed parser. The single-agent baseline uses one generalist persona and previous handoffs, with stage-specific tools. Multi uses role-specific prompts and scoped evidence. This is a controlled comparison of decision policies under one controller. It does not benchmark an unconstrained general-purpose agent. One run per case, cold/warm model state, tiny sample size, repeated phrasing and synthetic known quantities limit inference. No observed real savings or SLA claim follows from it.

**Engineering evidence.** The simulator originally double-counted arrivals in the displayed opening balance. An earlier study oracle incorrectly preferred expediting over the cheaper qualified 500-unit quote. Independent daily conservation and complete option enumeration exposed these errors. Restart tests also found that validating an invalid override only after checkpoint resume could replay it on the next attempt; the CLI now validates before journaling the reply.

See [multi summary](../results/multi-summary.json), [single summary](../results/single-summary.json) and [rules summary](../results/rules-summary.json).

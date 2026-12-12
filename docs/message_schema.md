# Handoffs and trace payloads

The validators live in `schemas.py` and `contracts.py`. LangGraph stores JSON-compatible representations in its state. The trace wraps handoffs in `{from, to, payload}`; local tool attempts include the role, model, inputs, selected tool, arguments, outcome and timing.

| Sender → receiver | Type and invariants | Example fields |
|---|---|---|
| Lookup → risk | OrderMatch: supplier_id and reason strings, distinct candidate_order_ids, match_status in matched / ambiguous / no_match. Cardinalities are 1 / at least 2 / 0. | S004, matched, [PO-101] |
| Risk → impact | Investigation: order_id, supplier_id, source. A human can select only a displayed ambiguous candidate. | PO-101, S004, purchase_orders |
| Impact → planner | ImpactReport: order_id, revised_day, coverage_days or null, first_safety_breach or null, stockout_days, baseline/delayed/additional unmet units, additional loss. | PO-101, revised day 12, coverage 8, breach 7, shortage 3 days, 450 additional unmet |
| Planner → review | Recommendation: order_id, option_id, residual unmet units, incremental cost, total cost, net benefit. The graph also presents the eligible option table. | buy-ALT-A-500, 0 unmet, INR 34,500 total |
| Review → graph | Review: action in approve / override / reject / reconsider. Only override includes option_id, which must exist in the displayed feasible set. | {"action":"override","option_id":"wait"} |
| Human → investigator | Clarification: a bounded answer string; for ambiguous results, one exact candidate ID. | {"answer":"PO-101"} |

Example risk handoff from the demo:

```json
{"from":"risk","to":"impact","payload":{"order_id":"PO-101","supplier_id":"S004","source":"purchase_orders"}}
```

For the complete messages, open [success](../results/multi-success.json), [ambiguity and rejection](../results/multi-ambiguous.json) and [conflicting evidence](../results/multi-eta-disagreement.json).

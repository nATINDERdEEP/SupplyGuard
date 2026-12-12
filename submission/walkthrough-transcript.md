# SupplyGuard AI walkthrough

The local video shows the archived trace viewer. Narration is synthesized. Live Qwen calls and SQLite results were captured in the evaluation runs. Human responses in these particular traces were supplied by the test operator script.

## The decision

A procurement manager receives a seven-day delay notice for two thousand bearings. There are two open orders from the same supplier. Picking the wrong order would make every cost estimate downstream look precise for the wrong shipment. SupplyGuard uses three local decision roles to investigate the report, calculate its impact, and compare feasible responses. A manager reviews the evidence and owns the final decision. The demonstration uses synthetic data, one warehouse, and simulated actions.

## Order evidence

Here is the actual tool call from the successful Qwen run. The model extracted the supplier, product and shipment quantity from the report. Python checked the arguments and queried the local database. One order matched all three fields. The risk investigator handed that order ID to the impact analyst. Without the quantity, both open orders fit. In that case, the graph can pause and ask which order the manager means. This is the boundary between interpreting language and verifying a business fact.

## Inventory counterfactual

Both simulations start with twelve hundred bearings and consume one hundred fifty per day. Receipts arrive before demand. Under the original plan the shipment arrives on day five. After the delay it arrives on day twelve. Inspect the daily rows: the warehouse covers day eight, then misses one hundred fifty units on each of days nine, ten, and eleven. Four hundred fifty additional unmet units at five hundred rupees each produce a modeled disruption loss of two hundred twenty-five thousand rupees. The daily ledger also makes a timing error visible during testing.

## Mitigation choice

The planner compares waiting, moving the existing shipment forward, and buying additional lots from a qualified supplier. Buying four hundred units is cheaper up front, but leaves fifty units unmet. A five-hundred-unit lot arrives on day eight and costs thirty-four thousand five hundred rupees including freight. It covers the shortage. Expediting costs forty-five thousand. The calculated benefit of the selected lot over waiting is one hundred ninety thousand five hundred rupees. Enumeration is practical at this scale and makes every rejection inspectable. More warehouses or a shared budget would change the optimization problem.

## Human checkpoint

This screen is a different run. Its report omitted quantity. The manager selected one of the two displayed orders, received a recommendation, and rejected it. The normal CLI pauses on these decisions, and a saved run can resume from another process. The evaluation uses scripted human responses to make the comparison reproducible. A successful approval writes one simulated receipt per run. A rejection leaves the ledger empty. Tests also found a replay bug when an invalid override was validated too late. The application now checks a reply before resuming its checkpoint.

## Evaluation

On four reserved reports the rules system, the generalist and the three-role policy each passed three cases. They failed differently. The fixed parser missed a quantity expressed in pieces. The language-model policies understood that phrase, but asked for identifiers already present in a terse report. The evidence guard caught an invented product in a separate validation case. These traces explain where human work increases and where validation matters. The timing measurements are local single-run observations. Four synthetic cases cannot establish an accuracy advantage for multiple agents.

## Future work

The first extension is shipment-level evidence for partial deliveries. A five-hundred-unit shipment can belong to a larger purchase order. Matching solely on the full order quantity would then be misleading. Before deployment, expand the blind evaluation with unseen supplier language, require versioned evidence and authenticated approvals, and monitor escalation and latency. The repository includes the tests, run traces and hand calculations needed to challenge each decision in this walkthrough.

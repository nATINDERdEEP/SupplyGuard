# Data model and assumptions

All business rows are synthetic and represent one decision-time snapshot of a single warehouse. `enterprise.seed` creates the schema and data on first use. Known revised arrivals are estimates available at investigation time. Forecast demand is the input to a scenario, with no future actuals available to agents.

| Table and grain | Key | Units and meaning |
|---|---|---|
| purchase_orders, one single-product inbound order | order_id | Supplier/product codes, ordered units, open/closed, original and confirmed revised arrival day, optional expedite day and fixed quote in INR. A null revised ETA means missing evidence. |
| inventory, one product at this warehouse | product_id | Opening usable units, target safety stock, daily demand forecast, INR penalty per unmet unit, forecast horizon in days. |
| offers, one emergency product/supplier quote | product_id + supplier_id | Qualification, arrival day, minimum order and pack multiple, maximum capacity, full incremental unit price and fixed freight in INR. |
| simulations, one approved local action per run | run_id | Selected option ID. A row is a simulated decision receipt. |

Generation deliberately fixes five open orders, four products and four offers to cover distinct decision branches. A uniform seeded draw (default 42) chooses among four source order profiles and three lot sizes for twelve closed distractors. The main inputs are hand-designed fixtures; randomness does not create experimental independence. To try a new seed, call `seed` on a fresh database. Existing rows are preserved.

**Timing.** Day 1 is the first forecast day. Beginning inventory carries from the previous close. Confirmed receipts arrive before demand. Lost demand does not carry over. Other open orders with known arrival dates within the horizon contribute equally to both scenarios. Safety stock is a target and can be consumed. Coverage is opening inventory divided by constant daily demand; zero demand yields no finite coverage. Analysis excludes deliveries outside the fixed horizon.

**Cost.** Wait incurs the shortage penalty. Expediting moves the existing shipment and adds its fee. An alternate purchase adds supply while the original PO remains due, so its entire purchase price and freight are incremental. A depleted buffer has no separate penalty. There is no salvage credit, carrying cost, uncertain lead time, reservation, split shipment or substitution. Site and currency are fixed. Conditions unsupported by these assumptions need new evidence/modeling.

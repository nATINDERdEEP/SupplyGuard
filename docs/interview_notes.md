# Interview questions and live extensions

1. **What does “matched” certify?** Show the lookup rows and quantity filter. Explain when partial shipments invalidate the full-order assumption.
2. **Why use an LLM at all?** Discuss flexible report language and selection of a clarification action. Point to the pieces example, the terse-report failure and the equally accurate, faster rules baseline.
3. **How does the third agent make a decision?** It sees executable alternatives and measured costs, then requests a recommendation or more evidence. Python validates the selected option against the minimum of the enumerated feasible set. Explain what is deliberately deterministic.
4. **What happens if the tool invents an ID?** Separate the model's proposed arguments, schema validation, textual grounding and SQL evidence. A well-formed hallucination can pass a type check.
5. **What does INR 190,500 mean?** For one simulated fixture, waiting costs 225,000 and buying a feasible 500-unit lot costs 34,500 with zero residual unmet units. The difference is modeled net benefit.
6. **How does approval survive a restart?** Use the same thread ID and SQLite checkpointer. Discuss validation before resume, idempotency and the unique ledger key.
7. **What would you change first?** Pick one observed failure. Propose a new, blinded test set with aliases, partial receipts and terse language before claiming improvement.
8. **How would this serve 1,000 users?** Walk through bounded queues, isolated sessions, snapshot/version checks, durable transactional storage and capacity measurements. See production_design.md.

**Live coding practice.** Add a budget ceiling to the planner. First decide whether the cap applies to incremental spend or total cost. Write a boundary test at the exact cap, preserve waiting as a candidate, then compare the new selection. A second exercise is a split-shipment evidence model that maintains both purchase-order and shipment IDs.

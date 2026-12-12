# Architecture and execution

Python 3.12 runs three role-specific Qwen decision policies through a LangGraph StateGraph. Each role gets an instruction, scoped tools and evidence. All roles reuse one local model. Specialist autonomy is bounded: the risk role can look up or ask, impact can calculate or request evidence, and planning can propose or refer a conflict back. Arithmetic, eligibility, minimum-cost verification and approval use application code.

```mermaid
flowchart TD
 R[Risk investigator] -->|resolved order| I[Impact analyst]
 R -->|missing ID or ambiguous PO| C[Human clarification]
 C -->|supplement report| R
 C -->|select evidenced PO| I
 I -->|cost and stockout message| P[Mitigation planner]
 I -->|missing or conflicting ETA| V[Risk evidence recheck]
 V -->|confirmed| I
 V -->|unresolved| E[Escalated]
 P -->|request clarification of impact| I
 P --> H[Human review]
 H -->|reconsider once| P
 H -->|reject| X[End]
 H -->|approve or valid override| S[Simulation ledger]
```

**Entry point.** `supplyguard.py start` creates a UUID and seeds business data. Each graph node appends evidence to the checkpointed trace. `contracts.py` validates handoffs. `local_model.py` sends one bounded request to Ollama. The SQL and deterministic tools are the source of record for IDs and amounts. See `risk_agent.py` for the earlier single-lookup exercise and clarification text; the CLI uses the broader role policy in `workflow.py`.

**Durability.** A SQLite LangGraph checkpointer stores the thread keyed by run ID. Human replies are validated before sending `Command(resume=...)`; invalid values would otherwise be journaled and replayed at the interrupt. Interrupt nodes have no irreversible operation before the pause. The final node inserts a simulated action under a unique run ID in a separate transaction. Replay of the same choice has no further effect. A conflicting replay fails. The checkpoint and ledger live in separate databases; idempotent insertion covers the crash window between them.

**Limits.** Two clarification replies, one tool-selection repair per decision, one reconsideration/feedback budget, graph recursion limit 30, 180-second local HTTP timeout. Invalid evidence and tool failures escalate rather than becoming an empty SQL result. Runtime model outages require operator investigation. Supported operation is one human resumer per local run. Production constraints are in production_design.md.

Framework references: [graph routing](https://docs.langchain.com/oss/python/langgraph/graph-api), [checkpoint interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts), [Ollama tool calling](https://docs.ollama.com/capabilities/tool-calling).

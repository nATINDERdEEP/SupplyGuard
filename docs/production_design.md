# Production design and failure modes

| Failure or operating condition | Current behavior | Next engineering decision |
|---|---|---|
| Plausible but invented supplier/product/quantity | Strict call schema, literal evidence screen, parameterized SQL and a quantity check; trace records rejected calls | Entity resolution against an authorized catalog, provenance spans, normalized units and adversarial report evaluation |
| Missing or disagreeing ETA | Impact requests evidence. Risk rechecks the business snapshot and escalates if unresolved | Timestamped records, source priorities and an evidence-correction workflow |
| Model returns malformed calls or is offline | One repair for invalid tool selections, finite HTTP timeout, explicit escalation on connection errors | Backoff for transient failures, circuit breaker, health metrics and incident ownership |
| Simultaneous approval or mutable inventory | Single-operator prototype, persistent checkpoints and unique simulated ledger key | Transactional compare-and-swap per run, snapshot version at approval, authenticated reviewers, outbox and audited authorization |
| Long prompts, costs and private reports | Local Qwen; stored prompts, business tool results, timing and token counts | Scoped access, encryption, redaction, retention and deletion; trace sampling and latency percentiles |
| Many concurrent users | Local SQLite and one GPU constrain concurrency | Introduce a work queue with per-tenant quotas; measure GPU batching and tail latency; migrate checkpoints and ledger to transactional server storage |
| Updates during a workflow | Reproducible code, model tag and reviewed fixtures | Pin the model digest, use versioned prompts and message migrations, drain old workers and canary new versions against frozen traces |

Use the current system for simulated demonstrations. Real procurement needs vendor authorization, authentication, segregation of duties, current quotes, cancellation rules and reconciliation. Multiple incoming shipments are incorporated when their ETAs are known. Unknown arrivals, substitutions, reserved stock, partial deliveries and shifting demand need explicit uncertainty handling before making consequential decisions.

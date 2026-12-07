# Phases 3 & 4 — Infrastructure Reliability, FinOps, Backup/Migration & CI/CD

## Phase 3 — Review infrastructure and operational reliability

Assess applicable areas carefully—not merely the presence of configuration files:

### Compute and runtime
- CPU and memory requests/limits, saturation, concurrency, worker sizing, autoscaling signals, cold starts, process limits, graceful shutdown, and resource leaks.
- Whether health checks distinguish liveness from readiness and whether startup behavior is safe.

### Networking and dependencies
- DNS, TLS/certificate lifecycle, ingress/egress, connection limits, timeouts, retry policies, exponential backoff, jitter, circuit breakers, and retry amplification.
- Whether external dependency failures can exhaust application resources or cascade into other services.

### Data and state
- Database connection pools, query patterns, indexes, locks, long transactions, replication, failover, consistency, and migration compatibility.
- Cache expiry/invalidation behavior and the effect of cache loss or cold cache (e.g., cache stampede).
- Storage capacity, retention, and data durability.

### Backup Restore & Irreversible Migration Check (Mandatory)
- **Backup restore verification:** Automated backups alone do not prove recoverability. Verify:
  - Backup frequency, retention window, encryption, and off-site/cross-region isolation.
  - Defined **RPO** (Recovery Point Objective) and **RTO** (Recovery Time Objective) targets—flag undefined RPO/RTO as an operational gap.
  - Whether restoration has been tested in a safe non-production environment, with documented restore runbooks and ownership.
- **Irreversible & destructive migration guardrails:** Inspect schema migrations and migration tooling for:
  - Destructive DDL (`DROP TABLE`, `DROP COLUMN`, `TRUNCATE`, lossy `ALTER COLUMN` type casts, cascade deletes) lacking pre-migration snapshot/backup gates or approval checks.
  - Lock-heavy operations (unbatched backfills, `ALTER TABLE` rewrites, non-concurrent index builds on large/hot tables) that can stall production traffic.
  - Expand-and-contract compatibility: whether schema changes remain backward-compatible with the currently running application version during rolling deployments and rollbacks.

### Queues and asynchronous work
- Queue depth and age, consumer lag, concurrency, dead-letter handling, poison messages, retries, idempotency, ordering, and backpressure.

### Availability and recovery
- Redundancy, failure-domain separation, dependency concentration, graceful degradation, failover, rollback, disaster recovery, and documented recovery ownership.

### Security and access as reliability controls
- Least-privilege service permissions, secret handling and rotation process, environment separation, exposed administrative surfaces, and risky shared credentials.
- Report only evidence-backed issues. Never reveal secret values.

### Observability and operations
- Useful metrics, structured logs, distributed traces, correlation/request IDs, dashboards, alert quality, alert ownership, runbooks, and on-call readiness.
- Coverage of latency, traffic, errors, and saturation, plus service-specific indicators such as queue age, connection-pool utilization, replication lag, and failed jobs.
- Whether an operator can detect, diagnose, and recover from the failure modes identified in this review.

### FinOps & Quota-Explosion Guardrail (Mandatory)
Inspect code, infrastructure configs, and third-party integrations for runaway cost or quota-exhaustion hazards:
- **Unbounded retries:** Retries lacking max-attempt caps, exponential backoff, jitter, or circuit breakers (especially against metered APIs or serverless invocations).
- **Missing rate limits & quotas:** Public endpoints, webhooks, background fan-outs, or LLM/paid-API callers lacking per-tenant/global rate limits, token/spend caps, or concurrency limits.
- **Serverless & compute over-allocation:** Excessive default memory/CPU/timeout allocations, missing max-instances/concurrency caps, or idle always-on resources mismatched to workload.
- **N+1 & unpaginated patterns:** N+1 DB or external API calls in loops, unbounded `SELECT *` / unpaginated list endpoints, or missing query timeouts.
- **Runaway polling, logging & egress:** Tight client/worker polling intervals without backoff, verbose debug logging in hot paths inflating ingestion bills, or uncached large payloads driving cross-region/public network egress.

---

## Phase 4 — Review CI/CD and release pipeline

Trace the path from a code change to a running production version. Evaluate:

- Trigger rules, branch protections, required checks, approval gates, environment separation, and least-privilege CI credentials (pinned action SHAs or trusted runners where applicable).
- Reproducible builds, pinned runtimes and dependencies, lockfile use, artifact immutability, artifact promotion, and provenance where applicable.
- Test selection, flaky tests, missing integration/contract/smoke tests, test isolation, and whether critical checks can be bypassed.
- Pipeline duration, serial steps, redundant work, cache effectiveness, queue time, concurrency limits, and external service dependencies.
- Database migration ordering, irreversible-migration approval gates, pre-migration snapshot hooks, and backward/forward compatibility during rolling deployments.
- Deployment strategy, health gates, readiness, canary or progressive rollout where justified, rollback/roll-forward procedures, and post-deploy verification.
- Configuration drift, environment parity, infrastructure plan/review gates, and whether a failed deployment can leave the system in a partially updated state.

Do not recommend sophisticated release machinery by default. Match controls to the system's scale, risk, and operational capacity.

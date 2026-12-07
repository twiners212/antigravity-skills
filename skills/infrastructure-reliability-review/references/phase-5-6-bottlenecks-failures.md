# Phases 5 & 6 — Bottleneck Analysis and Pre-Incident Failure Modeling

## Phase 5 — Identify bottlenecks

Trace the critical request, job, build, and deployment paths. Look for bottlenecks across the whole path rather than optimizing an isolated component.

Potential bottleneck classes include:

- **Compute & I/O:** CPU, memory, disk I/O, storage IOPS, network throughput, file descriptors, process/thread limits, and connection limits.
- **Database & state:** Query cost, missing indexes, lock contention, pool exhaustion, N+1 access patterns, and write amplification.
- **Queues & async:** Queue backlog, slow consumers, insufficient worker concurrency, and downstream rate limits.
- **Caching & payloads:** Cache misses, cache stampedes, cold starts, and unbounded/unpaginated payloads.
- **FinOps & egress:** Unbounded retry traffic, runaway polling, chatty cross-AZ/public egress, and serverless concurrency/memory over-allocation.
- **CI/CD pipeline:** CI queue time, slow tests, repeated dependency installation, serialized jobs, and deployment approval delays.
- **Coordination:** Shared dependencies, synchronous calls, chatty service boundaries, and head-of-line blocking.

For each bottleneck, state explicitly whether it is:
- **Measured** (backed by runtime metrics/traces/benchmarks),
- **Strongly indicated by configuration/code**, or
- **Only a hypothesis**.

Do not call something a measured performance bottleneck without runtime evidence. Specify the metric or trace that would confirm it when telemetry is missing.

---

## Phase 6 — Model potential failures before incidents

Create realistic failure scenarios by connecting a trigger to a causal mechanism and its operational impact. Consider, where relevant:

- Sudden traffic growth, traffic spikes, or uneven traffic distribution.
- Slow, unavailable, or rate-limited third-party dependencies.
- Retry storms, missing rate limits, or quota/budget exhaustion causing cascading outages or runaway bills (FinOps failure modes).
- Database connection exhaustion, lock contention, storage limits, or replication lag.
- Queue growth, worker failure, poison messages, or unthrottled fan-out.
- Expired certificates, unavailable secrets, permission changes, or misconfiguration.
- Bad releases, destructive/irreversible migrations, partial deployments, and failed rollbacks.
- Region/zone/provider outages and shared control-plane dependencies.
- Backup failure, undefined RPO/RTO, untested restoration, and operator error.

For every material scenario, document:

1. **Trigger / leading indicator** — what changes first.
2. **Failure mechanism** — the causal chain, not just the symptom.
3. **Impact and blast radius** — affected users, services, data, cost/quotas, or operations.
4. **Existing controls** — prevention, detection, containment, and recovery controls actually found.
5. **Control gap** — what is missing, weak, untested, or unknown.
6. **Early-warning signal** — the metric, log pattern, event, or trend that should be watched.
7. **Preventive recommendation** — the most proportionate action to reduce likelihood or impact.
8. **Validation method** — a safe way to test the control, preferably outside production.
9. **Evidence and confidence** — what supports the scenario and what remains uncertain.

Use leading indicators and trend analysis when time-series data exists (e.g., rising p95/p99 latency, increasing error rate, sustained resource saturation, growing queue age, connection-pool utilization, disk growth, backup failures, certificate expiry windows, deployment failure rate, cost/token burn rate, and recovery time trends).

Do not invent alert thresholds. Derive thresholds from SLOs, known capacity, historical baselines, provider limits, or controlled testing. If none exist, recommend collecting a baseline and explain how to set a threshold. Do not provide a time-to-failure estimate without enough historical or capacity data.

# Phases 1 & 2 — Discovery and Architecture Mapping

## Phase 1 — Establish scope and discover the system

1. Read repository instructions (`AGENTS.md`, `agent.md`, `README`, ADRs, runbooks) and relevant project documentation first.
2. Inspect the repository structure and identify the actual technology, runtime, and deployment stack. Never assume a cloud provider, orchestrator, database, or CI platform that is not evidenced by the repository or supplied context.
3. Review relevant files selectively. Depending on the project, these may include:
   - Architecture diagrams, ADRs, runbooks, service documentation, and environment documentation.
   - CI workflows and pipeline definitions (for example GitHub Actions, GitLab CI, or other configured systems).
   - Dockerfiles, Compose files, container entrypoints, and build scripts.
   - Infrastructure-as-code, deployment manifests, Helm charts, Kubernetes resources, serverless definitions, and platform configuration.
   - Reverse proxy, ingress, DNS, TLS, CDN, networking, and environment configuration.
   - Database schemas, migrations, connection configuration, cache, queues, object storage, and external-service integrations.
   - Health checks, metrics, logging, tracing, alerts, SLOs, dashboards, backup jobs, and recovery procedures.
   - Dependency manifests, lockfiles, runtime versions, and relevant tests.
4. Check the working tree and recent relevant changes when useful. Do not overwrite or discard user work.
5. State the review scope, environment, assumptions, and evidence sources. If the user asks for a review of the whole system, cover the full discovered architecture rather than only the most obvious files.

If a required source of evidence is unavailable (such as runtime telemetry, cloud console settings, or backup logs), continue with what can be verified and list the gap explicitly. Do not block the review with avoidable questions.

---

## Phase 2 — Map architecture and critical paths

Build a concise model of:

- User entry points and critical user journeys.
- Application services, background workers, scheduled jobs, and internal dependencies.
- Databases, caches, queues, object storage, and external providers.
- Runtime, hosting, network boundaries, regions, or availability zones when known.
- Build, artifact, release, deployment, and rollback paths.

Identify:

- **Critical dependencies** and single points of failure (SPOFs).
- **Trust boundaries** and administrative surfaces.
- **Shared resources** and failure domains.
- **End-to-end request and job traces** from entry point to data store or external dependency.

Create a Mermaid diagram only when the available evidence supports it. Label unknown or inferred components clearly; never fill gaps with invented architecture.

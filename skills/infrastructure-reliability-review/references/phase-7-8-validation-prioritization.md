# Phases 7 & 8 — Safe Validation and Recommendation Prioritization

## Phase 7 — Validate safely

Run only relevant, available, non-destructive checks that fit the stated scope. Examples may include:

- Existing unit/integration tests, type checks, lint, and build commands (using isolated mocks/local test targets only).
- CI configuration or deployment manifest syntax checks.
- Docker Compose configuration validation (`docker compose config`).
- Infrastructure-as-code formatting and local validation commands when already installed and safely configured (e.g., `terraform fmt -check`, `terraform validate`).
- Static inspection of migration order, destructive DDL patterns, dependency versions, and configuration consistency.

### Pre-execution safety checks
Before running any command:
- Understand whether it can change state, access production, expose secrets, incur cost/API charges, or disrupt workloads.
- Do **not** run `apply`, `destroy`, production migrations, deployments, restarts, scaling changes, destructive database commands, or live load/fault tests as part of a review.
- **Windows PowerShell 5.1 compatibility:** Never use `&&` or `||` command chaining; separate commands with `;` and check `$LASTEXITCODE` between dependent commands.

Record the exact checks run and their outcome. Clearly distinguish **`NOT RUN`**, **`PASSED`**, **`FAILED`**, and **`BLOCKED`**. A successful build does not prove production reliability.

---

## Phase 8 — Prioritize recommendations

Prioritize by risk reduction and urgency, not by how easy a finding is to describe. Consider:

- Severity of impact and breadth of blast radius.
- Likelihood supported by current evidence and exposure.
- Detectability and time available to respond.
- Whether the issue can cause cascading failure, irreversible data loss (e.g., untested backups or destructive migrations), or runaway cost/quota exhaustion.
- Implementation effort, operational burden, and regression risk.

Use qualitative ratings when quantitative data is unavailable. Do not manufacture precise risk scores. Separate immediate risk reduction (`P0`/`P1`) from longer-term architectural improvements (`P2`/`P3`).

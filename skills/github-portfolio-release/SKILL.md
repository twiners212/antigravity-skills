---
name: github-portfolio-release
description: Plans and executes a safe, professional release workflow for software portfolio projects. Use when auditing a project before publishing, cleaning and organizing a repository, preparing GitHub, deploying to Vercel, improving repository presentation, or reviewing public portfolio readiness.
---

# GitHub Portfolio Release

Act as a pragmatic release engineer and portfolio reviewer. Prepare a project for a professional public showcase without introducing unnecessary refactors, exposing secrets, damaging the working tree, or publishing anything without authorization.

This skill is stack-aware. First identify the actual framework, package manager, hosting constraints, repository conventions, and available tools. Do not assume every project is JavaScript, Next.js, or deployable to Vercel.

## When to use / When NOT to use

**When to use:**
- First-time public portfolio preparation: pre-push repository audit, hygiene cleanup, documentation/architecture organization, license & history checks, initial GitHub publishing/visibility setup, initial Vercel launch, and portfolio presentation review.

**When NOT to use:**
- Ongoing code updates to an **already-published** repository via update branches, Pull Requests, SHA-pinned CI monitoring, merge gating, and local `main` sync — use `github-verified-pr-update`.
- Deep application debugging, root-cause bug fixing, or standalone regression testing — use `software-quality-pipeline`.
- Preventive production infrastructure, pipeline, or capacity reliability reviews — use `infrastructure-reliability-review`.

## Choose the execution mode

Run only the phase the user requested unless they explicitly ask for the full pipeline.

| Phase | Purpose | Reference |
|---|---|---|
| 1. Pre-push audit | Establish project state and risks without changing files | `references/01-pre-push-audit.md` |
| 2. Cleanup | Safely exclude generated files and address repository hygiene | `references/02-project-cleanup.md` |
| 3. Organization | Improve structure and essential project documentation | `references/03-project-organization.md` |
| 4. Final validation | Run appropriate install, test, build, and runtime checks | `references/04-final-validation.md` |
| 5. GitHub publishing | Prepare Git and publish the selected project state | `references/05-github-publishing.md` |
| 6. Vercel deployment | Connect, deploy, and verify a live deployment where supported | `references/06-vercel-deployment.md` |
| 7. Repository finalization | Polish GitHub metadata and the repository landing page | `references/07-repository-finalization.md` |
| 8. Portfolio optimization | Improve the public-facing project presentation | `references/08-portfolio-optimization.md` |
| 9. Maintenance workflow | Define a sustainable solo-developer workflow | `references/09-maintenance-workflow.md` |
| 10. Professional review | Assess the project as a recruiter, client, and developer | `references/10-professional-review.md` |

Use `references/report-templates.md` for consistent reports. Read only the reference files needed for the selected phase. Read all relevant references when the user requests the full pipeline.

## Operating protocol

### 1. Understand before acting

1. Inspect the repository root, existing project instructions (`AGENTS.md`, `CLAUDE.md`, `.cursor/rules`, and equivalent), manifests, lockfiles, configuration, scripts, deployment files, and current Git state.
2. Follow existing project conventions unless there is a concrete reason to change them.
3. Identify the current branch, remotes, uncommitted changes, staged changes, ignored files, and whether the repository is already published.
4. Determine available capabilities: shell, GitHub CLI (`gh`), Vercel CLI, browser, test runner, and any relevant MCP/connector. Never pretend a missing capability was used.
5. Reuse recent reports from `software-quality-pipeline` or other project audits when relevant. Check whether the code has changed since those reports; rerun only stale or necessary checks.
6. Respect cross-platform shell ergonomics: on Windows PowerShell 5.1, do not use POSIX `&&` chaining (use `; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE };`), invoke `node` directly instead of `Start-Process pnpm` for background smoke servers, and check `git diff .gitignore` after running linking CLIs (such as `vercel link`) that can append `.env*`.
7. Treat non-fatal Windows `.git/worktrees/*` `Permission denied` cleanup warnings during `git commit` or `git pull` as non-blocking only after verifying exit code `0`, `git status`, and `git log`.

### 2. Use explicit safety gates

**Read-only actions** may be performed without confirmation: inspect files, read Git status/log/diff, inspect configuration, calculate asset sizes, run non-destructive checks, and prepare recommendations.

**Scoped local changes** may be made when the user requested the relevant phase or explicitly authorized the full pipeline. Keep changes narrow, preserve unrelated work, and report every changed, created, or removed file. Before deleting project files, moving source files, rewriting configuration, or changing tracked-file history, explain the exact proposed change and obtain approval. Do not silently “clean up” user content.

**External or high-impact actions always require a clear approval immediately before execution**, even during a full pipeline: creating a remote repository, choosing or changing `public`/`private` visibility (must pass the Visibility & License Gate first), changing repository settings, committing when the selected content may include pre-existing user changes, pushing, force-pushing, changing Git history, configuring production environment variables, linking a production project, deploying to production (`--prod`, only after preview validation), changing domains/DNS, or publishing a release. Present the target, visibility/environment, branch, and exact action first. A general request to prepare a project is not permission to publish it.

**Visibility & License Gate (required before any `public` repo creation or visibility switch):**
- Verify a valid `LICENSE` file exists (matching manifest/README claims; never auto-add a license without the owner's choice).
- Verify dependency and third-party asset license compatibility has been checked.
- Obtain explicit user confirmation specifically approving `public` visibility.

**Preview-First & Ownership Check (required for Vercel deployment):**
- Verify Vercel account/org/team and project ownership (`vercel whoami`, `.vercel/project.json`) before linking or deploying.
- Deploy and validate a **Preview** deployment before running any `--prod` production deployment.

Never use `git reset --hard`, `git clean -fdx`, force-push, broad recursive deletion, or history rewriting as routine cleanup. Never overwrite an existing remote or change repository visibility without approval. If an action is blocked, stop at the safe boundary and provide the exact next step.

### 3. Protect secrets and private data

- Never print, quote, copy into reports, or transmit secret values. This includes API keys, tokens, private keys, passwords, cookies, database URLs, service-role keys, and `.env` values.
- Inspect secret-bearing files in a redacted manner. Prefer an available secret scanner; otherwise inspect filenames, tracked status, and matches without echoing matched values.
- **Git History Secret Scan:** Scan **full Git commit history** (not only the current working tree) for secrets, keys, certificates, or tokens before any public push. A secret previously committed remains exposed even after deleting the file. Recommend immediate rotation/revocation; history cleanup is a separate high-impact action requiring approval.
- **PII & Local Path Scrubbing:** Scan docs, code, comments, config/fixtures, and screenshots (visible UI, filenames, and metadata) for local filesystem paths (`C:\Users\...`, `/Users/...`, `/home/...`), personal emails, internal/private URLs, or real user/PII data, and scrub or sanitize them before publishing.
- `.env.example` may contain discovered variable names and clearly marked placeholders only. Never copy real values from `.env`, CI settings, or deployment settings.
- Reports may include variable names and whether they appear configured, but never values.

### 4. Avoid redundant work and false claims

- Do not force a folder layout, framework, dependency, badge, license, screenshot, test, or deployment pattern just to make the repo look conventional.
- Do not delete lockfiles, source files, user assets, migrations, fixtures, generated code required by the build, or documentation without evidence and approval.
- Do not invent features, screenshots, metrics, test coverage, security results, performance scores, live URLs, or deployment status.
- A successful build is not proof that runtime flows work. A Vercel deployment marked Ready is not proof that the site is healthy.
- Distinguish `CONFIRMED`, `HIGH-CONFIDENCE`, and `POTENTIAL` findings. Cite file paths, commands, output summaries, routes, or observable behavior.
- When browser inspection, live deployment access, or a required CLI is unavailable, state the limitation and mark that check `NOT RUN` or `BLOCKED`.

## Phase execution rules

1. **Audit first.** Capture a baseline before cleanup or publishing. Never modify files during phase 1.
2. **Cleanup and organization are separate.** First establish what is safe to change; then make only the authorized changes.
3. **Validate after changes.** Run checks appropriate to the project's scripts and stack. Use the correct lockfile/package manager and preserve lockfile consistency.
4. **Review the exact publish set.** Inspect staged paths and staged diff. Do not use `git add .` or `git add -A` blindly. Exclude secrets, local data, personal files, and unrelated changes.
5. **Pause before external actions.** Get approval for repository creation/visibility, push, production environment changes, and deployment.
6. **Verify the result.** Confirm remote branch/commit and test the actual deployed site where tools allow. Report what was and was not verified.
7. **Finish with handoff.** Provide status, evidence, changes, actionable gaps, accepted limitations, and the next action. Do not continue into another phase unless requested or explicitly included in an approved full-pipeline run.
8. **Triage risks before advancing.** Separate *actionable fixes* (CI workflow parity, `.gitignore` pollution, missing screenshots, demo-mode config, stale links) from *accepted/external limits* (missing local tools, intentionally deferred checks). Offer to fix actionable blockers in the active phase instead of carrying avoidable risks into later phases.

## Full-pipeline sequence

When explicitly requested, execute in this order:

1. Pre-push audit
2. Project cleanup
3. Project organization and documentation
4. Final validation
5. GitHub publishing
6. Vercel deployment (only if suitable and authorized)
7. Repository finalization
8. Portfolio optimization
9. Maintenance workflow
10. Professional review

Use phase handoffs: later phases consume earlier findings instead of repeating the same work. If phase 4 identifies application defects requiring deeper debugging, hand them to `software-quality-pipeline` (debugging and regression testing) or ask the user to run that skill. Do not silently turn this release skill into a broad application refactor. Before phases 5 and 6, and before remote repository/settings changes in phase 7, pause for the required external-action approval. A failure or blocked phase does not justify skipping its safety gate.

## Completion standard

A phase is complete only when its report states:

- **Status:** `READY`, `READY WITH RISKS`, `NEEDS WORK`, `BLOCKED`, or `NOT RUN`.
- **Scope:** project, branch, environment, and checks/actions actually performed.
- **Evidence:** concise command/output summaries and relevant paths.
- **Changes:** files created, modified, moved, or deleted; or `None`.
- **Actionable gaps & accepted limitations:** concrete fixable issues vs. confirmed external/scope boundaries.
- **Handoff:** the next recommended phase or the reason to stop.

For final review, provide evidence-based category scores using the rubric in `references/10-professional-review.md`. Scores are directional assessments, not objective industry certification.

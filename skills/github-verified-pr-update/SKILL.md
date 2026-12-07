---
name: github-verified-pr-update
description: >-
  Safely ships ongoing code updates to an existing GitHub repository via an
  isolated update branch and Pull Request with explicit staging, stale-base
  checks, pre-push verification, SHA-pinned CI monitoring, safe merge gating,
  local main sync, and optional post-deploy smoke checks. Use when the user asks
  to push updates, open an update branch/PR, verify before pushing, or merge
  after CI passes.
---

# GitHub Verified PR Update

Execute a disciplined **verify -> branch -> PR -> CI watch -> merge -> post-deploy**
workflow for ongoing repository updates without pushing directly to protected or
default branches.

## When to use / When NOT to use

**When to use:**
- Shipping ongoing code, config, or release updates to an **existing** repository via an isolated update branch and Pull Request.
- Running local pre-push verification, watching SHA-pinned GitHub Actions runs, gating merges, syncing local `main`, or creating a follow-up version tag/release.

**When NOT to use:**
- First-time public portfolio repository audit, repo cleanup, documentation organization, initial GitHub publishing/visibility selection, or initial Vercel launch and portfolio presentation review — use `github-portfolio-release`.
- Standalone bug investigation, root-cause debugging, or regression test creation without shipping a PR — use `software-quality-pipeline`.
- Preventive production architecture, pipeline, or capacity reliability reviews — use `infrastructure-reliability-review`.

## Prerequisites & Guardrails

1. **Inspect repo context first (read-only):**
   - Check `git status -sb`, `git branch -vv`, `git log --oneline -5`, the project manifest (e.g. `package.json`, `pyproject.toml`), and `.github/workflows/*.yml` to learn the exact CI gates and default branch (typically `main`).
   - Check `gh auth status` early so missing CLI auth is caught before branching/pushing.
2. **Protect secrets & production databases:**
   - Never print secret values from `.env*` or CI configs.
   - Before running DB-touching tests, seeds, or mutating E2E scripts, verify the target `DATABASE_URL` / `DIRECT_DATABASE_URL` hostname is local or explicitly approved.
3. **Explicit Staging & Dirty-Tree Guard:**
   - **Never** run `git add -A` or `git add .`. Stage only explicitly named paths (`git add <path1> <path2>`).
   - Before committing, inspect untracked and modified files (`git status -sb`), unstaged diffs, and the exact staged set (`git diff --cached --stat` and `git diff --cached`) so secrets, `.env*` files, build logs, or stray/unrelated files are never committed.
   - Preserve pre-existing unrelated changes in the working tree; never bundle or discard them without explicit user approval.
4. **Shell compatibility (Windows PowerShell 5.1):**
   - Never use POSIX `&&` or `||` command chaining in PowerShell 5.1; separate commands with `;` and check `$LASTEXITCODE` after every critical command (`cmd1; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }`).
   - On Windows, leftover `.git/worktrees/*` directories can emit non-fatal `Permission denied` cleanup warnings during `git commit` or `git pull`; confirm actual success via exit code `0`, `git status`, and `git log` before treating it as a failure.

## Step-by-Step Workflow

### 1. Pre-Push Local Verification Gate
Match the repository's CI checks locally on the exact changes to be shipped:
- Run static analysis, lint, unit tests, and build commands defined in the project manifest and CI workflows.
- Run targeted integration/E2E tests affected by the diff (using safe/non-production DB targets only).
- When integration tests and browser E2E tests share a database, run them **sequentially** (never concurrently) to prevent seed-count or state collisions.
- If the update is a versioned release (e.g., `1.0.0` -> `1.1.0`), bump the manifest version (`package.json`) and update `CHANGELOG.md` (*Keep a Changelog* format) **before** running the final `typecheck`/`lint` gate.
- Enforce the Explicit Staging & Dirty-Tree Guard: review `git status -sb`, stage explicitly by path, and verify `git diff --cached --stat` before committing.

### 2. Isolate Updates & Guard Against Stale Base Branch
Never push updates directly to the default branch when a PR workflow is requested:
- **If currently on a clean update branch:** ensure all intended changes are explicitly staged and committed cleanly.
- **If commits were already made on local `main` ahead of `origin/main`:**
  1. Create the update branch from current `HEAD`: `git checkout -b <type>/<short-topic>; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }` (e.g., `fix/auth-contrast` or `feat/audit-sync`).
  2. Reset local `main` back to `origin/main`: `git branch -f main origin/main` (verify `git log --oneline <branch> ^main` shows all intended commits).
- **If uncommitted changes exist on `main`:** create the branch first (`git checkout -b <type>/<short-topic>; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }`), then review `git status -sb` / `git diff`, stage explicitly by path, inspect `git diff --cached --stat`, and commit only scoped files.
- **Stale Base Branch Guard (required before opening or merging a PR):**
  1. Fetch latest remote state: `git fetch origin; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }`.
  2. Check whether the update branch is behind `origin/main` (or the target base branch): `git rev-list --left-right --count origin/main...HEAD`.
  3. If the left count (`origin/main` ahead of `HEAD`) is non-zero, rebase (`git rebase origin/main`) or merge (`git merge origin/main`) per repo convention, resolve any conflicts, and re-run Step 1 verification before pushing.

### 3. Push & Open Pull Request
1. Push with upstream tracking:
   `git push -u origin <branch>; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }`
2. Create the PR targeting the default branch with a concise change summary and exact local verification evidence:
   `gh pr create --base main --head <branch> --title "<title>" --body "<body>"; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }`
   (When shipping performance or bundle optimizations, include measured before/after build outputs such as First Load JS per route rather than estimates.)
3. If `gh` is unavailable or unauthenticated, stop after push and provide the exact PR URL, title, and body to the user.

### 4. SHA-Pinned CI Verification, Pre-Merge Gates & Merge
Never merge while any CI job is failing, while the branch is stale, before required env/migration readiness is confirmed, or before the latest commit's runs complete:
1. **Re-verify Stale Base Branch Guard before merge:**
   - Run `git fetch origin; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }` and confirm the update branch is not behind `origin/main` (`git rev-list --left-right --count origin/main...HEAD` and PR `mergeStateStatus`). If behind, update the branch, re-run Step 1 locally, push, and watch CI on the new SHA.
2. **Check branch protection before using `--auto`:**
   - Query `gh api repos/{owner}/{repo}/branches/main/protection` (or inspect PR `mergeStateStatus`).
   - **Pitfall:** If branch protection does *not* enforce required status checks, `gh pr merge --auto` merges **immediately** without waiting for CI. Only use `--auto` when required checks are genuinely enforced by GitHub.
3. **Wait for ALL CI runs matching the exact pushed commit SHA:**
   - Capture `$sha = (git rev-parse HEAD).Trim()`.
   - Poll `gh run list --branch <branch> --event pull_request --commit $sha --json databaseId --jq ".[].databaseId"` (2s interval up to ~20s, without `--limit 1` so multiple PR workflows are all discovered) instead of blindly running `gh pr checks --watch` immediately (which can latch onto an older commit's finished run).
   - **No-CI / skipped fallback:** If no workflow runs appear after ~20s (e.g., no GitHub Actions configured or `paths-ignore` skipped them), verify `gh pr checks <prNumber>` for any external status checks and proceed cleanly instead of hanging or failing.
   - Watch every returned workflow run for `$sha` to completion: `foreach ($id in $runIds) { gh run watch $id --exit-status --interval 15; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE } }` (or run `gh pr checks <prNumber> --watch` once the runs for `$sha` have registered).
4. **If any check fails (CI Retry Cap = 3):**
   - Inspect exact failure logs (`gh run view <runId> --job <jobId> --log-failed`), fix on `<branch>`, re-verify locally, stage explicitly, push, and repeat Step 4.3. Do **not** merge.
   - **Retry cap:** Allow at most **3 auto-fix iterations** for the same failing CI check. If that check still fails after 3 attempts, stop auto-fixing and escalate to the user with the failing check name, run/job IDs, failure summary, and attempted fixes.
5. **Pre-Merge Migration & Env Var Gate:**
   - Inspect the PR diff (`git diff origin/main...HEAD --stat` or `gh pr diff <prNumber> --name-only`).
   - If the diff modifies database schemas/migrations or adds/renames environment variables, **pause before merging** and explicitly confirm with the user that target/production environment variables are configured and database migration readiness (ordering, backwards compatibility, backup/rollout plan) is verified.
6. **If all checks pass and pre-merge gates are satisfied:**
   - Merge cleanly and delete the remote update branch (`--squash` by default, unless repository settings or the user explicitly specify `--merge` or `--rebase`):
     `gh pr merge <prNumber> --squash --delete-branch; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }`

### 5. Post-Merge Sync & Live Verification
1. After confirming the PR is merged, switch back to `main`, fast-forward, and remove the local update branch (`-D` is required after `--squash` because the squashed commit has a new SHA, making `-d` fail):
   ```powershell
   git checkout main; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
   git pull --ff-only; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
   git branch -D <branch>; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
   ```
2. Find and watch all `push` CI runs on `main` matching the new merge commit SHA (`--event push --commit <main_HEAD_SHA>`) across all triggered CI/deploy workflows and jobs (skipping cleanly if none are triggered).
3. If the repo deploys to a live host (e.g., Vercel), verify the new production deployment reaches `Ready` (e.g., `npx vercel ls --yes`), then run strictly **read-only** production smoke checks against the live URL.
4. **If the merged PR is a versioned release (and approved by the user):**
   - Verify the merge commit on `main` (`git log -n 3 --oneline`), then create and push an **annotated** tag: `git tag -a vX.Y.Z -m "..."; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }` and `git push origin vX.Y.Z; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }`.
   - Match the repository's existing release style via `gh release list` / `gh release view <prev-tag>`, write release notes to a temporary markdown file, run `gh release create vX.Y.Z --title "<title>" --notes-file <temp-file>; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }`, delete the temporary file immediately, and confirm clean `git status` + `gh release list` (`Latest`).

## Completion Report
Report concisely with verified evidence only:
- Pre-push check results, base-branch sync status, and exact branch/commits shipped.
- PR URL, triggered workflow run IDs/statuses across all CI/deploy workflows and jobs, migration/env-var gate confirmation (if applicable), and merge commit SHA.
- Live deployment status and post-deploy read-only verification results (or any skipped/blocked steps).

---
name: github-verified-pr-update
description: >-
  Safely ships code updates to GitHub via an isolated update branch and Pull
  Request with pre-push verification, SHA-pinned CI monitoring, safe merge
  gating, local main sync, and optional post-deploy smoke checks. Use when the
  user asks to push updates, open an update branch/PR, verify before pushing,
  or merge after CI passes.
---

# GitHub Verified PR Update

Execute a disciplined **verify -> branch -> PR -> CI watch -> merge -> post-deploy**
workflow for ongoing repository updates without pushing directly to protected or
default branches.

## Prerequisites & Guardrails

1. **Inspect repo context first (read-only):**
   - Check `git status -sb`, `git branch -vv`, `git log --oneline -5`, the project manifest (e.g. `package.json`, `pyproject.toml`), and `.github/workflows/*.yml` to learn the exact CI gates and default branch (typically `main`).
   - Check `gh auth status` early so missing CLI auth is caught before branching/pushing.
2. **Protect secrets & production databases:**
   - Never print secret values from `.env*` or CI configs.
   - Before running DB-touching tests, seeds, or mutating E2E scripts, verify the target `DATABASE_URL` / `DIRECT_DATABASE_URL` hostname is local or explicitly approved.
3. **Shell compatibility (Windows PowerShell 5.1):**
   - Never rely on `;` alone to fail fast — check `$LASTEXITCODE` between commands (`cmd1; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }`).
   - On Windows, leftover `.git/worktrees/*` directories can emit non-fatal `Permission denied` cleanup warnings during `git commit` or `git pull`; confirm actual success via exit code `0`, `git status`, and `git log` before treating it as a failure.

## Step-by-Step Workflow

### 1. Pre-Push Local Verification Gate
Match the repository's CI checks locally on the exact changes to be shipped:
- Run static analysis, lint, unit tests, and build commands defined in the project manifest and CI workflows.
- Run targeted integration/E2E tests affected by the diff (using safe/non-production DB targets only).
- When integration tests and browser E2E tests share a database, run them **sequentially** (never concurrently) to prevent seed-count or state collisions.
- If the update is a versioned release (e.g., `1.0.0` -> `1.1.0`), bump the manifest version (`package.json`) and update `CHANGELOG.md` (*Keep a Changelog* format) **before** running the final `typecheck`/`lint` gate.
- Audit staged/untracked files (`git status -sb`, `git diff --stat`) so secrets, build logs, or stray temp files are excluded before committing.

### 2. Isolate Updates on an Update Branch
Never push updates directly to the default branch when a PR workflow is requested:
- **If currently on a clean update branch:** ensure all intended changes are committed cleanly.
- **If commits were already made on local `main` ahead of `origin/main`:**
  1. Create the update branch from current `HEAD`: `git checkout -b <type>/<short-topic>` (e.g., `fix/auth-contrast` or `feat/audit-sync`).
  2. Reset local `main` back to `origin/main`: `git branch -f main origin/main` (verify `git log --oneline <branch> ^main` shows all intended commits).
- **If uncommitted changes exist on `main`:** create the branch first (`git checkout -b <type>/<short-topic>`), then review `git diff` and commit only scoped files.

### 3. Push & Open Pull Request
1. Push with upstream tracking:
   `git push -u origin <branch>`
2. Create the PR targeting the default branch with a concise change summary and exact local verification evidence:
   `gh pr create --base main --head <branch> --title "<title>" --body "<body>"`
   (When shipping performance or bundle optimizations, include measured before/after build outputs such as First Load JS per route rather than estimates.)
3. If `gh` is unavailable or unauthenticated, stop after push and provide the exact PR URL, title, and body to the user.

### 4. SHA-Pinned CI Verification & Merge Gate
Never merge while any CI job is failing or before the latest commit's runs complete:
1. **Check branch protection before using `--auto`:**
   - Query `gh api repos/{owner}/{repo}/branches/main/protection` (or inspect PR `mergeStateStatus`).
   - **Pitfall:** If branch protection does *not* enforce required status checks, `gh pr merge --auto` merges **immediately** without waiting for CI. Only use `--auto` when required checks are genuinely enforced by GitHub.
2. **Wait for ALL CI runs matching the exact pushed commit SHA:**
   - Capture `$sha = (git rev-parse HEAD).Trim()`.
   - Poll `gh run list --branch <branch> --event pull_request --commit $sha --json databaseId --jq ".[].databaseId"` (2s interval up to ~20s, without `--limit 1` so multiple PR workflows are all discovered) instead of blindly running `gh pr checks --watch` immediately (which can latch onto an older commit's finished run).
   - **No-CI / skipped fallback:** If no workflow runs appear after ~20s (e.g., no GitHub Actions configured or `paths-ignore` skipped them), verify `gh pr checks <prNumber>` for any external status checks and proceed cleanly instead of hanging or failing.
   - Watch every returned workflow run for `$sha` to completion: `foreach ($id in $runIds) { gh run watch $id --exit-status --interval 15 }` (or run `gh pr checks <prNumber> --watch` once the runs for `$sha` have registered).
3. **If any check fails:**
   - Inspect exact failure logs (`gh run view <runId> --job <jobId> --log-failed`), fix on `<branch>`, re-verify locally, push, and repeat Step 4.2. Do **not** merge.
4. **If all checks pass:**
   - Merge cleanly and delete the remote update branch (`--squash` by default, unless repository settings or the user explicitly specify `--merge` or `--rebase`):
     `gh pr merge <prNumber> --squash --delete-branch`

### 5. Post-Merge Sync & Live Verification
1. After confirming the PR is merged, switch back to `main`, fast-forward, and remove the local update branch (`-D` is required after `--squash` because the squashed commit has a new SHA, making `-d` fail):
   ```powershell
   git checkout main
   git pull --ff-only; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
   git branch -D <branch>
   ```
2. Find and watch all `push` CI runs on `main` matching the new merge commit SHA (`--event push --commit <main_HEAD_SHA>`) across all triggered CI/deploy workflows and jobs (skipping cleanly if none are triggered).
3. If the repo deploys to a live host (e.g., Vercel), verify the new production deployment reaches `Ready` (e.g., `npx vercel ls --yes`), then run strictly **read-only** production smoke checks against the live URL.
4. **If the merged PR is a versioned release (and approved by the user):**
   - Verify the merge commit on `main` (`git log -n 3 --oneline`), then create and push an **annotated** tag: `git tag -a vX.Y.Z -m "..."` and `git push origin vX.Y.Z`.
   - Match the repository's existing release style via `gh release list` / `gh release view <prev-tag>`, write release notes to a temporary markdown file, run `gh release create vX.Y.Z --title "<title>" --notes-file <temp-file>`, delete the temporary file immediately, and confirm clean `git status` + `gh release list` (`Latest`).

## Completion Report
Report concisely with verified evidence only:
- Pre-push check results and exact branch/commits shipped.
- PR URL, triggered workflow run IDs/statuses across all CI/deploy workflows and jobs, and merge commit SHA.
- Live deployment status and post-deploy read-only verification results (or any skipped/blocked steps).

# Broken workflow answers

How to practice: copy one file into `.github/workflows/`, push, observe, diagnose from the logs and
the UI only, fix, then read the answer. Also run `zizmor .github/workflows/` before and after.

| File | Root cause | Fix | The general lesson |
|---|---|---|---|
| 01 | Uploading SARIF needs `security-events: write`; the workflow grants only `contents: read` | add `permissions: {contents: read, security-events: write}` **on that job** | read the error literally; least privilege means granting per job, so new steps can need new grants |
| 02 | `${{ }}` is expanded into the shell script before it runs, so the PR title becomes code (script injection) | `env: {TITLE: ${{ github.event.pull_request.title }}}` then `echo "Thanks: $TITLE"` | untrusted context goes through `env:`, never inline; zizmor and CodeQL for Actions flag it |
| 03 | The job's `if:` never matches on `push`, so it's **skipped**, and a skipped required check counts as passing | trigger on `pull_request` (and `push` to main), drop the bad `if:`; add a check in the gate that every scanner job actually ran (the gate in security.yml fails on skipped jobs) | "green" isn't evidence. Monitor that checks actually ran and actually find things |
| 04 | Pwn request: `pull_request_target` runs with secrets and a write token, then checks out and **executes** the fork's code (`npm ci` runs lifecycle scripts, `npm test` runs anything) | use `pull_request` (no secrets for forks); if secrets are truly needed, split: untrusted build in `pull_request`, privileged step in a separate `workflow_run` that treats artifacts as data | this exact pattern leaked the token behind the March 2026 Trivy/TeamPCP compromise; newer `actions/checkout` refuses fork heads under `pull_request_target` unless you set `allow-unsafe-pr-checkout` |
| 05 | Installer fetched from a moving branch with `curl | sh`: rate limits make it flaky, and `main` can change under you (or be compromised) | download a **pinned release**, verify its checksum or signature, retry with backoff, cache it; better, use a pinned container image or a hash-locked package | flakiness and supply-chain risk often have the same fix: pin and verify |

## The method (say this when they ask "how do you fix a broken pipeline?")

1. **Scope:** one job or many? One repo or all? Since when? Is it every run or intermittent?
2. **Diff the last green run against the first red one:** workflow file, action versions, runner image,
   tool versions, dependency versions, secrets and tokens (expired?), external services. Pinned versions
   are what make this diff possible.
3. **Reproduce** in the same container or runner image. `act` can help for GitHub Actions; for TeamCity,
   rerun on the same agent and compare with another agent.
4. **Check infrastructure:** disk full, network or proxy, registry rate limits, expired certificates,
   runner capacity and queue time.
5. **Separate flaky from deterministic:** rerun, then look at history. Flaky checks are worse than slow
   ones because people learn to ignore them.
6. **Fix, then prevent:** pin the thing that moved, add the health check or alert that would have
   caught it, and write two sentences in the team's runbook.

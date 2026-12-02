# AppSec pipeline lab

A small Flask service with security bugs **on purpose** (SQL injection and XSS), and a GitHub
Actions pipeline that finds them. It's a hands-on lab for CI/CD security: nothing here should ever
be deployed.

## What the pipeline does

`.github/workflows/security.yml`, on every push and pull request:

| Job | What |
|---|---|
| tests | the app's unit tests, in the same Python image the app ships in |
| secrets | gitleaks on the full git history |
| semgrep | rule tests first, then custom rules in `.semgrep/` plus `p/default`; diff-aware on PRs (`--baseline-commit`) |
| codeql | Python (with a model for Flask's `@app.get`/`@app.post` routes, `day1-sast-dast/codeql/`) and the workflows themselves |
| sca | Trivy on `app/requirements.txt`; dependency review on PRs |
| image | builds the image once, scans it, writes a CycloneDX SBOM; on `main`, pushes that exact image to GHCR and attests build provenance and the SBOM |
| dast | ZAP (`day1-sast-dast/zap/leaderboard.yaml`) against the image just built |
| gate | reads every SARIF file, writes one summary, fails if any scanner didn't run, and in enforce mode also on blocking findings (`day4-cicd/scripts/gate.py`) |

Set the repo variable `SECURITY_GATE_MODE` to `monitor` (default) or `enforce`.

Actions are pinned to version tags so the file is readable; pinning them to commit SHAs (run
`uvx zizmor .github/workflows/`) is the first exercise.

## Also here

- `day4-cicd/broken-workflows/`: five broken workflows with answers. Don't copy `04` into
  `.github/workflows/` on a public repo: it's a pwn request.
- `day4-cicd/terraform/`: a small Docker-provider config, and a bad one to scan.
- `day4-cicd/teamcity/settings.kts`: the Semgrep stage as TeamCity Kotlin DSL.
- `.githooks/pre-commit`: gitleaks on staged changes (`git config core.hooksPath .githooks`).

## Run the app locally

```bash
cd day1-sast-dast/zap && docker compose up -d --build leaderboard     # http://127.0.0.1:8080
docker compose run --rm zap zap.sh -cmd -autorun /zap/wrk/leaderboard.yaml
```

Expect GitHub to open code scanning, Dependabot and secret-scanning alerts: the app and its pinned
dependencies are vulnerable on purpose, and no real secrets are committed.

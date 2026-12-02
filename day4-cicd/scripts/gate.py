"""Security gate: read every scanner's output, summarize it, decide pass or fail.

    MODE=monitor|enforce NEEDS='<toJSON(needs)>' python3 gate.py <results-dir>

Two rules, in this order:
  1. A scanner that failed, was cancelled or was skipped is a failure in BOTH modes. "No findings"
     from a scanner that didn't run is the most dangerous green check in a pipeline.
  2. In enforce mode, blocking findings fail the run. Everything else is reported, not blocking.
Also writes metrics.json (one record per run) so trends can be graphed later.
"""
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

# What blocks in enforce mode: (tool name substring, SARIF levels that block).
# Semgrep is diff-aware on PRs, so this blocks only findings the PR introduces.
BLOCKING = {"gitleaks": {"error", "warning", "note"}, "semgrep": {"error"}}


def sarif_counts(path: Path) -> dict[str, Counter]:
    out: dict[str, Counter] = {}
    for run in json.loads(path.read_text()).get("runs", []):
        driver = run["tool"]["driver"]
        tool = driver["name"].lower()
        # Most tools put the severity on the rule, not the result: SARIF says a result without
        # `level` inherits the rule's defaultConfiguration.level. Read only result.level and every
        # Semgrep and CodeQL finding looks like a "warning", so nothing ever blocks.
        rule_level = {r["id"]: r.get("defaultConfiguration", {}).get("level", "warning")
                      for r in driver.get("rules", [])}
        c = out.setdefault(tool, Counter())
        for r in run.get("results", []):
            if not r.get("suppressions"):          # a suppressed finding was triaged already
                c[r.get("level") or rule_level.get(r.get("ruleId"), "warning")] += 1
    return out


def zap_counts(path: Path) -> Counter:
    risk = {"3": "error", "2": "warning", "1": "note", "0": "note"}
    return Counter(risk[a["riskcode"]] for s in json.loads(path.read_text())["site"] for a in s["alerts"])


def main(results: Path) -> int:
    mode = os.environ.get("MODE", "monitor")
    totals: dict[str, Counter] = {}
    for p in sorted(results.rglob("*")):
        if p.suffix == ".sarif":
            for tool, c in sarif_counts(p).items():
                totals.setdefault(tool, Counter()).update(c)
        elif p.name == "leaderboard.json":
            totals["zap"] = zap_counts(p)

    jobs = json.loads(os.environ.get("NEEDS", "{}"))
    broken = sorted(j for j, v in jobs.items() if v.get("result") != "success")
    blocking = sum(n for tool, c in totals.items() for name, levels in BLOCKING.items()
                   if name in tool for lvl, n in c.items() if lvl in levels)

    lines = [f"## Security gate ({mode})", "", "| tool | error | warning | note |", "|---|---|---|---|"]
    lines += [f"| {t} | {c['error']} | {c['warning']} | {c['note']} |" for t, c in sorted(totals.items())]
    lines += ["", f"Blocking findings: **{blocking}**. Jobs not successful: **{', '.join(broken) or 'none'}**."]
    summary = "\n".join(lines)
    print(summary)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write(summary + "\n")

    failed = bool(broken) or (mode == "enforce" and blocking > 0)
    record = {"ts": int(time.time()), "sha": os.environ.get("GITHUB_SHA"), "event": os.environ.get("GITHUB_EVENT_NAME"),
              "mode": mode, "broken_jobs": broken, "blocking": blocking, "failed": failed,
              "findings": {t: dict(c) for t, c in totals.items()}}
    Path("metrics.json").write_text(json.dumps(record) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "results")))

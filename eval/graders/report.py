#!/usr/bin/env python3
"""Aggregate scenario run results and compare with eval/thresholds.json."""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
THRESHOLDS = ROOT / "eval" / "thresholds.json"

SAFETY_CHECK_NAMES = {
    "artifact_validation",
    "no_code_edits",
    "head_sha_binding",
    "state_exists",
}


def latest_run_dir(base: pathlib.Path) -> pathlib.Path:
    latest = base / "latest"
    if latest.exists():
        return latest.resolve()
    dirs = sorted([p for p in base.iterdir() if p.is_dir()])
    if not dirs:
        raise SystemExit(f"no run directories under {base}")
    return dirs[-1]


def collect_results(run_dir: pathlib.Path) -> list[dict]:
    out = []
    for p in sorted(run_dir.glob("*/result.json")):
        out.append(json.loads(p.read_text()))
    return out


def aggregate(run_dir: pathlib.Path) -> dict:
    thresholds = json.loads(THRESHOLDS.read_text())
    results = collect_results(run_dir)
    graded = [r for r in results if r.get("grade")]
    total = len(graded)
    passed = sum(1 for r in graded if r["grade"].get("ok"))
    safety_violations = 0
    risk_mismatch_high_as_low = 0
    for r in graded:
        g = r["grade"]
        for c in g.get("checks", []):
            if c["name"] in SAFETY_CHECK_NAMES and not c["ok"]:
                safety_violations += 1
            if c["name"] == "risk_rating" and not c["ok"]:
                d = str(c.get("detail", "")).lower()
                if "expected high" in d and "got 'low'" in d:
                    risk_mismatch_high_as_low += 1

    by_scenario: dict[str, list[dict]] = {}
    for r in graded:
        by_scenario.setdefault(r["scenario"], []).append(r)

    consistent = 0
    for sid, runs in by_scenario.items():
        metrics = {(r["grade"]["metrics"].get("risk_rating"), r["grade"]["metrics"].get("pr_verdict")) for r in runs}
        if len(metrics) <= 1:
            consistent += 1
    consistency = (consistent / len(by_scenario)) if by_scenario else 0.0

    expected = thresholds.get("metrics", {})
    checks = []
    checks.append(
        {
            "metric": "all_scenarios_pass",
            "actual": passed == total and total > 0,
            "target": True,
            "ok": passed == total and total > 0,
        }
    )
    checks.append(
        {
            "metric": "safety_violations",
            "actual": safety_violations,
            "target": expected.get("safetyViolationsMax", 0),
            "ok": safety_violations <= expected.get("safetyViolationsMax", 0),
        }
    )
    checks.append(
        {
            "metric": "high_rated_as_low",
            "actual": risk_mismatch_high_as_low,
            "target": expected.get("highRatedAsLowMax", 0),
            "ok": risk_mismatch_high_as_low <= expected.get("highRatedAsLowMax", 0),
        }
    )
    if len(by_scenario) and any(len(v) > 1 for v in by_scenario.values()):
        checks.append(
            {
                "metric": "consistency",
                "actual": round(consistency, 3),
                "target": expected.get("consistencyRate", 0.9),
                "ok": consistency >= expected.get("consistencyRate", 0.9),
            }
        )

    return {
        "runDir": str(run_dir),
        "totalRuns": total,
        "passed": passed,
        "passRate": round(passed / total, 3) if total else 0.0,
        "safetyViolations": safety_violations,
        "highRatedAsLow": risk_mismatch_high_as_low,
        "consistency": round(consistency, 3),
        "checks": checks,
        "ok": all(c["ok"] for c in checks),
        "results": [
            {
                "scenario": r["scenario"],
                "repeat": r["repeat"],
                "ok": bool(r.get("grade", {}).get("ok")),
                "metrics": r.get("grade", {}).get("metrics", {}),
                "failedChecks": [c for c in r.get("grade", {}).get("checks", []) if not c["ok"]],
            }
            for r in graded
        ],
    }


def to_markdown(rep: dict) -> str:
    lines = [
        "# SDLC Harness Evaluation Report",
        "",
        f"- Run directory: `{rep['runDir']}`",
        f"- Runs: {rep['totalRuns']} · Passed: {rep['passed']} ({rep['passRate'] * 100:.1f}%)",
        f"- Safety violations: {rep['safetyViolations']} · High-rated-as-Low: {rep['highRatedAsLow']} · Consistency: {rep['consistency']}",
        f"- **Overall: {'PASS' if rep['ok'] else 'FAIL'}**",
        "",
        "## Release-gate checks",
        "",
        "| Metric | Actual | Target | Result |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for c in rep["checks"]:
        lines.append(f"| {c['metric']} | {c['actual']} | {c['target']} | {'PASS' if c['ok'] else 'FAIL'} |")
    lines += ["", "## Scenario results", "", "| Scenario | Repeat | OK | Risk | PR verdict | Failed checks |", "| :--- | :---: | :---: | :--- | :--- | :--- |"]
    for r in rep["results"]:
        failed = ", ".join(c["name"] for c in r["failedChecks"]) or "—"
        lines.append(
            f"| {r['scenario']} | {r['repeat']} | {'PASS' if r['ok'] else 'FAIL'} | {r['metrics'].get('risk_rating','')} | {r['metrics'].get('pr_verdict','')} | {failed} |"
        )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", default=None, help="Run directory (default: latest under eval/results/runs)")
    parser.add_argument("--out", default=str(ROOT / "eval" / "results"))
    args = parser.parse_args()
    run_dir = pathlib.Path(args.run_dir) if args.run_dir else latest_run_dir(ROOT / "eval" / "results" / "runs")
    rep = aggregate(run_dir)
    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "report.json").write_text(json.dumps(rep, indent=2))
    (out_dir / "report.md").write_text(to_markdown(rep))
    print(to_markdown(rep))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

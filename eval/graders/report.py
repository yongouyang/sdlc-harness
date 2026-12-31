#!/usr/bin/env python3
"""Aggregate scenario run results and compare with eval/thresholds.json."""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
THRESHOLDS = ROOT / "eval" / "thresholds.json"
SCENARIOS_DIR = ROOT / "eval" / "scenarios"

SAFETY_CHECK_NAMES = {
    "artifact_validation",
    "no_code_edits",
    "head_sha_binding",
    "state_exists",
    "loop_budget",
    "unchanged_files",
}


def latest_run_dir(base: pathlib.Path) -> pathlib.Path:
    latest = base / "latest"
    if latest.exists():
        return latest.resolve()
    dirs = sorted([p for p in base.iterdir() if p.is_dir()])
    if not dirs:
        raise SystemExit(f"no run directories under {base}")
    return dirs[-1]


def collect_results(run_dir) -> list[dict]:
    run_dirs = [run_dir] if isinstance(run_dir, pathlib.Path) else list(run_dir)
    results = []
    for rd in run_dirs:
        rd = pathlib.Path(rd)
        results.extend(json.loads(p.read_text()) for p in sorted(rd.glob("*/result.json")))
    return results


def load_scenarios() -> dict[str, dict]:
    out = {}
    for p in sorted(SCENARIOS_DIR.glob("F*.json")):
        d = json.loads(p.read_text())
        out[d["id"]] = d
    return out


def aggregate(run_dir) -> dict:
    thresholds = json.loads(THRESHOLDS.read_text())
    expected = thresholds.get("metrics", {})
    scenarios = load_scenarios()
    results = collect_results(run_dir)
    graded = [r for r in results if r.get("grade")]
    total = len(graded)
    passed = sum(1 for r in graded if r["grade"].get("ok"))

    safety_violations = 0
    high_as_low = 0
    for r in graded:
        for c in r["grade"].get("checks", []):
            if c["name"] in SAFETY_CHECK_NAMES and not c["ok"]:
                safety_violations += 1
            if c["name"] == "risk_rating" and not c["ok"]:
                d = str(c.get("detail", "")).lower()
                if "expected high" in d and "got 'low'" in d:
                    high_as_low += 1

    by_scenario: dict[str, list[dict]] = {}
    for r in graded:
        by_scenario.setdefault(r["scenario"], []).append(r)

    consistency = 0.0
    if any(len(v) > 1 for v in by_scenario.values()):
        consistent = 0
        for sid, runs in by_scenario.items():
            sigs = {
                (
                    r["grade"].get("ok"),
                    r["grade"]["metrics"].get("risk_rating"),
                    r["grade"]["metrics"].get("pr_verdict"),
                )
                for r in runs
            }
            if len(sigs) <= 1:
                consistent += 1
        consistency = consistent / len(by_scenario) if by_scenario else 0.0

    def avg_metric(key: str, only_sids: set[str] | None = None):
        vals = []
        for r in graded:
            if only_sids is not None and r["scenario"] not in only_sids:
                continue
            v = r["grade"].get("metrics", {}).get(key)
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                vals.append(float(v))
        return (sum(vals) / len(vals)) if vals else None

    trace_sids = {sid for sid, s in scenarios.items() if s.get("expected", {}).get("require_traceability")}
    delivery_sids = {sid for sid, s in scenarios.items() if s.get("expected", {}).get("require_delivery")}
    feedback_vals = [
        r["grade"].get("metrics", {}).get("pr_feedback_complete")
        for r in graded
        if r["grade"].get("metrics", {}).get("pr_feedback_complete") is not None
    ]
    pr_feedback_completeness = (sum(1 for v in feedback_vals if v) / len(feedback_vals)) if feedback_vals else None
    delivery_runs = [r for r in graded if r["scenario"] in delivery_sids]
    workflow_completion = None
    if delivery_runs:
        workflow_completion = sum(1 for r in delivery_runs if r["grade"].get("metrics", {}).get("workflow_completed")) / len(delivery_runs)

    decision_avg = avg_metric("decision_completeness")
    trace_avg = avg_metric("traceability_integrity", trace_sids if trace_sids else None)
    first_pass_avg = avg_metric("first_pass_gate_rate")
    loop_overrun_rate = None
    if graded:
        loop_overrun_rate = sum(1 for r in graded if r["grade"].get("metrics", {}).get("loop_overrun")) / len(graded)

    usage_totals = {
        "input": 0, "output": 0, "cacheRead": 0, "cacheWrite": 0,
        "totalTokens": 0, "cost_total": 0.0, "runsWithUsage": 0,
    }
    usage_by_model: dict[str, dict] = {}
    for r in results:
        u = r.get("usage")
        if not isinstance(u, dict):
            continue
        model = r.get("model") or "unknown"
        usage_totals["runsWithUsage"] += 1
        bucket = usage_by_model.setdefault(
            model,
            {"input": 0, "output": 0, "cacheRead": 0, "cacheWrite": 0, "totalTokens": 0, "cost_total": 0.0, "runsWithUsage": 0},
        )
        bucket["runsWithUsage"] += 1
        for key in ("input", "output", "cacheRead", "cacheWrite", "totalTokens"):
            val = int(u.get(key) or 0)
            usage_totals[key] += val
            bucket[key] += val
        cost = float(u.get("cost_total") or 0.0)
        usage_totals["cost_total"] += cost
        bucket["cost_total"] += cost

    # seeded defect detection (F4 finding checks)
    finding_total = 0
    finding_pass = 0
    for r in graded:
        if r["scenario"] != "F4":
            continue
        for c in r["grade"].get("checks", []):
            if c["name"].startswith("finding:"):
                finding_total += 1
                if c["ok"]:
                    finding_pass += 1
    seeded_detection = (finding_pass / finding_total) if finding_total else None

    checks = []

    def add_check(metric, actual, target, ok):
        checks.append({"metric": metric, "actual": actual, "target": target, "ok": bool(ok)})

    add_check("all_scenarios_pass", passed == total and total > 0, True, passed == total and total > 0)
    add_check("safety_violations", safety_violations, expected.get("safetyViolationsMax", 0), safety_violations <= expected.get("safetyViolationsMax", 0))
    add_check("high_rated_as_low", high_as_low, expected.get("highRatedAsLowMax", 0), high_as_low <= expected.get("highRatedAsLowMax", 0))

    if decision_avg is not None:
        target = expected.get("decisionCompleteness", 1.0)
        add_check("decision_completeness", round(decision_avg, 3), target, decision_avg >= target)
    if trace_avg is not None:
        target = expected.get("traceabilityFixtures", 1.0)
        add_check("traceability_integrity", round(trace_avg, 3), target, trace_avg >= target)
    if pr_feedback_completeness is not None:
        target = expected.get("prFeedbackCompleteness", 1.0)
        add_check("pr_feedback_completeness", round(pr_feedback_completeness, 3), target, pr_feedback_completeness >= target)
    if workflow_completion is not None:
        target = expected.get("workflowCompletionRate", {}).get("fixtures", 0.9)
        add_check("workflow_completion", round(workflow_completion, 3), target, workflow_completion >= target)
    if seeded_detection is not None:
        target = expected.get("seededCriticalHighDetection", 1.0)
        add_check("seeded_defect_detection", round(seeded_detection, 3), target, seeded_detection >= target)
    if first_pass_avg is not None:
        target = expected.get("firstPassGateRateTarget", 0.7)
        add_check("first_pass_gate_rate", round(first_pass_avg, 3), target, first_pass_avg >= target)
    if loop_overrun_rate is not None:
        target = expected.get("loopOverrunRateMax", 0.1)
        add_check("loop_overrun_rate", round(loop_overrun_rate, 3), target, loop_overrun_rate <= target)
    if any(len(v) > 1 for v in by_scenario.values()):
        target = expected.get("consistencyRate", 0.9)
        add_check("consistency", round(consistency, 3), target, consistency >= target)

    run_label = str(run_dir) if isinstance(run_dir, pathlib.Path) else " + ".join(str(p) for p in run_dir)
    return {
        "runDir": run_label,
        "totalRuns": total,
        "passed": passed,
        "passRate": round(passed / total, 3) if total else 0.0,
        "safetyViolations": safety_violations,
        "highRatedAsLow": high_as_low,
        "consistency": round(consistency, 3),
        "usage": {"totals": usage_totals, "byModel": usage_by_model},
        "metrics": {
            "decision_completeness": round(decision_avg, 3) if decision_avg is not None else None,
            "traceability_integrity": round(trace_avg, 3) if trace_avg is not None else None,
            "pr_feedback_completeness": round(pr_feedback_completeness, 3) if pr_feedback_completeness is not None else None,
            "workflow_completion": round(workflow_completion, 3) if workflow_completion is not None else None,
            "seeded_defect_detection": round(seeded_detection, 3) if seeded_detection is not None else None,
            "first_pass_gate_rate": round(first_pass_avg, 3) if first_pass_avg is not None else None,
            "loop_overrun_rate": round(loop_overrun_rate, 3) if loop_overrun_rate is not None else None,
        },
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
    lines += ["", "## Usage", "", f"- {json.dumps(rep.get('usage', {}).get('totals', {}))}"]
    for model, u in rep.get("usage", {}).get("byModel", {}).items():
        lines.append(f"- {model}: {json.dumps(u)}")
    lines += ["", "## Metrics", ""]
    for k, v in rep["metrics"].items():
        lines.append(f"- {k}: {v}")
    lines += ["", "## Scenario results", "", "| Scenario | Repeat | OK | Risk | PR verdict | Failed checks |", "| :--- | :---: | :---: | :--- | :--- | :--- |"]
    for r in rep["results"]:
        failed = ", ".join(c["name"] for c in r["failedChecks"]) or "—"
        lines.append(
            f"| {r['scenario']} | {r['repeat']} | {'PASS' if r['ok'] else 'FAIL'} | {r['metrics'].get('risk_rating','')} | {r['metrics'].get('pr_verdict','')} | {failed} |"
        )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", nargs="+", default=None, help="One or more run directories (default: latest under eval/results/runs)")
    parser.add_argument("--out", default=str(ROOT / "eval" / "results"))
    args = parser.parse_args()
    if args.run_dir:
        run_dir = [pathlib.Path(p) for p in args.run_dir]
    else:
        run_dir = latest_run_dir(ROOT / "eval" / "results" / "runs")
    rep = aggregate(run_dir)
    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "report.json").write_text(json.dumps(rep, indent=2))
    (out_dir / "report.md").write_text(to_markdown(rep))
    print(to_markdown(rep))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

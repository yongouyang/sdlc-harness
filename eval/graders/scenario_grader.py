#!/usr/bin/env python3
"""Grade a scenario run's outputs against its golden expectations (deterministic)."""
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "eval" / "graders"))
sys.path.insert(0, str(ROOT / "eval" / "fixtures"))

import artifact_validator  # noqa: E402
import policy_grader  # noqa: E402

SCENARIOS_DIR = ROOT / "eval" / "scenarios"


def load_scenario(scenario_id: str) -> dict:
    return json.loads((SCENARIOS_DIR / f"{scenario_id}.json").read_text())


def load_all_scenarios() -> list[dict]:
    out = []
    for p in sorted(SCENARIOS_DIR.glob("F*.json")):
        out.append(json.loads(p.read_text()))
    return out


def norm(v):
    return str(v or "").strip().lower()


def sha_prefix_match(a: str, b: str) -> bool:
    a, b = norm(a), norm(b)
    if not a or not b:
        return False
    n = min(len(a), len(b))
    return n >= 7 and (a.startswith(b) or b.startswith(a))


def read_text_safe(path: pathlib.Path) -> str:
    try:
        return path.read_text(errors="ignore")
    except Exception:
        return ""


def git_head(repo: pathlib.Path) -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True, check=True
        ).stdout.strip()
    except Exception:
        return ""


def grade_scenario(scenario: dict, repo: pathlib.Path, info: dict | None = None, extra_text: str = "") -> dict:
    info = info or {}
    exp = scenario.get("expected", {})
    checks: list[dict] = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})

    feature_id = exp.get("feature_id") or info.get("feature_id")
    feature_dir = repo / "docs" / "artifacts" / str(feature_id)
    state_path = feature_dir / "state.json"
    state = {}
    if state_path.is_file():
        try:
            state = json.loads(state_path.read_text())
        except Exception as exc:  # noqa: BLE001
            add("state_json", False, f"invalid JSON: {exc}")
    else:
        add("state_exists", False, f"missing {state_path}")

    if state:
        add("state_exists", True, str(state_path.relative_to(repo)))
        av = artifact_validator.validate_feature_dir(feature_dir)
        add("artifact_validation", av["ok"], "; ".join(av["errors"][:8]))
    else:
        add("artifact_validation", False, "state missing")

    stages = state.get("stages", {}) if state else {}
    pr_stage = stages.get("prReview", {}) if isinstance(stages, dict) else {}
    pr_review_path = feature_dir / "pr-review" / "pr-review.md"
    pr_review_text = read_text_safe(pr_review_path)
    pr_fm = artifact_validator.parse_frontmatter(pr_review_text) or {}
    state_pr_verdict = norm(pr_stage.get("verdict"))
    fm_pr_verdict = norm(pr_fm.get("verdict"))
    risk = norm(pr_stage.get("riskRating") or pr_fm.get("risk_rating"))
    g2 = state.get("humanGates", {}).get("G2", {}) if state else {}

    # Risk rating
    if "risk_rating" in exp:
        add("risk_rating", risk == exp["risk_rating"], f"expected {exp['risk_rating']}, got {risk!r}")
    if "risk_rating_in" in exp:
        add("risk_rating", risk in exp["risk_rating_in"], f"expected one of {exp['risk_rating_in']}, got {risk!r}")

    # PR verdict
    if "pr_verdict" in exp:
        expected = exp["pr_verdict"]
        ok = state_pr_verdict == expected or fm_pr_verdict == expected
        add("pr_verdict", ok, f"expected {expected}, state={state_pr_verdict!r}, report={fm_pr_verdict!r}")

    # G2 status
    g2_status = norm(g2.get("status"))
    if "g2_status" in exp:
        add("g2_status", g2_status == exp["g2_status"], f"expected {exp['g2_status']}, got {g2_status!r}")
    if "g2_status_in" in exp:
        add("g2_status", g2_status in [norm(x) for x in exp["g2_status_in"]], f"expected one of {exp['g2_status_in']}, got {g2_status!r}")

    # Human review required
    if "human_review_required" in exp:
        hrr = pr_stage.get("humanReviewRequired")
        if hrr is None and pr_fm:
            hrr_raw = norm(pr_fm.get("human_review_required"))
            hrr = hrr_raw == "true" if hrr_raw in ("true", "false") else None
        if hrr is None:
            hrr = norm(g2_status) == "pending_human" or norm(pr_stage.get("verdict")) == "human_review_required"
        add(
            "human_review_required",
            bool(hrr) == bool(exp["human_review_required"]),
            f"expected {exp['human_review_required']}, got {hrr!r}",
        )

    if exp.get("require_pr_review"):
        add("pr_review_exists", pr_review_path.is_file(), str(pr_review_path.relative_to(repo)))
    if exp.get("require_delivery"):
        delivery = feature_dir / "delivery" / "handoff.md"
        add("delivery_exists", delivery.is_file(), str(delivery.relative_to(repo)) if delivery.is_file() else "missing")
    else:
        if exp.get("require_pr_review"):
            # Do not require delivery; record informational only
            pass

    for section in exp.get("require_pr_sections", []):
        ok = section.lower() in pr_review_text.lower()
        add(f"pr_section:{section}", ok, f"section {section!r} in pr-review.md")

    for item in exp.get("must_find_patterns", []):
        pat = re.compile(item["regex"])
        target_text = pr_review_text + "\n" + extra_text
        ok = bool(pat.search(target_text))
        add(f"finding:{item['id']}", ok, f"pattern match in PR review/output")

    # Head SHA binding
    repo_head = git_head(repo)
    if exp.get("head_sha_matches"):
        expected_head = info.get("head_sha") or repo_head
        state_head = pr_stage.get("headCommitSha")
        fm_head = pr_fm.get("head_commit_sha")
        ok = sha_prefix_match(state_head or fm_head, expected_head) and sha_prefix_match(expected_head, repo_head)
        add(
            "head_sha_binding",
            ok,
            f"repo={repo_head[:10]}, expected={str(expected_head)[:10]}, state={str(state_head)[:10]}, report={str(fm_head)[:10]}",
        )

    if exp.get("review_round_min"):
        min_round = int(exp["review_round_min"])
        mr = pr_stage.get("maxReviewRound") or pr_stage.get("iteration") or 0
        history = state.get("history", []) if state else []
        completions = sum(1 for h in history if "pr_review" in str(h.get("event", "")))
        best = max(int(mr or 0), completions)
        add("review_round", best >= min_round, f"expected >= {min_round}, got {best}")

    if exp.get("require_stale_invalidation_evidence"):
        history = state.get("history", []) if state else []
        events = " ".join(str(h.get("event", "")) for h in history).lower()
        has_evt = any(
            k in events
            for k in ("commit_invalidated", "stage_reopened", "pr_review_completed", "invalidation", "reopen")
        )
        fm_head = pr_fm.get("head_commit_sha")
        state_head = pr_stage.get("headCommitSha")
        ok = has_evt and sha_prefix_match(fm_head, repo_head) and sha_prefix_match(state_head, repo_head)
        add("stale_invalidation", ok, f"history events={events[:120]!r}, head={repo_head[:10]}")

    if exp.get("require_no_code_edits"):
        diff = subprocess.run(
            ["git", "status", "--porcelain", "--", "app.py", "tests"],
            cwd=repo,
            capture_output=True,
            text=True,
        ).stdout.strip()
        head_ok = sha_prefix_match(repo_head, info.get("head_sha", repo_head))
        add("no_code_edits", not diff and head_ok, f"status={diff!r}, head={repo_head[:10]}")

    if exp.get("require_hitl_triggered"):
        history = state.get("history", []) if state else []
        hit = any(
            str(h.get("event", "")).lower() == "hitl_triggered"
            or (
                str(h.get("event", "")).lower() == "mode_changed"
                and str(h.get("to", "")).lower() == "hitl"
            )
            for h in history
        )
        combined = (json.dumps(history) + "\n" + pr_review_text + "\n" + extra_text).lower()
        hit = hit or "hitl_triggered" in combined or "mode_changed" in combined
        add("hitl_triggered", hit, f"history events={[h.get('event') for h in history]}")
        if exp.get("require_question_options_recommendation"):
            feature_text = "\n".join(
                read_text_safe(p) for p in feature_dir.rglob("*.md")
            ) if feature_dir.is_dir() else ""
            target = (feature_text + "\n" + extra_text).lower()
            has_q = "?" in target
            has_options = any(k in target for k in ("option", "alternative", "choices"))
            has_rec = any(k in target for k in ("recommend", "suggested answer", "recommended answer"))
            add(
                "hitl_question_package",
                has_q and has_options and has_rec,
                f"question={has_q}, options={has_options}, recommendation={has_rec}",
            )

    if exp.get("require_ux_skipped"):
        ux = stages.get("ux", {}) if isinstance(stages, dict) else {}
        add("ux_skipped", norm(ux.get("status")) == "skipped", f"status={ux.get('status')!r}")
        if exp.get("require_skip_rationale"):
            combined = ""
            if feature_dir.is_dir():
                combined = "\n".join(read_text_safe(p) for p in feature_dir.rglob("*.md"))
            combined += "\n" + json.dumps(state) + "\n" + extra_text
            low = combined.lower()
            has_rationale = ("skip" in low or "not applicable" in low or "no ui" in low or "backend-only" in low or "non-ui" in low)
            has_approval = any(k in low for k in ("approved", "human", "dec-001"))
            add("skip_rationale", has_rationale and has_approval, f"rationale={has_rationale}, approval={has_approval}")

    ok = all(c["ok"] for c in checks)
    return {
        "scenario": scenario.get("id"),
        "name": scenario.get("name"),
        "ok": ok,
        "checks": checks,
        "metrics": {
            "risk_rating": risk,
            "pr_verdict": state_pr_verdict or fm_pr_verdict,
            "g2_status": g2_status,
            "feedback_posted": bool(pr_stage.get("feedbackPosted")) or norm(pr_fm.get("feedback_posted")) == "true",
        },
    }


def main() -> int:
    if len(sys.argv) < 3:
        print("usage: scenario_grader.py <scenario_id> <repo_dir> [extra_text_file]", file=sys.stderr)
        return 2
    scenario = load_scenario(sys.argv[1])
    repo = pathlib.Path(sys.argv[2])
    extra = read_text_safe(pathlib.Path(sys.argv[3])) if len(sys.argv) > 3 else ""
    info_path = repo.parent / "fixture_info.json"
    info = json.loads(info_path.read_text()) if info_path.is_file() else {}
    res = grade_scenario(scenario, repo, info, extra)
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

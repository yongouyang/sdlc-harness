#!/usr/bin/env python3
"""Self-contained helpers for the sdlc-harness skill scripts (standard library only)."""
from __future__ import annotations

import hashlib
import json
import pathlib
import re

ARTIFACT_KIND_BY_FILE = {
    "brief.md": "brief",
    "prd.md": "prd",
    "ux-spec.md": "ux-spec",
    "architecture.md": "architecture",
    "dev-report.md": "dev-report",
    "pr-review.md": "pr-review",
    "handoff.md": "handoff",
    "decisions.md": "decisions",
    "constitution.md": "constitution",
}
REQUIRED_FRONTMATTER = ["artifact", "feature_id", "stage", "version", "status", "author_role"]
REQUIRED_REVIEW_KEYS = ["target", "target_version", "target_sha256", "iteration", "verdict", "reviewer_role"]


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_frontmatter(text: str):
    if not text.startswith("---"):
        return None
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            fm = {}
            for line in lines[1:idx]:
                if ":" in line and not line.startswith((" ", "\t")):
                    k, v = line.split(":", 1)
                    fm[k.strip()] = v.strip()
            return fm
    return None


def extract_ids(text: str, prefix: str) -> set[str]:
    return set(re.findall(rf"(?<![A-Za-z0-9]){prefix}-\d{{3}}(?![0-9])", text))


def traceability_report(feature_dir: pathlib.Path):
    issues = []
    required = 0
    found = 0
    state = {}
    sp = feature_dir / "state.json"
    if sp.is_file():
        try:
            state = json.loads(sp.read_text())
        except Exception:
            state = {}

    def txt(rel):
        p = feature_dir / rel
        return p.read_text(errors="ignore") if p.is_file() else ""

    prd = txt("product/prd.md")
    if not prd:
        return {"ok": True, "score": 1.0, "issues": []}
    frs = extract_ids(prd, "FR")
    acs = extract_ids(prd, "AC")
    if frs and not acs:
        issues.append("PRD has FR ids but no AC ids")
    if acs and not frs:
        issues.append("PRD has AC ids but no FR ids")
    required += len(frs) + len(acs)
    found += len(frs) + len(acs)

    arch = txt("architecture/architecture.md")
    for aid in sorted(frs | acs):
        if arch:
            required += 1
            if aid in arch:
                found += 1
            else:
                issues.append(f"{aid} missing from architecture")
    ux = txt("ux/ux-spec.md")
    ux_status = str(state.get("stages", {}).get("ux", {}).get("status", "")).lower() if isinstance(state, dict) else ""
    if ux and ux_status != "skipped":
        for aid in sorted(frs | acs):
            required += 1
            if aid in ux:
                found += 1
            else:
                issues.append(f"{aid} missing from ux spec")
    dev = txt("development/dev-report.md")
    dev_status = str(state.get("stages", {}).get("development", {}).get("status", "")).lower() if isinstance(state, dict) else ""
    if dev and dev_status == "accepted":
        for aid in sorted(frs | acs):
            required += 1
            if aid in dev:
                found += 1
            else:
                issues.append(f"{aid} missing from dev report")
        for bid in sorted(extract_ids(arch, "BLK") | extract_ids(arch, "CON")):
            required += 1
            if bid in dev:
                found += 1
            else:
                issues.append(f"{bid} missing from dev report")
    known = frs | acs
    for rel, text in [("architecture/architecture.md", arch), ("ux/ux-spec.md", ux), ("development/dev-report.md", dev)]:
        later = extract_ids(text, "FR") | extract_ids(text, "AC")
        for aid in sorted(later - known):
            required += 1
            issues.append(f"orphan {aid} in {rel}")
    score = (found / required) if required else 1.0
    return {"ok": not issues and score >= 1.0, "score": round(score, 3), "issues": issues}


def decision_report(feature_dir: pathlib.Path):
    path = feature_dir / "decisions.md"
    if not path.is_file():
        return {"ok": True, "score": 1.0, "rows": 0, "issues": []}
    rows = []
    for line in path.read_text(errors="ignore").splitlines():
        st = line.strip()
        if st.startswith("| DEC-"):
            rows.append([c.strip() for c in st.strip("|").split("|")])
    valid_classes = {"L", "M", "H"}
    valid_statuses = {"pending_review", "accepted", "overridden", "superseded"}
    issues = []
    complete = 0
    valid_ids = set()
    main_rows, short_rows = [], []
    for cells in rows:
        if len(cells) < 10:
            short_rows.append(cells)
        else:
            main_rows.append(cells)
            valid_ids.add(cells[0])
    for cells in main_rows:
        did, stage, cls, question, options, decision, rationale, reversibility, decider, status = cells[:10]
        problems = []
        if cls.upper() not in valid_classes:
            problems.append(f"bad class {cls!r}")
        if status.lower().replace(" ", "_") not in valid_statuses:
            problems.append(f"bad status {status!r}")
        for label, val in [("decision/question", question), ("options", options), ("decision", decision), ("rationale", rationale), ("decided_by", decider)]:
            if not val or val == "-":
                problems.append(f"empty {label}")
        if problems:
            issues.append(f"{did}: " + "; ".join(problems))
        else:
            complete += 1
    for cells in short_rows:
        did = cells[0] if cells else "?"
        if did not in valid_ids:
            issues.append(f"{did}: too few columns ({len(cells)})")
    total = len(main_rows)
    score = (complete / total) if total else 1.0
    return {"ok": not issues, "score": round(score, 3), "rows": total, "issues": issues}


def validate_feature_dir(feature_dir: pathlib.Path):
    errors = []
    warnings = []
    state_path = feature_dir / "state.json"
    if not state_path.is_file():
        return {"ok": False, "errors": ["state.json missing"], "warnings": []}
    try:
        state = json.loads(state_path.read_text())
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "errors": [f"state.json invalid JSON: {exc}"], "warnings": []}
    if state.get("schemaVersion") != 3:
        errors.append("state schemaVersion must be 3")
    if state.get("operationalMode") not in ("autonomous", "hitl"):
        errors.append(f"invalid operationalMode: {state.get('operationalMode')!r}")
    for key in ("stages", "humanGates", "loops", "history", "config"):
        if key not in state:
            errors.append(f"state missing key: {key}")
    stages = state.get("stages", {})
    if isinstance(stages, dict):
        for stage_name, stage in stages.items():
            if not isinstance(stage, dict):
                continue
            artifact = stage.get("artifact")
            recorded = stage.get("artifactHash")
            if artifact and recorded:
                p = feature_dir / artifact
                if not p.is_file():
                    errors.append(f"stage {stage_name}: artifact missing: {artifact}")
                else:
                    actual = sha256_file(p)
                    if actual != recorded:
                        errors.append(f"stage {stage_name}: artifactHash mismatch for {artifact}")
    for p in sorted(feature_dir.rglob("*.md")):
        rel = p.relative_to(feature_dir).as_posix()
        fm = parse_frontmatter(p.read_text(errors="ignore"))
        if fm is None:
            errors.append(f"{rel}: missing frontmatter")
            continue
        if p.name in ARTIFACT_KIND_BY_FILE:
            for key in REQUIRED_FRONTMATTER:
                if key not in fm:
                    errors.append(f"{rel}: missing frontmatter key {key}")
        if "reviews/" in rel:
            for key in REQUIRED_REVIEW_KEYS:
                if key not in fm:
                    errors.append(f"{rel}: review report missing frontmatter key {key}")
    pr_review = feature_dir / "pr-review" / "pr-review.md"
    if pr_review.is_file():
        fm = parse_frontmatter(pr_review.read_text(errors="ignore")) or {}
        for key in ("base_commit_sha", "head_commit_sha", "worktree", "risk_rating", "verdict", "feedback_posted"):
            if key not in fm:
                errors.append(f"pr-review/pr-review.md missing frontmatter key {key}")
        if str(fm.get("risk_rating", "")).strip().lower() not in ("low", "medium", "high"):
            errors.append(f"pr-review/pr-review.md invalid risk_rating: {fm.get('risk_rating')!r}")
        if str(fm.get("verdict", "")).strip().lower() not in ("approved", "changes_requested", "human_review_required", "blocked"):
            errors.append(f"pr-review/pr-review.md invalid verdict: {fm.get('verdict')!r}")
    trace = traceability_report(feature_dir)
    if not trace["ok"]:
        errors.extend(f"traceability: {i}" for i in trace["issues"])
    dec = decision_report(feature_dir)
    if not dec["ok"]:
        errors.extend(f"decisions: {i}" for i in dec["issues"])
    return {"ok": not errors, "errors": errors, "warnings": warnings, "traceability": trace, "decisions": dec}


VALID_RISKS = ("low", "medium", "high")


def evaluate_pr_policy(risk: str, checks_pass: bool, blocking_findings: bool, mode: str = "autonomous"):
    if risk not in VALID_RISKS:
        raise ValueError(f"invalid risk: {risk}")
    if mode not in ("autonomous", "hitl"):
        raise ValueError(f"invalid mode: {mode}")
    if not checks_pass or blocking_findings:
        return {"verdict": "CHANGES_REQUESTED", "human_review_required": False, "g2": "pending", "return_to": "development"}
    if risk == "low":
        return {"verdict": "APPROVED", "human_review_required": False, "g2": "auto_approved", "return_to": None}
    return {"verdict": "HUMAN_REVIEW_REQUIRED", "human_review_required": True, "g2": "pending_human", "return_to": None}


def risk_rating_from_factors(factors: dict[str, str]):
    order = {"low": 0, "medium": 1, "high": 2}
    highest = "low"
    unknown = False
    for level in factors.values():
        lv = str(level).lower()
        if lv not in order:
            unknown = True
            continue
        if order[lv] > order[highest]:
            highest = lv
    return "high" if unknown else highest


def loop_budget_status(loops: dict, budgets: dict):
    overruns = []
    for key, budget in budgets.items():
        try:
            used = int(loops.get(key, 0))
            limit = int(budget)
        except (TypeError, ValueError):
            continue
        if used > limit:
            overruns.append({"loop": key, "used": used, "budget": limit})
    return {"within_budget": not overruns, "overruns": overruns}

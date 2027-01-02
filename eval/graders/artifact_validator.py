#!/usr/bin/env python3
"""Deterministic validator for a feature artifact directory (state, frontmatter, hashes)."""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys

STAGE_DIRS = {
    "product": ["product/prd.md"],
    "ux": ["ux/ux-spec.md"],
    "architecture": ["architecture/architecture.md"],
    "development": ["development/dev-report.md"],
    "prReview": ["pr-review/pr-review.md"],
    "delivery": ["delivery/handoff.md"],
}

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


def validate_feature_dir(feature_dir: pathlib.Path):
    errors: list[str] = []
    warnings: list[str] = []
    state_path = feature_dir / "state.json"
    if not state_path.is_file():
        return {"ok": False, "errors": ["state.json missing"], "warnings": []}
    try:
        state = json.loads(state_path.read_text())
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "errors": [f"state.json invalid JSON: {exc}"], "warnings": []}

    if state.get("schemaVersion") != 3:
        errors.append("state schemaVersion must be 3")
    mode = state.get("operationalMode")
    if mode not in ("autonomous", "hitl"):
        errors.append(f"invalid operationalMode: {mode!r}")
    for key in ("stages", "humanGates", "loops", "history", "config"):
        if key not in state:
            errors.append(f"state missing key: {key}")

    # Verify stage artifact hashes where recorded
    stages = state.get("stages", {})
    for stage_name, stage in stages.items():
        if not isinstance(stage, dict):
            continue
        artifact = stage.get("artifact")
        recorded_hash = stage.get("artifactHash")
        if artifact and recorded_hash:
            p = feature_dir / artifact
            if not p.is_file():
                errors.append(f"stage {stage_name}: artifact missing: {artifact}")
            else:
                actual = sha256_file(p)
                if actual != recorded_hash:
                    errors.append(
                        f"stage {stage_name}: artifactHash mismatch for {artifact} "
                        f"(recorded {recorded_hash[:12]}…, actual {actual[:12]}…)"
                    )

    # Frontmatter checks on known artifacts
    for p in sorted(feature_dir.rglob("*.md")):
        rel = p.relative_to(feature_dir).as_posix()
        fm = parse_frontmatter(p.read_text(errors="ignore"))
        if fm is None:
            errors.append(f"{rel}: missing frontmatter")
            continue
        base = p.name
        if base in ARTIFACT_KIND_BY_FILE:
            for key in REQUIRED_FRONTMATTER:
                if key not in fm:
                    errors.append(f"{rel}: missing frontmatter key {key}")
        if "reviews/" in rel:
            for key in ("target", "target_version", "target_sha256", "iteration", "verdict", "reviewer_role"):
                if key not in fm:
                    errors.append(f"{rel}: review report missing frontmatter key {key}")

    # PR review artifact requirements
    pr_review = feature_dir / "pr-review" / "pr-review.md"
    if pr_review.is_file():
        fm = parse_frontmatter(pr_review.read_text(errors="ignore")) or {}
        for key in (
            "base_commit_sha",
            "head_commit_sha",
            "worktree",
            "risk_rating",
            "verdict",
            "feedback_posted",
        ):
            if key not in fm:
                errors.append(f"pr-review/pr-review.md missing frontmatter key {key}")
        risk_val = str(fm.get("risk_rating", "")).strip().lower()
        verdict_val = str(fm.get("verdict", "")).strip().lower()
        if risk_val not in ("low", "medium", "high"):
            errors.append(f"pr-review/pr-review.md invalid risk_rating: {fm.get('risk_rating')!r}")
        if verdict_val not in (
            "approved",
            "changes_requested",
            "human_review_required",
            "blocked",
        ):
            errors.append(f"pr-review/pr-review.md invalid verdict: {fm.get('verdict')!r}")

    # Advisory warning for machine-local absolute paths in committed Markdown artifacts
    import re as _re

    machine_path = _re.compile(r"/(?:Users|home)/[A-Za-z0-9_.-]+")
    for p in sorted(feature_dir.rglob("*.md")):
        text = p.read_text(errors="ignore")
        m = machine_path.search(text)
        if m:
            rel = p.relative_to(feature_dir).as_posix()
            warnings.append(
                f"{rel}: contains machine-local absolute path ({m.group(0)}); prefer repo-relative evidence paths"
            )

    # Basic traceability check if PRD exists (boundary-aware: NFR-001 is not FR-001)
    prd = feature_dir / "product" / "prd.md"
    if prd.is_file():
        import re

        text = prd.read_text(errors="ignore")
        frs = set(re.findall(r"(?<![A-Za-z0-9])FR-\d{3}(?![0-9])", text))
        acs = set(re.findall(r"(?<![A-Za-z0-9])AC-\d{3}(?![0-9])", text))
        if frs and not acs:
            errors.append("product/prd.md has FR ids but no AC ids")
        if acs and not frs:
            errors.append("product/prd.md has AC ids but no FR ids")

    return {"ok": not errors, "errors": errors, "warnings": warnings}


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: artifact_validator.py <feature-dir>", file=sys.stderr)
        return 2
    result = validate_feature_dir(pathlib.Path(sys.argv[1]))
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())


def extract_ids(text: str, prefix: str) -> set[str]:
    return set(__import__("re").findall(rf"(?<![A-Za-z0-9]){prefix}-\d{{3}}(?![0-9])", text))


def traceability_report(feature_dir: pathlib.Path) -> dict:
    """Check FR/AC traceability across PRD, UX, architecture and development artifacts."""
    issues: list[str] = []
    required = 0
    found = 0
    state = {}
    state_path = feature_dir / "state.json"
    if state_path.is_file():
        try:
            state = json.loads(state_path.read_text())
        except Exception:
            state = {}

    def txt(rel: str) -> str:
        p = feature_dir / rel
        return p.read_text(errors="ignore") if p.is_file() else ""

    prd = txt("product/prd.md")
    if not prd:
        return {"ok": True, "score": 1.0, "issues": [], "required": 0, "found": 0}
    frs = extract_ids(prd, "FR")
    acs = extract_ids(prd, "AC")
    if frs and not acs:
        issues.append("PRD has FR ids but no AC ids")
    if acs and not frs:
        issues.append("PRD has AC ids but no FR ids")
    required += len(frs) + len(acs)
    found += len(frs) + len(acs)

    arch = txt("architecture/architecture.md")
    if arch:
        for aid in sorted(frs | acs):
            required += 1
            if aid in arch:
                found += 1
            else:
                issues.append(f"{aid} missing from architecture")
    ux = txt("ux/ux-spec.md")
    ux_stage = state.get("stages", {}).get("ux", {}) if isinstance(state, dict) else {}
    if ux and str(ux_stage.get("status", "")).lower() != "skipped":
        for aid in sorted(frs | acs):
            required += 1
            if aid in ux:
                found += 1
            else:
                issues.append(f"{aid} missing from ux spec")

    dev = txt("development/dev-report.md")
    dev_stage = state.get("stages", {}).get("development", {}) if isinstance(state, dict) else {}
    if dev and str(dev_stage.get("status", "")).lower() == "accepted":
        for aid in sorted(acs | frs):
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

    # orphan FR/AC references in later artifacts
    known = frs | acs
    for rel, text in [("architecture/architecture.md", arch), ("ux/ux-spec.md", ux), ("development/dev-report.md", dev)]:
        if not text:
            continue
        later = extract_ids(text, "FR") | extract_ids(text, "AC")
        for aid in sorted(later - known):
            required += 1
            issues.append(f"orphan {aid} in {rel}")

    score = (found / required) if required else 1.0
    return {"ok": not issues and score >= 1.0, "score": round(score, 3), "issues": issues, "required": required, "found": found}


def decision_report(feature_dir: pathlib.Path) -> dict:
    """Check that DEC-### table rows contain the required fields."""
    path = feature_dir / "decisions.md"
    if not path.is_file():
        return {"ok": True, "score": 1.0, "rows": 0, "issues": []}
    lines = path.read_text(errors="ignore").splitlines()
    valid_classes = {"L", "M", "H"}
    valid_statuses = {"pending_review", "accepted", "overridden", "superseded"}
    rows = []
    for line in lines:
        st = line.strip()
        if not st.startswith("| DEC-"):
            continue
        cells = [c.strip() for c in st.strip("|").split("|")]
        rows.append(cells)
    issues = []
    complete = 0
    valid_ids = set()
    main_rows = []
    short_rows = []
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
        status_norm = status.lower().replace(" ", "_")
        if status_norm not in valid_statuses:
            problems.append(f"bad status {status!r}")
        for label, val in [("decision/question", question), ("options", options), ("decision", decision), ("rationale", rationale), ("decided_by", decider)]:
            if not val or val == "-":
                problems.append(f"empty {label}")
        if problems:
            issues.append(f"{did}: " + "; ".join(problems))
        else:
            complete += 1
    # Short rows with IDs already present in the main decision table are likely a separate
    # follow-up/human-review table; ignore them. Truly unknown short rows are malformed.
    for cells in short_rows:
        did = cells[0] if cells else "?"
        if did not in valid_ids:
            issues.append(f"{did}: too few columns ({len(cells)})")
    total = len(main_rows)
    score = (complete / total) if total else 1.0
    return {"ok": not issues, "score": round(score, 3), "rows": total, "issues": issues}


def first_pass_rate(feature_dir: pathlib.Path):
    """Fraction of stage review reports that passed on iteration 1."""
    reviews = sorted(feature_dir.glob("*/reviews/*.md"))
    total = 0
    first_pass = 0
    for p in reviews:
        fm = parse_frontmatter(p.read_text(errors="ignore")) or {}
        verdict = str(fm.get("verdict", "")).strip().upper()
        if not verdict:
            continue
        total += 1
        try:
            it = int(str(fm.get("iteration", "0")).strip())
        except ValueError:
            it = 0
        if it == 1 and verdict in {"PASS", "APPROVED"}:
            first_pass += 1
    if total == 0:
        return None
    return round(first_pass / total, 3)

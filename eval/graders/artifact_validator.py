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

    # Basic traceability check if PRD exists
    prd = feature_dir / "product" / "prd.md"
    if prd.is_file():
        text = prd.read_text(errors="ignore")
        frs = set(__import__("re").findall(r"FR-\d{3}", text))
        acs = set(__import__("re").findall(r"AC-\d{3}", text))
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

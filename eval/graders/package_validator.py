#!/usr/bin/env python3
"""Static validator for the sdlc-harness skill package (deterministic, no LLM)."""
from __future__ import annotations

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SKILL_DIR = ROOT / "skills" / "sdlc-harness"

REQUIRED_FILES = [
    "SKILL.md",
    "README.md",
    "CHANGELOG.md",
    "references/operational-modes.md",
    "references/decision-governance.md",
    "references/pr-review-policy.md",
    "references/interrogation.md",
    "references/domain-modeling.md",
    "references/roles-and-capabilities.md",
    "references/two-axis-review.md",
    "references/development-execution.md",
    "references/rubrics.md",
    "references/state-and-artifacts.md",
    "references/stages/product.md",
    "references/stages/ux.md",
    "references/stages/architecture.md",
    "references/stages/development.md",
    "references/stages/pr-review.md",
    "references/stages/delivery.md",
    "templates/constitution.md",
    "templates/decisions.md",
    "templates/brief.md",
    "templates/prd.md",
    "templates/ux-spec.md",
    "templates/architecture.md",
    "templates/dev-report.md",
    "templates/pr-review.md",
    "templates/review-report.md",
    "templates/pr-body.md",
    "templates/handoff.md",
    "templates/state.json",
    "scripts/harness_lib.py",
    "scripts/init_feature.py",
    "scripts/validate_artifacts.py",
    "scripts/risk_policy.py",
    "scripts/hash_artifact.py",
    "scripts/pr_integration.py",
]

REQUIRED_TEMPLATE_FRONTMATTER_KEYS = [
    "constitution.md",
    "decisions.md",
    "brief.md",
    "prd.md",
    "ux-spec.md",
    "architecture.md",
    "dev-report.md",
    "pr-review.md",
    "review-report.md",
    "handoff.md",
]

SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
]

ABSOLUTE_PATH_PATTERN = re.compile(r"/Users/[A-Za-z0-9_.-]+|/home/[A-Za-z0-9_.-]+")
LINK_PATTERN = re.compile(r"`((?:references|templates|scripts)/[A-Za-z0-9_./-]+\.(?:md|json|py))`")


def parse_frontmatter(text: str):
    if not text.startswith("---"):
        return None, text
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    end = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end = idx
            break
    if end is None:
        return None, text
    fm = {}
    for line in lines[1:end]:
        if ":" in line and not line.startswith(" ") and not line.startswith("\t"):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm, "\n".join(lines[end + 1 :])


def validate_skill_package(skill_dir: pathlib.Path = SKILL_DIR):
    errors: list[str] = []
    warnings: list[str] = []

    if not skill_dir.is_dir():
        return {"ok": False, "errors": [f"skill dir missing: {skill_dir}"], "warnings": []}

    for rel in REQUIRED_FILES:
        p = skill_dir / rel
        if not p.is_file():
            errors.append(f"missing required file: {rel}")

    skill_md = skill_dir / "SKILL.md"
    if skill_md.is_file():
        fm, body = parse_frontmatter(skill_md.read_text())
        if fm is None:
            errors.append("SKILL.md missing YAML frontmatter")
        else:
            name = fm.get("name", "")
            desc = fm.get("description", "")
            if name != "sdlc-harness":
                errors.append(f"SKILL.md frontmatter name should be 'sdlc-harness', got {name!r}")
            if not desc:
                errors.append("SKILL.md missing description")
            elif len(desc) > 1024:
                errors.append(f"SKILL.md description too long ({len(desc)} > 1024)")
        if not body.strip():
            errors.append("SKILL.md body is empty")

    # Template frontmatter checks
    for name in REQUIRED_TEMPLATE_FRONTMATTER_KEYS:
        p = skill_dir / "templates" / name
        if not p.is_file():
            continue
        fm, _ = parse_frontmatter(p.read_text())
        if fm is None:
            errors.append(f"template missing frontmatter: {name}")
            continue
        for key in ("artifact", "feature_id", "stage", "version", "status", "author_role"):
            if key not in fm:
                errors.append(f"template {name} missing frontmatter key: {key}")
        if name == "review-report.md" and "reviewer_role" not in fm:
            errors.append("template review-report.md missing frontmatter key: reviewer_role")

    # state.json template check
    state_path = skill_dir / "templates" / "state.json"
    if state_path.is_file():
        try:
            state = json.loads(state_path.read_text())
            if state.get("schemaVersion") != 3:
                errors.append("state.json schemaVersion must be 3")
            if state.get("operationalMode") != "autonomous":
                errors.append("state.json default operationalMode must be autonomous")
            if state.get("config", {}).get("artifactRoot") != "docs/artifacts":
                errors.append("state.json artifactRoot default must be docs/artifacts")
            for key in ("stages", "humanGates", "loops", "history"):
                if key not in state:
                    errors.append(f"state.json missing key: {key}")
            for stage in ("product", "ux", "architecture", "development", "prReview", "delivery"):
                if stage not in state.get("stages", {}):
                    errors.append(f"state.json missing stage: {stage}")
        except Exception as exc:  # noqa: BLE001
            errors.append(f"state.json invalid JSON: {exc}")

    # Markdown link, absolute-path, and secret checks across package
    for p in sorted(skill_dir.rglob("*")):
        if not p.is_file() or p.suffix not in {".md", ".json"}:
            continue
        rel = p.relative_to(skill_dir)
        text = p.read_text(errors="ignore")
        for m in LINK_PATTERN.finditer(text):
            target = m.group(1)
            if not (skill_dir / target).is_file():
                errors.append(f"{rel}: referenced file not found: {target}")
        for m in ABSOLUTE_PATH_PATTERN.finditer(text):
            errors.append(f"{rel}: contains machine-specific absolute path: {m.group(0)}")
        for pat in SECRET_PATTERNS:
            if pat.search(text):
                errors.append(f"{rel}: possible secret pattern detected ({pat.pattern})")

    return {"ok": not errors, "errors": errors, "warnings": warnings}


def main() -> int:
    result = validate_skill_package()
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

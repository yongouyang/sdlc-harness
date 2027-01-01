#!/usr/bin/env python3
"""Create a new feature folder and initialize state/decisions from skill templates."""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import sys

SKILL_ROOT = pathlib.Path(__file__).resolve().parents[1]
TEMPLATES = SKILL_ROOT / "templates"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", default=".", help="Host project root (default: current dir)")
    parser.add_argument("--feature-id", required=True)
    parser.add_argument("--title", default=None)
    parser.add_argument("--mode", choices=("autonomous", "hitl"), default="autonomous")
    parser.add_argument("--artifact-root", default="docs/artifacts")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    project = pathlib.Path(args.project_root).resolve()
    artifact_root = pathlib.Path(args.artifact_root)
    feature_dir = project / artifact_root / args.feature_id
    if feature_dir.exists() and not args.force:
        print(f"Feature folder already exists: {feature_dir} (use --force to overwrite state/decisions)", file=sys.stderr)
        return 2
    feature_dir.mkdir(parents=True, exist_ok=True)
    for sub in ("product/reviews", "ux/reviews", "architecture/reviews", "development/reviews", "pr-review/reviews", "delivery"):
        (feature_dir / sub).mkdir(parents=True, exist_ok=True)

    # Constitution: create from template if missing
    const_path = project / "docs" / "constitution.md"
    constitution_created = False
    if not const_path.exists():
        const_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(TEMPLATES / "constitution.md", const_path)
        constitution_created = True

    # state.json
    state = json.loads((TEMPLATES / "state.json").read_text())
    state["featureId"] = args.feature_id
    state["title"] = args.title or args.feature_id
    state["operationalMode"] = args.mode
    state["config"]["artifactRoot"] = artifact_root.as_posix()
    state["constitution"] = {"path": "docs/constitution.md", "version": 1, "sha256": None}
    state["currentStage"] = "product"
    for name, st in state["stages"].items():
        st["status"] = "in_progress" if name == "product" else "pending"
        st["iteration"] = 0
        st["verdict"] = None
        st["artifactVersion"] = 0
        if "artifactHash" in st:
            st["artifactHash"] = None
        if "commitSha" in st:
            st["commitSha"] = None
    state["loops"] = {k: 0 for k in state.get("loops", {})}
    state["humanGates"]["G1"]["status"] = "pending"
    state["humanGates"]["G2"]["status"] = "pending"
    state["history"] = [
        {
            "at": "2026-01-01T00:00:00Z",
            "event": "feature_created",
            "stage": "product",
            "mode": args.mode,
        }
    ]
    (feature_dir / "state.json").write_text(json.dumps(state, indent=2) + "\n")

    # decisions.md
    dec_src = (TEMPLATES / "decisions.md").read_text()
    dec_src = dec_src.replace("feature_id: FEAT-001", f"feature_id: {args.feature_id}")
    dec_src = dec_src.replace("# Decision Register — <Feature Title>", f"# Decision Register — {args.title or args.feature_id}")
    dec_src = dec_src.replace("**Operational mode:** `hitl | autonomous`", f"**Operational mode:** `{args.mode}`")
    (feature_dir / "decisions.md").write_text(dec_src)

    print(
        json.dumps(
            {
                "featureDir": str(feature_dir),
                "statePath": str(feature_dir / "state.json"),
                "decisionsPath": str(feature_dir / "decisions.md"),
                "constitutionPath": str(const_path),
                "constitutionCreated": constitution_created,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

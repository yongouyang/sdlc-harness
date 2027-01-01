#!/usr/bin/env python3
"""Validate a feature artifact directory: state, frontmatter, hashes, traceability, decisions."""
from __future__ import annotations

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import harness_lib  # noqa: E402


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: validate_artifacts.py <feature-dir>", file=sys.stderr)
        return 2
    result = harness_lib.validate_feature_dir(pathlib.Path(sys.argv[1]))
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

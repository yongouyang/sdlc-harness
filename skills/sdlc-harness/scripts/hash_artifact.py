#!/usr/bin/env python3
"""Print SHA-256 hash for an artifact file."""
from __future__ import annotations

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import harness_lib  # noqa: E402


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: hash_artifact.py <file>", file=sys.stderr)
        return 2
    p = pathlib.Path(sys.argv[1])
    if not p.is_file():
        print(f"file not found: {p}", file=sys.stderr)
        return 2
    print(json.dumps({"file": str(p), "sha256": harness_lib.sha256_file(p)}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

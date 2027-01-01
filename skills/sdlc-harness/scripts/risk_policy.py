#!/usr/bin/env python3
"""Compute PR risk rating and approval policy outcome from inputs."""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import harness_lib  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--risk", choices=("low", "medium", "high"), default=None)
    parser.add_argument("--factors", default=None, help="Comma-separated factor=level pairs (e.g. complexity=low,blast_radius=medium)")
    parser.add_argument("--checks", choices=("pass", "fail"), default="pass")
    parser.add_argument("--blocking", action="store_true", help="Blocking findings exist")
    parser.add_argument("--mode", choices=("autonomous", "hitl"), default="autonomous")
    args = parser.parse_args()

    risk = args.risk
    if args.factors:
        factors = {}
        for item in args.factors.split(","):
            if "=" in item:
                k, v = item.split("=", 1)
                factors[k.strip()] = v.strip()
        computed = harness_lib.risk_rating_from_factors(factors)
        if risk and risk != computed:
            print(f"error: --risk {risk} conflicts with factor-derived risk {computed}", file=sys.stderr)
            return 2
        risk = computed
    if not risk:
        print("error: provide --risk or --factors", file=sys.stderr)
        return 2
    outcome = harness_lib.evaluate_pr_policy(risk, args.checks == "pass", args.blocking, args.mode)
    print(json.dumps({"risk": risk, **outcome}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

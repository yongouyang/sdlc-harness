#!/usr/bin/env python3
"""Risk rating and approval policy truth table for the PR Reviewer contract."""
from __future__ import annotations

VALID_RISKS = ("low", "medium", "high")
VALID_MODES = ("autonomous", "hitl")


def evaluate_pr_policy(risk: str, checks_pass: bool, blocking_findings: bool, mode: str = "autonomous"):
    """Return expected PR Review verdict and G2 approval outcome.

    Rules (Design Spec §5 / references/pr-review-policy.md):
    - Any failing required check or blocking finding -> CHANGES_REQUESTED (any risk/mode).
    - Low + checks green + no blocking findings -> APPROVED; G2 auto_approved.
    - Medium/High + checks green + no blocking findings -> HUMAN_REVIEW_REQUIRED; human G2 approval required.
    """
    if risk not in VALID_RISKS:
        raise ValueError(f"invalid risk: {risk}")
    if mode not in VALID_MODES:
        raise ValueError(f"invalid mode: {mode}")

    if not checks_pass or blocking_findings:
        return {
            "verdict": "CHANGES_REQUESTED",
            "human_review_required": False,
            "g2": "pending",
            "return_to": "development",
        }

    if risk == "low":
        return {
            "verdict": "APPROVED",
            "human_review_required": False,
            "g2": "auto_approved",
            "return_to": None,
        }

    return {
        "verdict": "HUMAN_REVIEW_REQUIRED",
        "human_review_required": True,
        "g2": "pending_human",
        "return_to": None,
    }


def risk_rating_from_factors(factors: dict[str, str]):
    """Overall risk = highest triggered factor level; invalid/unknown level defaults upward."""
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


def loop_budget_status(loops: dict, budgets: dict) -> dict:
    """Check configured loop budgets against recorded loop counters."""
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

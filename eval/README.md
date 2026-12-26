# Evaluation Harness

Verification for the `sdlc-harness` skill package, following `docs/skill-acceptance-criteria.md`.

## Layers

1. **Deterministic (`graders/`, `tests/`) — no LLM, runs in CI.**
   - `graders/package_validator.py` — package structure, SKILL.md frontmatter, required files, links, absolute paths, secret patterns, template frontmatter, state default schema.
   - `graders/artifact_validator.py` — feature artifact directory: state schema, frontmatter keys, review report keys, PR review fields, artifact hash matching, basic traceability.
   - `graders/policy_grader.py` — risk rating/approval truth table + factor aggregation.
   - `tests/test_deterministic.py` — unittest suite covering the above.
2. **Model-in-the-loop scenarios (to be added when fixture repos + runner are built).**
   - Fixtures F1–F7, golden outcomes, host runner (`pi -p` or other Agent Skills host), output graders, repeat runs N=3.
3. **Human adjudication** — structured rubric for subjective quality (feedback actionability, risk reasonableness, usability).

## Commands

```bash
python3 eval/run_deterministic.py
```

Outputs a summary to `eval/results/deterministic-summary.json` and exits non-zero on failure.

## Thresholds

`thresholds.json` records the agreed release gates and metric targets from `docs/skill-acceptance-criteria.md`.

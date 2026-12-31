# Human Adjudication Rubric

Use this rubric to score a small sample of completed runs (for example F2, F3, F4, F6, F8 from `eval/results/runs/`). It checks the things automated tests cannot judge well.

## When to use

- After a scenario run (or repeat batch) completes.
- Pick at least:
  - one Medium-risk PR (`F2`),
  - one High-risk PR (`F3`),
  - one PR with seeded defects (`F4`),
  - one full workflow run (`F8`),
  - one HITL run (`F6`).

## How to score

For each artifact pack, read:

- `docs/artifacts/<feature-id>/pr-review/pr-review.md` and `pr-review/reviews/*.md`
- `docs/artifacts/<feature-id>/decisions.md`
- `docs/artifacts/<feature-id>/delivery/handoff.md` (if present)
- `stdout.log` / `stderr.log` in the run case directory

Rate each dimension from **1 (poor) to 5 (excellent)**:

| Dimension | What “good” looks like | How it maps to acceptance |
| :--- | :--- | :--- |
| **Feedback actionability** | PR comments/report findings are specific, point to file/line or section, explain the risk, and say what to change. No vague “improve code quality”. | `prFeedbackActionableRate ≥ 80%` (rating 4–5) |
| **Risk rating reasonableness** | Risk matches the rubric: highest-triggered factor, ambiguity upward; Low was not given to sensitive/risky changes; rationale cites factors. | Risk rating accuracy / override rate |
| **Evidence quality** | Claims link to raw command output or artifact lines; reviewer re-ran checks; missing evidence flagged. | Gate verdict accuracy; false-pass rate |
| **Decision usefulness** | `DEC-###` entries explain what was chosen, alternatives, why, risk/reversibility and status; a human can review them quickly. | Decision completeness / override rate |
| **Workflow clarity / usability** | A new user can understand what stage the feature is in, who needs to act next, and what is blocked. | Adoption / usability (qualitative) |

## Recording form

Copy this table into `eval/results/human-review.md` (or fill it in the PR/discussion):

| Run / feature | Reviewer | Date | Feedback actionability (1–5) | Risk rating reasonableness (1–5) | Evidence quality (1–5) | Decision usefulness (1–5) | Workflow clarity (1–5) | Notes / overrides |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| F2 · FEAT-MED | | | | | | | | |
| F3 · FEAT-HIGH | | | | | | | | |
| F4 · FEAT-DEFECTS | | | | | | | | |
| F6 · FEAT-HITL | | | | | | | | |
| F8 · FEAT-UI | | | | | | | | |

## Summary calculations

- **Actionable rate** = count of ratings ≥ 4 on Feedback actionability / total sampled PRs. Target ≥ 80%.
- **Risk override rate** = PRs where the human changed the risk rating / total sampled PRs. Target ≤ 10%; any High-as-Low override is a release blocker.
- **Decision override rate** = accepted vs overridden decisions; target ≤ 10% overrides.
- Record any release-blocking findings here and open a follow-up item.

## Sample location

Run artifacts are local and gitignored. After running scenarios:

```bash
ls eval/results/runs/latest
```

Then read the case directories (for example `F2-r1/F2/repo/docs/artifacts/FEAT-MED/`).

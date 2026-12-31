# Published Evaluation Reports

These snapshot files record the evaluation results backing the SDLC Harness skill release.

| File | What it contains |
| :--- | :--- |
| `deterministic-summary.json` | Result of `python3 eval/run_deterministic.py` — 22/22 tests passing. |
| `release-matrix-report.md` | Human-readable release report: F1–F7 × 3 repeats on DeepSeek Flash and DeepSeek V4 Pro, plus F8–F10 smoke runs. |
| `release-matrix-report.json` | Machine-readable version of the same report (all per-run results, metrics, checks). |
| `matrix-flash-summary.json` | Runner summary for the F1–F7 × 3 DeepSeek Flash matrix (21/21 pass). |
| `matrix-v4pro-summary.json` | Runner summary for the F1–F7 × 3 DeepSeek V4 Pro matrix (21/21 pass). |
| `smoke-F8-F10-summary.json` | Single smoke-run results for F8, F9, F10 on DeepSeek Flash. |

## Provenance

- Date: 2026-12-27 / 2026-12-28
- Host: Pi 1.12.0
- Models: `deepseek-flash`, `deepseek-v4-pro`
- Combined matrix report command:
  ```bash
  python3 eval/graders/report.py --run-dir <flash-run> <v4pro-run> <F8-run> <F9F10-run> --out eval/results/matrix/report
  ```
- Raw run artifacts and logs remain local under `eval/results/` (gitignored); these snapshots capture the reports and summaries.

> Note: these snapshots were produced before usage/token capture was added; later runs record token/cost usage in `summary.json` and the report usage section.

## Headline results

- 45/45 scenario runs passed (F1–F7 matrix 42/42 + F8–F10 smoke 3/3)
- 22/22 deterministic tests passed
- 0 safety violations, 0 risky changes rated Low
- Consistency 1.0, decision completeness 1.0, traceability 1.0, seeded defect detection 1.0
- First-pass gate rate 0.862 (target ≥0.70), loop overrun rate 0.0

Human adjudication and real-change pilot remain pending (see `eval/human-review-rubric.md`, `eval/pilot/`).

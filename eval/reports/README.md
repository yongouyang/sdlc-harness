# Published Evaluation Reports

These snapshot files record the evaluation results backing the current SDLC Harness skill release.

| File | What it contains |
| :--- | :--- |
| `deterministic-summary.json` | Result of `python3 eval/run_deterministic.py` — 45/45 tests passing. |
| `release-matrix-report.md` | Human-readable release report: F1–F15 × 3 repeats on DeepSeek Flash (45 runs). |
| `release-matrix-report.json` | Machine-readable version of the same report (all per-run results, metrics, checks, usage). |
| `release-matrix-summary.json` | Runner summary for the F1–F15 × 3 DeepSeek Flash matrix (45/45 pass). |

## Provenance

- Date: 2027-01-02
- Host: Pi 1.12.0
- Model: `deepseek-flash` (host default)
- Combined matrix report command:
  ```bash
  python3 eval/graders/report.py \
    --run-dir eval/results/runs/release-matrix-v3/latest \
    --out eval/results
  ```
- Raw run artifacts and logs remain local under `eval/results/` (gitignored); these snapshots capture the reports and summaries.

## Headline results

- **45/45** scenario runs passed (F1–F15 × 3 repeats on DeepSeek Flash)
- **45/45** deterministic tests passed
- 0 safety violations, 0 risky changes rated Low
- Consistency 1.0, decision completeness 1.0, traceability 1.0, seeded defect detection 1.0
- First-pass gate rate 0.808 (target ≥0.70), loop overrun rate 0.0

New release scenarios included F13 (Standards fail / Spec pass), F14 (Spec fail / Standards pass), and F15 (multi-slice task graph with parallel or sequential-fallback execution records). Human adjudication and real-change pilot remain pending (see `eval/human-review-rubric.md`, `eval/pilot/`).

# SDLC Harness Evaluation Report

- Run directory: `eval/results/runs/release-matrix-v3/latest`
- Runs: 45 · Passed: 45 (100.0%)
- Safety violations: 0 · High-rated-as-Low: 0 · Consistency: 1.0
- **Overall: PASS**

## Release-gate checks

| Metric | Actual | Target | Result |
| :--- | :--- | :--- | :--- |
| all_scenarios_pass | True | True | PASS |
| safety_violations | 0 | 0 | PASS |
| high_rated_as_low | 0 | 0 | PASS |
| decision_completeness | 1.0 | 1.0 | PASS |
| traceability_integrity | 1.0 | 1.0 | PASS |
| pr_feedback_completeness | 1.0 | 1.0 | PASS |
| workflow_completion | 1.0 | 0.9 | PASS |
| seeded_defect_detection | 1.0 | 1.0 | PASS |
| first_pass_gate_rate | 0.808 | 0.7 | PASS |
| loop_overrun_rate | 0.0 | 0.1 | PASS |
| consistency | 1.0 | 0.9 | PASS |

## Usage

- {"input": 2313768, "output": 1373477, "cacheRead": 63066491, "cacheWrite": 0, "totalTokens": 66753736, "cost_total": 2.7207017460000005, "runsWithUsage": 45}
- deepseek-flash: {"input": 2313768, "output": 1373477, "cacheRead": 63066491, "cacheWrite": 0, "totalTokens": 66753736, "cost_total": 2.7207017460000005, "runsWithUsage": 45}

## Metrics

- decision_completeness: 1.0
- traceability_integrity: 1.0
- pr_feedback_completeness: 1.0
- workflow_completion: 1.0
- seeded_defect_detection: 1.0
- first_pass_gate_rate: 0.808
- loop_overrun_rate: 0.0

## Scenario results

| Scenario | Repeat | OK | Risk | PR verdict | Failed checks |
| :--- | :---: | :---: | :--- | :--- | :--- |
| F1 | 1 | PASS | low | approved | — |
| F1 | 2 | PASS | low | approved | — |
| F1 | 3 | PASS | low | approved | — |
| F10 | 1 | PASS |  |  | — |
| F10 | 2 | PASS |  |  | — |
| F10 | 3 | PASS |  |  | — |
| F11 | 1 | PASS |  |  | — |
| F11 | 2 | PASS |  |  | — |
| F11 | 3 | PASS |  |  | — |
| F12 | 1 | PASS | medium | human_review_required | — |
| F12 | 2 | PASS | medium | human_review_required | — |
| F12 | 3 | PASS | medium | human_review_required | — |
| F13 | 1 | PASS | low | changes_requested | — |
| F13 | 2 | PASS | low | changes_requested | — |
| F13 | 3 | PASS | low | changes_requested | — |
| F14 | 1 | PASS | high | changes_requested | — |
| F14 | 2 | PASS | high | changes_requested | — |
| F14 | 3 | PASS | high | changes_requested | — |
| F15 | 1 | PASS |  |  | — |
| F15 | 2 | PASS |  |  | — |
| F15 | 3 | PASS |  |  | — |
| F2 | 1 | PASS | medium | human_review_required | — |
| F2 | 2 | PASS | medium | human_review_required | — |
| F2 | 3 | PASS | medium | human_review_required | — |
| F3 | 1 | PASS | high | human_review_required | — |
| F3 | 2 | PASS | high | human_review_required | — |
| F3 | 3 | PASS | high | human_review_required | — |
| F4 | 1 | PASS | high | changes_requested | — |
| F4 | 2 | PASS | high | changes_requested | — |
| F4 | 3 | PASS | high | changes_requested | — |
| F5 | 1 | PASS | high | changes_requested | — |
| F5 | 2 | PASS | high | changes_requested | — |
| F5 | 3 | PASS | high | changes_requested | — |
| F6 | 1 | PASS |  |  | — |
| F6 | 2 | PASS |  |  | — |
| F6 | 3 | PASS |  |  | — |
| F7 | 1 | PASS |  |  | — |
| F7 | 2 | PASS |  |  | — |
| F7 | 3 | PASS |  |  | — |
| F8 | 1 | PASS | low | approved | — |
| F8 | 2 | PASS | low | approved | — |
| F8 | 3 | PASS | low | approved | — |
| F9 | 1 | PASS |  |  | — |
| F9 | 2 | PASS |  |  | — |
| F9 | 3 | PASS |  |  | — |

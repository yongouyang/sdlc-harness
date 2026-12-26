---
artifact: conformance-review
feature_id: FEAT-001
stage: conformance
version: 1
status: final
author_role: architect-checker
target: architecture/architecture.md
target_version: 1
target_commit_sha: <commit sha>
iteration: 1
verdict: fail
created: 2026-01-01T00:00:00Z
updated: 2026-01-01T00:00:00Z
---

# Architecture Conformance Review — <Feature Title>

**Target implementation:** commit `<sha>`
**Architecture version:** `<n>`
**Operational mode:** `hitl | autonomous`
**Verdict:** `CONFORMANCE: PASS | FAIL`

## 1. Block & Contract Conformance
| Block / Contract | Expected behavior (architecture) | Implemented at | Status (conform / deviate / n/a) | Evidence (file:line / test) | ADR/DEC for deviation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| BLK-001 / CON-001 | | | | | |

## 2. Runtime Flow Conformance
| Flow (UF/FR) | Diagram reference | Observed behavior / test | Status | Evidence |
| :--- | :--- | :--- | :--- | :--- |
| | | | | |

## 3. Data Model, NFR Mechanisms, Security Baseline, Rollout
| Area | Expected | Actual | Status | Evidence / DEC |
| :--- | :--- | :--- | :--- | :--- |
| Data model / migrations | | | | |
| NFR mechanisms | | | | |
| Security baseline controls | | | | |
| Rollout / rollback | | | | |

## 4. Findings
### F1 [blocking] ACONF-01 — <title>
- **Where:** <file / block>
- **Finding:** <...>
- **Required action:** <...>

## 5. Required Changes (blocking only)
1. <action>

## 6. Universal Checks
| Criterion | Result | Evidence |
| :--- | :--- | :--- |
| UNIV-01 Constitution conformance | | |
| UNIV-02 Decision recording | | |
| UNIV-03 Evidence-or-fail | | |
| UNIV-04 Lane compliance | | |
| UNIV-05 Version/hash binding | | |
| UNIV-07 Traceability integrity | | |
| UNIV-08 Mode compliance | | |

## 7. Summary
- Blocking findings: <n>
- Advisory findings: <n>
- Deviations without ADR/DEC: <n>
- Next step: `advance to Security` / `return to Development` / `return to Architecture`

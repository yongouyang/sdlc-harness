---
artifact: qa-spec
feature_id: FEAT-001
stage: qa
version: 1
status: draft
author_role: qa-maker
commit_sha: <commit sha>
inputs:
  - path: docs/constitution.md
    version: 1
  - path: product/prd.md
    version: 1
  - path: ux/ux-spec.md
    version: 1
  - path: architecture/architecture.md
    version: 1
  - path: development/dev-report.md
    version: 1
  - path: decisions.md
    version: 1
created: 2026-01-01T00:00:00Z
updated: 2026-01-01T00:00:00Z
---

# QA Specification & Verification Report — <Feature Title>

## 1. QA Plan
- Scope: <...>
- Environments: <...>
- Test data: <...>
- Entry / exit criteria: <...>
- Tooling / commands: <...>

## 2. Acceptance Coverage Matrix
| AC ID | Verification level | Test ID(s) | Platform | Result | Waiver (if gap) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| AC-001 | integration / e2e | TEST-101 | Web | pass | |

## 3. Integration & E2E Test Suites
### Component / Integration Tests
| Test ID | Covers contract / AC | File | Result |
| :--- | :--- | :--- | :--- |
| TEST-101 | CON-001 / AC-001 | | |

### E2E Tests
| Test ID | Covers flow / AC | Platform | File | Result |
| :--- | :--- | :--- | :--- | :--- |
| TEST-201 | UF-001 / AC-001 | | | |

## 4. Execution Evidence
| Suite | Command | Environment / build | Output summary |
| :--- | :--- | :--- | :--- |
| integration | | | |
| e2e | | | |
| regression | | | |

## 5. Defect Log
| Defect ID | Severity | Title | Linked AC | Owner | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| DEF-001 | | | | | |

## 6. Skipped / Flaky Tests
| Test | Reason | Owner | Stabilization plan |
| :--- | :--- | :--- | :--- |

## 7. Coverage Metrics
<Line/branch/feature coverage and thresholds.>

## 8. QA Verdict & Residual Risk
- Verdict: `pass | fail`
- Residual risk / accepted defects: <...>

## 9. Open Questions & Assumptions
| ID | Question/Assumption | Owner | Status |
| :--- | :--- | :--- | :--- |

## 10. Change Log
| Version | Date | Author | Change |
| :--- | :--- | :--- | :--- |
| 1 | | qa-maker | Initial QA plan and results |

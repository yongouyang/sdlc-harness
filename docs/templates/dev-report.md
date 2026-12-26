---
artifact: dev-report
feature_id: FEAT-001
stage: development
version: 1
status: draft
author_role: developer-maker
inputs:
  - path: architecture/architecture.md
    version: 1
created: 2026-01-01T00:00:00Z
updated: 2026-01-01T00:00:00Z
---

# Development Report — <Feature Title>

## 1. Summary
<What was implemented and any deviations from the architecture.>

## 2. Task Breakdown & Traceability
| Task ID | Description | Block(s) | FR / AC | Changed files | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| TASK-001 | | BLK-001 | FR-001 / AC-001 | | done |

## 3. Automated Tests
| Test ID | Level (unit/component) | Covers AC | File | Result |
| :--- | :--- | :--- | :--- | :--- |
| TEST-001 | | AC-001 | | pass |

## 4. Deterministic Verification Evidence
| Check | Command | Result | Notes |
| :--- | :--- | :--- | :--- |
| lint | | | |
| typecheck | | | |
| unit/component tests | | | |
| build | | | |

## 5. Deviations from Architecture
| ADR / Deviation | Rationale | Approved by |
| :--- | :--- | :--- |

## 6. Error Handling & Observability
<How failures are handled; logs/metrics/traces added.>

## 7. Security Controls Implemented
<Input validation, server-side authorization, secret handling, dependency changes.>

## 8. Open Questions & Assumptions
| ID | Question/Assumption | Owner | Status |
| :--- | :--- | :--- | :--- |

## 9. Change Log
| Version | Date | Author | Change |
| :--- | :--- | :--- | :--- |
| 1 | | developer-maker | Initial implementation |

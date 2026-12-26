---
artifact: dev-report
feature_id: FEAT-001
stage: development
version: 1
status: draft
author_role: developer-maker
commit_sha: <commit sha>
inputs:
  - path: docs/constitution.md
    version: 1
  - path: architecture/architecture.md
    version: 1
  - path: decisions.md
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

## 4. Test-First Evidence (RED → GREEN)
| Test ID | Covers AC | RED command / assertion output (before implementation) | GREEN command / output (after implementation) |
| :--- | :--- | :--- | :--- |
| TEST-001 | AC-001 | | |

> Tests that only failed on parse/import/compile errors do not count as RED evidence.

## 5. Deterministic Verification Evidence
| Check | Command | Result | Notes |
| :--- | :--- | :--- | :--- |
| lint | | | |
| typecheck | | | |
| unit/component tests | | | |
| build | | | |

## 6. Deviations from Architecture
| ADR / DEC | Rationale | Risk class | Approved by |
| :--- | :--- | :---: | :--- |
| | | | |

## 7. Error Handling & Observability
<How failures are handled; logs/metrics/traces added.>

## 8. Security Controls Implemented
<Input validation, server-side authorization, secret handling, dependency changes.>

## 9. Lane Compliance
<Changed paths list; confirm no edits outside role lane.>

## 10. Decisions Made
| DEC ID | Class | Decision | Status (pending_review / accepted) |
| :--- | :---: | :--- | :--- |
| | | | |

## 11. Open Questions & Assumptions
| ID | Question/Assumption | Owner | Status |
| :--- | :--- | :--- | :--- |

## 12. Change Log
| Version | Date | Author | Change |
| :--- | :--- | :--- | :--- |
| 1 | | developer-maker | Initial implementation |

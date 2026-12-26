---
artifact: handoff
feature_id: FEAT-001
stage: delivery
version: 1
status: draft
author_role: engineering-delivery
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
  - path: qa/qa-spec.md
    version: 1
  - path: architecture/reviews/conformance-review-01.md
    version: 1
  - path: security/security-report.md
    version: 1
  - path: decisions.md
    version: 1
created: 2026-01-01T00:00:00Z
updated: 2026-01-01T00:00:00Z
---

# Delivery Handoff — <Feature Title>

**Operational mode:** `hitl | autonomous`
**Commit SHA:** `<sha>`

## 1. Summary
<What was delivered and the accepted stage versions.>

## 2. Human Gates
| Gate | Status | Reviewer | Date | Notes |
| :--- | :--- | :--- | :--- | :--- |
| G1 — Design approval | | | | |
| G2 — Release approval | | | | |

## 3. Accepted Artifacts
| Stage | Artifact | Version | SHA-256 | Verdict | Review |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Product | product/prd.md | | | | |
| UX | ux/ux-spec.md | | | | |
| Architecture | architecture/architecture.md | | | | |
| Development | development/dev-report.md | | | | |
| QA | qa/qa-spec.md | | | | |
| Conformance | architecture/reviews/conformance-review-01.md | | | CONFORMANCE: PASS | |
| Security | security/security-report.md | | | | |

## 4. Verification Evidence
| Check | Command | Result |
| :--- | :--- | :--- |
| lint | | |
| typecheck | | |
| unit/component tests | | |
| integration tests | | |
| e2e tests | | |
| build | | |
| security scans (SAST/SCA/secrets) | | |

## 5. Traceability Summary
| FR / AC | UX | Block / Contract | Tasks | Tests | QA | Conformance | Security |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |

## 6. Decisions Pending Human Review / Overrides
| DEC ID | Class | Stage | Decision | Status | Reviewer action |
| :--- | :---: | :--- | :--- | :--- | :--- |
| | | | | | |

## 7. Known Debts / Waived Advisory Findings
<list with rationale>

## 8. Open Items / Follow-ups
| Item | Owner | Due |
| :--- | :--- | :--- |

## 9. Change Log
| Version | Date | Author | Change |
| :--- | :--- | :--- | :--- |
| 1 | | engineering-delivery | Initial handoff |

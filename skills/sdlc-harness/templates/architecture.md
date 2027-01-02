---
artifact: architecture
feature_id: FEAT-001
stage: architecture
version: 1
status: draft
author_role: architect-maker
inputs:
  - path: docs/constitution.md
    version: 1
  - path: product/prd.md
    version: 1
  - path: ux/ux-spec.md
    version: 1
created: 2026-01-01T00:00:00Z
updated: 2026-01-01T00:00:00Z
---

# Architecture Specification — <Feature Title>

## 1. Upstream Verification (PRD & UX)
| Upstream artifact | Version | Reviewed | Findings (`blocking` / `advisory`) | Returned to |
| :--- | :--- | :--- | :--- | :--- |
| product/prd.md | 1 | | | |
| ux/ux-spec.md | 1 | | | |

**Feasibility verdict:** `feasible | feasible-with-constraints | blocked`
**Blocking upstream gaps:** <list or none>

## 2. System Context & Boundaries
<Actors, external systems, trust boundaries, in/out of scope.>

```mermaid
flowchart LR
  User --> System
```

## 3. Architecture & Flow Diagrams
### 3.1 Container / Component Diagram
```mermaid
flowchart TB
  BLK_001["BLK-001 <name>"] --> BLK_002["BLK-002 <name>"]
```

### 3.2 Runtime Flow Diagrams
#### Flow for FR-001 / UF-001
```mermaid
sequenceDiagram
  participant U as User
  participant A as BLK-001
  U->>A: request
  A-->>U: response
```

## 4. Building Blocks
| Block ID | Responsibility | Owned data | Interfaces / contracts | Dependencies |
| :--- | :--- | :--- | :--- | :--- |
| BLK-001 | | | CON-001 | |

## 5. Contracts
### CON-001 — <Name>
**Type:** API / Event / Schema / Function
**Owner block:** BLK-001
**Request / Input:** <schema or types>
**Response / Output:** <schema or types>
**Errors:** <codes, shapes, behavior>
**Auth / authorization:** <...>
**Versioning:** <...>

## 6. Data Model
<Entities, relationships, storage, migrations, retention, ownership.>

## 7. Technology Choices & ADRs
| ADR | Decision | Alternatives considered | Rationale / trade-offs |
| :--- | :--- | :--- | :--- |
| ADR-001 | | | |

## 8. NFR Mapping
| NFR | Architectural mechanism | Verification |
| :--- | :--- | :--- |
| NFR-001 | | |

## 9. Security Baseline & Threat Model Seed
- Authn/authz model: <...>
- Data classification: <...>
- Secrets handling: <...>
- Trust boundaries: <...>
- Initial threats: `THR-001` <...>

## 10. Verification Strategy
| Block / Contract | Test levels (unit/component/integration/e2e) | Pre-agreed test seams (interface/seam + DEC/ADR) | Tooling | Deterministic command |
| :--- | :--- | :--- | :--- | :--- |
| BLK-001 | | | | |

## 11. Traceability Matrix
| FR / AC | UX element | Block(s) | Contract(s) |
| :--- | :--- | :--- | :--- |
| FR-001 | SCR-001 | BLK-001 | CON-001 |

## 12. Rollout, Migration & Rollback
<Feature flags, backfill, deploy steps, rollback.>

## 13. Capacity / Cost / Documentation Impacts
<...>

## 14. Open Questions & Assumptions
| ID | Question/Assumption | Owner | Status |
| :--- | :--- | :--- | :--- |

## 15. Change Log
| Version | Date | Author | Change |
| :--- | :--- | :--- | :--- |
| 1 | | architect-maker | Initial draft |

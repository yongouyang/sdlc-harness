---
artifact: ux-spec
feature_id: FEAT-001
stage: ux
version: 1
status: draft
author_role: ux-maker
inputs:
  - path: docs/constitution.md
    version: 1
  - path: product/prd.md
    version: 1
created: 2026-01-01T00:00:00Z
updated: 2026-01-01T00:00:00Z
---

# UX Specification — <Feature Title>

## 1. UX Goals & Principles
<Key UX goals aligned to the PRD and target platforms (web/mobile).>

## 2. Information Architecture
<Sitemap / navigation impact / entry points.>

## 3. User Flows
### UF-001 — <Flow Name>
**Platforms:** Web / Mobile / Both
**Entry points:** <...>
**Linked requirements:** FR-001, AC-001
**Steps:**
1. <...>
**Decision points / branches:** <...>
**Exit points:** <...>
**Back/cancel behavior:** <...>

## 4. Screen Specifications
### SCR-001 — <Screen Name>
**Platforms:** <...>
**Linked flows / requirements:** UF-001, FR-001
**Design reference:** <stable link or path>

**Layout & components:** <CMP-001, spacing, responsive behavior>

**States:**
| State | Behavior / appearance | Copy |
| :--- | :--- | :--- |
| Default | | |
| Loading | | |
| Empty | | |
| Error | | |
| Success | | |
| Disabled / read-only | | |

**Interactions:** <triggers, transitions, validation timing>

**Microcopy:** <labels, errors, confirmations, destructive-action copy>

## 5. Components & Design Tokens
| Component | Reused/New | Tokens / specs |
| :--- | :--- | :--- |
| CMP-001 | | |

## 6. Responsive Behavior
| Breakpoint | Layout / behavior changes |
| :--- | :--- |

## 7. Platform Differences (Web vs Mobile)
<Interaction, navigation, permissions, hardware, conventions.>

## 8. Accessibility
- Target standard: WCAG 2.2 AA (or project standard)
- Keyboard/focus order: <...>
- Screen reader labels/announcements: <...>
- Contrast and target sizes: <...>
- Reduced motion: <...>

## 9. Analytics / Instrumentation
<Events, properties, triggers.>

## 10. Traceability Matrix
> List every `FR-###` and `AC-###` from the PRD. For backend/non-visual requirements, mark `<no direct UI surface / supporting contract>` and explain in Notes.

| FR / AC | Flow(s) | Screen(s) | Notes |
| :--- | :--- | :--- | :--- |
| FR-001 | | | |

## 11. Open Questions & Assumptions
| ID | Question/Assumption | Owner | Status |
| :--- | :--- | :--- | :--- |

## 12. Change Log
| Version | Date | Author | Change |
| :--- | :--- | :--- | :--- |
| 1 | | ux-maker | Initial draft |

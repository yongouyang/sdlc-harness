---
artifact: constitution
feature_id: project
stage: cross-stage
version: 1
status: approved
author_role: project-owner
created: 2026-01-01T00:00:00Z
updated: 2026-01-01T00:00:00Z
---

# Project Constitution

> Standing principles that every SDLC Harness stage and checker is evaluated against.
> Amendments require human approval, a version bump, and invalidate prior PASS verifications.

## 1. Engineering Principles
- <e.g., Tests are written first and must fail on an assertion before implementation.>
- <e.g., Prefer simple solutions; no new dependencies without a recorded DEC/ADR.>
- <e.g., All public APIs require contract schemas and backward-compatibility review.>

## 2. Stack & Architecture Constraints
- Languages / frameworks / versions: <...>
- Approved data stores: <...>
- Forbidden patterns / technologies: <...>

## 3. Commands (project adapter)
| Action | Command |
| :--- | :--- |
| setup | |
| lint | |
| typecheck | |
| unit/component tests | |
| integration tests | |
| e2e tests | |
| build | |
| security scans | |

## 4. Standards & Conventions
- Code style / formatting: <...>
- Error handling: <...>
- Observability: <...>
- Accessibility: <...>
- Documentation: <...>

## 5. Definition of Ready / Done
- **Ready:** <...>
- **Done:** <...>

## 6. Decision Pre-Authorization (Autonomous mode only)
Only list class-H actions explicitly pre-authorized for agents, with scope and limits.

| Action | Scope / limits | Approved by | Date |
| :--- | :--- | :--- | :--- |
| <none by default> | | | |

## 7. Amendment Log
| Version | Date | Author | Change |
| :--- | :--- | :--- | :--- |
| 1 | | | Initial constitution |

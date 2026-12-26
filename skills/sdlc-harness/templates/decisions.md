---
artifact: decisions
feature_id: FEAT-001
stage: cross-stage
version: 1
status: draft
author_role: workflow
created: 2026-01-01T00:00:00Z
updated: 2026-01-01T00:00:00Z
---

# Decision Register — <Feature Title>

**Operational mode:** `hitl | autonomous`

## How to use this register

- Record every consequential decision or assumption as `DEC-###`.
- **Risk class:**
  - `L` — low impact, reversible, derivable from accepted artifacts/constitution.
  - `M` — consequential: scope interpretation, design approach, UX behavior, architecture option, priority, test strategy.
  - `H` — high impact / irreversible: production deploy, destructive ops, spend, legal/compliance/privacy risk, security exception, breaking public API, data deletion, constitution change.
- **Mode rules:**
  - `hitl`: class M and H require human approval before dependent work proceeds.
  - `autonomous`: agents may decide class L and M; class M stays `pending_review` until human review. Class H requires human approval unless pre-authorized in `constitution.md`.
- Statuses: `pending_review | accepted | overridden | superseded`.
- Overrides re-open affected stages and invalidate prior PASS hashes.

## Decision log

| ID | Stage | Class | Decision / question | Options considered | Decision | Rationale & evidence | Reversibility | Decided by | Status | Human review |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| DEC-001 | architecture | M | <question> | <A / B / C> | <chosen> | <why + links> | reversible | architect-maker (autonomous) | pending_review | |
| DEC-002 | product | H | <question> | <A / B> | <chosen> | <why + links> | irreversible | human: <name> | accepted | approved <date> |

## Human review annotations

| Date | Reviewer | Decision ID | Action (accept / override / reopen) | Notes |
| :--- | :--- | :--- | :--- | :--- |
| | | | | |

## Deferred / open decisions

| Decision ID | Question | Owner | Due | Blocking? |
| :--- | :--- | :--- | :--- | :---: |
| | | | | |

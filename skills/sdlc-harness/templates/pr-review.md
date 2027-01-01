---
artifact: pr-review
feature_id: FEAT-001
stage: prReview
version: 1
status: draft
author_role: pr-reviewer-maker
base_commit_sha: <base sha>
head_commit_sha: <head sha>
worktree: <absolute path to isolated worktree>
pr_url: <PR URL or n/a>
feedback_posted: false
risk_rating: low   # low | medium | high
verdict: human_review_required   # approved | changes_requested | human_review_required | blocked
human_review_required: true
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

# Pull Request Review — <Feature Title / PR #>

**Base commit:** `<sha>` · **Head commit:** `<sha>`
**Worktree reviewed:** `<path>` (separate worktree; code read-only)
**Operational mode:** `hitl | autonomous`
**Risk rating:** `Low | Medium | High`
**Verdict:** `APPROVED | CHANGES_REQUESTED | HUMAN_REVIEW_REQUIRED | BLOCKED`
**PR feedback posted:** `true | false` (links below)

## 1. PR Summary & Scope
<What the PR claims to do; linked FR/AC/BLK/CON; diff stats; files changed.>

## 2. Independent Verification (re-run on head commit)
| Check | Command | Exit code | Output summary / path | Matches CI? |
| :--- | :--- | :---: | :--- | :---: |
| build | | | | |
| lint | | | | |
| typecheck | | | | |
| unit/component tests | | | | |
| integration tests | | | | |
| e2e tests | | | | |
| security scans | | | | |

## 3. Standards Review (Standards axis)

**Fixed point reviewed:** `<base sha>..<head sha>`
**Standards sources consulted:** `docs/constitution.md`, `CODING_STANDARDS.md`, `CONTRIBUTING.md`, ADRs/`GLOSSARY.md`, repo style docs (list the ones present)
**Tooling-enforced rules excluded:** <formatters/lint rules/type checks already covered by §2 re-run output>
**Smell baseline:** fixed Fowler baseline applied where no repo standard covers the concern; baseline-derived findings labelled `judgement call`; repo standards override the baseline

| Finding | Severity | File:line | Standard / smell | Description | Required action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| PRF-001 | blocking / advisory | | | | |

**Standards axis summary:** `<n> findings (<b> blocking, <a> advisory); worst: <one-line>`

## 4. Spec Review (Spec axis)

**Spec sources consulted (priority order):** accepted `product/prd.md` (`FR-###`/`AC-###`), `architecture/architecture.md` (`BLK-###`/`CON-###`), `decisions.md`/ADRs, originating issue/spec (if available)
**Coverage checks:** missing / extra / wrong behavior
**Spec axis:** `reviewed` | `skipped — no accepted spec available (sources checked: <...>)`

| Finding | Severity | File:line | Linked ID (`FR/AC/BLK/CON/DEC`) | Spec statement | Observed | Required action |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| PRF-002 | blocking / advisory | | | | | |

**Spec axis summary:** `<n> findings (<b> blocking, <a> advisory); worst: <one-line>`

## 5. Findings

Both axes' findings listed with their axis label; never merged or reranked across axes — each axis keeps its own order and severity in its own section.

| Finding | Axis (standards / spec) | Severity | File:line | Linked FR/AC/BLK | Description | Required action | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| PRF-001 | | blocking / advisory | | | | | |

## 6. Requirement & Test Adequacy
| AC / FR | Covered by tests? | RED/GREEN evidence credible? | Gaps / notes |
| :--- | :--- | :--- | :--- |
| AC-001 | | | |

## 7. Architecture Conformance
| Block / Contract / Flow | Expected | Observed | Status (conform / deviate) | Evidence | ADR/DEC if deviate |
| :--- | :--- | :--- | :--- | :--- | :--- |
| BLK-001 / CON-001 | | | | | |

## 8. Security Review
- Authorization / IDOR checks: <...>
- Input validation / injection review: <...>
- Secrets and dependency changes: <...>
- Sensitive data handling: <...>
- Scan results summarised: <...>
- Unresolved high/critical findings: <...>

## 9. Risk Assessment
| Factor | Triggered level (Low/Medium/High) | Evidence / rationale |
| :--- | :--- | :--- |
| Complexity / size | | |
| Blast radius | | |
| Sensitive areas | | |
| Verification confidence | | |
| Reversibility | | |
| **Overall risk rating** | **Low / Medium / High** | |

**Risk rationale:** <list triggering factors; ambiguity defaults upward; any downgrade requires recorded human decision.>

## 10. Approval Decision & Human Review Package
- **Decision rule applied:** <Low + green + no blocking → APPROVED as human; Medium/High → HUMAN_REVIEW_REQUIRED; any failure/blocking → CHANGES_REQUESTED>
- **G2 outcome:** `auto_approved` (Low) / `pending human approval` (Medium/High) / `not applicable`
- **For Medium/High — areas for human focus:** <files/areas, risks, impact if wrong, rollback plan, decisions needing confirmation>
- **Required changes (blocking only):**
  1. <action>

## 11. PR Feedback Posted
| Type (summary / inline) | Location / URL | Summary |
| :--- | :--- | :--- |
| | | |

`feedback_posted: false` reason (if applicable): <no PR integration / access / etc.>

## 12. Limitations & Unresolved Items
<Anything the reviewer could not verify; environment issues; open questions.>

## 13. Change Log
| Version | Date | Author | Change |
| :--- | :--- | :--- | :--- |
| 1 | | pr-reviewer-maker | Initial PR review |

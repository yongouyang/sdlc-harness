---
artifact: review
feature_id: FEAT-001
stage: product
version: 1
status: final
author_role: po-checker
reviewer_role: po-checker
target: product/prd.md
target_version: 1
target_sha256: <sha256 of target artifact>
commit_sha: <commit sha, required for code/QA/conformance/security>
iteration: 1
verdict: needs_work
created: 2026-01-01T00:00:00Z
updated: 2026-01-01T00:00:00Z
---

# Checker Review — <Stage> — Iteration <n>

**Target:** `<path>` (version `<n>`, sha256 `<hash>`)
**Operational mode:** `hitl | autonomous`
**Verdict:** `PASS | NEEDS_WORK | BLOCKED`

## 1. Universal Checks
| Criterion | Result | Evidence |
| :--- | :--- | :--- |
| UNIV-01 Constitution conformance | pass / fail / n/a | |
| UNIV-02 Decision recording | | |
| UNIV-03 Evidence-or-fail (deterministic commands re-run) | | |
| UNIV-04 Lane compliance (enforced / audited) | | |
| UNIV-05 Version/hash binding | | |
| UNIV-07 Traceability integrity | | |
| UNIV-08 Mode compliance | | |

## 2. Gate Results
| Criterion | Result | Evidence | Note |
| :--- | :--- | :--- | :--- |
| PO-01 | pass | §1 | |

## 3. Findings
### F1 [blocking] PO-03 — <title>
- **Where:** <section / line>
- **Finding:** <what is wrong>
- **Required action:** <what the maker must change>

### F2 [advisory] PO-10 — <title>
- **Where:** <section / line>
- **Finding:** <...>
- **Suggested action:** <...>

## 4. Required Changes (blocking only)
1. <action>
2. <action>

## 5. Interrogation Interview
### Round 1
#### Q1 — <Question title>
<Question body with options.>

**Recommended answer:** <...>

**Author response:** <...>
**Resolution:** resolved / deferred (owner, date) / blocking / recorded as DEC-XXX

## 6. Deterministic Evidence (re-run by checker)
| Command | Exit code | Output summary / path |
| :--- | :--- | :--- |
| | | |

## 7. Summary
- Blocking findings: <n>
- Advisory findings: <n>
- Unresolved interview decisions: <n>
- Required changes count: <n>
- Next step: <advance / return to maker / escalate to human>

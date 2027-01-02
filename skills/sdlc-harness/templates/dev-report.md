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

> The Developer persona owns implementation, QA verification, and security verification.
> QA and Security are embedded here; there are no separate QA/Security stages.
> The PR Reviewer independently re-verifies the PR in a separate worktree.

## 1. Summary
<What was implemented and any deviations from the architecture.>

## 2. Task Breakdown & Traceability
| Task ID | Description | Block(s) | FR / AC | Blocked by | Demoable outcome | Branch / worktree | Changed files | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TASK-001 | | BLK-001 | FR-001 / AC-001 | — | | | | done |

> Slices are tracer-bullet vertical slices (see the development execution reference).
> `Blocked by` lists blocking task IDs (`—` when no blockers); `Status` is one of `ready | blocked | in_progress | done`.

**Execution metadata**

| Field | Value |
| :--- | :--- |
| Execution mode | `sequential` (default/fallback) or `parallel` (capability-gated) |
| Integration branch | `<branch>` (current branch in sequential mode) |
| Final head commit | `<commit sha>` (integration HEAD verified by Developer Checker and PR Review) |
| Capability check / fallback reason | `<subagents + worktrees available, or reason parallel was not used>` |
| Test seams (pre-agreed) | `<seam/interface + DEC/ADR or task-plan reference; or n/a>` |

| Task ID | Branch | Worktree | Worktree base | Merge commit |
| :--- | :--- | :--- | :--- | :--- |
| TASK-001 | | | | |

> In sequential mode the per-task branch/worktree/merge fields are `—`; record parallel worktree paths, bases, and merge commits per task.

## 3. Automated Tests
| Test ID | Level (unit/component/integration/e2e) | Covers AC | File | Result |
| :--- | :--- | :--- | :--- | :--- |
| TEST-001 | | AC-001 | | pass |

## 4. Test-First Evidence (RED → GREEN)
| Test ID | Covers AC | RED command / assertion output (before implementation) | GREEN command / output (after implementation) |
| :--- | :--- | :--- | :--- |
| TEST-001 | AC-001 | | |

> Tests that only failed on parse/import/compile/missing-symbol errors do not count as RED evidence.
> Prefer repo-relative evidence paths; do not commit machine-local absolute paths.
> Record per-slice evidence and the final integrated run on the recorded final head commit; note the task slice (`TASK-###`) alongside the test row.

## 5. QA Plan & Acceptance Coverage
- Scope: <...>
- Environments / test data: <...>
- Entry / exit criteria: <...>
- Tooling / commands: <...>

| AC ID | Verification level | Test ID(s) | Platform | Result | Waiver (if gap) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| AC-001 | unit / component / integration / e2e | TEST-001 | Web | pass | |

## 6. QA Execution Evidence
| Suite | Command | Environment / build | Output summary |
| :--- | :--- | :--- | :--- |
| unit/component | | | |
| integration | | | |
| e2e | | | |
| regression | | | |

## 7. Defects & Test Anomalies
| Defect ID | Severity | Title | Linked AC | Owner | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| DEF-001 | | | | | |

Skipped / flaky tests:
| Test | Reason | Owner | Stabilization plan |
| :--- | :--- | :--- | :--- |

**QA verdict:** `pass | fail` — residual risk: <...>

## 8. Deterministic Verification Evidence

> Final integrated checks run on the integration HEAD recorded in §2; the final head commit must be the commit that produced this output.

| Check | Command | Result | Notes |
| :--- | :--- | :--- | :--- |
| lint | | | |
| typecheck | | | |
| unit/component tests | | | |
| integration tests | | | |
| e2e tests | | | |
| build | | | |

## 9. Security Verification
- Threat model (`THR-###`):

| Threat ID | Threat / abuse case | Boundary / surface | Mitigation / control | Block/Contract | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| THR-001 | | | | | |

- Authn/authz checks: <...>
- Input validation / injection review: <...>
- Sensitive data & hardening: <...>

Security scans:
| Scan | Command / tool | Version / commit | Output path | Result |
| :--- | :--- | :--- | :--- | :--- |
| Secret scan | | | | |
| SCA / dependency scan | | | | |
| SAST | | | | |

Findings register:
| Vuln ID | Severity / CVSS | Title | Reproduction | Remediation | Owner | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| VUL-001 | | | | | | |

- Authorized scope statement: <environments owned/allowed; no DoS/destructive payloads>
- Security sign-off: `pass | fail` — unresolved critical/high: <...> — residual risk: <...>

## 10. Deviations from Architecture
| ADR / DEC | Rationale | Risk class | Approved by |
| :--- | :--- | :---: | :--- |
| | | | |

## 11. Error Handling & Observability
<How failures are handled; logs/metrics/traces added.>

## 12. Lane Compliance
<Changed paths list; confirm no edits outside role lane.>

## 13. Decisions Made
| DEC ID | Class | Decision | Status (pending_review / accepted) |
| :--- | :---: | :--- | :--- |
| | | | |

## 14. Open Questions & Assumptions
| ID | Question/Assumption | Owner | Status |
| :--- | :--- | :--- | :--- |

## 15. Change Log
| Version | Date | Author | Change |
| :--- | :--- | :--- | :--- |
| 1 | | developer-maker | Initial implementation, QA, and security evidence |

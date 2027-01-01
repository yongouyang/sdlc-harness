# PR Review Policy

The PR Reviewer persona independently reviews the Pull Request in a separate git worktree, provides PR feedback, assigns a Low/Medium/High risk rating, and applies the approval policy.

## 1. Independent review protocol

1. **Isolate:** identify PR base/head commits and the PR reference/URL if available. Create a separate git worktree checked out at the head commit (detached); do not use the developer's working tree. Record `worktree`, `base_commit_sha`, `head_commit_sha`. Treat code/tests/branch/history as **read-only**; never edit code/tests and never merge.
2. **Verify:** re-run the project's declared commands on the head commit in the worktree: build, lint, typecheck, unit/component tests, integration tests, e2e tests, security scans. Attach raw output and compare with CI status.
3. **Review diff — Standards axis:** inspect the full diff against the base; check scope, changed files, debug artifacts, secrets, error handling, observability, doc/type updates. Run the Standards axis per `references/two-axis-review.md`: standards sources in priority order, tooling-enforced rules excluded, Fowler smell baseline applied as judgement calls.
4. **Traceability & tests — Spec axis:** verify every claimed `FR-###`/`AC-###`/`BLK-###`/`CON-###` is covered; check test adequacy (meaningful assertions, edge/error paths, RED→GREEN evidence credibility, skipped/flaky tests). Run the Spec axis per `references/two-axis-review.md`: spec sources in priority order, missing/extra/wrong behavior, and the skip record when no spec is available.
5. **Architecture conformance:** verify implementation matches blocks/contracts/data model/NFR mechanisms/rollout; deviations require ADR/DEC. Use criteria `PR-CONF-01..07` in `rubrics.md`.
6. **Security:** review authz, input validation/encoding, secret/dependency changes, scan evidence, sensitive data handling; unresolved high/critical findings block approval.
7. **Findings:** write `PRF-###` findings with severity, file:line, axis (`standards | spec`), linked requirement/block, description, required action. Report the axes side by side under their own Standards and Spec sections with a one-line summary each; never merge or rerank findings across axes. Blocking findings go in `required_changes`.
8. **Risk rating:** rate using §2 and record rationale tied to factors.
9. **Verdict:** apply §3 approval matrix.
10. **PR feedback:** post summary + findings/inline comments to the PR via host integration when available; record links and `feedback_posted: true`. Otherwise set `feedback_posted: false` and deliver the report to the human reviewer.
11. **PR Reviewer Checker audit:** in a fresh context (separate from PR Reviewer Maker), audit worktree isolation, no code edits, evidence/SHA binding, two-axis separation, risk rating, verdict policy, feedback accuracy, and required human package; write `pr-review/reviews/pr-review-audit-<nn>.md`.

Run both axes (`references/two-axis-review.md`) before writing findings: when the host supports subagents, run Standards and Spec as fresh parallel subagents, each with only its own axis inputs and the full smell baseline pasted into the Standards prompt; otherwise run them sequentially in that order.

The worktree path must be outside the developer's workspace; cleanup is optional after review, but the recorded path must have existed and matched the SHAs during review.

## 2. Risk rating rubric

Rate each factor; **overall risk = the highest level triggered**. If factors conflict or the reviewer is uncertain, **default to the higher level**. Cite the triggering factors in the report.

| Factor | Low | Medium | High |
| :--- | :--- | :--- | :--- |
| **Complexity / size** | Small, localized change; single module/block; straightforward logic. | Moderate change across multiple files/modules; non-trivial logic. | Large or cross-cutting change; multiple blocks/services; concurrency, state-machine, or subtle logic. |
| **Blast radius** | Isolated internal behavior; no shared surface affected. | Shared/internal module, feature-flagged behavior, internal API/schema change. | Public API/contract breaking change, auth/security, payments/PII, data migration or deletion, infra/deploy/IAM, cross-system impact. |
| **Sensitive areas** | None. | Performance-sensitive path, new non-critical dependency, accessibility-critical UI, non-breaking schema change. | Authn/authz, secrets, PII/payments, destructive migration, new critical dependency, supply-chain/IAM/infra. |
| **Verification confidence** | Full test coverage of changed behavior incl. edge/error paths; all checks green; credible RED/GREEN evidence. | Solid unit/integration coverage; some E2E gaps; all required checks green. | Weak/missing tests, E2E gaps, unverifiable behavior, or unresolved findings. |
| **Reversibility** | Trivially revertible. | Feature flag or documented rollback plan. | Irreversible migration/data deletion; hard or costly rollback. |

**Low-risk eligibility (all must hold):**
- No Medium or High trigger in any factor.
- All required CI checks, build, lint, typecheck, unit/component/integration/e2e tests pass on the head commit.
- No blocking findings; no unresolved high/critical security findings.
- No unapproved architecture drift.

Any Medium trigger with no High trigger → **Medium**. Any High trigger → **High**. A human may downgrade only with a recorded decision; downgrades invalidate prior approval and require re-review.

## 3. Approval matrix

| Risk | Verdict when all checks pass and no blocking findings | Verdict when checks fail or blocking findings exist | Required PR feedback | G2 / merge approval |
| :--- | :--- | :--- | :--- | :--- |
| **Low** | `APPROVED` | `CHANGES_REQUESTED` | Summary review + findings; inline comments optional. | PR Reviewer approval counts as human approval; G2 `auto_approved`; merge may proceed. |
| **Medium** | `HUMAN_REVIEW_REQUIRED` | `CHANGES_REQUESTED` | Additional PR feedback: summary + considerations/risks + findings. | **Some human review required:** targeted review of flagged areas/files + explicit human approval; G2 `approved`. |
| **High** | `HUMAN_REVIEW_REQUIRED` | `CHANGES_REQUESTED` | Detailed PR feedback: inline comments + summary covering impact, design, tests, security, migration/rollback, risks. | **Human review required** to assess impact and quality + explicit human approval; G2 `approved`. |

Rules:
- `CHANGES_REQUESTED` returns the PR to Development with `required_changes`; a new commit invalidates prior review and requires re-review (`prReviewToDev` budget applies).
- The PR Reviewer never merges and never edits code/tests. For Low risk it records approval as the human per policy.
- `BLOCKED` means the reviewer cannot verify (missing access, environment failure, unresolved class-H decision) or budget exhausted.
- Human override of risk rating or approval is recorded as a gate/decision record and invalidates prior approval.
- Any check failure or blocking finding → `CHANGES_REQUESTED` regardless of risk level.

## 4. Human review package for Medium/High

The PR review report must provide:
- risk rating and triggering factors;
- findings/feedback summary and inline comment links;
- files/areas requiring human focus;
- impact if the change is wrong, and rollback plan;
- unresolved questions/decisions requiring confirmation;
- verification evidence and commit SHA.

## 5. PR review report required sections

Use `templates/pr-review.md`:
frontmatter with `base_commit_sha`, `head_commit_sha`, `worktree`, `pr_url`, `feedback_posted`, `risk_rating`, `verdict`, `human_review_required`; sections for summary/scope, independent verification, standards review (Standards axis), spec review (Spec axis), findings, requirement/test adequacy, architecture conformance, security review, risk assessment, approval decision/human package, feedback posted, limitations, change log. The Standards and Spec sections follow `references/two-axis-review.md`: reported side by side, never merged or reranked across axes, each ending with a one-line axis summary (counts + worst issue; the Spec section records the skip when no spec is available).


## 6. PR integration helper

Optional deterministic helper: `scripts/pr_integration.py` (uses `gh` for GitHub or `glab` for GitLab when installed/authenticated; standard library only).

```bash
python3 scripts/pr_integration.py info --pr <PR number/URL> [--repo owner/repo] [--provider auto|github|gitlab]
python3 scripts/pr_integration.py status --pr <PR number/URL>
python3 scripts/pr_integration.py diff --pr <PR number/URL> --out pr.diff
python3 scripts/pr_integration.py post --pr <PR number/URL> --event comment|approve|request-changes --body-file review.md
```

Use `info` to obtain `baseSha`, `headSha`, `url`, and `ciStatus` before creating the review worktree (still verify commits yourself). Use `diff` to inspect the PR diff. Use `post` to publish the summary/inline feedback and (for Low-risk approvals only) the approval review; record the returned URL/status in `feedback_posted` and the report.

If the helper returns `posted: false` or no PR integration is configured, set `feedback_posted: false`, deliver the structured report to the human reviewer, and never claim feedback was posted. The helper never merges and never edits code.

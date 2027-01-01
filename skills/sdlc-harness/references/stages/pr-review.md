# Stage: PR Review (`prReview`)

**Maker:** PR Reviewer Maker · **Checker:** PR Reviewer Checker
**Artifacts:** `pr-review/pr-review.md` (template `templates/pr-review.md`), `pr-review/reviews/pr-review-audit-<nn>.md`, PR feedback (when integration available)

The PR Reviewer is **independent** of the Developer. It works only in a separate git worktree, re-verifies the PR, gives feedback, rates risk, and applies the approval policy.

## Inputs
- Accepted `product/prd.md`, `ux/ux-spec.md` (if not skipped), `architecture/architecture.md`, `development/dev-report.md` (versions/hashes)
- `docs/constitution.md`, `decisions.md`
- PR metadata: base/head commit SHAs, PR URL/number (if available), branch/diff

## Maker procedure (PR Reviewer Maker)
1. Lane: read-only on code/tests/branch/history; write only `pr-review/pr-review.md`, `decisions.md` annotations, and PR comments via integration. Never edit code/tests and never merge.
2. **PR metadata (optional helper):** if a PR integration is available, run `python3 scripts/pr_integration.py info --pr <ref>` to fetch `baseSha`, `headSha`, `url`, `ciStatus`, and `diff` for a local diff file; verify the commits and record them. If unavailable, note `feedback_posted: false`.
3. **Isolate:** create a separate git worktree checked out at the PR head commit (detached); record `worktree` path, `base_commit_sha`, `head_commit_sha`. Do not review in the developer's working tree. Example:

```bash
git fetch origin <base> <head>
git worktree add --detach /tmp/pr-review-<feature-id>-<head-short> <head>
cd /tmp/pr-review-<feature-id>-<head-short>
git status   # confirm clean and read-only intent
```

4. **Independent re-verification:** run project commands from `constitution.md` (build, lint, typecheck, unit/component/integration/e2e tests, security scans) on the head commit in the worktree. Attach raw output and compare with CI status. If any check fails or evidence is missing → likely `CHANGES_REQUESTED` (or `BLOCKED` if environment cannot verify).
5. **Diff & scope review:** inspect full diff against base; verify changed files match PR/task scope; check for debug leftovers/secrets/unrelated edits; file:line findings.
6. **Requirements & tests:** verify claimed `FR/AC/BLK/CON` coverage; check test quality/assertions/edge-error paths and credibility of RED/GREEN evidence; check skipped/flaky tests.
7. **Architecture conformance:** apply `PR-CONF-01..PR-CONF-07` in `references/rubrics.md`; deviations require ADR/DEC.
8. **Security review:** authz/IDOR, input validation/encoding, secrets/dependencies, scan evidence, sensitive data; unresolved high/critical findings block approval.
9. **Findings:** write `PRF-###` entries with severity (blocking/advisory), file:line, linked IDs, description, required action. Add blocking findings to `required_changes`.
10. **Risk rating:** rate each factor in `references/pr-review-policy.md` (complexity/size, blast radius, sensitive areas, verification confidence, reversibility). Overall = highest triggered; ambiguity defaults upward; cite triggering factors; Low requires no Medium/High trigger.
11. **Verdict** per approval matrix:
    - `APPROVED` only when risk **Low**, all required CI/build/lint/typecheck/tests pass, no blocking findings, no unapproved architecture drift; acts as human approval → G2 `auto_approved`.
    - `HUMAN_REVIEW_REQUIRED` when risk **Medium/High** and no blocking findings/failing checks; provide required feedback + human review package (Medium: targeted review of flagged areas; High: detailed impact/quality review).
    - `CHANGES_REQUESTED` when any check fails or blocking findings exist (any risk) → return to Development with `required_changes`.
    - `BLOCKED` when reviewer cannot verify, environment fails, class-H decision open, or budget exhausted.
12. **PR feedback:** use `python3 scripts/pr_integration.py post --pr <ref> --event ... --body-file <file>` when PR integration is available (or host `gh`/API/MCP), record returned links/status; else set `feedback_posted: false` and deliver the report to the human reviewer.
13. Write `pr-review/pr-review.md` per `templates/pr-review.md`; compute its hash; update `state.json` `prReview` fields (`riskRating`, `baseCommitSha`, `headCommitSha`, `worktree`, `prUrl`, `feedbackPosted`, `humanReviewRequired`, `verdict`, `lastReview`, history). Increment `maxReviewRound` on re-review.

## Checker procedure (PR Reviewer Checker)
1. Fresh context; lane only `pr-review/reviews/*`.
2. Audit the PR review report against universal criteria, PR-01..PR-12, and PR-CONF-01..PR-CONF-07:
   - worktree isolation existed and matched base/head SHAs; reviewer made no code/test/branch edits;
   - independent commands re-run and raw output attached for current head;
   - findings accurate, specific, file:line grounded, and linked to IDs;
   - RED/GREEN/test adequacy checked;
   - architecture conformance and security reviewed;
   - risk rating correctly applies factor rubric (highest trigger, ambiguity upward, Low eligibility strict);
   - verdict matches approval matrix; human review package complete for Medium/High;
   - PR feedback links accurate or `feedback_posted: false` justified.
3. Write `pr-review/reviews/pr-review-audit-<nn>.md` using `templates/review-report.md` (stage `prReview`, target `pr-review/pr-review.md`); verdict `PASS | NEEDS_WORK | BLOCKED`.
4. Update `state.json`; if audit `NEEDS_WORK`, return to PR Reviewer Maker (increment `makerChecker` loop budget). If `PASS`:
   - Low risk + `APPROVED`: set `prReview.status: accepted`; set G2 `auto_approved` with `riskRating: low`, `approvalMode: auto_approved`; advance to `delivery`.
   - Medium/High + `HUMAN_REVIEW_REQUIRED`: set G2 `pending`/human-review-required; present Decision Review Package; wait for human approval → record `humanGates.G2` (`approved | changes_requested | rejected`); if approved advance to `delivery`; if changes requested return to Development (or upstream) and re-review.
   - `CHANGES_REQUESTED`: return to Development with `required_changes`; increment `prReviewToDev` (or `prReviewToUpstream` for upstream defects); update state history; new commit invalidates prior review/approval and requires fresh PR Review.
5. Human override of risk rating/approval: record `DEC`/gate update, invalidate prior approval, re-open as needed.

## Exit criteria
- Audit `PASS` bound to current PR head SHA and PR review hash.
- `APPROVED` (Low, G2 auto) or G2 human approval recorded (Medium/High).
- `prReview` accepted; `currentStage` advances to `delivery`.

## Key rubric criteria
PR-01..PR-12, PR-CONF-01..PR-CONF-07, risk rubric and approval matrix in `references/pr-review-policy.md`, plus UNIV-01..UNIV-08.

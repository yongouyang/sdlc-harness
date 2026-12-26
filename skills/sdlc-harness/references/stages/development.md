# Stage: Development (`development`)

**Maker:** Developer Maker · **Checker:** Developer Checker
**Artifacts:** `development/dev-report.md` (template `templates/dev-report.md`), implementation diff, all automated tests, QA & security evidence; reviews in `development/reviews/dev-review-<nn>.md`

The Developer persona owns **implementation + QA verification + security verification**. There are no separate QA or Security stages. The PR Reviewer will independently re-verify in a separate worktree.

## Inputs
- Accepted `product/prd.md`, `ux/ux-spec.md` (when not skipped), `architecture/architecture.md` (versions/hashes)
- `docs/constitution.md` (commands, standards, pre-authorized actions), `decisions.md`
- Repository state / target branch / issue context

## Maker procedure (Developer Maker)
1. Lane: write implementation files, all test files, `development/dev-report.md`, `decisions.md`. Do not edit accepted PRD/UX/architecture artifacts.
2. Read architecture blocks/contracts/ADRs, verification strategy, UX spec, and PRD acceptance criteria. Plan tasks `TASK-###` mapped to `BLK/CON/FR/AC`; record consequential deviations as ADR/DEC.
3. **Implement** in small, reviewable commits. Apply error handling, observability, and security controls per architecture (server-side authz, input validation, no secrets in code).
4. **Automated tests (QA):** write unit/component + integration/e2e tests for every `AC-###` and edge/error/permission path (`TEST-###`).
   - **Test-first evidence:** run new/changed acceptance tests before implementing behavior; capture RED output showing an assertion failure (not parse/import/compile error); implement; capture GREEN output. Record in dev-report §4.
   - Build QA plan, acceptance coverage matrix (`AC → test → platform → result → waiver`), execution evidence, defect log `DEF-###` with severity/owner, skipped/flaky test rationale, residual risk + QA verdict.
5. **Security verification:** update threat model `THR-###` (assets, trust boundaries, attack surface, mitigations/accepted risk); verify authn/authz + IDOR/privilege escalation with tests; input validation/output encoding against injection classes; run secret scan, SCA/dependency scan, SAST on the current commit; handle sensitive data (classification, encryption, PII redaction, retention); platform hardening per spec; log findings `VUL-###` with severity/CVSS, reproduction, remediation, owner/status; state authorized scope (owned environments only; no DoS/destructive payloads without explicit approval); security sign-off + residual risk.
6. Run deterministic checks from `constitution.md`: lint, typecheck, unit/component/integration/e2e tests, build, security scans. Attach raw outputs with commands and exit codes; never fabricate.
7. Record `commit_sha`, changed files, tasks, deviations, decisions (`DEC`), open questions in `development/dev-report.md` (all sections incl. QA + security). Compute SHA-256 of dev-report; update `state.json` (`development.status: in_review`, version/hash/commitSha/history).

## Checker procedure (Developer Checker)
1. Fresh context; lane only `development/reviews/*`.
2. Verify target version/hash/commit SHA and lane compliance.
3. Gate review:
   - Universal criteria;
   - Implementation & test rubric DEV-01..DEV-13;
   - QA rubric DEV-QA-01..DEV-QA-08;
   - Security rubric DEV-SEC-01..DEV-SEC-10.
   Re-run deterministic commands yourself and attach your own raw output (lint, typecheck, all test levels, build, security scans). Do not rely solely on maker logs.
4. Check RED/GREEN evidence quality, coverage matrix completeness, defect/vulnerability triage, authorized scope, architecture conformance, traceability, decisions, and doc/type updates.
5. Interrogation focus: missing task/test/evidence; assertion RED vs parse failure; coverage gaps/happy-only tests; architectural deviation without ADR/DEC; environment/build mismatch; flaky tests; defects without regression tests; authorization/IDOR; untrusted input/validation; secrets/dependencies; sensitive data; residual risks; current-commit evidence.
6. Write `development/reviews/dev-review-<nn>.md` from `templates/review-report.md` with findings, `required_changes`, verdict `PASS | NEEDS_WORK | BLOCKED`.
7. Update state/history; increment `makerChecker` on NEEDS_WORK. Only blocking findings + `required_changes` return to maker. On PASS: `development` accepted; advance `currentStage` to `prReview`; prepare PR/commit info for PR Reviewer.

## Exit criteria
- Verdict `PASS` bound to current dev-report hash + commit SHA; all blocking findings resolved.
- Implementation, tests, QA evidence, security evidence, and traceability complete.
- `currentStage` advances to `prReview`.

## Key rubric criteria
DEV-01..DEV-13, DEV-QA-01..DEV-QA-08, DEV-SEC-01..DEV-SEC-10 + UNIV-01..UNIV-08 (all in `references/rubrics.md`).

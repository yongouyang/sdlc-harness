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
2. Read architecture blocks/contracts/ADRs, verification strategy, UX spec, and PRD acceptance criteria. **Build the task graph before implementation** per `references/development-execution.md`: tracer-bullet vertical slices `TASK-###` mapped to `BLK/CON/FR/AC`, each demoable/verifiable on its own and sized to fit one fresh context window, with declared blocking edges (`Blocked by`) and blocks (architecture blocks/contracts). Work the ready frontier blockers-first; prefactoring ("make the change easy, then make the easy change") goes first; wide refactors use expand-contract (expand beside old → blast-radius migrate batches each keeping green → contract/delete old; when batches cannot stay green alone, share an integration branch and end with an integrate-and-verify ticket). Record consequential deviations as ADR/DEC.
3. **Choose execution mode** and record it in dev-report §2: sequential is the default and the fallback when the host lacks fresh subagents/worktrees; optional parallel mode is capability-gated. In parallel mode each ready frontier task gets a fresh implementer subagent in its own git worktree/branch based on the integration branch; the implementer confirms its worktree base, drives RED→GREEN test-first per slice, captures RED/GREEN evidence and changed files, and merges the integration branch tip into its branch before reporting done. A merger subagent or the Developer Maker integrates each completed task into the integration branch, records the merge commit, updates the frontier, and starts newly unblocked tasks.
4. **Implement** the ready frontier blockers-first per `references/development-execution.md` in small, reviewable commits/slices. Apply error handling, observability, and security controls per architecture (server-side authz, input validation, no secrets in code).
5. **Automated tests (QA):** write unit/component + integration/e2e tests for every `AC-###` and edge/error/permission path (`TEST-###`).
   - **Test-first evidence:** run new/changed acceptance tests at a pre-agreed seam before implementing behavior per slice; capture RED output showing an assertion failure on behavior (not parse/import/compile/missing-symbol error); implement; capture GREEN output. Apply DEV-12/DEV-14/DEV-16..DEV-20 (seams, behavior-focused tests, non-tautological assertions, mock fidelity, isolated refactoring) and record per-slice and final integrated evidence in dev-report §4.
   - Build QA plan, acceptance coverage matrix (`AC → test → platform → result → waiver`), execution evidence, defect log `DEF-###` with severity/owner, skipped/flaky test rationale, residual risk + QA verdict.
6. **Security verification:** update threat model `THR-###` (assets, trust boundaries, attack surface, mitigations/accepted risk); verify authn/authz + IDOR/privilege escalation with tests; input validation/output encoding against injection classes; run secret scan, SCA/dependency scan, SAST on the current commit; handle sensitive data (classification, encryption, PII redaction, retention); platform hardening per spec; log findings `VUL-###` with severity/CVSS, reproduction, remediation, owner/status; state authorized scope (owned environments only; no DoS/destructive payloads without explicit approval); security sign-off + residual risk.
7. Run deterministic checks from `constitution.md`: lint, typecheck, unit/component/integration/e2e tests, build, security scans. Attach raw outputs with commands and exit codes; never fabricate. When all tasks are `done`, run the **final integrated deterministic checks on the integration HEAD** and record the final head commit that passed them.
8. Record `commit_sha` (final integration HEAD), changed files, tasks, execution metadata (execution mode, integration branch, per-task branch/worktree, merge commits, final head commit; sequential fallback reason when parallel is unavailable), per-slice/final RED→GREEN evidence, deviations, decisions (`DEC`), open questions in `development/dev-report.md` (all sections incl. QA + security). Compute SHA-256 of dev-report; update `state.json` (`development.status: in_review`, version/hash/commitSha/history).

## Checker procedure (Developer Checker)
1. Fresh context; lane only `development/reviews/*`.
2. Verify target version/hash/commit SHA and lane compliance.
3. Gate review:
   - Universal criteria;
   - Implementation & test rubric DEV-01..DEV-20 (DEV-16..DEV-20: pre-agreed seams, implementation-decoupled tests, non-tautological assertions, mock fidelity/no drift, refactoring isolated/owned by review);
   - QA rubric DEV-QA-01..DEV-QA-08;
   - Security rubric DEV-SEC-01..DEV-SEC-10.
   Re-run deterministic commands yourself and attach your own raw output (lint, typecheck, all test levels, build, security scans) on the recorded final head commit. Do not rely solely on maker logs.
4. Check task graph slicing and execution records (DEV-14/DEV-15), TDD anti-pattern and test-seam quality against DEV-12/DEV-16..DEV-20, per-slice and final RED/GREEN evidence, coverage matrix completeness, defect/vulnerability triage, authorized scope, architecture conformance, traceability, decisions, and doc/type updates.
5. Interrogation focus: missing task/test/evidence; horizontal/oversized slices, cyclic/inconsistent blocking edges, prefactor ordering, expand-contract greenness, sequential fallback justification, worktree base/merge-conflict handling, stale final head; RED assertion vs parse/import/compile/missing-symbol failure; pre-agreed seams vs unplanned hooks; implementation-coupled or tautological tests; mock drift; refactoring bundled into behavior changes (DEV-16..DEV-20); coverage gaps/happy-only tests; architectural deviation without ADR/DEC; environment/build mismatch; flaky tests; defects without regression tests; authorization/IDOR; untrusted input/validation; secrets/dependencies; sensitive data; residual risks; current-commit evidence.
6. Write `development/reviews/dev-review-<nn>.md` from `templates/review-report.md` with findings, `required_changes`, verdict `PASS | NEEDS_WORK | BLOCKED`.
7. Update state/history; increment `makerChecker` on NEEDS_WORK. Only blocking findings + `required_changes` return to maker. On PASS: `development` accepted; advance `currentStage` to `prReview`; prepare PR/commit info for PR Reviewer.

## Exit criteria
- Verdict `PASS` bound to current dev-report hash + commit SHA; all blocking findings resolved.
- Task graph (tracer-bullet slices, blocking edges, prefactor/expand-contract where relevant) and execution records (mode, integration branch, branch/worktree, merge commits, final head commit) are complete and consistent with the verified commit.
- Implementation, tests, QA evidence, security evidence, and traceability complete.
- `currentStage` advances to `prReview`.

## Key rubric criteria
DEV-01..DEV-20 (DEV-14 task graph/tracer slices/blocking edges; DEV-15 execution integration/worktree isolation + final head evidence; DEV-16..DEV-20 pre-agreed seams, implementation-decoupled tests, non-tautological assertions, mock fidelity/no mock drift, refactoring isolated for review), DEV-QA-01..DEV-QA-08, DEV-SEC-01..DEV-SEC-10 + UNIV-01..UNIV-08 (all in `references/rubrics.md`).

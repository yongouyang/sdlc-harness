# Stage Rubrics and Interrogation Banks

Each gate criterion is marked **Blocking** (B) or **Advisory** (A). A `PASS` verdict requires every blocking criterion to be `pass` or justified `n/a`. Every result must cite evidence from the artifact or command output.

---

## 0. Universal Cross-Stage Criteria

Applied to every stage checker in addition to the stage-specific rubric. A failure on any universal criterion is blocking.

| ID | Criterion | Blocking | Evidence |
| :--- | :--- | :---: | :--- |
| UNIV-01 | **Constitution conformance:** the artifact conforms to `docs/constitution.md`; any deviation is recorded as a `DEC-###`/ADR with rationale. | B | Constitution check in review report |
| UNIV-02 | **Decision recording:** every consequential decision or assumption made in this stage has a `DEC-###` entry with options, decision, rationale, evidence, risk, owner, and status. No silent decisions. | B | `decisions.md` filter |
| UNIV-03 | **Evidence-or-fail:** every criterion result cites artifact lines or raw command output; the checker re-runs deterministic commands itself and attaches its own output. Missing evidence is `fail`, not `n/a`. | B | Review report evidence |
| UNIV-04 | **Lane compliance:** maker changed only paths allowed by the Role Capability Matrix; checker wrote only its review report. The review records whether lane compliance was host-enforced or audited. | B | Diff / changed-files check; enforced/audited record |
| UNIV-05 | **Version/hash binding:** review records `target_version`, `target_sha256` (and `commit_sha` for code stages); hash matches the artifact reviewed. | B | Review frontmatter |
| UNIV-06 | **Required changes:** blocking findings are summarized in `required_changes`; the maker resolves each or defers with an approved `DEC-###`. | B | Review report + next version |
| UNIV-07 | **Traceability integrity:** every upstream `FR-###`/`AC-###`/UX/architecture element relevant to this stage is mapped; no orphan IDs. | B | Traceability matrix |
| UNIV-08 | **Mode compliance:** decisions respect `operationalMode` — HITL: class-M/H human-approved before dependent work; Autonomous: class-M logged `pending_review`, class-H human-approved (or pre-authorized); checkers independent in both. | B | `decisions.md`, `state.json` |

---

## 1. Product Stage (PO Maker → PO Checker)

**Artifact:** `product/prd.md`

### 1.1 Gate Rubric

| ID | Criterion | Blocking | Evidence |
| :--- | :--- | :---: | :--- |
| PO-01 | Problem statement and target users are stated, with the business/user outcome and success metrics. | B | Problem, Goals sections |
| PO-02 | Every functional requirement (`FR-###`) is traceable to a stated goal or user problem. | B | FR → Goal mapping |
| PO-03 | Every `FR-###` has at least one observable, binary acceptance criterion (`AC-###`) in Given/When/Then or equivalent form. | B | FR/AC sections |
| PO-04 | Acceptance criteria cover error paths, edge cases, permissions/roles, and data boundary states. | B | AC coverage |
| PO-05 | Scope is explicit: in-scope and out-of-scope items listed; no contradictions with requirements. | B | Scope section |
| PO-06 | No unresolved vague language ("fast", "intuitive", "user-friendly") without a measurable definition. | B | Full document |
| PO-07 | Non-functional requirements are numeric where relevant (threshold + condition + measurement) and cover security, privacy, accessibility, compliance, availability. | B | NFR section |
| PO-08 | Assumptions, dependencies, and open questions are listed with owners/status. | B | Assumptions/Open Questions |
| PO-09 | Requirement IDs are unique, stable, and cross-references resolve. | B | Full document |
| PO-10 | Priorities or release slicing (MVP vs later) are declared. | A | Priorities |
| PO-11 | Change log records revisions between versions. | A | Change log |

### 1.2 Interrogation Focus

- **Outcome:** Why this, why now? What happens if we do nothing? Which metric moves?
- **Users:** Who exactly is the user, what job are they doing, and what workaround exists today?
- **Scope:** What is explicitly excluded? Which stated requirement could be cut without losing the outcome?
- **Acceptance criteria:** What exact state proves each requirement is done? What invalid input or failure path is missing?
- **Priorities:** If two requirements conflict, which wins? What is MVP?
- **Assumptions:** Which assumptions, if false, invalidate the spec? Who verifies them and by when?
- **Dependencies:** Which teams/systems are required, and what is their commitment status?

---

## 2. UX Stage (UX Maker → UX Checker)

**Artifact:** `ux/ux-spec.md` plus linked designs/screens

### 2.1 Gate Rubric

| ID | Criterion | Blocking | Evidence |
| :--- | :--- | :---: | :--- |
| UX-01 | Every in-scope `FR-###` and `AC-###` appears in the traceability matrix and maps to at least one flow (`UF-###`) and screen (`SCR-###`), or is explicitly marked "no direct UI surface / supporting contract" with rationale (backend/non-visual requirements still must be listed). | B | Traceability matrix |
| UX-02 | Every interactive screen defines all relevant states: default, loading, empty, error, success, disabled/read-only, and validation errors. | B | Screen specs |
| UX-03 | Every user flow has explicit entry points, exit points, back/cancel behavior, and no dead ends. | B | Flow section |
| UX-04 | Accessibility requirements are specified: WCAG target level, keyboard/focus order, screen-reader labels, contrast, touch targets, reduced motion. | B | Accessibility section |
| UX-05 | Responsive behavior is specified for web and mobile, including breakpoints and platform-specific differences. | B | Responsive/Platform section |
| UX-06 | Components are specified consistently: layout, spacing, typography, color, states, and design tokens/component names. | B | Component specs |
| UX-07 | Microcopy, error messages, empty-state copy, and validation messages are written (no placeholder lorem ipsum). | B | Screen specs |
| UX-08 | Specifications are verifiable: dimensions, spacing, tokens, interaction triggers, and transitions are concrete; links to designs are stable and accessible. | B | Full document |
| UX-09 | Open design questions and assumptions are listed with owners/status. | B | Open Questions |
| UX-10 | Design-system reuse is identified where possible; new components are flagged. | A | Components |
| UX-11 | Analytics/event instrumentation requirements are noted where relevant. | A | Analytics |
| UX-12 | Change log records revisions between versions. | A | Change log |

### 2.2 Interrogation Focus

- **Coverage:** Which `FR-###`/`AC-###` is hardest to represent, and does the design actually satisfy it?
- **States:** What does the user see while data loads, when the list is empty, when the request fails, and when they lack permission?
- **Flows:** Where do users enter from, and where do they go after completion or cancel? Are there dead ends or loops?
- **Mobile vs web:** Which interactions/patterns differ by platform, and why? Does anything violate platform conventions?
- **Accessibility:** How is this operated by keyboard only, by screen reader, at 200% zoom, with reduced motion?
- **Content:** What exactly does the UI say for errors, confirmations, empty states, and destructive actions?
- **Engineering handoff:** Is any dimension, state, token, or transition left to the engineer's guess?
- **Ambiguity:** Are there two valid interpretations of a screen or flow? Which is intended?

---

## 3. Architecture Stage (Architect Maker → Architect Checker)

**Artifact:** `architecture/architecture.md`

### 3.1 Gate Rubric

| ID | Criterion | Blocking | Evidence |
| :--- | :--- | :---: | :--- |
| ARCH-01 | Upstream verification of the accepted PRD and UX spec is recorded: feasibility, contradictions, missing constraints, and blocking gaps returned to Product/UX. | B | Upstream Verification section |
| ARCH-02 | System context and boundaries are defined: actors, external systems, trust boundaries, in-scope vs out-of-scope systems. | B | Context diagram/section |
| ARCH-03 | Architecture diagram(s) and runtime flow/sequence charts cover every primary feature flow (`UF-###`/`FR-###`); diagrams are checked in as text-based (Mermaid/PlantUML) or stable assets. | B | Diagrams section |
| ARCH-04 | Every building block (`BLK-###`) has a single responsibility, owned data, dependencies, and interfaces. | B | Building blocks |
| ARCH-05 | Every inter-block and external contract (`CON-###`) is specified: inputs, outputs, errors, auth, versioning, schema/type. | B | Contracts section |
| ARCH-06 | Data model is defined: entities, relationships, storage, migrations, retention, ownership. | B | Data model |
| ARCH-07 | NFR mapping: PRD non-functional requirements map to architectural mechanisms (performance, availability, scalability, observability). | B | NFR mapping |
| ARCH-08 | Security baseline is defined: authn/authz model, data classification, secrets handling, trust boundaries, initial threat model (`THR-###`). | B | Security section |
| ARCH-09 | Technology choices and architecture decisions (`ADR-###`) include rationale, alternatives considered, and trade-offs. | B | ADRs |
| ARCH-10 | Traceability matrix maps every `FR-###`, `AC-###`, and UX element (`UF-###`, `SCR-###`, `CMP-###`) to blocks/contracts; no orphans. | B | Traceability matrix |
| ARCH-11 | Verification strategy declares test levels and tooling per block (unit, component, integration, e2e) and deterministic check commands. | B | Verification strategy |
| ARCH-12 | Rollout, migration, feature-flag, and rollback approach is stated where data or behavior changes. | B | Rollout section |
| ARCH-13 | Open technical questions and assumptions are listed with owners/status. | B | Open Questions |
| ARCH-14 | Capacity/cost estimate, security review readiness, and documentation/runbook impacts are noted. | A | Capacity/Docs |

### 3.2 Interrogation Focus

- **Upstream gaps:** Which PRD requirement or UX state is technically infeasible, contradictory, or underspecified? What must Product/UX clarify?
- **Boundaries:** What is inside the system, what is external, and where are the trust boundaries?
- **Flows:** Which runtime flow has no diagram? Which failure/retry/async path is missing?
- **Contracts:** Which contract lacks error, versioning, or auth semantics? Who owns it?
- **Building blocks:** Which block has more than one reason to change? Which dependency direction is wrong?
- **Data:** Where does data live, who owns it, how is it migrated and rolled back?
- **NFRs:** Which non-functional requirement has no architectural mechanism to satisfy it?
- **Trade-offs:** Which alternative was rejected, and what breaks if the chosen option fails?
- **Verification:** How will each critical block/contract be tested, and which tests are deterministic?

---

## 4. Development Stage (Developer Maker → Developer Checker; includes QA & Security)

**Artifacts:** `development/dev-report.md`, implementation diff, automated tests, QA/security evidence. QA and Security are embedded in the Developer persona — there are no separate QA or Security stages.

### 4.1 Implementation & Test Rubric

| ID | Criterion | Blocking | Evidence |
| :--- | :--- | :---: | :--- |
| DEV-01 | Every architecture block (`BLK-###`), contract (`CON-###`), `FR-###`, and `AC-###` maps to tasks (`TASK-###`); no orphan requirements or blocks. | B | Traceability matrix |
| DEV-02 | Implementation conforms to architecture contracts and block boundaries; deviations are recorded in an ADR or decision. | B | Dev report / ADR |
| DEV-03 | Automated unit/component tests (`TEST-###`) exist for every `AC-###` and cover edge, error, and permission paths. | B | Test files + matrix |
| DEV-04 | Deterministic checks pass: lint, typecheck, unit/component/integration/e2e tests, build (project-configured commands with attached raw output). | B | Command output |
| DEV-05 | Diff scope matches the task list; no unrelated edits, debug leftovers, secrets, or generated artifacts. | B | Diff review |
| DEV-06 | Error handling and dependency failure modes match the architecture spec. | B | Code review |
| DEV-07 | Security controls in code: server-side authorization, input validation, no hardcoded secrets, dependency hygiene. | B | Code review |
| DEV-08 | Observability hooks (logs, metrics, traces) match the architecture spec where required. | B | Code review |
| DEV-09 | Developer report lists tasks, changed files, commands with evidence, QA/security evidence, and open questions. | B | Dev report |
| DEV-10 | Test coverage meets the project threshold or uncovered areas are justified. | A | Coverage report |
| DEV-11 | Documentation/type definitions are updated alongside the code. | A | Diff review |
| DEV-12 | **Test-first evidence (RED-before-GREEN):** each new/changed acceptance test was written at a pre-agreed seam and run before the implementing code; RED output shows a meaningful assertion failure on expected behavior (not a parse/import/compile/missing-symbol error), then the same test passes (GREEN); per-slice and final integrated evidence attached. | B | RED/GREEN evidence table in dev-report |
| DEV-13 | Commit SHA, changed files, and deterministic check output correspond to the current diff. | B | Dev report + commit |
| DEV-14 | **Task graph of vertical tracer-bullet slices:** every `TASK-###` cuts a narrow complete path through its layers and is demoable/verifiable alone, sized to one fresh context window, mapped to `TASK/FR/AC/BLK/CON`, with acyclic blocking edges consistent with done/merge order; prefactors come first; wide refactors use expand-contract (expand → green migrate batches → contract) with a shared integration branch and an integrate-and-verify ticket when batches cannot stay green alone; each slice pairs its behavior with a seam-level RED→GREEN test. | B | Dev-report §2 task graph + diffs |
| DEV-15 | **Execution records and integrated head:** execution mode is recorded as sequential or capability-gated parallel; parallel records the integration branch, per-task branch/worktree bases, merge commits, frontier order, and final head; sequential fallback records the reason; per-slice RED/GREEN evidence exists and final integrated deterministic checks ran on the recorded final head commit matching the commit the checker re-ran. | B | Dev-report §2/§4/§8 + worktree/merge records |
| DEV-16 | **Pre-agreed test seams:** test seams (interfaces, ports, adapters, injected clocks/IDs, fakes at external boundaries) are agreed in architecture/contracts or the task plan (DEC/ADR) before implementation and recorded in dev-report execution metadata; tests assert through those seams rather than private internals; any seam added during implementation is recorded and reviewed. | B | Architecture verification strategy + dev-report §2 + test diff |
| DEV-17 | **Behavior-focused, implementation-decoupled tests:** tests assert observable behavior and contract outcomes (`AC-###`/`CON-###`), not private helpers, internal data structures, call order, or other implementation details; a behavior-preserving refactor should not require rewriting tests. | B | Test diff + review |
| DEV-18 | **Non-tautological assertions:** every assertion states an independently derived expected value/outcome from `AC-###`/contracts (literal, fixture, state transition, error); no test restates production logic, recomputes expected values with the code under test, or only asserts that a mock was called. | B | Test diff + review |
| DEV-19 | **Mock fidelity / no mock drift:** mocks, fakes, and stubs stay faithful to the real contract (shared schema/type or contract test), are limited to external boundaries, and are updated when the real interface changes; do not mock the unit under test or let drifted mocks make green tests lie. | B | Test diff + contract tests |
| DEV-20 | **Refactoring isolated and owned by review:** behavior-preserving refactors are separate prefactor/refactor slices or PR-scoped cleanup, not mixed silently into behavior changes; refactoring belongs to review on the Standards axis, and a refactor that changes behavior or lacks characterization/regression tests is sent back. | B | Task graph + diff + PR review |

### 4.2 QA Verification Rubric (embedded in Developer)

| ID | Criterion | Blocking | Evidence |
| :--- | :--- | :---: | :--- |
| DEV-QA-01 | Acceptance-coverage matrix maps every `AC-###` to automated verification (unit/component/integration/e2e) with test IDs and results; gaps have approved waivers. | B | Coverage matrix in dev-report |
| DEV-QA-02 | Test plan defines scope, environments, test data, entry/exit criteria, and tooling. | B | Dev report §QA plan |
| DEV-QA-03 | Component/integration tests cover critical interconnections and contracts (`CON-###`) and pass. | B | Execution output |
| DEV-QA-04 | E2E tests cover primary user flows (`UF-###`) on target platforms (web/mobile where applicable) and pass. | B | Execution output |
| DEV-QA-05 | Negative, boundary, permission, and error paths are covered. | B | Test list |
| DEV-QA-06 | Test data and environments are reproducible; skipped/disabled/flaky tests are documented with reason and owner. | B | Test report |
| DEV-QA-07 | Execution results are attached with commands and output; failures are logged as defects (`DEF-###`) with severity and owner. | B | Execution report |
| DEV-QA-08 | No open blocking/high-severity defects; residual defects have owner, severity, and accepted rationale; QA verdict states pass/fail and residual risk. | B | Defect log + summary |

### 4.3 Security Verification Rubric (embedded in Developer)

| ID | Criterion | Blocking | Evidence |
| :--- | :--- | :---: | :--- |
| DEV-SEC-01 | Threat model updated for the feature: assets, trust boundaries, attack surface, and threats (`THR-###`) with mitigations or accepted risk. | B | Threat model in dev-report |
| DEV-SEC-02 | Authentication and authorization are enforced server-side and verified by tests; privilege escalation and IDOR paths checked. | B | Code review + tests |
| DEV-SEC-03 | Input validation and output encoding are verified against injection classes (SQL, command, template, XSS). | B | Review evidence |
| DEV-SEC-04 | Secret scan passes: no hardcoded credentials, tokens, or keys; secret handling follows policy. | B | Scan output |
| DEV-SEC-05 | Dependency/supply-chain scan (SCA) run; new vulnerabilities triaged with severity and owner. | B | Scan output |
| DEV-SEC-06 | Static analysis (SAST) run; findings triaged, with blocking issues recorded. | B | Scan output |
| DEV-SEC-07 | Sensitive data handling verified: classification, encryption in transit/at rest, PII redaction in logs, retention. | B | Review evidence |
| DEV-SEC-08 | Platform hardening per spec: security headers, CORS, CSRF, rate limiting, session/token handling. | B | Review evidence |
| DEV-SEC-09 | Findings (`VUL-###`) include severity/CVSS, reproduction, remediation, owner, and status; no unresolved critical/high vulnerabilities; sign-off verdict states residual risk and accepted exceptions. | B | Findings register |
| DEV-SEC-10 | Security testing stays within authorized scope: no active scans on non-owned environments, no DoS/destructive payloads without explicit approval. | B | Scope statement in report |

### 4.4 Interrogation Focus

- **Traceability:** Which `AC-###`/`FR-###`/contract/block has no task, test, or evidence?
- **Test-first and seams:** Does the RED log show an assertion failure before GREEN? Which test would still pass if the behavior regressed? Were seams pre-agreed (DEV-16), are tests implementation-coupled or tautological (DEV-17/DEV-18), are mocks contract-faithful (DEV-19), and are refactors isolated for review (DEV-20)?
- **Coverage:** Which `AC-###` is verified only by a happy-path test? Which test proves a rejection path?
- **Conformance:** Which architectural contract or block boundary was bent, and why? Is there an ADR/DEC?
- **Environment:** Is the tested build the same commit as the implementation report?
- **Flakiness:** Which tests depend on timing, network, seeded order, or shared accounts? How are they stabilized?
- **Defects:** Which failing test has no `DEF-###`, and which defect has no regression test? What residual risk is accepted, by whom?
- **Security:** Where is authorization enforced, and what happens if a user tampers with IDs/roles? Which endpoint accepts untrusted input, how is it validated/encoded? How are secrets delivered/rotated? Which new dependency has known CVEs? Where is sensitive data stored, logged, or sent to third parties?
- **Evidence:** Was the attached check output produced from the current commit? Are scans run on the current commit/artifact?

---

## 5. PR Review Stage (PR Reviewer Maker → PR Reviewer Checker)

**Artifacts:** `pr-review/pr-review.md`, PR feedback thread (when integration available), `pr-review/reviews/pr-review-audit-01.md`.

The PR Reviewer works in a **separate git worktree** checked out at the PR base/head commits, has **read-only access to code and tests**, never edits the branch/history, never merges, and posts feedback to the PR when a PR integration is available.

### 5.1 Independent Review & Evidence Rubric

| ID | Criterion | Blocking | Evidence |
| :--- | :--- | :---: | :--- |
| PR-01 | **Isolated worktree:** PR was checked out in a separate git worktree at recorded `base_commit_sha`/`head_commit_sha`; worktree path and SHAs are recorded; no edits to code, tests, branch, or history. | B | PR review frontmatter + git status |
| PR-02 | **Independent re-verification:** reviewer re-ran CI/build/lint/typecheck/unit/integration/e2e tests for the current head commit and attached raw output; failures are reported (not assumed green from CI status alone). | B | Command output table |
| PR-03 | **Diff and scope review:** full diff against base reviewed; changed files match task/PR scope; no debug artifacts, secrets, or unrelated edits; findings mapped to file:line. | B | Diff review |
| PR-04 | **Requirement coverage:** PR covers the `FR-###`/`AC-###`/`BLK-###` it claims; missing or extra scope is identified. | B | Traceability check |
| PR-05 | **Test adequacy:** new/changed behavior is covered by meaningful assertions including edge/error paths; RED/GREEN evidence is present and credible; skipped/flaky tests are documented. | B | Test review |
| PR-06 | **Security review:** authz, input handling, secret/dependency changes, and scan evidence are reviewed; unresolved high/critical findings block approval. | B | Security review section |
| PR-07 | **PR feedback:** findings are actionable, specific, severity-tagged; summary + inline comments posted when integration exists; otherwise `feedback_posted: false` with report delivered to human. | B | PR feedback links / report |
| PR-08 | **Risk rating:** Low/Medium/High assigned with rationale tied to the risk rubric factors (§5.4); ambiguity defaults upward; downgrades require recorded human decision. | B | Risk assessment section |
| PR-09 | **Approval policy:** verdict matches §5.5 — `APPROVED` only for Low risk with all checks passing and no blocking findings; Medium/High are `HUMAN_REVIEW_REQUIRED` unless blocking findings/failing checks require `CHANGES_REQUESTED`. | B | Verdict section |
| PR-10 | **PR Reviewer Checker audit:** fresh-context audit confirms worktree isolation, evidence/hash/SHA binding, risk rating, verdict validity, feedback accuracy, and absence of code edits. | B | `pr-review/reviews/pr-review-audit-01.md` |
| PR-11 | **Prompt for human review (Medium/High):** detailed PR feedback + risk rationale + impacted areas + unresolved questions are ready for the human reviewer. | B | Report §Human review package |
| PR-12 | **Traceability:** every finding (`PRF-###`) maps to file/line and relevant `FR-###`/`AC-###`/`BLK-###`; all blocking findings are in `required_changes`. | B | PR review report |
| PR-13 | **Standards axis:** runs per `references/two-axis-review.md`: standards sources identified and cited, tooling-enforced rules excluded, fixed Fowler smell baseline applied with repository standards overriding it, baseline-derived findings labelled `judgement call`, and findings reported in their own Standards section with a one-line summary. | B | Standards Review section |
| PR-14 | **Spec axis:** runs per `references/two-axis-review.md`: spec sources checked in priority order (or the skip recorded), missing/extra/wrong behavior reported in its own Spec section, findings not merged or reranked across axes, with a one-line summary. | B | Spec Review section |

### 5.2 Architecture Conformance (verified in PR Review)

| ID | Criterion | Blocking | Evidence |
| :--- | :--- | :---: | :--- |
| PR-CONF-01 | Implementation matches architecture blocks (`BLK-###`) and contracts (`CON-###`); deviations are recorded as ADR/DEC with rationale. | B | Conformance matrix |
| PR-CONF-02 | Runtime flows/sequence behavior matches architecture diagrams and contracts; verified by tracing tests/code. | B | Code + test tracing |
| PR-CONF-03 | Data model, storage, migrations, and retention match the architecture (or deviation recorded). | B | Migration/code review |
| PR-CONF-04 | NFR mechanisms (performance, availability, observability) are implemented as designed. | B | Code/config evidence |
| PR-CONF-05 | Security baseline controls from the architecture are implemented or explicitly documented as findings/open items. | B | Code + security review |
| PR-CONF-06 | Rollout, feature flag, migration, and rollback mechanisms exist as specified. | B | Config/code evidence |
| PR-CONF-07 | No unapproved architectural drift: changed dependencies, cross-block calls, or schema changes have an ADR/DEC. | B | Diff + ADR list |

### 5.3 Risk Rating Rubric

Rate each factor; overall risk = the **highest** level triggered. When factors conflict or the reviewer is uncertain, **default to the higher risk level**. The rating must cite the triggering factors.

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
- No blocking PR findings; no unresolved high/critical security findings.
- No unapproved architecture drift.
Any Medium trigger with no High trigger → **Medium**. Any High trigger → **High**.

### 5.4 Approval Policy Matrix

| Risk | Reviewer verdict when all checks pass and no blocking findings | Reviewer verdict when checks fail or blocking findings exist | Required PR feedback | G2 / merge approval |
| :--- | :--- | :--- | :--- | :--- |
| **Low** | `APPROVED` | `CHANGES_REQUESTED` | Summary review + findings; inline comments optional. | PR Reviewer approval counts as human approval; G2 `auto_approved`; merge may proceed. |
| **Medium** | `HUMAN_REVIEW_REQUIRED` | `CHANGES_REQUESTED` | Additional PR feedback: summary + considerations/risks + findings. | **Some human review required:** targeted review of flagged areas/files + explicit human approval; G2 `approved`. |
| **High** | `HUMAN_REVIEW_REQUIRED` | `CHANGES_REQUESTED` | Detailed PR feedback: inline comments + summary covering impact, design, tests, security, migration/rollback, risks. | **Human review required** to assess impact and quality + explicit human approval; G2 `approved`. |

Additional rules:

- `CHANGES_REQUESTED` returns the PR to Development with `required_changes`; a new commit invalidates the prior review and requires re-review (`prReviewToDev` budget applies).
- The PR Reviewer never merges and never edits code/tests; for Low risk it records approval as the human per the policy above.
- Human override of risk rating or approval is recorded as a gate/decision record and invalidates prior approval.
- `BLOCKED` is used when the reviewer cannot verify (missing access, environment failure, unresolved class-H decision, budget exhausted).

### 5.5 PR Feedback & Interrogation Focus

- **Scope:** Does the diff contain changes not required by the PR/requirements? Is any required behavior missing?
- **Tests:** Would the tests actually fail if the behavior regressed? Are edge/error/permission paths asserted? Is RED/GREEN evidence credible?
- **Conformance:** Which block/contract was implemented differently, and where is the ADR/DEC for it?
- **Two-axis separation:** Did the Standards and Spec axes run with isolated inputs (fresh parallel subagents or sequential fallback)? Are findings kept in their own sections without cross-axis merging or reranking, with tooling-enforced rules excluded, the smell baseline applied only as `judgement call` findings, and the Spec-axis skip recorded when no spec exists?
- **Security:** Where is authorization enforced? How is untrusted input validated? Are new dependencies or secrets safe?
- **Risk:** Which risk factor triggered the rating? Could a human reasonably disagree? What would reduce the risk (smaller PR, feature flag, more tests, split migration)?
- **Medium/High human package:** Which files/areas must a human focus on? What is the impact if this is wrong? What is the rollback plan?
- **Feedback quality:** Are comments specific, actionable, and grounded in the current head commit? Is the summary accurate and free of claims not backed by re-run evidence?

---

## 6. Decision Register Governance (all stages)

Applies to the `decisions.md` register and the operational mode in `state.json`.

| ID | Criterion | Blocking | Evidence |
| :--- | :--- | :---: | :--- |
| DEC-01 | Every consequential decision/assumption raised in a review or interview has a `DEC-###` record. | B | `decisions.md` |
| DEC-02 | Each record includes: stage, question/decision, options considered, chosen decision, rationale, evidence, risk class (L/M/H), reversibility, deciding role, status. | B | `decisions.md` |
| DEC-03 | HITL: class-M/H decisions show human approval before dependent work proceeded; no agent-only approval. | B | `decisions.md` + state history |
| DEC-04 | Autonomous: class-M decisions are logged and remain `pending_review` until human review; class-H decisions have explicit human approval or recorded pre-authorization in `constitution.md`. | B | `decisions.md` + gates |
| DEC-05 | Decisions are consistent with the constitution and upstream accepted criteria; contradictions are flagged and routed upstream. | B | Cross-check |
| DEC-06 | Human overrides are recorded and trigger re-opening of affected stages with version bump and PASS invalidation. | B | State history |
| DEC-07 | The Decision Review Package at G1/G2 includes all pending/medium/high-risk decisions, open questions, evidence, PR risk rating, and unresolved escalations. | B | Gate package |

---

## 7. Cross-Stage Checker Rules

- Checker roles must run in a **fresh context** from the maker. PR Reviewer Maker and PR Reviewer Checker are also separate contexts.
- The checker must not modify artifacts or implementation; it only writes review reports (checkers have read-only lanes; see the Role Capability Matrix).
- The **PR Reviewer** must work in a **separate git worktree** at the PR base/head commits, treat code/tests as read-only, never edit the branch/history, and never merge the PR.
- Findings format: `F<n> [blocking|advisory] <rubric-id or question ref> — <finding> — <required action>`; PR findings use `PRF-###` with file/line references.
- `n/a` results require a one-line rationale.
- Every review includes a `required_changes` list of blocking actions only; the maker consumes only that list plus blocking findings.
- Every interview round records questions, recommended answers, author responses, and resolved/deferred status; decisions go to the decision owner per operational mode.
- A `PASS` verdict asserts: all blocking criteria (including universal criteria) pass, no unresolved blocking interviews, and evidence is attached.
- Developer Checkers must re-run declared deterministic commands (lint, typecheck, all test levels, build, security scans) and attach their own output.
- The PR Reviewer independently re-runs CI/build/lint/typecheck/tests in the separate worktree and attaches its own output; it does not rely solely on CI status or developer logs.
- PR feedback is posted to the PR via host integration when available; otherwise `feedback_posted: false` and the report is delivered to the human reviewer.
- PR Review returns `CHANGES_REQUESTED` to Development (or upstream stages for design/spec defects); new commits/edited artifacts invalidate prior approvals and require re-review.
- Risk-based G2: Low + all checks green + no blocking findings → PR Reviewer approval satisfies G2; Medium/High → explicit human approval required; `BLOCKED` always requires human resolution.
- Human gates G1 and G2 are recorded in `state.json`; mode switches never waive Medium/High human PR review or class-H approvals.

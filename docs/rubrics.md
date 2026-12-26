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
| UNIV-04 | **Lane compliance:** maker changed only paths allowed by the Role Capability Matrix; checker wrote only its review report. | B | Diff / changed-files check |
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
| PO-07 | Non-functional requirements are stated where relevant (performance, security, privacy, accessibility, compliance, availability). | B | NFR section |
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
| UX-01 | Every in-scope `FR-###` and `AC-###` maps to at least one flow (`UF-###`) and screen (`SCR-###`); matrix included. | B | Traceability matrix |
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
| ARCH-14 | Capacity/cost estimate and documentation/runbook impacts are noted. | A | Capacity/Docs |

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

## 4. Development Stage (Developer Maker → Developer Checker)

**Artifacts:** `development/dev-report.md`, implementation diff, automated unit/component tests

### 4.1 Gate Rubric

| ID | Criterion | Blocking | Evidence |
| :--- | :--- | :---: | :--- |
| DEV-01 | Every architecture block (`BLK-###`), contract (`CON-###`), `FR-###`, and `AC-###` maps to tasks (`TASK-###`); no orphan requirements or blocks. | B | Traceability matrix |
| DEV-02 | Implementation conforms to architecture contracts and block boundaries; deviations are recorded in an ADR or open question. | B | Dev report / ADR |
| DEV-03 | Automated unit/component tests (`TEST-###`) exist for every `AC-###` and cover edge, error, and permission paths. | B | Test files + matrix |
| DEV-04 | Deterministic checks pass: lint, typecheck, unit/component tests, build (project-configured commands with attached output). | B | Command output |
| DEV-05 | Diff scope matches the task list; no unrelated edits, debug leftovers, secrets, or generated artifacts. | B | Diff review |
| DEV-06 | Error handling and dependency failure modes match the architecture spec. | B | Code review |
| DEV-07 | Security controls in code: server-side authorization, input validation, no hardcoded secrets, dependency hygiene. | B | Code review |
| DEV-08 | Observability hooks (logs, metrics, traces) match the architecture spec where required. | B | Code review |
| DEV-09 | Developer report lists tasks, changed files, commands with evidence, and open questions. | B | Dev report |
| DEV-10 | Test coverage meets the project threshold or uncovered areas are justified. | A | Coverage report |
| DEV-11 | Documentation/type definitions are updated alongside the code. | A | Diff review |
| DEV-12 | **Test-first evidence:** each new/changed acceptance test was run before the implementing code and failed on an assertion (RED output attached), then passed (GREEN); tests that only fail on parse/import/compile errors do not count. | B | RED/GREEN evidence table in dev-report |
| DEV-13 | Commit SHA, changed files, and deterministic check output correspond to the current diff. | B | Dev report + commit |

### 4.2 Interrogation Focus

- **Traceability:** Which `AC-###` has no automated test, or whose test would still pass if the behavior regressed?
- **Conformance:** Which architectural contract or block boundary was bent, and why?
- **Failure modes:** What happens on timeout, malformed response, unauthorized access, or retry?
- **Tests:** Which new tests are deterministic and which depend on clocks, networks, or shared state?
- **Scope:** Which changed lines serve no `TASK-###`? What debug code or artifacts remain?
- **Evidence:** Was the attached check output produced from the current diff? Does the RED log show an assertion failure before GREEN?

---

## 5. QA Stage (QA Maker → QA Checker)

**Artifact:** `qa/qa-spec.md`, integration/e2e tests, execution evidence

### 5.1 Gate Rubric

| ID | Criterion | Blocking | Evidence |
| :--- | :--- | :---: | :--- |
| QA-01 | Acceptance-coverage matrix maps every `AC-###` to automated verification (unit/component/integration/e2e) with test IDs and results; gaps have approved waivers. | B | Coverage matrix |
| QA-02 | QA plan defines scope, environments, test data, entry/exit criteria, and tooling. | B | Test plan |
| QA-03 | Component/integration tests cover critical interconnections and contracts (`CON-###`) and pass. | B | Execution output |
| QA-04 | E2E tests cover primary user flows (`UF-###`) on target platforms (web/mobile where applicable) and pass. | B | Execution output |
| QA-05 | Negative, boundary, permission, and error paths are covered. | B | Test list |
| QA-06 | Test data and environments are reproducible; skipped/disabled/flaky tests are documented with reason and owner. | B | Test report |
| QA-07 | Execution results are attached with commands and output; failures are logged as defects (`DEF-###`) with severity and owner. | B | Execution report |
| QA-08 | Regression suite is run and passing (or failures triaged in the defect log). | B | Output |
| QA-09 | No open blocking/high-severity defects; residual defects have owner, severity, and accepted rationale. | B | Defect log |
| QA-10 | QA verdict states pass/fail against acceptance criteria with residual risk. | B | QA summary |
| QA-11 | Coverage metrics are reported and meet project thresholds. | A | Coverage report |
| QA-12 | Automation runs in CI or a documented scheduled environment. | A | CI config |

### 5.2 Interrogation Focus

- **Coverage:** Which `AC-###` is verified only by a happy-path test? Which test proves a rejection path?
- **Level:** Why is this AC tested at unit level rather than integration/e2e (or vice versa)?
- **Environment:** Is the tested build the same version as the accepted development artifact?
- **Flakiness:** Which tests depend on timing, network, seeded order, or shared accounts? How are they stabilized?
- **Defects:** Which failing test has no defect record, and which defect has no regression test?
- **Platforms:** Were mobile and web flows both verified where the UX spec requires both?
- **Sign-off:** Which residual risks are accepted, by whom?

---

## 6. Security Stage (Security Maker → Security Checker)

**Artifact:** `security/security-report.md` (with threat model, scan evidence, findings)

### 6.1 Gate Rubric

| ID | Criterion | Blocking | Evidence |
| :--- | :--- | :---: | :--- |
| SEC-01 | Threat model updated for the feature: assets, trust boundaries, attack surface, and threats (`THR-###`) with mitigations or accepted risk. | B | Threat model |
| SEC-02 | Authentication and authorization are enforced server-side and verified by tests; privilege escalation and IDOR paths checked. | B | Code review + tests |
| SEC-03 | Input validation and output encoding are verified against injection classes (SQL, command, template, XSS). | B | Review evidence |
| SEC-04 | Secret scan passes: no hardcoded credentials, tokens, or keys; secret handling follows policy. | B | Scan output |
| SEC-05 | Dependency/supply-chain scan (SCA) run; new vulnerabilities triaged with severity and owner. | B | Scan output |
| SEC-06 | Static analysis (SAST) run; findings triaged, with blocking issues recorded. | B | Scan output |
| SEC-07 | Sensitive data handling verified: classification, encryption in transit/at rest, PII redaction in logs, retention. | B | Review evidence |
| SEC-08 | Platform hardening per spec: security headers, CORS, CSRF, rate limiting, session/token handling. | B | Review evidence |
| SEC-09 | Findings (`VUL-###`) include severity/CVSS, reproduction, remediation, owner, and status; no unresolved critical/high vulnerabilities. | B | Findings register |
| SEC-10 | Security sign-off verdict states residual risk and accepted exceptions with approver. | B | Sign-off section |
| SEC-11 | Penetration test or abuse-case testing is performed for high-risk features. | A | Test evidence |
| SEC-12 | Compliance mapping (e.g., OWASP ASVS/Top 10, privacy) is documented where required. | A | Compliance mapping |

### 6.2 Interrogation Focus

- **Threats:** Which new trust boundary or data flow lacks a threat and mitigation?
- **Authorization:** Where is authorization enforced, and what happens if a user tampers with IDs or roles?
- **Inputs:** Which endpoint or file upload accepts untrusted input, and how is it validated/encoded?
- **Secrets:** How is each credential delivered and rotated? What would a secret scan find in the diff?
- **Dependencies:** Which newly added dependency is unmaintained or has known CVEs? Who triages it?
- **Data:** Where is sensitive data stored, logged, or sent to third parties? How is it deleted?
- **Findings:** Which finding is marked accepted risk, by whom, and with what compensating control?
- **Verification:** Were scans run on the current commit/artifact? Are outputs attached?

---

## 7. Architecture Conformance Check (Architect Checker, after QA)

**Artifact:** `architecture/reviews/conformance-review-01.md` (target: implementation at `commit_sha`)

| ID | Criterion | Blocking | Evidence |
| :--- | :--- | :---: | :--- |
| ACONF-01 | Implementation matches architecture blocks (`BLK-###`) and contracts (`CON-###`); deviations are recorded as ADR/DEC with rationale. | B | Conformance matrix |
| ACONF-02 | Runtime flows/sequence behavior matches the architecture diagrams and contracts; verified by tracing tests/code. | B | Code + test tracing |
| ACONF-03 | Data model, storage, migrations, and retention match the architecture (or deviation recorded). | B | Migration/code review |
| ACONF-04 | NFR mechanisms (performance, availability, observability) are implemented as designed. | B | Code/config evidence |
| ACONF-05 | Security baseline controls from the architecture are implemented or explicitly handed to Security with open items. | B | Code + handoff list |
| ACONF-06 | Rollout, feature flag, migration, and rollback mechanisms exist as specified. | B | Config/code evidence |
| ACONF-07 | No unapproved architectural drift: changed dependencies, cross-block calls, or schema changes have an ADR/DEC. | B | Diff + ADR list |
| ACONF-08 | Verdict recorded with `commit_sha` and hash-bound review metadata: `CONFORMANCE: PASS` or `FAIL`. | B | Review report |

**Interrogation focus:** Which block/contract was implemented differently and why? Which diagram no longer matches runtime behavior? Which deviation has no ADR/DEC? Which NFR mechanism was deferred?

---

## 8. Decision Register Governance (all stages)

Applies to the `decisions.md` register and the operational mode in `state.json`.

| ID | Criterion | Blocking | Evidence |
| :--- | :--- | :---: | :--- |
| DEC-01 | Every consequential decision/assumption raised in a review or interview has a `DEC-###` record. | B | `decisions.md` |
| DEC-02 | Each record includes: stage, question/decision, options considered, chosen decision, rationale, evidence, risk class (L/M/H), reversibility, deciding role, status. | B | `decisions.md` |
| DEC-03 | HITL: class-M/H decisions show human approval before dependent work proceeded; no agent-only approval. | B | `decisions.md` + state history |
| DEC-04 | Autonomous: class-M decisions are logged and remain `pending_review` until human review; class-H decisions have explicit human approval or recorded pre-authorization in `constitution.md`. | B | `decisions.md` + gates |
| DEC-05 | Decisions are consistent with the constitution and upstream accepted criteria; contradictions are flagged and routed upstream. | B | Cross-check |
| DEC-06 | Human overrides are recorded and trigger re-opening of affected stages with version bump and PASS invalidation. | B | State history |
| DEC-07 | The Decision Review Package at G1/G2 includes all pending/medium/high-risk decisions, open questions, evidence, and unresolved escalations. | B | Gate package |

---

## 9. Cross-Stage Checker Rules

- Checker roles must run in a **fresh context** from the maker.
- The checker must not modify artifacts or implementation; it only writes review reports (checkers have read-only lanes; see Role Capability Matrix).
- Findings format: `F<n> [blocking|advisory] <rubric-id or question ref> — <finding> — <required action>`.
- `n/a` results require a one-line rationale.
- Every review includes a `required_changes` list of blocking actions only; the maker consumes only that list plus blocking findings.
- Every interview round records questions, recommended answers, author responses, and resolved/deferred status; decisions go to the decision owner per operational mode.
- A `PASS` verdict asserts: all blocking criteria (including universal criteria) pass, no unresolved blocking interviews, and evidence is attached.
- Development, QA, Conformance, and Security checkers must run the declared deterministic commands themselves and attach their own output (not only trust maker-provided logs).
- QA, Conformance, and Security may return findings to Development or Architecture; the affected stage is re-opened and re-checked. Verdicts are bound to the artifact hash/commit SHA; edits invalidate prior PASS.
- No verdict may be recorded if the reviewed artifact's hash does not match the current file.
- Human gates G1 and G2 are required as specified in the operational mode; in Autonomous mode G2 release sign-off remains mandatory.

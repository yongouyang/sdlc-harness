# SDLC Harness — Design Specification

**Status:** Draft v0.3 (design stage)
**Scope:** Design spec only. The reusable skill package is the next deliverable.

## 1. Purpose

`sdlc-harness` is a reusable, agent- and model-agnostic workflow pattern for moving a feature from idea to delivery through explicit persona stages:

1. **Product Owner (PO)** — turns a feature brief into functional specifications.
2. **UX Designer** — turns the functional specs into web and mobile designs, flows, and interaction specifications.
3. **Engineering & Delivery** — expands into specialized personas:
   - **Architect** — verifies the PO and UX artifacts for feasibility and consistency, defines the system architecture, flow diagrams, contracts, and building blocks; later performs an independent **conformance review** of the implementation against the architecture.
   - **Developer** — implements the building blocks according to the architecture and writes automated unit/component tests mapped to acceptance criteria using test-first evidence.
   - **QA** — verifies the feature by inspecting and running automated component/integration/e2e tests against acceptance criteria.
   - **Security Expert** — verifies the cybersecurity posture of the architecture and implementation, including vulnerabilities introduced by the changes.

Every persona role has a **Maker** (produces the artifact or verification) and an independent **Checker** (verifies the work against acceptance criteria), with explicit stage contracts, a project constitution, deterministic gate reviews, interrogation interviews, bounded per-loop iteration, and structured handoffs.

The workflow supports two **operational modes** — **HITL (Human in the Loop)** and **Autonomous** — governing who makes decisions and how decisions are reviewed. In both modes, consequential decisions are recorded and presented to a human reviewer.

The pattern is packaged as a reusable Agent Skill so any team can adopt it with their own tools.

## 2. Core Principles

- **Explicit stage contracts.** Every stage declares inputs, outputs, rubric, lane/write scope, evidence requirements, and exit criteria.
- **Maker/Checker separation.** The checker never edits the artifact and never accepts the maker's self-report. The checker works from a fresh context and produces evidence-backed findings.
- **Constitution governs.** A project-level `docs/constitution.md` declares standing principles (quality, testing, stack rules, security baselines, commands, pre-authorized actions). Every checker verifies conformance; deviations require a recorded decision.
- **Deterministic gates first, judgement second.** Rubrics use observable pass/fail criteria with evidence citations. The interview handles ambiguity the rubric cannot.
- **Decisions are recorded.** Every consequential decision or assumption is recorded as `DEC-###` with options, decision, rationale, evidence, risk, reversibility, owner, and review status.
- **Bounded iteration.** Each loop has an explicit iteration budget; exhausting it escalates to a human. Feedback to makers is limited to blocking findings and a `required_changes` list.
- **Traceable artifacts.** Requirements, UX elements, architectural blocks/contracts, tasks, tests, decisions, and security findings share IDs across stages so coverage is auditable.
- **Evidence or it didn't happen.** A gate cannot pass on claims. Checkers re-run declared deterministic commands themselves and attach raw output; missing evidence is a failed criterion.
- **Verdicts are bound to artifact state.** A PASS records the artifact version/hash (and commit SHA where code exists). Editing an accepted artifact invalidates the PASS and re-opens the gate.
- **Role lanes are enforced.** Checkers are read-only and write only review reports; makers write only their stage's paths. Host hooks/permissions enforce lanes where available; otherwise the checker audits lane compliance.
- **Human owns outcomes; agents own facts.** Facts are retrieved from the workspace/tools. Decision authority depends on the operational mode and decision class; class-H decisions always require humans.
- **Portable.** Artifacts are plain Markdown with YAML frontmatter plus a small JSON state file. No tool, agent, or model is assumed.

## 3. Roles and Stages

| Stage / Checkpoint | Maker | Checker | Primary Artifact |
| :--- | :--- | :--- | :--- |
| Intake | Requester / PO Maker | — | `brief.md` |
| Product (`product`) | PO Maker | PO Checker | `product/prd.md` |
| UX (`ux`) | UX Maker | UX Checker | `ux/ux-spec.md` (+ linked designs) |
| Architecture (`architecture`) | Architect Maker | Architect Checker | `architecture/architecture.md` |
| Human Gate G1 | Human reviewer | — | Decision Review Package (no new artifact; approval recorded in `state.json`) |
| Development (`development`) | Developer Maker | Developer Checker | `development/dev-report.md` + implementation diff + unit/component tests |
| QA (`qa`) | QA Maker | QA Checker | `qa/qa-spec.md` + integration/e2e tests + execution evidence |
| Architecture Conformance (`conformance`) | Developer (implementation is the target) | Architect Checker (conformance mode) | `architecture/reviews/conformance-review-01.md` |
| Security (`security`) | Security Maker | Security Checker | `security/security-report.md` |
| Human Gate G2 | Human reviewer | — | Decision Review Package + release approval recorded in `state.json` |
| Delivery (`delivery`) | Engineering (Architect or Developer) | Human / release owner | `delivery/handoff.md` |

Stage rules:

- **Product** produces the PRD: problem, goals, personas, functional requirements (`FR-###`) with testable acceptance criteria (`AC-###`), numeric NFRs, scope, assumptions, risks, open questions, scenario coverage.
- **UX** consumes the accepted PRD and produces the web + mobile UX spec: flows, screen specs, all states, responsive rules, accessibility, microcopy, components/tokens, traceability, open questions.
- **Architecture** starts with explicit **upstream verification** of PRD + UX (feasibility, contradictions, missing constraints). It then produces context/boundaries, diagrams, building blocks (`BLK-###`), contracts (`CON-###`), data model, ADRs, NFR mapping, verification strategy, capacity/cost (proportional), rollout/rollback. Blocking upstream gaps return to PO/UX.
- **Development** implements the architecture with unit/component tests (`TEST-###`) mapped to `AC-###`, test-first RED→GREEN evidence, deterministic checks (lint, typecheck, tests, build), and traceability to `TASK-###`/`BLK-###`.
- **QA** independently verifies the feature: QA plan, acceptance coverage matrix, component/integration/e2e tests and execution, defects (`DEF-###`) with severity, residual risk, verdict.
- **Architecture Conformance** (after QA, before Security): the Architect Checker verifies the implementation matches the architecture (blocks, contracts, data model, ADRs, NFR mechanisms, rollout). Deviations must be recorded as ADRs/decisions. Verdict `CONFORMANCE: PASS|FAIL`; failures return to Development (or Architecture if the design itself is wrong).
- **Security** verifies cybersecurity: threat model (`THR-###`), authn/authz, data-flow checks, SAST/SCA/secret scans, findings (`VUL-###`) with severity/CVSS, authorized scope, sign-off. Blocking findings return to Development or Architecture.
- **Delivery** assembles the handoff package with accepted versions, hashes, verification evidence, decision summary, traceability, and known debts.

If a feature has no UI surface, UX may be marked `skipped` with rationale and human approval. QA and Security are mandatory unless explicitly waived by a human with recorded rationale.

### 3.1 Role Capability Matrix (Lanes)

| Role | Allowed writes | Read-only elsewhere |
| :--- | :--- | :--- |
| PO Maker | `product/prd.md`, `decisions.md` | All other artifacts |
| PO Checker | `product/reviews/*` | Everything |
| UX Maker | `ux/ux-spec.md`, linked design files, `decisions.md` | All other artifacts |
| UX Checker | `ux/reviews/*` | Everything |
| Architect Maker | `architecture/architecture.md`, `decisions.md`, ADRs | All other artifacts |
| Architect Checker | `architecture/reviews/*` (incl. conformance review), `decisions.md`? no — review annotations only | Everything |
| Developer Maker | Implementation paths, unit/component test files, `development/dev-report.md`, `decisions.md` | Must not edit accepted PRD/UX/architecture artifacts |
| Developer Checker | `development/reviews/*` | Everything |
| QA Maker | `qa/qa-spec.md`, integration/e2e test files, `decisions.md` | Must not edit production code |
| QA Checker | `qa/reviews/*` | Everything |
| Security Maker | `security/security-report.md`, `decisions.md` | Must not edit production code |
| Security Checker | `security/reviews/*` | Everything |
| Delivery Maker | `delivery/handoff.md` | Everything else |
| Human reviewer | Gate status, decision review annotations | — |

Enforcement: use host-level hooks/permissions (e.g., sandboxed subagent tools, write path restrictions) where the host supports them. Where enforcement is unavailable, checkers must verify no out-of-lane files changed and report it as a blocking finding.

## 4. Operational Modes: HITL and Autonomous

The feature's `operationalMode` is set in `state.json` (default `hitl`) and applies to decision authority — not to maker/checker independence. Mode may be changed mid-flight; record `mode_changed` in history with who/why.

### 4.1 Mode Definitions

| Mode | Decision model | Human involvement |
| :--- | :--- | :--- |
| **HITL** (default) | Agents present options + recommendation; humans decide class-M and class-H decisions. Only class-L decisions are agent-made. | Human participates in interviews, approves decisions as they arise, approves G1 and G2 synchronously. |
| **Autonomous** | Agents make class-L and class-M decisions, record them in `decisions.md` as `DEC-###` with rationale, and present the decision register to the human reviewer. Class-H decisions still require human approval unless explicitly pre-authorized. | Human reviewer reviews the Decision Review Package at G1 (asynchronous) and must approve G2 before Delivery. May override any decision; overrides re-open affected stages. |

In both modes the **human reviewer receives a Decision Review Package** containing:
- accepted artifacts and versions/hashes,
- `decisions.md` filtered to medium/high risk and `pending_review` decisions,
- unresolved questions/assumptions and escalation items,
- the verdicts and open advisory findings from each gate.

### 4.2 Decision Classes

| Class | Definition | Examples | HITL | Autonomous |
| :--- | :--- | :--- | :--- | :--- |
| **L** (low impact) | Reversible, local, derivable from accepted artifacts/constitution. | Naming, formatting, file layout inside a block, low-risk implementation detail. | Agent decides; log if non-obvious (`DEC`, may be omitted for trivial). | Agent decides; log if non-obvious. |
| **M** (consequential) | Affects scope interpretation, design approach, UX behavior, architecture option, priorities, test strategy, or cross-stage contracts. | Choosing an API shape among feasible options, selecting a UX pattern, deferring an edge case, choosing a test level. | Human decides (options + recommended answer) before dependent work proceeds. | Agent decides, logs `DEC-###`, status `pending_review`; presented at G1/G2. |
| **H** (high impact / irreversible) | Destructive or irreversible actions, production deploy, spend, legal/compliance/privacy risk acceptance, security exception, breaking public API, data deletion, changing the constitution. | Deploying to prod, deleting data, accepting a high vulnerability, changing auth model. | Human approval required. | Human approval required unless explicitly pre-authorized in `constitution.md` with scope. |

### 4.3 Decision Register and Review

- All class-M/H decisions are stored in `decisions.md` with `DEC-###` IDs and statuses: `pending_review | accepted | overridden | superseded`.
- In HITL, a class-M decision has `decidedBy` the human reviewer; in Autonomous, `decidedBy` the agent role, and the status remains `pending_review` until the human reviewer accepts or overrides it.
- The human can accept, override, or reopen. An override updates the decision, re-opens the earliest affected stage, bumps the artifact version, and invalidates prior PASS hashes.
- Checkers must verify that decisions are recorded, consistent with artifacts/constitution, and that no class-M/H decision was silently made without a record.

### 4.4 Human Gates

| Gate | When | HITL | Autonomous |
| :--- | :--- | :--- | :--- |
| **G1 — Design approval** | After Architecture gate PASS, before Development. | Synchronous: human approves architecture + UX + PRD + decisions before Development starts. | Asynchronous: Decision Review Package delivered to human reviewer; Development may proceed unless a class-H decision or flagged blocker is open. |
| **G2 — Release approval** | After Security gate PASS, before Delivery/release. | Synchronous human approval. | Human reviewer reviews the full Decision Review Package; sign-off is still required before delivery/release. |

### 4.5 Switching Modes

- Switching HITL → Autonomous: pending class-M decisions may be delegated to agents; record the switch.
- Switching Autonomous → HITL: any `pending_review` decisions become blocking until human-resolved.
- Mode and gate records are in `state.json`; history is append-only.

## 5. Workflow State Machine

```text
BRIEF
  └─► PO_MAKE ─► PO_CHECK ─[PASS]─► UX_MAKE ─► UX_CHECK ─[PASS]─► ARCH_MAKE ─► ARCH_CHECK ─[PASS]─► G1
        ▲ NEEDS_WORK                  ▲ NEEDS_WORK                  ▲ NEEDS_WORK / upstream returns
        └─────────────────────────────┴─────────────────────────────┘

G1 ─► DEV_MAKE ─► DEV_CHECK ─[PASS]─► QA_MAKE ─► QA_CHECK ─[PASS]─► CONFORMANCE ─[PASS]─► SEC_MAKE ─► SEC_CHECK ─[PASS]─► G2 ─► DELIVERY
        ▲ NEEDS_WORK          │           ▲ NEEDS_WORK │               │ CONFORMANCE: FAIL      ▲ NEEDS_WORK │
        └─────────────────────┴───────────┴──────────────┴───────────────┴────────────────────────┴─────────────┘
                                    (returns to Development, or Architecture/PO/UX when defect is upstream)

BLOCKED / budget exhausted / class-H escalation ──► human reviewer (pause and resolve)
```

Verdicts and markers:

| Verdict | Meaning | Next step |
| :--- | :--- | :--- |
| `PASS` | No blocking findings; all mandatory criteria pass; evidence attached; artifact hash recorded. | Advance (or gate). |
| `NEEDS_WORK` | Blocking findings exist. | Maker revises; version increments; loop iteration + 1. |
| `BLOCKED` | Human decision, missing input, or budget exhausted. | Pause; record question/owner; resume on human input. |
| `CONFORMANCE: PASS / FAIL` | Implementation conforms (or not) to architecture. | FAIL returns to Development (or Architecture). |
| Gate `approved / rejected / changes_requested` | Human gate decision. | `rejected`/`changes_requested` re-opens the owning stage. |

**Verdict binding rule:** every review report records `target_version`, `target_sha256`, and (for code/QA/Security/Conformance) `commit_sha`. Any edit to the target artifact changes its hash and voids the PASS; the stage re-opens until re-checked.

## 6. Stage Contract Template

Each stage contract specifies:

1. **Objective** — what decision/artifact the stage exists for.
2. **Inputs** — accepted upstream artifacts + versions, constitution, decisions.
3. **Maker duties** — required sections, ID conventions, self-check expectations, clarify pass if needed.
4. **Outputs** — file paths and required frontmatter (with version/hash fields).
5. **Lane / write scope** — allowed paths from the Role Capability Matrix.
6. **Gate rubric** — criteria IDs in [`rubrics.md`](rubrics.md), blocking/advisory, plus universal cross-stage criteria.
7. **Interview focus** — question areas for the checker's interrogation.
8. **Decision policy** — which decisions may be made under the active operational mode and must be logged as `DEC-###`.
9. **Iteration budget** — loop-specific budget from `state.json`.
10. **Deterministic checks** — commands/scripts the checker must run and re-run (Development, QA, Conformance, Security).

## 7. Interrogation Protocol

Every check has two layers:

### 7.1 Gate Review (written, deterministic)

- The checker evaluates every rubric criterion as `pass`, `fail`, or `n/a` with evidence citations (artifact section/line, command output, screenshot).
- Findings are numbered (`F1`, `F2`, …) and classified `blocking` or `advisory`.
- A single unresolved blocking finding prevents `PASS`.
- The checker writes `reviews/<stage>-review-<nn>.md`, including `required_changes` (blocking actions only) and a constitution/decision check.
- The checker re-runs deterministic commands itself and attaches raw output.

### 7.2 Interrogation Interview (interactive, round-based)

After the gate review, the checker interviews the artifact's author (or human stakeholder) to resolve decisions that cannot be derived from artifacts or workspace.

- **Facts are the checker's job.** Look them up in files/docs/tools first.
- **Decisions go to the decision owner** per the operational mode: in HITL, class-M/H decisions go to the human; in Autonomous, the author agent answers and logs consequential resolutions as `DEC-###` (`pending_review`).
- **Rounds.** Batch independent questions; dependent questions go to later rounds.
- **Format.** `Q1`, `Q2`, with title, body, options, and a recommended answer that "yes" accepts.
- **Recording.** Record questions, answers, resolutions in the review report; answers changing the artifact trigger a maker revision and re-check.
- **Termination.** Done when every open decision is settled or explicitly deferred with an owner and date.

The protocol mirrors the `grilling` skill's design-tree/frontier-round format so `grill-me` can be reused.

## 8. Iteration, Loop Budgets, and Escalation

- An **iteration** = one maker revision + one checker review cycle.
- Default loop budgets (`config.maxLoopIterations` in `state.json`):

| Loop | Default | Trigger |
| :--- | :---: | :--- |
| `makerChecker` | 3 | NEEDS_WORK on any stage's maker/checker loop |
| `qaToDev` | 3 | QA defects returned to Development |
| `conformanceToDev` | 2 | Architecture conformance FAIL returned to Development/Architecture |
| `securityToDev` | 2 | Security findings returned to Development/Architecture |
| `checkerToUpstream` | 2 | Checker returns blocking findings to an earlier stage |

- Only blocking findings and the `required_changes` list are returned to the maker; advisory findings stay in the report and handoff ledger.
- At budget exhaustion without PASS, the checker issues `BLOCKED` with unresolved findings/questions and an escalation summary.
- Human actions: grant extra iterations, resolve decisions, waive advisory findings (recorded), override a decision (re-opens affected stage), reopen upstream stage.
- In Autonomous mode, budget exhaustion still escalates to a human; agents cannot self-grant more iterations.

## 9. Artifact Storage and Schemas

### 9.1 Directory Layout

```text
<project root>/
├── docs/
│   └── constitution.md                  # project-level standing principles + commands
└── sdlc/features/<feature-id>/
    ├── brief.md
    ├── state.json
    ├── decisions.md                     # decision register (DEC-###)
    ├── product/
    │   ├── prd.md
    │   └── reviews/po-review-01.md
    ├── ux/
    │   ├── ux-spec.md
    │   └── reviews/ux-review-01.md
    ├── architecture/
    │   ├── architecture.md
    │   └── reviews/
    │       ├── arch-review-01.md
    │       └── conformance-review-01.md
    ├── development/
    │   ├── dev-report.md
    │   └── reviews/dev-review-01.md
    ├── qa/
    │   ├── qa-spec.md
    │   └── reviews/qa-review-01.md
    ├── security/
    │   ├── security-report.md
    │   └── reviews/sec-review-01.md
    └── delivery/
        └── handoff.md
```

### 9.2 Artifact Frontmatter

```yaml
---
artifact: prd   # brief | prd | ux-spec | architecture | dev-report | qa-spec | security-report | conformance-review | review | handoff | decisions | constitution
feature_id: FEAT-001
stage: product  # intake | product | ux | architecture | development | qa | conformance | security | delivery | cross-stage
version: 1      # increments on every maker revision
status: draft   # draft | in_review | accepted | rejected
author_role: po-maker
inputs:
  - path: brief.md
    version: 1
  - path: docs/constitution.md
    version: 1
created: 2026-01-01T00:00:00Z
updated: 2026-01-01T00:00:00Z
---
```

Review reports additionally include `target`, `target_version`, `target_sha256`, `commit_sha`, `iteration`, `verdict`, `reviewer_role`.

### 9.3 State File (`state.json`)

```json
{
  "schemaVersion": 2,
  "featureId": "FEAT-001",
  "title": "Example feature",
  "operationalMode": "hitl",
  "config": {
    "maxIterationsPerStage": 3,
    "maxLoopIterations": {
      "makerChecker": 3,
      "qaToDev": 3,
      "conformanceToDev": 2,
      "securityToDev": 2,
      "checkerToUpstream": 2
    },
    "artifactRoot": "sdlc/features"
  },
  "constitution": { "path": "docs/constitution.md", "version": 1, "sha256": null },
  "decisions": { "path": "decisions.md", "pendingReview": 0 },
  "humanGates": {
    "G1": { "status": "pending", "reviewedBy": null, "reviewedAt": null },
    "G2": { "status": "pending", "reviewedBy": null, "reviewedAt": null }
  },
  "currentStage": "product",
  "stages": { "...": "see docs/templates/state.json for the full example" },
  "history": [
    { "at": "2026-01-01T00:00:00Z", "event": "feature_created", "stage": "product" }
  ]
}
```

Stage entries carry `status`, `iteration`, `artifact`, `artifactVersion`, `artifactHash`, `lastReview`, `verdict`, and loop counters where relevant. `conformance` is a stage entry with `targetCommit` and verdict.
Stage statuses: `pending | in_progress | in_review | needs_work | accepted | skipped | blocked`.
Gate statuses: `pending | approved | rejected | changes_requested`.
Full example: [`templates/state.json`](templates/state.json).

### 9.4 ID and Traceability Conventions

- Requirements: `FR-001`; acceptance criteria: `AC-001`.
- UX: flows `UF-001`, screens `SCR-001`, components `CMP-001`.
- Architecture: blocks `BLK-001`, contracts `CON-001`, decisions `ADR-001`.
- Engineering: tasks `TASK-001`, tests `TEST-001`.
- QA defects: `DEF-001`; threats: `THR-001`; vulnerabilities: `VUL-001`; cross-stage decisions: `DEC-001`.
- Traceability rules:
  - Every `FR-###` has ≥ 1 testable `AC-###`.
  - Every `FR-###`/`AC-###` maps to UX flow/screen unless UX skipped.
  - Every UX screen/flow maps to ≥ 1 `FR-###` or is explicitly supporting/brand.
  - Every `FR-###`, `AC-###`, and UX element maps to ≥ 1 block and contract where applicable.
  - Every `FR-###` and contract maps to ≥ 1 task and ≥ 1 automated test.
  - Every `AC-###` maps to QA execution evidence or approved waiver.
  - Every threat has mitigation mapped to a block/control or accepted risk; every vulnerability has severity/owner/status.
  - Every consequential decision has a `DEC-###` linked to affected artifacts; every deviation from constitution/architecture has a decision record.
  - Orphan IDs fail the relevant gate.

### 9.5 Gate Binding and Invalidation

- `artifactHash` is SHA-256 of the artifact file (or canonical artifact bundle) recorded at review time; `commit_sha` is recorded for implementation/QA/Conformance/Security.
- A checker must confirm the hash matches the current artifact before recording a verdict.
- Editing an accepted artifact bumps `version`, changes the hash, and re-opens its stage (status `in_progress`), invalidating downstream passes that depended on it.
- Human override of a decision triggers the same invalidation for affected stages.

## 10. Skill Packaging (Next Deliverable)

Target format: Agent Skills (`SKILL.md` directory), portable across Pi, Claude Code, and other Agent Skills hosts.

Proposed layout:

```text
skills/sdlc-harness/
├── SKILL.md                      # entry/router: mode selection, stage & role, next step
├── references/
│   ├── operational-modes.md
│   ├── decision-governance.md
│   ├── stages/product.md
│   ├── stages/ux.md
│   ├── stages/architecture.md
│   ├── stages/development.md
│   ├── stages/qa.md
│   ├── stages/conformance.md
│   ├── stages/security.md
│   ├── interrogation.md
│   ├── rubrics.md
│   └── state-and-artifacts.md
└── templates/
    ├── constitution.md
    ├── decisions.md
    ├── brief.md
    ├── prd.md
    ├── ux-spec.md
    ├── architecture.md
    ├── dev-report.md
    ├── qa-spec.md
    ├── security-report.md
    ├── conformance-review.md
    ├── review-report.md
    ├── handoff.md
    └── state.json
```

Packaging rules:

- Single entry skill with on-demand references so only the active stage/rubric loads.
- Context budget: each role loads its contract, rubric, templates, `constitution.md`, `decisions.md` (filtered to its stage), and only the upstream artifacts it needs. Project commands live once in `constitution.md`.
- Role lanes and mode rules are stated in each role prompt; host-level hooks/permissions enforce them where available and are documented as a host capability.
- Mode selection is part of the entry skill: ask/config `hitl` or `autonomous`, record in `state.json`, apply decision classes and gates.

## 11. Validating the Harness Itself

Pilot with 1–2 real features and track:

- **First-pass gate rate** per stage (iteration 1 pass rate).
- **Iterations per loop** and recurring findings (rubric/template improvement signals).
- **Escaped defects** caught by later stages that an earlier gate should have caught.
- **Conformance/security return rate** and rework loops.
- **Decision override rate** and pending human-review decisions (mode effectiveness).
- **Gate invalidation rate** (edits after PASS).
- **Handoff rework** and cycle time per stage.

No benchmark/scorecard platform is in scope; evaluation-harness ideas remain deferred until the workflow skill is validated.

## 12. Open Decisions

| # | Decision | Default / recommendation | Status |
| :--- | :--- | :--- | :--- |
| O1 | UX stage required for non-UI features? | Skippable with recorded rationale + human approval | Proposed |
| O2 | Engineering structure | Sequential maker/checker roles: Architecture → Development → QA → Conformance → Security | Implemented in v0.3; confirm |
| O3 | Interview participant | Checker interviews artifact author; HITL routes class-M/H to human; Autonomous logs decisions for later review | Updated in v0.3 |
| O4 | Artifact root location | `sdlc/features/` in the host project, configurable | Proposed |
| O5 | Packaging | Single entry skill + on-demand references | Proposed |
| O6 | Maker/checker identity | Different contexts; checker fresh context; model may differ | Proposed |
| O7 | Conformance placement | After QA and before Security | Proposed |
| O8 | Architect upstream verification authority | Architect may return PRD/UX artifacts with blocking findings | Proposed |
| O9 | Default operational mode | `hitl`; `autonomous` opt-in per feature | Proposed |
| O10 | Per-loop budgets | Defaults in §8; configurable per feature | Proposed |
| O11 | G2 in Autonomous mode | Human sign-off still required before delivery/release | Proposed |

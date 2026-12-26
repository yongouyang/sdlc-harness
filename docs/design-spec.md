# SDLC Harness — Design Specification

**Status:** Draft v0.2 (design stage)
**Scope:** Design spec only. The reusable skill package is the next deliverable.

## 1. Purpose

`sdlc-harness` is a reusable, agent- and model-agnostic workflow pattern for moving a feature from idea to delivery through explicit persona stages:

1. **Product Owner (PO)** — turns a feature brief into functional specifications.
2. **UX Designer** — turns the functional specs into web and mobile designs, flows, and interaction specifications.
3. **Engineering & Delivery** — expands into four specialized personas:
   - **Architect** — verifies the PO and UX artifacts for feasibility and consistency, defines the system architecture, flow diagrams, contracts, and building blocks.
   - **Developer** — implements the building blocks according to the architecture and writes automated unit/component tests mapped to acceptance criteria.
   - **QA** — verifies the feature by inspecting and running automated component/integration/e2e tests against acceptance criteria.
   - **Security Expert** — verifies the cybersecurity posture of the architecture and implementation, including vulnerabilities introduced by the changes.

Every persona role has a **Maker** (produces the artifact or verification) and an independent **Checker** (verifies the work against acceptance criteria), with:

- explicit stage contracts (inputs, outputs, acceptance criteria),
- a deterministic **gate review** against a rubric,
- an **interrogation interview** that stress-tests assumptions and surfaces missing decisions,
- bounded maker → checker **iteration loops**,
- structured handoff artifacts so the next persona can begin without tribal knowledge.

The pattern is packaged as a reusable Agent Skill so any team can adopt it with their own tools.

## 2. Core Principles

- **Explicit stage contracts.** Every stage declares its inputs, outputs, rubric, and exit criteria.
- **Maker/Checker separation.** The checker never edits the artifact and never accepts the maker's self-report. The checker works from a fresh context and produces evidence-backed findings.
- **Deterministic gates first, judgement second.** Rubrics use observable pass/fail criteria with evidence citations. The interview handles ambiguity the rubric cannot.
- **Bounded iteration.** Each stage allows a configurable number of maker/checker iterations (default 3), after which the stage escalates to a human.
- **Traceable artifacts.** Requirements, UX elements, architectural blocks/contracts, tasks, tests, and security findings share IDs across stages so coverage is auditable.
- **Human owns decisions; agents own facts.** Checkers retrieve facts from the workspace/tools themselves. Decisions and trade-offs belong to the artifact author or human stakeholder.
- **Verification is independent and layered.** Developer tests prove code behavior; QA independently runs component/integration/e2e verification; Security independently checks threats and vulnerabilities.
- **Portable.** Artifacts are plain Markdown with YAML frontmatter plus a small JSON state file. No tool, agent, or model is assumed.

## 3. Roles and Stages

| Stage | Maker | Checker | Primary Artifact |
| :--- | :--- | :--- | :--- |
| Intake | Requester / PO Maker | — | `brief.md` (optional; PO Maker drafts it from the request if absent) |
| Product (`product`) | PO Maker | PO Checker | `product/prd.md` |
| UX (`ux`) | UX Maker | UX Checker | `ux/ux-spec.md` (+ linked designs) |
| Architecture (`architecture`) | Architect Maker | Architect Checker | `architecture/architecture.md` |
| Development (`development`) | Developer Maker | Developer Checker | `development/dev-report.md` + implementation diff + unit/component tests |
| QA (`qa`) | QA Maker | QA Checker | `qa/qa-spec.md` + integration/e2e tests + execution evidence |
| Security (`security`) | Security Maker | Security Checker | `security/security-report.md` |
| Delivery (`delivery`) | Engineering (Architect or Developer) | Human / release owner | `delivery/handoff.md` |

Stage-specific rules:

- **Product Stage** produces the PRD: problem, goals, personas, functional requirements (`FR-###`) each with testable acceptance criteria (`AC-###`), non-functional requirements, scope, assumptions, risks, open questions.
- **UX Stage** consumes the accepted PRD and produces the UX spec for **web and mobile**: flows, screen specs, all interaction states, responsive rules, accessibility requirements, microcopy, component/token usage, and a traceability matrix to `FR-###` / `AC-###`.
- **Architecture Stage** begins with an explicit **upstream verification** of the accepted PRD and UX spec (feasibility, contradictions, unstated constraints, platform/tech risks). It then produces the architecture: system context and boundaries, architecture/component diagrams, runtime flow diagrams, building blocks (`BLK-###`), interface and API/event contracts (`CON-###`), data model, technology choices/ADRs, NFR strategy, verification strategy, and rollout/rollback approach. Blocking upstream defects are raised back to PO/UX before design proceeds.
- **Development Stage** implements the architecture: code changes, unit and component tests (`TEST-###`) mapped to `AC-###`, and a developer report with deterministic evidence (lint, typecheck, unit/component tests, build) plus traceability to tasks (`TASK-###`) and architectural blocks.
- **QA Stage** independently verifies the feature: produces the QA plan and acceptance-coverage matrix, authors/extends component, integration, and e2e tests where needed, runs them, records execution evidence, and logs defects with severity. QA sign-off requires every `AC-###` to have mapped passing verification or an approved waiver.
- **Security Stage** verifies cybersecurity: threat model (`THR-###`), architecture security review, authn/authz and data-flow checks, SAST/SCA/secret scans, vulnerability findings (`VUL-###`) with severity and remediation, and a sign-off verdict with residual risk. Blocking findings return to Development or Architecture.
- **Delivery** assembles the handoff package with accepted versions, verification evidence, traceability summary, and known debts.

If a feature has no UI surface, the UX stage may be marked `skipped` in `state.json` with a recorded rationale and human approval. QA and Security are mandatory for every feature unless explicitly waived by a human with rationale.

## 4. Workflow State Machine

```text
BRIEF
  └─► PO_MAKE ──► PO_CHECK ──[PASS]─► UX_MAKE ──► UX_CHECK ──[PASS]─► ARCH_MAKE ──► ARCH_CHECK ──[PASS]─►
        ▲            │                    ▲            │                    ▲             │
        └─NEEDS_WORK─┘                    └─NEEDS_WORK─┘                    └─NEEDS_WORK─┘

      DEV_MAKE ──► DEV_CHECK ──[PASS]─► QA_MAKE ──► QA_CHECK ──[PASS]─► SEC_MAKE ──► SEC_CHECK ──[PASS]─► DELIVERY
        ▲            │                    ▲           │                    ▲            │
        └─NEEDS_WORK─┘                    └─NEEDS_WORK┘                    └─NEEDS_WORK─┘
                     │                                    │                             │
                     └──────────── BLOCKED / MAX ITERATIONS ───────────────────────────┘
                                              (escalate to human)
```

Checker verdicts:

| Verdict | Meaning | Next step |
| :--- | :--- | :--- |
| `PASS` | No blocking findings; all mandatory rubric criteria pass. | Advance to next stage. |
| `NEEDS_WORK` | One or more blocking findings; maker can fix within the stage. | Maker revises, new artifact version, re-check (iteration + 1). |
| `BLOCKED` | Requires a human decision, missing input, or iteration limit reached. | Pause stage; record question/owner; resume on human input. |

Cross-stage returns are allowed: QA or Security can re-open Development or Architecture; Architecture can return the PRD/UX spec to Product/UX. Every re-open is recorded in `state.json` history. QA and Security may run sequentially (default) or in parallel after Development if the host supports it; sequential is the reference model for state tracking.

## 5. Stage Contract Template

Each stage contract specifies:

1. **Objective** — what decision/artifact the stage exists for.
2. **Inputs** — accepted upstream artifacts and required versions.
3. **Maker duties** — required artifact sections, ID conventions, self-check expectations.
4. **Outputs** — file paths and required frontmatter.
5. **Gate rubric** — criteria IDs defined in [`rubrics.md`](rubrics.md), each marked blocking or advisory.
6. **Interview focus** — question areas for the checker's interrogation.
7. **Iteration limit** — defaults to 3 unless overridden in `state.json`.
8. **Deterministic checks** — commands/scripts the checker must run (Development, QA, Security stages).

Detailed per-stage contracts and rubrics live in [`rubrics.md`](rubrics.md).

## 6. Interrogation Protocol

Every check has two layers:

### 6.1 Gate Review (written, deterministic)

- The checker evaluates every rubric criterion as `pass`, `fail`, or `n/a`, citing evidence (artifact section, line, screenshot, command output).
- Findings are numbered (`F1`, `F2`, …) and classified `blocking` or `advisory`.
- A single unresolved blocking finding means the verdict cannot be `PASS`.
- The checker writes the result to `reviews/<stage>-review-<nn>.md` using the review template.

### 6.2 Interrogation Interview (interactive, round-based)

After the gate review, the checker interviews the artifact's author (or human stakeholder) to resolve decisions that cannot be derived from the artifacts or workspace.

Rules:

- **Facts are the checker's job.** Look them up in files, docs, or tools before asking. Never ask the author for something derivable from the workspace.
- **Decisions are the author's/human's job.** Put each open decision to them with your recommended answer.
- **Rounds.** Batch independent questions into one round; questions that depend on another open answer belong to a later round.
- **Format.** Number questions (`Q1`, `Q2`), state the question title and body, include options where helpful, and give a recommended answer that "yes" would accept.
- **Recording.** Record questions, answers, and resolved decisions in the review report. Answers that change the artifact must trigger a maker revision and re-check.
- **Termination.** The interview is done when every open decision is settled or explicitly deferred with an owner and date. Unresolved blocking decisions prevent `PASS`.

The protocol intentionally mirrors the `grilling` skill's design-tree/frontier-round format so the existing `grill-me` skill can be reused for the interview layer.

## 7. Iteration and Escalation

- An **iteration** = one maker revision + one checker review cycle.
- Default maximum: **3 iterations per stage** (`config.maxIterationsPerStage` in `state.json`).
- At the limit without `PASS`, the checker issues `BLOCKED` with a summary of unresolved findings and questions.
- A human can: grant additional iterations, resolve blocking decisions, waive advisory findings (recorded with rationale), or reopen an upstream stage.
- Advisory findings never block advancement; they are carried into the handoff report as known debts.

## 8. Artifact Storage and Schemas

### 8.1 Directory Layout

```text
sdlc/features/<feature-id>/
├── brief.md
├── state.json
├── product/
│   ├── prd.md
│   └── reviews/po-review-01.md
├── ux/
│   ├── ux-spec.md
│   └── reviews/ux-review-01.md
├── architecture/
│   ├── architecture.md
│   └── reviews/arch-review-01.md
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

The root (`sdlc/features/`) is configurable. Designs can live beside the UX spec or be linked (e.g., Figma URLs); architecture diagrams are checked in as text-based diagrams (Mermaid/PlantUML) or stable image files. Links must be stable and accessible to the next stage.

### 8.2 Artifact Frontmatter

All Markdown artifacts use YAML frontmatter:

```yaml
---
artifact: prd            # brief | prd | ux-spec | architecture | dev-report | qa-spec | security-report | review | handoff
feature_id: FEAT-001
stage: product           # intake | product | ux | architecture | development | qa | security | delivery
version: 1               # increments on every maker revision
status: draft            # draft | in_review | accepted | rejected
author_role: po-maker    # <stage>-maker / <stage>-checker / requester
inputs:                  # upstream artifacts + versions consumed
  - path: brief.md
    version: 1
created: 2026-01-01T00:00:00Z
updated: 2026-01-01T00:00:00Z
---
```

Review reports add `target`, `target_version`, `iteration`, `verdict`, and `reviewer_role`.

### 8.3 State File (`state.json`)

Machine-readable source of truth for progress, versions, verdicts, and history:

```json
{
  "schemaVersion": 1,
  "featureId": "FEAT-001",
  "title": "Example feature",
  "config": { "maxIterationsPerStage": 3 },
  "currentStage": "architecture",
  "stages": {
    "product": {
      "status": "accepted",
      "iteration": 1,
      "artifact": "product/prd.md",
      "artifactVersion": 1,
      "lastReview": "product/reviews/po-review-01.md",
      "verdict": "PASS"
    },
    "architecture": {
      "status": "in_review",
      "iteration": 1,
      "artifact": "architecture/architecture.md",
      "artifactVersion": 1,
      "lastReview": "architecture/reviews/arch-review-01.md",
      "verdict": null
    }
  },
  "history": [
    { "at": "2026-01-01T00:00:00Z", "event": "stage_started", "stage": "product" }
  ]
}
```

Stage statuses: `pending | in_progress | in_review | needs_work | accepted | skipped | blocked`.
The full schema and example live in [`templates/state.json`](templates/state.json).

### 8.4 ID and Traceability Conventions

- Functional requirements: `FR-001`, `FR-002`, … (stable, never renumbered).
- Acceptance criteria: `AC-001`, `AC-002`, … scoped under each FR.
- UX flows: `UF-001`; screens: `SCR-001`; components: `CMP-001`; states referenced by name per screen.
- Architectural blocks: `BLK-001`; contracts (API/event/schema): `CON-001`; architecture decisions: `ADR-001`.
- Engineering tasks: `TASK-001`; automated tests: `TEST-001`.
- QA defects: `DEF-001`; security threats: `THR-001`; vulnerabilities: `VUL-001`.
- Traceability rules:
  - Every `FR-###` must have ≥ 1 testable `AC-###`.
  - Every `FR-###`/`AC-###` must map to ≥ 1 UX flow/screen (unless UX skipped).
  - Every UX screen/flow must map to ≥ 1 `FR-###` or be explicitly marked as supporting/brand.
  - Every `FR-###`, `AC-###`, and UX element must map to ≥ 1 architecture block (`BLK-###`) and, where interface-crossing, ≥ 1 contract (`CON-###`).
  - Every `FR-###` and architecture contract must map to ≥ 1 development task (`TASK-###`) and ≥ 1 automated test (`TEST-###`).
  - Every `AC-###` must map to QA verification evidence (test id + execution result) or an approved waiver.
  - Every threat (`THR-###`) must have a mitigation mapped to a block/control or an accepted risk; every vulnerability (`VUL-###`) must have severity, owner, and status.
  - Orphan IDs fail the relevant gate.

## 9. Skill Packaging (Next Deliverable)

Target format: Agent Skills (`SKILL.md` directory), portable across Pi, Claude Code, and other Agent Skills hosts.

Proposed package layout:

```text
skills/sdlc-harness/
├── SKILL.md                      # entry/router: explains workflow, chooses stage & role
├── references/
│   ├── stages/product.md
│   ├── stages/ux.md
│   ├── stages/architecture.md
│   ├── stages/development.md
│   ├── stages/qa.md
│   ├── stages/security.md
│   ├── interrogation.md
│   ├── rubrics.md
│   └── state-and-artifacts.md
└── templates/
    ├── brief.md
    ├── prd.md
    ├── ux-spec.md
    ├── architecture.md
    ├── dev-report.md
    ├── qa-spec.md
    ├── security-report.md
    ├── review-report.md
    ├── handoff.md
    └── state.json
```

Design choice: a **single entry skill with on-demand reference files**, rather than many separate skills, so the model only loads the stage/rubric it needs. Role prompts (maker vs checker) are selected by the entry skill. Confirm in validation before implementation.

## 10. Validating the Harness Itself

Pilot with 1–2 real features and track:

- **First-pass gate rate** per stage (how often maker output passes the rubric on iteration 1).
- **Iterations per stage** and which findings recur (rubric/template improvement signals).
- **Escaped defects** — issues caught by a later stage that an earlier gate should have caught.
- **Handoff rework** — questions the next role must ask after handoff.
- **Cycle time per stage**.

No benchmark/scorecard platform is in scope for this version; the previous evaluation-harness ideas are deferred until the workflow skill is validated.

## 11. Open Decisions

| # | Decision | Default / recommendation | Status |
| :--- | :--- | :--- | :--- |
| O1 | UX stage required for non-UI features? | Skippable with recorded rationale + human approval | Proposed |
| O2 | Engineering structure | Four sequential maker/checker roles: Architecture → Development → QA → Security | Accepted by v0.2 direction; confirm ordering |
| O3 | Are interviews always human-in-the-loop, or maker-as-author? | Checker interviews artifact author; human joins for product/scope decisions and escalations | Proposed |
| O4 | Artifact root location | `sdlc/features/` in the host project, configurable | Proposed |
| O5 | Packaging: one entry skill + references vs multiple skills | Single entry skill + references | Proposed |
| O6 | Do makers and checkers use the same agent identity? | Must be different contexts (fresh context for checker); model may differ | Proposed |
| O7 | QA and Security sequencing | Sequential: Development → QA → Security; parallel allowed if host supports it | Proposed |
| O8 | Architect upstream verification authority | Architect may return PRD/UX artifacts with blocking findings before architecture begins | Proposed |

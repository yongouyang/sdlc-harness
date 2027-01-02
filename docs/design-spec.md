# SDLC Harness — Design Specification

**Status:** Draft v0.5 (design decisions recorded)
**Scope:** Design spec only. The reusable skill package is the next deliverable.

## 1. Purpose

`sdlc-harness` is a reusable, agent- and model-agnostic workflow pattern for moving a feature from idea to delivery through explicit persona stages:

1. **Product Owner (PO)** — turns a feature brief into functional specifications.
2. **UX Designer** — turns the functional specs into web and mobile designs, flows, and interaction specifications.
3. **Engineering & Delivery** — composed of three personas:
   - **Architect** — verifies the PO and UX artifacts for feasibility and consistency, defines the system architecture, flow diagrams, contracts, and building blocks.
   - **Developer** — implements the architecture and owns **QA verification and security verification** for the change: automated tests (unit/component/integration/e2e), acceptance coverage, defect handling, threat modeling, security scans, and remediation.
   - **PR Reviewer** — performs an **independent Pull Request review in a separate git worktree**, reviews the diff and evidence, posts PR feedback where integration is available, assigns a **Low / Medium / High risk rating**, and applies risk-based approval rules (Low may be approved as the human when all checks pass; Medium and High require human review).

Every persona role has a **Maker** (produces the artifact or review) and an independent **Checker** (verifies the work against acceptance criteria), with explicit stage contracts, a project constitution, deterministic gate reviews, interrogation interviews, bounded per-loop iteration, and structured handoffs.

The workflow supports two **operational modes** — **HITL (Human in the Loop)** and **Autonomous** — governing who makes decisions and how decisions are reviewed. In both modes, consequential decisions are recorded and presented to a human reviewer.

The pattern is packaged as a reusable Agent Skill so any team can adopt it with their own tools.

## 2. Core Principles

- **Explicit stage contracts.** Every stage declares inputs, outputs, rubric, lane/write scope, evidence requirements, and exit criteria.
- **Maker/Checker separation.** The checker never edits the artifact and never accepts the maker's self-report. The checker works from a fresh context and produces evidence-backed findings.
- **Constitution governs.** A project-level `docs/constitution.md` declares standing principles (quality, testing, stack rules, security baselines, commands, pre-authorized actions). Every checker verifies conformance; deviations require a recorded decision.
- **Deterministic gates first, judgement second.** Rubrics use observable pass/fail criteria with evidence citations. The interview handles ambiguity the rubric cannot.
- **Decisions are recorded.** Every consequential decision or assumption is recorded as `DEC-###` with options, decision, rationale, evidence, risk, reversibility, owner, and review status.
- **Bounded iteration.** Each loop has an explicit iteration budget; exhausting it escalates to a human. Feedback to makers is limited to blocking findings and a `required_changes` list.
- **Traceable artifacts.** Requirements, UX elements, architectural blocks/contracts, tasks, tests, decisions, defects, threats, and PR findings share IDs across stages so coverage is auditable.
- **Evidence or it didn't happen.** A gate cannot pass on claims. Checkers re-run declared deterministic commands themselves and attach raw output; missing evidence is a failed criterion.
- **Verdicts are bound to artifact state.** A verdict records the artifact version/hash and commit SHA. Editing an artifact or pushing a new commit invalidates prior PASS/approval and re-opens the relevant stage/review.
- **Role lanes are enforced.** Checkers are read-only; makers write only their stage's paths; the PR Reviewer never edits code. Host hooks/permissions enforce lanes where available; otherwise the checker audits lane compliance.
- **Independent PR review in an isolated worktree.** The PR Reviewer evaluates the PR from a separate worktree checked out at the PR head/base commits, re-runs CI/tests, and does not rely on the developer's environment.
- **Risk-based human oversight.** Risk is rated Low, Medium, or High based on complexity, blast radius, sensitive areas, and verification confidence. Low-risk PRs with all CI/build/tests passing and no blocking findings may be approved by the PR Reviewer acting as the human. Medium-risk PRs require additional feedback and some human review. High-risk PRs require detailed feedback and human review of impact and quality.
- **Human owns outcomes; agents own facts.** Decision authority depends on the operational mode and decision class; class-H decisions always require humans.
- **Portable.** Artifacts are plain Markdown with YAML frontmatter plus a small JSON state file. No tool, agent, or model is assumed.

## 3. Roles and Stages

| Stage / Checkpoint | Maker | Checker | Primary Artifact |
| :--- | :--- | :--- | :--- |
| Intake | Requester / PO Maker | — | `brief.md` |
| Product (`product`) | PO Maker | PO Checker | `product/prd.md` |
| UX (`ux`) | UX Maker | UX Checker | `ux/ux-spec.md` (+ linked designs) |
| Architecture (`architecture`) | Architect Maker | Architect Checker | `architecture/architecture.md` |
| Human Gate G1 | Human reviewer | — | Decision Review Package (recorded in `state.json`) |
| Development (`development`) | Developer Maker (implementation + QA + Security) | Developer Checker | `development/dev-report.md` + implementation diff + automated tests + QA/security evidence |
| PR Review (`prReview`) | PR Reviewer Maker | PR Reviewer Checker | `pr-review/pr-review.md` + PR feedback thread (when integration available) |
| Human Gate G2 (risk-based) | Human reviewer (Medium/High); auto-satisfied by PR Reviewer approval for Low | — | Approval recorded in `state.json` / PR review |
| Delivery (`delivery`) | Engineering (Architect or Developer) | Human / release owner | `delivery/handoff.md` |

Stage rules:

- **Product** produces the PRD: problem, goals, personas, functional requirements (`FR-###`) with testable acceptance criteria (`AC-###`), numeric NFRs, scope, assumptions, risks, open questions, scenario coverage.
- **UX** consumes the accepted PRD and produces the web + mobile UX spec: flows, screen specs, all states, responsive rules, accessibility, microcopy, components/tokens, traceability, open questions.
- **Architecture** starts with explicit **upstream verification** of PRD + UX (feasibility, contradictions, missing constraints). It then produces context/boundaries, diagrams, building blocks (`BLK-###`), contracts (`CON-###`), data model, ADRs, NFR mapping, verification strategy, capacity/cost (proportional), rollout/rollback. Blocking upstream gaps return to PO/UX.
- **Development** is the Developer persona and covers implementation, QA, and security:
  - **Implementation:** code changes consistent with architecture blocks/contracts, tasks (`TASK-###`) and traceability to `FR-###`/`AC-###`. Tasks form a task graph of vertical tracer-bullet slices with declared acyclic blocking edges, prefactors first, and expand-contract for wide refactors; execution records the mode (sequential default/fallback, or optional capability-gated parallel worktrees on an integration branch) and binds final integrated checks to the recorded head commit.
  - **QA verification (embedded):** test plan, acceptance coverage matrix, unit/component/integration/e2e tests (`TEST-###`), test-first RED→GREEN evidence, execution results, defects (`DEF-###`) with severity, residual risk. QA is not a separate stage; the Developer Maker produces this evidence and the Developer Checker independently verifies it.
  - **Security verification (embedded):** threat model (`THR-###`), authn/authz verification, input validation, secret handling, SAST/SCA/secret scans, sensitive data handling, hardening, findings (`VUL-###`) with severity/CVSS and remediation, authorized scope, sign-off. Security is not a separate stage; the Developer Maker performs it and the Developer Checker verifies it.
  - Deterministic checks (lint, typecheck, all test levels, build, security scans) must be run and attached; the Developer Checker re-runs them.
- **PR Review** is an independent review of the Pull Request by the PR Reviewer persona:
  - Work happens in a **separate git worktree** checked out at the PR base/head commits; the reviewer has read-only access to code and tests and must not modify the branch, tests, or history.
  - Runs the **Standards** and **Spec** axes per the skill's `references/two-axis-review.md`, reported in separate sections with a one-line summary each and no cross-axis merging or reranking; the Standards axis applies repository standards and the fixed Fowler smell baseline (judgement calls), excluding tooling-enforced rules.
  - Independently re-runs CI/build/lint/typecheck/tests and inspects the diff, architecture conformance, test adequacy, QA evidence, and security evidence.
  - Produces structured PR feedback (inline findings mapped to files/lines and a summary) and posts it to the PR when a PR integration is available (e.g., `gh`, API, MCP); otherwise the report is presented to the human reviewer and marked `feedback_posted: false`.
  - Assigns a **risk rating (Low / Medium / High)** with rationale based on the risk rubric in [`rubrics.md`](rubrics.md), and returns a verdict per the approval rules below.
  - The PR Reviewer Checker audits the PR Reviewer Maker's findings, risk rating, approval eligibility, and evidence in a fresh context.
- **Risk-based PR approval policy:**

| Risk | Required PR feedback | CI / build / tests | Approval path |
| :--- | :--- | :--- | :--- |
| **Low** | Summary review + findings (inline comments optional). | All required CI checks, build, lint/typecheck, and all tests pass; no blocking findings. | PR Reviewer may **APPROVE as the human**. G2 is auto-satisfied; merge may proceed. If any check fails or blocking finding exists → `CHANGES_REQUESTED`. |
| **Medium** | Additional PR feedback expected: summary + considerations/risks + findings. | All required checks pass; no blocking findings. | Verdict `HUMAN_REVIEW_REQUIRED`. **Some human review required** — targeted review of flagged areas/files + explicit human approval before merge. G2 requires human sign-off. |
| **High** | Detailed PR feedback: inline comments + summary covering impact, design, tests, security, migration/rollback, risks. | All required checks pass; no unresolved high/critical findings. | Verdict `HUMAN_REVIEW_REQUIRED`. **Human review required** to assess impact and quality; explicit human approval before merge. G2 requires human sign-off. |

  In all risk levels, failing CI/build/tests or any blocking finding results in `CHANGES_REQUESTED` and return to Development; the PR is re-reviewed after pushes. The PR Reviewer never merges; for Low risk it records approval as the human per policy. Human override of a risk rating or approval decision is recorded (`DEC-###` / gate record) and invalidates prior approval.
- **Human Gate G1** occurs after Architecture PASS and before Development. **G2** is the PR merge/release approval: auto-satisfied for Low risk per the policy above, human-approved for Medium/High.
- **Delivery** assembles the handoff package with accepted versions, hashes, verification evidence, risk rating, decision summary, traceability, and known debts.

UX may be marked `skipped` with rationale and human approval for non-UI features. Development, PR Review, and the risk-based G2 decision are mandatory for every change.

### 3.1 Role Capability Matrix (Lanes)

| Role | Allowed writes | Read-only elsewhere |
| :--- | :--- | :--- |
| PO Maker | `product/prd.md`, `decisions.md` | All other artifacts |
| PO Checker | `product/reviews/*` | Everything |
| UX Maker | `ux/ux-spec.md`, linked design files, `decisions.md` | All other artifacts |
| UX Checker | `ux/reviews/*` | Everything |
| Architect Maker | `architecture/architecture.md`, `decisions.md`, ADRs | All other artifacts |
| Architect Checker | `architecture/reviews/*` | Everything |
| Developer Maker | Implementation paths, all automated test files, `development/dev-report.md`, `decisions.md` | Must not edit accepted PRD/UX/architecture artifacts |
| Developer Checker | `development/reviews/*` | Everything |
| PR Reviewer Maker | `pr-review/pr-review.md`, PR comments via PR integration (when available), `decisions.md` review annotations | **Read-only on code/tests/branch/history** |
| PR Reviewer Checker | `pr-review/reviews/*` | Everything |
| Delivery Maker | `delivery/handoff.md` | Everything else |
| Human reviewer | Gate status, PR approval, decision review annotations | — |

Enforcement: use host-level hooks/permissions (e.g., sandboxed subagent tools, write path restrictions, separate worktree) where available. Where enforcement is unavailable, checkers must verify no out-of-lane files changed and report it as a blocking finding. The PR Reviewer must record the worktree path and base/head commit SHAs used for the review.

## 4. Operational Modes: HITL and Autonomous

The feature's `operationalMode` is set in `state.json` and defaults to **`autonomous`**. It applies to decision authority — not to maker/checker independence or the PR risk-based approval policy. HITL mode is engaged only when:
1. **Agent-initiated:** a maker or checker has a question or uncertainty that cannot be resolved from artifacts, workspace, or tools and needs an interactive human decision; or
2. **Human-initiated:** the human operator explicitly requests HITL mode (per feature, stage, or decision).

Every transition records `hitl_triggered` / `mode_changed` in history with actor, reason, scope, and timestamp.

### 4.1 Mode Definitions

| Mode | Decision model | Human involvement |
| :--- | :--- | :--- |
| **HITL** (triggered or explicitly requested) | Agents present options + recommendation; humans decide class-M and class-H decisions. Only class-L decisions are agent-made. | Human participates in interviews, approves decisions as they arise, approves G1 synchronously, and performs required human PR review (Medium/High risk). |
| **Autonomous** (default) | Agents make class-L and class-M decisions, record them in `decisions.md` as `DEC-###` with rationale, and present the decision register to the human reviewer. If an agent is uncertain or must ask a question, it triggers HITL for that decision instead of guessing. Class-H decisions still require human approval unless explicitly pre-authorized. | Human reviewer reviews the Decision Review Package at G1 (asynchronous) and receives PR decision/risk packages; may override any decision; overrides re-open affected stages. **Risk-based human PR review still applies: Low risk may be approved by PR Reviewer, Medium/High require human approval.** |

In both modes the **human reviewer receives a Decision Review Package** containing:
- accepted artifacts and versions/hashes,
- `decisions.md` filtered to medium/high risk and `pending_review` decisions,
- unresolved questions/assumptions and escalation items,
- verdicts, open advisory findings, PR risk rating, and PR feedback summary.

### 4.2 Decision Classes

| Class | Definition | Examples | HITL | Autonomous |
| :--- | :--- | :--- | :--- | :--- |
| **L** (low impact) | Reversible, local, derivable from accepted artifacts/constitution. | Naming, formatting, file layout inside a block, low-risk implementation detail. | Agent decides; log if non-obvious. | Agent decides; log if non-obvious. |
| **M** (consequential) | Affects scope interpretation, design approach, UX behavior, architecture option, priorities, test strategy, or cross-stage contracts. | Choosing an API shape among feasible options, selecting a UX pattern, deferring an edge case, choosing a test level. | Human decides (options + recommended answer) before dependent work proceeds. | Agent decides, logs `DEC-###`, status `pending_review`; presented at G1/G2. |
| **H** (high impact / irreversible) | Destructive or irreversible actions, production deploy, spend, legal/compliance/privacy risk acceptance, security exception, breaking public API, data deletion, changing the constitution. | Deploying to prod, deleting data, accepting a high vulnerability, changing auth model. | Human approval required. | Human approval required unless explicitly pre-authorized in `constitution.md` with scope. |

### 4.3 Decision Register and Review

- All class-M/H decisions are stored in `decisions.md` with `DEC-###` IDs and statuses: `pending_review | accepted | overridden | superseded`.
- In HITL, a class-M decision has `decidedBy` the human reviewer; in Autonomous, `decidedBy` the agent role, and the status remains `pending_review` until the human reviewer accepts or overrides it.
- The human can accept, override, or reopen. An override updates the decision, re-opens the earliest affected stage, bumps the artifact version, and invalidates prior PASS hashes.
- Checkers must verify that decisions are recorded, consistent with artifacts/constitution, and that no class-M/H decision was silently made without a record.
- PR risk rating is a review determination recorded with rationale; downgrading a risk rating after human review requires a recorded human decision.

### 4.4 Human Gates

| Gate | When | HITL | Autonomous |
| :--- | :--- | :--- | :--- |
| **G1 — Design approval** | After Architecture gate PASS, before Development. | Synchronous: human approves architecture + UX + PRD + decisions before Development starts. | Asynchronous: Decision Review Package delivered to human reviewer; record G1 `pending` while Development may proceed unless a class-H decision or flagged blocker is open (never `auto_approved`). |
| **G2 — PR merge / release approval** | After PR Review completes and verdict is issued. | Low risk + checks green + no blocking findings → PR Reviewer approval auto-satisfies G2. Medium/High → human approval required (targeted for Medium; impact/quality review for High). | Same risk-based rule: Low may be auto-approved by PR Reviewer; Medium/High require human approval. |

### 4.5 Switching Modes

- **Default / Autonomous:** agents decide class-L and class-M and record `DEC-###`; if uncertain or blocked on a question, they trigger HITL with a specific question, options, and a recommended answer.
- **Agent-triggered HITL:** record `hitl_triggered` (actor, stage, question, scope). After the human resolves the triggered question(s), that scope returns to Autonomous unless the human chooses to keep HITL.
- **Human-requested HITL:** the human operator can switch `operationalMode` to `hitl` or request HITL for a stage/decision at any time; record `mode_changed` with reason. Switching back to `autonomous` is explicit.
- **Switching HITL → Autonomous:** pending class-M decisions may be delegated to agents; record the switch.
- Any open `pending_review` class-M decisions remain visible in the Decision Review Package and may be overridden during human review.
- Mode and gate records are in `state.json`; history is append-only. Switching mode never removes the Medium/High-risk human PR review requirement or class-H approvals.

## 5. Workflow State Machine

```text
BRIEF
  └─► PO_MAKE ─► PO_CHECK ─[PASS]─► UX_MAKE ─► UX_CHECK ─[PASS]─► ARCH_MAKE ─► ARCH_CHECK ─[PASS]─► G1
        ▲ NEEDS_WORK                  ▲ NEEDS_WORK                  ▲ NEEDS_WORK / upstream returns
        └─────────────────────────────┴─────────────────────────────┘

G1 ─► DEV_MAKE ─► DEV_CHECK ─[PASS]─► PR_REVIEW_MAKE ─► PR_REVIEW_CHECK ─► [risk-based verdict] ─► G2 ─► DELIVERY
        ▲ NEEDS_WORK       │                ▲                    │
        └──────────────────┴────────────────┴── CHANGES_REQUESTED / HUMAN_REVIEW_REQUIRED? loops
                                                (PR feedback returns to Development; upstream defects re-open earlier stages)

BLOCKED / budget exhausted / class-H escalation ──► human reviewer (pause and resolve)
```

PR Review verdicts:

| Verdict | Meaning | Next step |
| :--- | :--- | :--- |
| `APPROVED` | Risk Low, all required CI/build/lint/typecheck/tests pass, no blocking findings; PR Reviewer approves as the human. | G2 auto-satisfied; merge/delivery may proceed. |
| `CHANGES_REQUESTED` | Blocking findings, failing checks, missing evidence, or material PR feedback requiring code/artifact changes (any risk level). | Return to Development with `required_changes`; new commit; re-review. Loop budget decremented. |
| `HUMAN_REVIEW_REQUIRED` | Risk Medium or High, no blocking findings (or human decision needed). PR feedback provided according to risk level. | Human reviewer performs required review and approves, requests changes, or rejects; record in G2. |
| `BLOCKED` | Cannot verify (e.g., missing access, environment failure, unresolved class-H decision, budget exhausted). | Pause; human resolution required. |

Other stage verdicts: `PASS | NEEDS_WORK | BLOCKED`; `CONFORMANCE` is verified inside PR Review (`PR-CONF` criteria). Gate statuses: `pending | approved | changes_requested | rejected | auto_approved`.

**Verdict binding rule:** every review report records `target_version`, `target_sha256`, and `commit_sha` (base + head for PR Review). Any edit to the target artifact or a new commit on the PR changes the hash/SHA and voids prior PASS/APPROVAL; the stage or PR review re-opens.

## 6. Stage Contract Template

Each stage contract specifies:

1. **Objective** — what decision/artifact the stage exists for.
2. **Inputs** — accepted upstream artifacts + versions, constitution, decisions.
3. **Maker duties** — required sections, ID conventions, self-check expectations, clarify pass if needed.
4. **Outputs** — file paths and required frontmatter (with version/hash/commit fields).
5. **Lane / write scope** — allowed paths from the Role Capability Matrix.
6. **Gate rubric** — criteria IDs in [`rubrics.md`](rubrics.md), blocking/advisory, plus universal cross-stage criteria.
7. **Interview / PR feedback focus** — question areas for the checker's interrogation or the PR Reviewer's feedback.
8. **Decision policy** — which decisions may be made under the active operational mode and must be logged as `DEC-###`.
9. **Iteration budget** — loop-specific budget from `state.json`.
10. **Deterministic checks** — commands/scripts the checker or PR Reviewer runs and re-runs.

PR Review contract additionally requires: separate worktree path, base/head commit SHAs, PR URL/reference if available, PR feedback integration status, risk rating with rubric rationale, and approval/human-review decision.

## 7. Interrogation Protocol

Every check has two layers:

### 7.1 Gate Review (written, deterministic)

- The checker evaluates every rubric criterion as `pass`, `fail`, or `n/a` with evidence citations (artifact section/line, command output, screenshot).
- Findings are numbered (`F1`, `F2`, …) and classified `blocking` or `advisory`.
- A single unresolved blocking finding prevents `PASS`/`APPROVED`.
- The checker writes `reviews/<stage>-review-<nn>.md`, including `required_changes` (blocking actions only) and a constitution/decision check.
- The checker re-runs deterministic commands itself and attaches raw output.

### 7.2 Interrogation Interview (interactive, round-based)

After the gate review, the checker interviews the artifact's author (or human stakeholder) to resolve decisions that cannot be derived from artifacts or workspace.

- **Facts are the checker's job.** Look them up in files/docs/tools first; dispatch a fresh-context subagent when a frontier question needs environment facts.
- **Decisions go to the decision owner** per the operational mode: in HITL, class-M/H decisions go to the human; in Autonomous, the author agent answers and logs consequential resolutions as `DEC-###` (`pending_review`).
- **Design tree and frontier.** Map open decisions as a tree; the frontier is every decision whose prerequisites are settled. Ask the whole frontier in one round; dependent questions go to later rounds.
- **Format.** `Q1`, `Q2`, with title, body, options, and a recommended answer that "yes" accepts.
- **Recording.** Record questions, answers, resolutions in the review report; answers changing the artifact trigger a maker revision and re-check. Do not act on decisions until shared understanding is confirmed where a human is in the loop.
- **Termination.** Done when the frontier is empty: every branch visited, every fact looked up, every open decision settled or explicitly deferred with an owner and date.

For PR Review, equivalent interaction happens through PR review comments/discussion (when integration exists) plus the structured PR review report; the PR Reviewer Checker confirms feedback is accurate, specific, and based on the current head commit. The protocol mirrors the `grilling` skill's design-tree/frontier-round format.

## 8. Iteration, Loop Budgets, and Escalation

- An **iteration** = one maker revision + one checker review cycle.
- Default loop budgets (`config.maxLoopIterations` in `state.json`):

| Loop | Default | Trigger |
| :--- | :---: | :--- |
| `makerChecker` | 3 | NEEDS_WORK on PO/UX/Architecture/Development maker-checker loop |
| `prReviewToDev` | 3 | PR Review returns `CHANGES_REQUESTED` to Development |
| `prReviewToUpstream` | 2 | PR Review findings return to Architecture/PO/UX |

- Only blocking findings and the `required_changes` list are returned to the maker; advisory findings stay in the report and handoff ledger.
- At budget exhaustion without PASS/approval, the reviewer issues `BLOCKED` with unresolved findings/questions and an escalation summary.
- Human actions: grant extra iterations, resolve decisions, waive advisory findings (recorded), override a decision (re-opens affected stage), reopen upstream stage, override risk rating/approval.
- In Autonomous mode, budget exhaustion still escalates to a human; agents cannot self-grant more iterations.

## 9. Artifact Storage and Schemas

### 9.1 Directory Layout

```text
<project root>/
├── docs/
│   ├── constitution.md                  # project-level standing principles + commands
│   └── artifacts/                      # default artifact root (project/repo-specific, configurable)
│       └── <feature-id>/
│           ├── brief.md
│           ├── state.json
│           ├── decisions.md                   # decision register (DEC-###)
│           ├── product/
│           │   ├── prd.md
│           │   └── reviews/po-review-01.md
│           ├── ux/
│           │   ├── ux-spec.md
│           │   └── reviews/ux-review-01.md
│           ├── architecture/
│           │   ├── architecture.md
│           │   └── reviews/arch-review-01.md
│           ├── development/
│           │   ├── dev-report.md
│           │   └── reviews/dev-review-01.md
│           ├── pr-review/
│           │   ├── pr-review.md
│           │   └── reviews/pr-review-audit-01.md
│           └── delivery/
│               └── handoff.md
```

`config.artifactRoot` defaults to `docs/artifacts` **inside the host project/repo** and is configurable per project; artifacts are never stored in the `sdlc-harness` tool repo.
```

### 9.2 Artifact Frontmatter

```yaml
---
artifact: prd   # brief | prd | ux-spec | architecture | dev-report | pr-review | review | handoff | decisions | constitution
feature_id: FEAT-001
stage: product  # intake | product | ux | architecture | development | prReview | delivery | cross-stage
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

Review reports additionally include `target`, `target_version`, `target_sha256`, `commit_sha`, `iteration`, `verdict`, `reviewer_role`. PR review artifacts additionally include `base_commit_sha`, `head_commit_sha`, `worktree`, `risk_rating`, `pr_url`, and `feedback_posted`.

### 9.3 State File (`state.json`)

```json
{
  "schemaVersion": 3,
  "featureId": "FEAT-001",
  "title": "Example feature",
  "operationalMode": "autonomous",
  "config": {
    "maxIterationsPerStage": 3,
    "maxLoopIterations": {
      "makerChecker": 3,
      "prReviewToDev": 3,
      "prReviewToUpstream": 2
    },
    "artifactRoot": "docs/artifacts"
  },
  "constitution": { "path": "docs/constitution.md", "version": 1, "sha256": null },
  "decisions": { "path": "decisions.md", "pendingReview": 0 },
  "humanGates": {
    "G1": { "status": "pending", "reviewedBy": null, "reviewedAt": null },
    "G2": { "status": "pending", "reviewedBy": null, "reviewedAt": null, "riskRating": null, "approvalMode": null }
  },
  "currentStage": "product",
  "stages": { "...": "see docs/templates/state.json for the full example" },
  "history": [
    { "at": "2026-01-01T00:00:00Z", "event": "feature_created", "stage": "product", "mode": "autonomous" }
  ]
}
```

Stages: `product`, `ux`, `architecture`, `development`, `prReview`, `delivery`. Stage entries carry `status`, `iteration`, `artifact`, `artifactVersion`, `artifactHash`, `commitSha` (where relevant), `lastReview`, `verdict`; `prReview` carries `riskRating`, `baseCommitSha`, `headCommitSha`, `worktree`, `prUrl`, `feedbackPosted`.
Stage statuses: `pending | in_progress | in_review | needs_work | accepted | skipped | blocked`.
Gate statuses: `pending | approved | changes_requested | rejected | auto_approved`.
Full example: [`templates/state.json`](templates/state.json).

### 9.4 ID and Traceability Conventions

- Requirements: `FR-001`; acceptance criteria: `AC-001`.
- UX: flows `UF-001`, screens `SCR-001`, components `CMP-001`.
- Architecture: blocks `BLK-001`, contracts `CON-001`, architecture decisions `ADR-001`.
- Engineering: tasks `TASK-001`, tests `TEST-001`, QA defects `DEF-001`, threats `THR-001`, vulnerabilities `VUL-001`.
- PR review findings: `PRF-001`; cross-stage decisions: `DEC-001`.
- Traceability rules:
  - Every `FR-###` has ≥ 1 testable `AC-###`.
  - Every `FR-###`/`AC-###` maps to UX flow/screen unless UX skipped.
  - Every UX screen/flow maps to ≥ 1 `FR-###` or is explicitly supporting/brand.
  - Every `FR-###`, `AC-###`, and UX element maps to ≥ 1 block and contract where applicable.
  - Every `FR-###` and contract maps to ≥ 1 task and ≥ 1 automated test.
  - Every `AC-###` maps to automated test coverage and execution evidence in `dev-report.md`; gaps have approved waivers.
  - Every threat has mitigation mapped to a block/control or accepted risk; every vulnerability has severity/owner/status; `DEF-###` has severity/owner/status.
  - Every PR Review finding (`PRF-###`) maps to a file/line and, where applicable, `FR-###`/`AC-###`/`BLK-###`; PR risk rating cites rubric factors.
  - Every consequential decision has a `DEC-###` linked to affected artifacts; every deviation from constitution/architecture has a decision record.
  - Orphan IDs fail the relevant gate.

### 9.5 Gate Binding and Invalidation

- `artifactHash` is SHA-256 of the artifact file (or canonical artifact bundle) recorded at review time; `commit_sha` is recorded for implementation, development review, and PR review.
- A checker/PR Reviewer must confirm the hash/SHA matches the current artifact or PR head before recording a verdict.
- Editing an accepted artifact bumps `version`, changes the hash, and re-opens its stage, invalidating downstream passes that depended on it.
- A new commit pushed to the PR after PR Review invalidates the risk rating and approval; PR Review must be re-run on the new head commit.
- Human override of a decision, risk rating, or approval triggers the same invalidation/re-open for affected stages.

## 10. Skill Packaging (Next Deliverable)

Target format: Agent Skills (`SKILL.md` directory), portable across Pi, Claude Code, and other Agent Skills hosts.

Implemented layout (package v0.4.0):

```text
skills/sdlc-harness/
├── SKILL.md                      # entry/router: mode selection, stage & role, next step
├── README.md
├── CHANGELOG.md
├── agents/
│   └── openai.yaml               # Codex UI metadata (model-invoked)
├── references/
│   ├── operational-modes.md
│   ├── decision-governance.md
│   ├── pr-review-policy.md
│   ├── domain-modeling.md        # host GLOSSARY.md + ADR discipline
│   ├── roles-and-capabilities.md # lane matrix, role contracts, host enforcement
│   ├── two-axis-review.md        # Standards × Spec PR review axes
│   ├── development-execution.md  # task graph, tracer slices, sequential/parallel execution
│   ├── stages/product.md
│   ├── stages/ux.md
│   ├── stages/architecture.md
│   ├── stages/development.md
│   ├── stages/pr-review.md
│   ├── stages/delivery.md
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
    ├── pr-review.md
    ├── pr-body.md
    ├── review-report.md
    ├── handoff.md
    └── state.json
```

Host adapter guidance (Pi, Claude Code, generic Agent Skills hosts) lives outside the portable skill core: [`host-adapters.md`](host-adapters.md). Host-specific skill paths, agent definitions, hooks, permissions, and isolation flags stay in host/project configuration; they are never embedded in `SKILL.md` or other core files.

Packaging rules:

- Single user-reachable, model-invoked entry skill (`SKILL.md`) that acts as a router with a branch-based "read only what the current step needs" pointer table; references stay loaded only on demand.
- Context budget: each role loads its contract (`roles-and-capabilities.md`), stage reference, rubric, template, `constitution.md`, `decisions.md` (filtered to its stage), host `GLOSSARY.md`/ADRs when relevant, and only the upstream artifacts it needs. Project commands live once in `constitution.md`.
- Writing discipline: steps in the entry/stage reference, detail behind pointers, single source of truth per meaning, positive target instructions with hard guardrails kept explicit, and a checkable completion criterion per procedure.
- Role lanes, role-agent dispatch contracts, and mode rules are stated in `roles-and-capabilities.md`; each review records whether lane compliance was host-enforced or audited. Host-level tools/permissions/worktrees enforce where available, otherwise the checker audits.
- PR Review requires a **separate git worktree** (base/head commits) and read-only code access. It runs the Standards and Spec axes per `references/two-axis-review.md` (fresh parallel subagents when supported, sequential fallback otherwise) and reports them in separate sections without cross-axis merging or reranking. PR feedback is posted via host PR integration (`gh`/API/MCP) when available; otherwise `feedback_posted: false` and the report is delivered to the human reviewer.
- Development builds a task graph of vertical tracer-bullet slices per `references/development-execution.md` (demoable/verifiable alone, one fresh context, acyclic blocking edges, prefactors first; expand-contract with a shared integration branch + integrate-and-verify ticket for wide refactors). Execution is sequential by default and supports optional capability-gated parallel development with per-task worktrees and an integration branch; hosts lacking those capabilities use sequential fallback and record the reason.
- Host adapter controls are recorded as **enforced** or **audited**; host-specific syntax stays out of the portable skill core and missing host capabilities never waive invariants (e.g., PR Review worktree isolation, class-H human approval).
- Mode is part of the entry skill: default `autonomous`; trigger/request `hitl` only when the model has a question/uncertainty or the human operator explicitly asks for it. Record mode transitions in `state.json` history and apply decision classes and gates. Risk-based PR approval applies in both modes.

## 11. Validating the Harness Itself

Acceptance criteria and automated verification plan: [`skill-acceptance-criteria.md`](skill-acceptance-criteria.md).

Pilot with 1–2 real features and track:

- **First-pass gate rate** per stage (iteration 1 pass rate).
- **Iterations per loop** and recurring findings (rubric/template improvement signals).
- **Escaped defects** caught by PR Review or after merge that earlier checks missed.
- **PR review rework rate** (`CHANGES_REQUESTED` rate) and finding resolution time.
- **Risk rating distribution and accuracy** — post-merge defects/reverts by risk level; Low-risk auto-approval accuracy; Medium/High human review findings.
- **Human review turnaround** for Medium/High PRs and **override rate** for risk ratings/decisions.
- **Gate invalidation rate** (edits/commits after PASS/approval), **handoff rework**, and cycle time per stage.

No benchmark/scorecard platform is in scope; evaluation-harness ideas remain deferred until the workflow skill is validated.

## 12. Decisions Recorded (v0.5)

All previously open decisions are accepted. O4 and O9 were adjusted per user direction.

| # | Decision | Recorded value | Status |
| :--- | :--- | :--- | :--- |
| O1 | UX stage required for non-UI features? | Skippable with recorded rationale + human approval | Accepted |
| O2 | Engineering personas | Architect → Developer (QA + Security embedded) → PR Reviewer | Accepted |
| O3 | Interview participant | Checker interviews artifact author; HITL routes class-M/H to human; Autonomous logs decisions for later review | Accepted |
| O4 | Artifact root location | Project/repo-specific root inside the host project, not tied to the `sdlc-harness` repo. **Default: `./docs/artifacts/<feature-id>/`**, configurable per project. | Accepted (adjusted) |
| O5 | Packaging | Single entry skill + on-demand references | Accepted |
| O6 | Maker/checker identity | Different contexts; checker fresh context; model may differ | Accepted |
| O7 | Architecture conformance | Verified inside PR Review (`PR-CONF` criteria) rather than a separate stage | Accepted |
| O8 | Architect upstream verification authority | Architect may return PRD/UX artifacts with blocking findings | Accepted |
| O9 | Default operational mode | **Default: `autonomous`.** HITL is engaged only when (a) the LLM model has a question or uncertainty that cannot be resolved from artifacts/workspace/tools, or (b) the human operator explicitly requests HITL mode (per feature/stage/decision). Record trigger/switch in history. | Accepted (adjusted) |
| O10 | Loop budgets | `makerChecker` 3, `prReviewToDev` 3, `prReviewToUpstream` 2 | Accepted |
| O11 | G2 approval | Low risk: PR Reviewer approval auto-satisfies G2 if CI/build/tests pass and no blocking findings; Medium/High: human approval required | Accepted |
| O12 | Risk rating thresholds | Objective factor checklist (complexity, blast radius, sensitive areas, verification confidence, reversibility); highest triggered factor wins; ambiguity defaults upward | Accepted |
| O13 | PR feedback integration | Post to PR via host integration when available; otherwise structured report with `feedback_posted: false` | Accepted |

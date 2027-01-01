---
name: sdlc-harness
description: Persona-based SDLC workflow for features and changes. Use when running a structured feature-delivery flow with maker/checker gates, PRD/UX/architecture/development/PR-review artifacts, decision records, autonomous or HITL modes, and risk-based PR approval.
---

# SDLC Harness

Take a feature from idea to accepted PR through explicit persona stages, independent maker/checker gates, recorded decisions, and evidence-bound verdicts.

**Path rules:** Paths in this skill are relative to this skill directory. Artifacts belong to the **host project/repo**, never to this skill's repository. Default artifact root: `docs/artifacts/<feature-id>/` in the host project (configurable in `state.json`). Project constitution: `docs/constitution.md`; project domain docs: `GLOSSARY.md` and `docs/adr/`.

**Operating mode:** Default is `autonomous`; engage `hitl` only when a maker/checker has a question that cannot be resolved from artifacts, workspace, or tools, or when the human asks for it. Class-H actions still require human approval unless pre-authorized in `constitution.md`. Details and decision classes: `references/operational-modes.md`.

## Read only what the current step needs

| When you need… | Read |
| :--- | :--- |
| The current stage's maker/checker procedure | `references/stages/<stage>.md` (product, ux, architecture, development, pr-review, delivery) |
| State, artifact layout, hashes, traceability, role lanes | `references/state-and-artifacts.md` |
| Operational modes, decision classes, human gates | `references/operational-modes.md` |
| Decision record rules (`DEC-###`) | `references/decision-governance.md` |
| Gate review and round-based interview protocol | `references/interrogation.md` |
| Domain vocabulary and ADR discipline | `references/domain-modeling.md` |
| Role contracts, host enforcement, role-agent dispatch | `references/roles-and-capabilities.md` |
| PR review isolation, risk rubric, approval matrix | `references/pr-review-policy.md`, `references/stages/pr-review.md` |
| How PR review runs the Standards and Spec axes | `references/two-axis-review.md` |
| Task graph, tracer slices, sequential/parallel execution | `references/development-execution.md` |
| Acceptance criteria for a gate | `references/rubrics.md` |
| Artifact to instantiate | `templates/` (copy the matching template) |

Pick the rows that match the active stage and role. Do not load unrelated references.

## Stage routing

| Stage key | Maker → Checker | Reference | Primary artifact(s) |
| :--- | :--- | :--- | :--- |
| `product` | PO Maker → PO Checker | `references/stages/product.md` | `product/prd.md` |
| `ux` | UX Maker → UX Checker | `references/stages/ux.md` | `ux/ux-spec.md` (+ linked designs) |
| `architecture` | Architect Maker → Architect Checker | `references/stages/architecture.md` | `architecture/architecture.md` |
| `development` | Developer Maker → Developer Checker (QA + Security embedded) | `references/stages/development.md` | `development/dev-report.md` + code/tests/evidence |
| `prReview` | PR Reviewer Maker → PR Reviewer Checker | `references/stages/pr-review.md` | `pr-review/pr-review.md` + `pr-review/reviews/pr-review-audit-*.md` |
| `delivery` | Delivery Maker → human/release owner | `references/stages/delivery.md` | `delivery/handoff.md` |

**Human gates:**
- **G1 — Design approval:** after Architecture PASS, before Development. HITL: synchronous human approval. Autonomous: deliver the Decision Review Package asynchronously; Development proceeds unless a class-H decision or flagged blocker is open.
- **G2 — PR merge/release approval:** after PR Review. Low risk + all required checks/tests pass + no blocking findings → PR Reviewer `APPROVED` satisfies G2 (`auto_approved`). Medium/High → explicit human approval required.

## Start or resume a feature

1. Confirm `feature-id` and artifact root (`config.artifactRoot`, default `docs/artifacts`). Create `docs/artifacts/<feature-id>/` when missing.
2. Ensure `docs/constitution.md` exists. If missing, create it from `templates/constitution.md`, populate stack/commands from repository evidence, and record a `DEC-###` noting it needs human review. Constitution amendments are class-H.
3. Read `state.json` if present; otherwise initialize from `templates/state.json` with `operationalMode: "autonomous"` (unless the human requested HITL), `artifactRoot: "docs/artifacts"`, and append a `feature_created` history event. Ensure `decisions.md` exists from `templates/decisions.md`.
4. Determine the active stage and next actor from `state.json`. Honor open `NEEDS_WORK` reviews before advancing. Never skip a gate; re-open a stage whenever an accepted artifact's hash/version changes or a new commit lands.
5. Load the active stage reference, the matching role contract in `references/roles-and-capabilities.md`, relevant rubric criteria, template, accepted upstream artifacts, and `decisions.md` filtered to the feature.

Done when the current stage, role, next artifact, and required inputs are identified.

## Run a maker

1. Read your role contract (`references/roles-and-capabilities.md`), the stage reference, template, accepted upstream artifacts, constitution, and decisions. Use the project glossary vocabulary and respect ADRs.
2. Produce or revise only your lane's files. Never edit accepted upstream artifacts; raise a finding or return instead.
3. Increment artifact `version`, record inputs with versions, complete required sections and IDs, and record consequential decisions as `DEC-###` per operational mode. Resolve domain terms into `GLOSSARY.md` and hard-to-reverse decisions into ADRs as they crystallise (`references/domain-modeling.md`).
4. Run the deterministic commands declared in `constitution.md`; attach real raw outputs. Never fabricate or paraphrase command results. Test-first changes require RED (assertion failure) then GREEN evidence.
5. Self-check against the stage and universal rubric criteria; compute the artifact SHA-256; update `state.json` (stage status, iteration, version/hash, history) and submit for checking.

Done when the artifact is valid, required evidence is attached, and state/history are updated.

## Run a checker

1. Start in a **fresh context** from the maker. Your lane is read-only except your review report path. Read your checker role contract, stage reference, rubric, template, and `references/interrogation.md`.
2. Verify `target_version`/`target_sha256` (and `commit_sha` for code stages) against the current artifact, and check lane compliance. Record whether lane compliance was host-enforced or audited.
3. Perform the written **gate review**: record `pass | fail | n/a` with evidence (section/line, file:line, raw command output). Re-run deterministic commands yourself and attach your own output. A missing evidence item is `fail`. Check lane compliance, traceability, constitution conformance, decision completeness, and mode compliance.
4. Run the round-based **interrogation** to resolve decisions not derivable from artifacts/workspace/tools. Facts are your job; decisions go to the owner per operational mode. Record questions, options/recommendation, responses, resolutions.
5. Write the review report from `templates/review-report.md` with target version/hash/commit, evidence, findings (`F1` blocking/advisory), `required_changes` (blocking only), and verdict. Update `state.json`:
   - `PASS` → advance or gate.
   - `NEEDS_WORK` → return to maker with only blocking findings and `required_changes`; increment the loop.
   - `BLOCKED` → pause and escalate to human with the unresolved summary.
   - Loop budget exhaustion → `BLOCKED`; never self-grant extra iterations.

Done when the review report carries a bound verdict with evidence, findings, `required_changes`, and updated state/history.

## PR review

The PR Reviewer Maker follows `references/stages/pr-review.md` and `references/pr-review-policy.md`: work only in a **separate git worktree** checked out at the PR base/head commits, treat code/tests/branch/history as read-only, independently re-run build/lint/typecheck/tests/security scans, run the Standards and Spec axes per `references/two-axis-review.md`, review findings, assign Low/Medium/High risk, apply verdict policy, and post feedback when host integration exists. The PR Reviewer Checker audits in a fresh context. A new commit invalidates prior review, risk rating, and approval.

## Helper scripts (optional, standard library only)

Resolve paths relative to this skill directory:

```bash
python3 scripts/init_feature.py --project-root <repo> --feature-id FEAT-001 --title "..." [--mode autonomous|hitl]
python3 scripts/validate_artifacts.py <repo>/docs/artifacts/FEAT-001
python3 scripts/risk_policy.py --factors complexity=low,blast_radius=medium,sensitive_areas=low,verification=low,reversibility=low --checks pass
python3 scripts/hash_artifact.py <repo>/docs/artifacts/FEAT-001/product/prd.md
python3 scripts/pr_integration.py info --pr <PR number/URL>
python3 scripts/pr_integration.py post --pr <PR number/URL> --event comment --body-file review.md
```

`validate_artifacts.py` checks state schema, frontmatter, artifact hashes, traceability and decision completeness; `risk_policy.py` applies risk/approval rules; `pr_integration.py` fetches PR metadata/diff/CI and posts comments/reviews via `gh`/`glab` when available.

## Non-negotiable invariants

- Checkers never edit artifacts, code, or tests; the PR Reviewer never edits code/tests/branch and never merges.
- No verdict without attached evidence; checkers re-run deterministic commands themselves.
- Verdicts are bound to artifact hashes/commit SHAs; any change invalidates them.
- Class-H actions require human approval (or explicit constitution pre-authorization); Medium/High PRs require human review.
- Decisions are recorded in `decisions.md`; never make consequential decisions silently.
- Unresolved loop budget or escalation → `BLOCKED` for human review.

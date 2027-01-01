---
name: sdlc-harness
description: Persona-based SDLC workflow for features and changes. Stages are Product Owner, UX Designer, Architect, Developer (with QA and Security verification embedded), and independent PR Reviewer with Low/Medium/High risk-rated approval. Use when the user wants to run a structured SDLC/feature-delivery workflow, create or review PRD/UX/architecture/development/PR-review artifacts, or apply maker/checker gates, decision records, HITL/Autonomous operation, and risk-based PR approval.
---

# SDLC Harness

Reusable, agent- and model-agnostic workflow for taking a feature from idea to accepted PR through explicit persona stages, maker/checker gates, recorded decisions, and evidence-bound verdicts.

**Path rules:** Paths in this skill are relative to this skill directory (`SKILL.md`'s folder). Artifacts belong to the **host project/repo**, never to this skill's repository. Default artifact root: `docs/artifacts/<feature-id>/` in the host project (configurable in `state.json`). Project constitution: `docs/constitution.md` in the host project.

**Read first when needed:**
- `references/state-and-artifacts.md` — layout, schemas, hashes, lanes, traceability, state updates
- `references/operational-modes.md` — autonomous default, HITL triggers, gates
- `references/decision-governance.md` — decision records (`DEC-###`) and review
- `references/interrogation.md` — gate review and interview protocol
- `references/pr-review-policy.md` — separate worktree, independent verification, risk rating, approval
- `references/rubrics.md` — universal and stage acceptance criteria
- `references/stages/<stage>.md` — stage-specific procedure
- `templates/` — artifact templates to copy/instantiate

## Operating mode

Default operational mode is **`autonomous`** (`operationalMode` in `state.json`).

- **Autonomous (default):** make class-L and class-M decisions; record consequential decisions in `decisions.md` as `DEC-###` with options/rationale/evidence, status `pending_review`; present the decision register to the human reviewer at gates and in handoff. Class-H decisions (irreversible/destructive, production deploy, spend, legal/compliance/privacy risk acceptance, security exception, breaking public API, data deletion, constitution change) still require explicit human approval unless pre-authorized in `constitution.md`.
- **HITL (only when triggered or requested):** engage HITL only when (1) a maker or checker has a question or uncertainty that cannot be resolved from artifacts, workspace, or tools, or (2) the human operator explicitly requests HITL mode (per feature, stage, or decision). Record `hitl_triggered` / `mode_changed` in `state.json` history with actor, reason, scope, timestamp. After an agent-triggered question is resolved, return that scope to autonomous unless the human keeps HITL.

Never use mode as an excuse to skip maker/checker independence, class-H approvals, or risk-based human PR review.

## Stage routing

| Stage key | Maker → Checker | Reference | Primary artifact(s) |
| :--- | :--- | :--- | :--- |
| `product` | PO Maker → PO Checker | `references/stages/product.md` | `product/prd.md` |
| `ux` | UX Maker → UX Checker | `references/stages/ux.md` | `ux/ux-spec.md` (+ linked designs) |
| `architecture` | Architect Maker → Architect Checker | `references/stages/architecture.md` | `architecture/architecture.md` |
| `development` | Developer Maker → Developer Checker (QA + Security embedded) | `references/stages/development.md` | `development/dev-report.md` + code/tests/evidence |
| `prReview` | PR Reviewer Maker → PR Reviewer Checker | `references/stages/pr-review.md` | `pr-review/pr-review.md` + `pr-review/reviews/pr-review-audit-*.md` |
| `delivery` | Delivery Maker → human/release owner | `references/stages/delivery.md` | `delivery/handoff.md` |

Human gates:
- **G1 — Design approval:** after Architecture PASS, before Development. In HITL, synchronous human approval. In Autonomous, deliver Decision Review Package asynchronously; Development may proceed unless a class-H decision or flagged blocker is open.
- **G2 — PR merge/release approval:** after PR Review. Low risk + all required checks/tests pass + no blocking findings → PR Reviewer `APPROVED` counts as human approval (G2 `auto_approved`). Medium/High risk → explicit human review/approval required (Medium: targeted review of flagged areas; High: impact and quality review).

## Start or resume a feature

1. Confirm `feature-id` and artifact root (`config.artifactRoot`, default `docs/artifacts` in the host project). Create `docs/artifacts/<feature-id>/` if missing.
2. Ensure the project constitution exists at `docs/constitution.md`. If missing, create it from `templates/constitution.md`, populate stack/commands from repository evidence, and record a `DEC-###` noting it needs human review. Constitution amendments are class-H.
3. Read `state.json` if present; otherwise initialize from `templates/state.json` with `operationalMode: "autonomous"` (unless the human requested HITL), `artifactRoot: "docs/artifacts"`, and append a `feature_created` history event. Ensure `decisions.md` exists from `templates/decisions.md`.
4. Determine the active stage and next actor from `state.json` (honor open `NEEDS_WORK` reviews before advancing). Never skip a gate; re-open a stage whenever an accepted artifact's hash/version changes or a new commit lands.
5. Load only what you need: the stage reference, relevant rubric criteria, template(s), accepted upstream artifacts, `constitution.md`, and `decisions.md` filtered to the feature.

## Running a Maker

1. Read your role's stage reference, the artifact template, accepted upstream artifacts (with versions/hashes), constitution, and decisions.
2. Produce or revise **only** your lane's files (see `references/state-and-artifacts.md` capability matrix). Never edit accepted upstream artifacts; if upstream is wrong, raise a finding/return instead.
3. Increment the artifact `version`; record inputs with versions; complete required sections and IDs; record consequential decisions as `DEC-###` per operational mode.
4. Run the deterministic commands required by the stage (from `constitution.md`); attach real raw outputs; never fabricate or paraphrase command results. Test-first changes require RED (assertion failure) then GREEN evidence.
5. Self-check against your stage rubric and `references/rubrics.md` universal criteria; compute SHA-256 of the artifact; update `state.json` (stage status/iteration/history) and submit for checking.

## Running a Checker

1. Start in a **fresh context** from the maker. Your lane is read-only except your review report path (`<stage>/reviews/<stage>-review-<nn>.md` or PR audit path).
2. Verify `target_version` / `target_sha256` (and `commit_sha` for code stages) match the current artifact before reviewing.
3. Perform the written **gate review** per the stage rubric and universal criteria: record `pass | fail | n/a` with evidence (section/line, file:line, raw command output). Re-run deterministic commands yourself; attach your own output. A missing evidence item is `fail`.
4. Check lane compliance, traceability, constitution conformance, decision completeness, and mode compliance.
5. Run the round-based **interrogation interview** (`references/interrogation.md`) to resolve decisions not derivable from artifacts/workspace/tools. Facts are your job; decisions go to the owner per operational mode. Record questions, options/recommended answers, responses, resolutions.
6. Write the review report from `templates/review-report.md`: `target_version`, `target_sha256`, `commit_sha`, evidence, findings (`F1` blocking/advisory), `required_changes` (blocking actions only), verdict, next step.
7. Update `state.json`: stage status, verdict, `artifactHash`, `artifactVersion`, `lastReview`, loop counters, and an append-only history event.
   - `PASS` → advance (or gate). `NEEDS_WORK` → return to maker with only blocking findings + `required_changes`; increment the relevant loop. `BLOCKED` → pause and escalate to human with the unresolved summary.
   - Loop budget exhaustion → `BLOCKED`; never self-grant extra iterations.
   - Editing an accepted artifact or pushing a new commit invalidates the PASS/approval; re-open the affected stage/review.

## PR Review specifics

The PR Reviewer Maker must:
1. Work only in a **separate git worktree** checked out at the PR base/head commits; record `worktree`, `base_commit_sha`, `head_commit_sha`. Treat code/tests/branch/history as read-only; never edit code/tests and never merge.
2. Independently re-run the project's CI/build/lint/typecheck/all tests and security scans on the head commit; attach raw output.
3. Review the diff against the base, requirement coverage, test adequacy/RED-GREEN evidence, architecture conformance (`PR-CONF`), and security (`references/pr-review-policy.md`).
4. Produce `pr-review/pr-review.md` from `templates/pr-review.md` with findings (`PRF-###`, file:line, severity), required feedback, risk assessment, and verdict.
5. Assign risk using the rubric in `references/pr-review-policy.md` (highest triggered factor; ambiguity defaults upward; Low eligibility requires all checks passing and no blocking findings). Verdicts: `APPROVED` (Low only, as the human → G2 auto), `HUMAN_REVIEW_REQUIRED` (Medium/High with no blocking findings), `CHANGES_REQUESTED` (any risk with failing checks/blocking findings), `BLOCKED` (cannot verify/escalation).
6. Post feedback to the PR via host integration (`gh`, API, MCP, etc.) when available; otherwise set `feedback_posted: false` and deliver the report to the human reviewer.
7. The PR Reviewer Checker audits the review in a fresh context (separate from the maker), verifies worktree isolation, evidence/commit binding, risk rating, verdict policy, feedback accuracy, and writes `pr-review/reviews/pr-review-audit-<nn>.md` using the review-report template.
8. A new commit invalidates the PR review/risk rating/approval; re-run PR Review on the new head commit. Human overrides of risk/approval are recorded and invalidate prior approval.

## Helper scripts (optional, standard library only)

Use these when helpful to avoid manual state/hash errors; resolve paths relative to this skill directory:

```bash
python3 scripts/init_feature.py --project-root <repo> --feature-id FEAT-001 --title "..." [--mode autonomous|hitl]
python3 scripts/validate_artifacts.py <repo>/docs/artifacts/FEAT-001
python3 scripts/risk_policy.py --factors complexity=low,blast_radius=medium,sensitive_areas=low,verification=low,reversibility=low --checks pass
python3 scripts/risk_policy.py --risk low --checks pass
python3 scripts/hash_artifact.py <repo>/docs/artifacts/FEAT-001/product/prd.md
python3 scripts/pr_integration.py info --pr <PR number/URL>      # base/head SHA, CI status via gh/glab
python3 scripts/pr_integration.py diff --pr <PR number/URL> --out pr.diff
python3 scripts/pr_integration.py post --pr <PR number/URL> --event comment --body-file review.md
```

`validate_artifacts.py` checks state schema, frontmatter, artifact hashes, traceability and decision completeness; `risk_policy.py` applies the PR risk/approval rules deterministically; `pr_integration.py` fetches PR metadata/diff/CI and posts comments/reviews via `gh` (GitHub) or `glab` (GitLab) when available, returning `posted: false`/`error` otherwise.

## Non-negotiable invariants

- Checkers never edit artifacts/code/tests; PR Reviewer never edits code/tests/branch and never merges.
- No verdict without attached evidence; checkers re-run deterministic commands.
- Verdicts are bound to artifact hashes/commit SHAs; any change invalidates them.
- Class-H actions require human approval (or explicit constitution pre-authorization); Medium/High PRs require human review.
- Decisions are recorded in `decisions.md`; do not silently make consequential decisions.
- Unresolved loop budget or escalation → `BLOCKED` for human review.

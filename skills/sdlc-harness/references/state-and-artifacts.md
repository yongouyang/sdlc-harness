# State and Artifacts

Artifacts live in the **host project/repo**, not in the `sdlc-harness` skill repo.

## 1. Layout

```text
<host project root>/
├── docs/
│   ├── constitution.md
│   └── artifacts/                    # default artifactRoot (project/repo-specific, configurable)
│       └── <feature-id>/
│           ├── brief.md
│           ├── state.json
│           ├── decisions.md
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

`config.artifactRoot` defaults to `docs/artifacts` and may be set to any host-project-relative path. Never store artifacts inside the skill package.

## 2. Initialization checklist

Optional helper: `python3 scripts/init_feature.py --project-root <repo> --feature-id <id> --title "<title>"` creates the folders, `state.json`, `decisions.md` and a constitution draft if missing. Validate with `python3 scripts/validate_artifacts.py <feature-dir>`; compute hashes with `python3 scripts/hash_artifact.py <file>`.

1. Create artifact root and `<feature-id>/` directories.
2. `docs/constitution.md`: if missing, copy `templates/constitution.md`, populate project stack/commands from repository evidence, and record `DEC` pending review (amendments are class-H).
3. Copy `templates/state.json` to `<feature-id>/state.json`; set `featureId`, `title`, `operationalMode` (default `autonomous`), `config.artifactRoot`, initialize `currentStage: "product"`, stages, loops, gates; append `feature_created` history.
4. Copy `templates/decisions.md` to `<feature-id>/decisions.md`.
5. If a request exists without a brief, create `brief.md` from `templates/brief.md` (class-L/M; record decision if scope assumptions are made).
6. Prepare `product/`, `ux/`, `architecture/`, `development/`, `pr-review/`, `delivery/` and `reviews/` subfolders as stages start.

## 3. Frontmatter requirements

All Markdown artifacts start with YAML frontmatter. Common keys:

```yaml
artifact: prd   # brief | prd | ux-spec | architecture | dev-report | pr-review | review | handoff | decisions | constitution
feature_id: FEAT-001
stage: product  # intake | product | ux | architecture | development | prReview | delivery | cross-stage
version: 1
status: draft   # draft | in_review | accepted | rejected
author_role: po-maker
inputs:
  - path: brief.md
    version: 1
  - path: docs/constitution.md
    version: 1
created: ISO-8601
updated: ISO-8601
```

Review reports add: `target`, `target_version`, `target_sha256`, `commit_sha` (for code stages), `iteration`, `verdict`, `reviewer_role`.
PR review adds: `base_commit_sha`, `head_commit_sha`, `worktree`, `pr_url`, `feedback_posted`, `risk_rating`, `verdict`, `human_review_required`.
Every maker revision increments `version` and updates `updated`.

## 4. State file (`state.json`) schema v3

Top-level keys:
- `schemaVersion`: 3
- `featureId`, `title`
- `operationalMode`: `autonomous` (default) | `hitl`
- `config`: `maxIterationsPerStage` (3), `maxLoopIterations` (`makerChecker: 3`, `prReviewToDev: 3`, `prReviewToUpstream: 2`), `artifactRoot: "docs/artifacts"`
- `constitution`: `{ path, version, sha256 }`
- `decisions`: `{ path, pendingReview }`
- `humanGates`: `G1`, `G2` with `status` (`pending | approved | changes_requested | rejected | auto_approved`), `reviewedBy`, `reviewedAt`, `notes`; G2 also `riskRating`, `approvalMode` (`auto_approved | human_approved | ...`)
- `currentStage`: `product | ux | architecture | development | prReview | delivery`
- `stages`: `product`, `ux`, `architecture`, `development`, `prReview`, `delivery`
  - common fields: `status`, `iteration`, `artifact`, `artifactVersion`, `artifactHash`, `lastReview`, `verdict`; code stages add `commitSha`
  - `prReview` adds: `riskRating`, `baseCommitSha`, `headCommitSha`, `worktree`, `prUrl`, `feedbackPosted`, `humanReviewRequired`, `maxReviewRound`
- `loops`: counters for each loop key
- `history`: append-only array of `{ at: ISO-8601, event, ...details }`

Statuses:
- Stage: `pending | in_progress | in_review | needs_work | accepted | skipped | blocked`
- Stage verdicts: `PASS | NEEDS_WORK | BLOCKED`; PR verdicts: `APPROVED | CHANGES_REQUESTED | HUMAN_REVIEW_REQUIRED | BLOCKED`
- History events (examples): `feature_created`, `stage_started`, `maker_completed`, `review_completed`, `needs_work`, `stage_accepted`, `stage_reopened`, `gate_approved`, `gate_rejected`, `gate_auto_approved`, `hitl_triggered`, `mode_changed`, `decision_overridden`, `loop_incremented`, `blocked`, `pr_review_completed`, `commit_invalidated`.

Update `state.json` atomically whenever a stage transitions, verdict is recorded, decision/gate resolves, mode changes, or loop increments. Keep history append-only.

## 5. Hashing, version binding, invalidation

Compute SHA-256 for the artifact file (and record base/head commit SHAs for code/PR stages):

```bash
shasum -a 256 <file>        # macOS
sha256sum <file>            # Linux
```

- Store `artifactHash` in state and `target_sha256` in the review report. Verify before recording a verdict.
- Editing an accepted artifact increments `version`, changes the hash, re-opens its stage (`in_progress`), and invalidates dependent downstream PASS/approvals.
- A new commit on the PR invalidates PR review risk rating/approval (`commit_invalidated`), requiring re-review.
- Human override of a decision/risk/approval invalidates affected stages.
- Never reuse a PASS for a different version/hash.

## 6. Role capability matrix (lanes)

| Role | Allowed writes | Read-only elsewhere |
| :--- | :--- | :--- |
| PO Maker | `product/prd.md`, `decisions.md` | all other artifacts |
| PO Checker | `product/reviews/*` | everything |
| UX Maker | `ux/ux-spec.md`, linked design files, `decisions.md` | all other artifacts |
| UX Checker | `ux/reviews/*` | everything |
| Architect Maker | `architecture/architecture.md`, ADRs, `decisions.md` | all other artifacts |
| Architect Checker | `architecture/reviews/*` | everything |
| Developer Maker | implementation paths, all test files, `development/dev-report.md`, `decisions.md` | accepted PRD/UX/architecture artifacts |
| Developer Checker | `development/reviews/*` | everything |
| PR Reviewer Maker | `pr-review/pr-review.md`, PR comments via integration, `decisions.md` annotations | code/tests/branch/history |
| PR Reviewer Checker | `pr-review/reviews/*` | everything |
| Delivery Maker | `delivery/handoff.md` | everything else |
| Human reviewer | gate status, decision review annotations, PR approval | — |

Enforce lanes with host hooks/permissions where available; otherwise checkers audit changed files and report out-of-lane modifications as blocking.

## 7. ID conventions and traceability

- `FR-###` requirements; `AC-###` acceptance criteria.
- `UF-###` UX flows; `SCR-###` screens; `CMP-###` components.
- `BLK-###` architecture blocks; `CON-###` contracts; `ADR-###` architecture decisions.
- `TASK-###` tasks; `TEST-###` automated tests; `DEF-###` QA defects; `THR-###` threats; `VUL-###` vulnerabilities.
- `PRF-###` PR review findings; `DEC-###` cross-stage decisions.

Traceability rules:
- Every `FR-###` has ≥ 1 testable `AC-###`; every `AC-###`/`FR-###` maps to UX flow/screen unless UX skipped.
- Every UX element maps to ≥ 1 `FR-###` or is explicitly supporting/brand.
- Every `FR/AC`/UX element maps to blocks/contracts where applicable; every `FR`/contract maps to ≥ 1 task and ≥ 1 automated test.
- Every `AC-###` maps to test coverage + execution evidence in `dev-report.md` (or approved waiver).
- Threats have mitigations/control mapping or accepted risk; vulnerabilities and defects have severity/owner/status.
- Every PR finding maps to file:line and relevant FR/AC/BLK; risk rating cites rubric factors.
- Every consequential decision has a `DEC-###`; deviations from constitution/architecture have decisions/ADRs.
- Orphan IDs are blocking findings in the relevant gate.

## 8. Review report and required changes

- Write stage checker reports at `<stage>/reviews/<stage>-review-<nn>.md` using `templates/review-report.md`; PR audit reports at `pr-review/reviews/pr-review-audit-<nn>.md`.
- Include universal checks table, gate results, findings `F1`/`PRF-###` with blocking/advisory, `required_changes` (blocking only), interrogation record, deterministic evidence re-run by checker, summary/verdict.
- Only blocking findings + `required_changes` return to the maker.
- Loop counters increment on each return; budget exhaustion → `BLOCKED` with escalation summary; never self-grant iterations.

## 9. Templates

`templates/constitution.md`, `decisions.md`, `brief.md`, `prd.md`, `ux-spec.md`, `architecture.md`, `dev-report.md`, `pr-review.md`, `review-report.md`, `handoff.md`, `state.json`. Copy and instantiate; do not leave placeholder text in accepted artifacts.

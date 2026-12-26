# Stage: Product (`product`)

**Maker:** PO Maker · **Checker:** PO Checker
**Artifact:** `product/prd.md` (template `templates/prd.md`), `product/reviews/po-review-<nn>.md`

## Objective
Turn a feature brief into a complete, testable Product Requirements Document that tells UX and Engineering what to design/build and how success is verified.

## Inputs
- `brief.md` (create from `templates/brief.md` if missing; record scope assumptions as `DEC`)
- `docs/constitution.md`, `decisions.md`
- Any human-provided requirements/notes

## Maker procedure (PO Maker)
1. Lane: write only `product/prd.md` and `decisions.md`; do not edit upstream/accepted artifacts.
2. Read brief + constitution; if the request is ambiguous, resolve what you can from artifacts/workspace. In Autonomous, record consequential interpretations as `DEC-###` (`pending_review`); if genuinely uncertain or blocked on a human decision, trigger HITL (`operational-modes.md`) with question/options/recommendation.
3. Write `product/prd.md` per `templates/prd.md`:
   - Problem & background, goals with measurable metrics, target users/personas.
   - Scope (in/out), explicit exclusions.
   - Functional requirements `FR-###` each with priority and testable acceptance criteria `AC-###` (Given/When/Then), covering happy path, alternate paths, edge cases, errors, permissions/roles, data boundary states. Include a scenario list per requirement (at least happy/alternate/edge/error/abuse where relevant).
   - Numeric NFRs with threshold + condition + measurement method (performance, reliability, security, privacy, accessibility, compliance, observability, cost).
   - Assumptions/dependencies, risks, open questions with owners, release slicing/priorities, change log.
4. Self-check against PO-01..PO-11 in `rubrics.md` and universal criteria. No vague adjectives without measurable definition.
5. Compute SHA-256 of `product/prd.md`; update `state.json` (`product.status: in_review`, `artifactVersion`, `artifactHash`, history). Increment version on revisions.

## Checker procedure (PO Checker)
1. Fresh context; lane only `product/reviews/*`.
2. Verify `target_version`/`target_sha256` match `product/prd.md`; verify lane compliance.
3. Gate review: evaluate universal criteria + PO-01..PO-11 with evidence; run deterministic checks if any; record findings (`F<n>{blocking/advisory}`), `required_changes` (blocking only), verdict `PASS | NEEDS_WORK | BLOCKED`.
4. Interrogation (`references/interrogation.md`): challenge outcome, users, scope, missing acceptance criteria, priority conflicts, assumptions, dependencies. Record Q/A and resolutions.
5. Write `product/reviews/po-review-<nn>.md` from `templates/review-report.md`; update `state.json` (verdict, status, lastReview, history; increment `loops.makerChecker` on NEEDS_WORK). On PASS, status `accepted`; advance to `ux` (or skip UX per rules).

## Exit criteria
- Verdict `PASS` bound to the current PRD hash.
- All blocking findings resolved; required changes addressed or deferred with approved `DEC`.
- On PASS, `product` stage accepted and `currentStage` advances to `ux`.

## Key rubric criteria (see `references/rubrics.md`)
PO-01..PO-11 + UNIV-01..UNIV-08.

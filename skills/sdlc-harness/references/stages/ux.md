# Stage: UX (`ux`)

**Maker:** UX Maker · **Checker:** UX Checker
**Artifact:** `ux/ux-spec.md` (template `templates/ux-spec.md`) + linked designs; reviews in `ux/reviews/ux-review-<nn>.md`

## Objective
Translate the accepted PRD into an actionable, verifiable web + mobile design specification: flows, screens, all states, responsive behavior, accessibility, microcopy, components/tokens, and traceability.

## Inputs
- Accepted `product/prd.md` (version + hash from `state.json`)
- `docs/constitution.md`, `decisions.md`
- Linked design assets/prototypes (stable links/paths)

## Skipping UX (non-UI features)
If the feature has no user interface, UX may be marked `skipped` in `state.json` with a recorded rationale and **explicit human approval**. Explicit human approval means a named human reviewer's recorded decision (HITL response, gate approval, or prior `constitution.md` pre-authorization). An agent's own inference, the absence of UI, or a general task instruction is not sufficient human approval; if approval is not already recorded, trigger HITL (ask the human) or record the skip request as pending/blocked. Do not skip silently.

## Maker procedure (UX Maker)
1. Lane: write only `ux/ux-spec.md`, linked design files under `ux/`, and `decisions.md`.
2. Read accepted PRD + constitution; verify every in-scope `FR-###`/`AC-###` is covered. If PRD is contradictory/underspecified, trigger HITL or record blocking upstream finding (do not silently redefine requirements).
3. Write `ux/ux-spec.md` per `templates/ux-spec.md`:
   - UX goals/principles, information architecture, user flows `UF-###` for primary and error/edge paths with entry/exit and back/cancel behavior.
   - Screen specs `SCR-###` with platform(s), linked requirements, layout/components, and all states: default, loading, empty, error, success, disabled/read-only, validation errors.
   - Concrete microcopy (labels, errors, confirmations, destructive actions, empty states) — no placeholders.
   - Components `CMP-###`, design tokens/specs, responsive breakpoints, web vs mobile differences.
   - Accessibility: WCAG level, keyboard/focus order, screen-reader labels/announcements, contrast, touch targets, reduced motion.
   - Traceability matrix listing **every `FR-###` and `AC-###` from the PRD** — including backend-only or non-visual requirements (mark those as "no direct UI surface / supporting contract" with a short rationale). Analytics/events where relevant; open questions/assumptions; change log.
   - All specs verifiable (dimensions, spacing, tokens, interaction triggers/transitions, stable design links).
4. Self-check against UX-01..UX-12 + universal criteria.
5. Compute SHA-256; update `state.json` (`ux.status: in_review`, version/hash/history).

## Checker procedure (UX Checker)
1. Fresh context; lane only `ux/reviews/*`.
2. Verify target version/hash and lane compliance.
3. Gate review: universal criteria + UX-01..UX-12 with evidence; findings `F<n>`, `required_changes`, verdict `PASS | NEEDS_WORK | BLOCKED`.
4. Interrogation focus: every PRD `FR-###`/`AC-###` present in the traceability matrix (UX-01; including non-UI/backend requirements), hardest requirement coverage, missing states (loading/empty/error/permission), dead ends/loops, platform differences, accessibility operation (keyboard/screen reader/zoom/reduced motion), exact copy, handoff gaps, ambiguity between interpretations.
5. Write `ux/reviews/ux-review-<nn>.md` from `templates/review-report.md`; update state/history; increment `makerChecker` on NEEDS_WORK.
6. On PASS, status `accepted`; advance to `architecture`.

## Exit criteria
- Verdict `PASS` bound to current UX spec hash; all blocking findings resolved.
- UX stage accepted; `currentStage` advances to `architecture`.

## Key rubric criteria
UX-01..UX-12 + UNIV-01..UNIV-08.

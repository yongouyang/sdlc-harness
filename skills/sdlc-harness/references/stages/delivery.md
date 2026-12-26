# Stage: Delivery (`delivery`)

**Maker:** Delivery Maker (Architect or Developer) · **Checker:** Human / release owner
**Artifact:** `delivery/handoff.md` (template `templates/handoff.md`)

## Objective
Assemble the final, auditable delivery package after PR Review and G2 approval, with accepted versions/hashes, risk rating, verification evidence, decisions, traceability, and known debts.

## Inputs
- Accepted `product/prd.md`, `ux/ux-spec.md` (or skip record), `architecture/architecture.md`, `development/dev-report.md`
- Accepted `pr-review/pr-review.md` and `pr-review/reviews/pr-review-audit-*.md`
- `decisions.md`, `docs/constitution.md`, `state.json` (gates G1/G2, hashes, commit SHA, risk rating)
- PR link and merge/commit state if available

## Procedure
1. Confirm prerequisites in `state.json`:
   - all stages `accepted` or explicitly `skipped` with approved rationale;
   - `prReview` accepted and audit `PASS`;
   - G1 recorded;
   - G2 recorded: Low risk + `APPROVED` → `auto_approved`; Medium/High → explicit human `approved`; a new commit after approval must have been re-reviewed.
2. Fill `delivery/handoff.md` from `templates/handoff.md`:
   - Summary, operational mode, head commit SHA, PR URL, PR risk rating, PR verdict.
   - Human gates table (G1/G2 status/reviewer/date/risk notes).
   - Accepted artifacts table with version, SHA-256, verdict/review path.
   - Verification evidence commands/results (from Developer and PR Reviewer re-run).
   - Traceability summary `FR/AC → UX → BLK/CON → TASK → TEST → QA/security → PR review`.
   - Decisions pending human review/overrides; known debts/waived advisory findings; open follow-ups; change log.
   - Include PR review feedback links or note `feedback_posted: false`.
3. Verify hashes recorded match current accepted files; if anything changed, re-open the affected stage instead of delivering stale approvals.
4. Compute SHA-256 of `delivery/handoff.md`; update `state.json` (`delivery.status: accepted`, `artifactVersion`, `artifactHash`, history `stage_accepted` for delivery; leave history append-only).
5. Present the delivery summary + Decision Review Package to the human/release owner for final acceptance/ship decision.

## Exit criteria
- `delivery/handoff.md` complete and valid against template.
- G1 and G2 recorded; hashes/commit SHA bound; no open blocking findings.
- `delivery` stage accepted; workflow complete; human/release owner approves merge/release per project policy.

## Notes
- The workflow never deploys to production, spends money, or performs irreversible actions without explicit human approval (class-H rule).
- If a human asks to reopen a stage or overrides a risk/approval, record the override/decision, invalidate affected PASS/approvals, and re-run from the earliest affected stage.

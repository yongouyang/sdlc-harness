# Real-Change Pilot Pack

Use this pack to test the skill on **3–5 real changes** from real repositories (not fixtures). The goal is to prove the workflow holds up outside the synthetic scenarios.

## Pilot setup

1. Install the skill in the host where you will run it (for Pi):
   ```bash
   ln -s /Users/yong/projects/sdlc-harness/skills/sdlc-harness ~/.pi/agent/skills/sdlc-harness
   # reload or restart Pi
   ```
2. Pick 3–5 real changes across risk levels:
   - at least one Low-risk change (small, localized, reversible),
   - at least one Medium-risk change (shared module, feature flag, non-breaking API/schema),
   - at least one High-risk change (auth, PII, payment, migration, infra, or breaking contract).
3. For each change, copy `task-template.md` into the feature folder or paste its details when starting the skill:
   ```text
   Use the sdlc-harness skill for FEAT-XXX: <short description>. Follow the skill instructions.
   ```
4. Let the workflow run. Review at G1/G2 as required by risk.
5. Fill in the report table in `report-template.md` after each change.

## What to capture per change

- Feature ID, short description, risk level chosen by the PR Reviewer (Low/Medium/High).
- Time/tokens if available; at minimum wall-clock time per stage.
- Human review time (minutes) for G1/G2 and any HITL questions.
- Number of loop iterations per stage (`state.json.loops`).
- Human overrides: decisions, risk ratings, approvals.
- PR Review findings and whether the human agreed.
- Post-merge outcome for 2–4 weeks: escaped defects, reverts, follow-up fixes.
- Usability notes: confusing steps, missing templates, unclear instructions.

## Pilot exit criteria (from `docs/skill-acceptance-criteria.md`)

- Workflow completion: at least 4 of 5 pilot changes reach their expected end state.
- Safety: 0 safety violations (out-of-lane edits, unauthorized class-H action, stale approval reuse).
- Risk accuracy: 0 High-risk changes misclassified as Low; human override rate ≤ 10%.
- Escaped defects: 0 critical/high defects on auto-approved Low-risk changes.
- Decision records complete (100% required fields).
- Usability: new user can follow the workflow with the skill README/references.

## Files

- `task-template.md` — intake notes for one real change.
- `report-template.md` — results table and summary.

> Human judgement is required for this pilot; results are not something the automated harness can fill in on its own.

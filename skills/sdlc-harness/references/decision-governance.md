# Decision Governance

Every consequential decision or assumption is recorded in `decisions.md` as a `DEC-###` record.

## Required fields for every `DEC-###`

- **ID:** `DEC-001`, `DEC-002`, … (stable, never reused).
- **Stage:** product | ux | architecture | development | prReview | delivery | cross-stage.
- **Class:** `L`, `M`, or `H` (definitions in `operational-modes.md`).
- **Decision / question:** the concrete decision or assumption.
- **Options considered:** alternatives with brief trade-offs.
- **Decision:** the chosen option.
- **Rationale & evidence:** why, with links to artifact sections/files/tests/commands.
- **Reversibility:** reversible | feature-flag | irreversible.
- **Decided by:** role (agent) or human name/role.
- **Status:** `pending_review | accepted | overridden | superseded`.
- **Human review:** reviewer, date, action/notes.

## Who decides

- **Class L:** any maker/checker agent; log if non-obvious.
- **Class M:**
  - HITL: human decides before dependent work proceeds.
  - Autonomous: agent decides and logs `DEC-###` with status `pending_review`; human may accept/override during gate review.
- **Class H:** human approval always required unless the specific action/scope is explicitly pre-authorized in `constitution.md`; record the approval or pre-authorization reference.

## When to create a decision record

Create/update a `DEC` whenever:

- a requirement or acceptance criterion has an ambiguity resolved by interpretation;
- a design/UX/architecture option among alternatives is chosen;
- a test level, deferral, waiver, or scope trade-off is decided;
- a deviation from the constitution or architecture is accepted;
- an interview question is resolved by choosing an option rather than a derivable fact;
- a human overrides a decision, risk rating, or gate verdict;
- a trigger/session changes operational mode for a reason.

Do not record trivial mechanical edits as decisions.

## Checks

- Checkers verify that decisions exist for all consequential choices in their stage (universal criterion UNIV-02) and that they are consistent with the constitution and accepted upstream artifacts.
- A checker may challenge a decision; if it changes, bump the affected artifact version and re-open dependent stages.
- Human overrides set status to `overridden` (plus new decision if needed) and invalidate any prior PASS/approval that depended on it.
- Unresolved pending decisions in class M must be presented in the Decision Review Package; class-H unresolved decisions block dependent work.

## Review workflow

1. Maker adds/updates the decision entry alongside the artifact.
2. Checker validates completeness/consistency during gate review and interrogation.
3. At G1/G2 the Decision Review Package surfaces `pending_review`/medium/high decisions to the human reviewer.
4. Human accepts, overrides, or reopens; record the review annotation in `decisions.md` and in `state.json` history.

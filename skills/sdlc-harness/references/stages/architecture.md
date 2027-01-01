# Stage: Architecture (`architecture`)

**Maker:** Architect Maker · **Checker:** Architect Checker
**Artifact:** `architecture/architecture.md` (template `templates/architecture.md`); reviews in `architecture/reviews/arch-review-<nn>.md`

## Objective
Verify the PRD and UX artifacts are feasible/consistent, then define the architecture: boundaries, diagrams, building blocks, contracts, data model, ADRs, NFR mechanisms, verification strategy, and rollout.

## Inputs
- Accepted `product/prd.md`, `ux/ux-spec.md` (versions/hashes)
- `docs/constitution.md`, `decisions.md`, design/architecture references from host repo
- Host-project domain docs when present: `GLOSSARY.md`, `GLOSSARY-MAP.md`, `docs/adr/`

## Maker procedure (Architect Maker)
1. Lane: write only `architecture/architecture.md`, ADR entries (inside the artifact, `architecture/adr-*.md`, or project-level `docs/adr/`), `decisions.md`.
2. **Upstream verification first:** review PRD + UX for feasibility, contradictions, missing constraints, platform/tech risks. Check domain terms against `GLOSSARY.md` and the code. Record findings in `architecture.md` §1. Blocking gaps must be returned to Product/UX before design proceeds (`BLOCKED`/upstream finding with owner); non-blocking findings require `DEC`/assumption.
3. Use `references/domain-modeling.md` while designing: qualify new domain concepts, keep the glossary free of implementation detail, and write a durable ADR only when the decision is hard to reverse, surprising without context, and the result of a real trade-off. When a project-wide ADR lives in `docs/adr/`, link it from `architecture.md` rather than copying it.
4. Write `architecture/architecture.md` per `templates/architecture.md`:
   - System context, actors, external systems, trust boundaries, in/out of scope; context diagram.
   - Architecture/component diagram(s) and runtime flow/sequence diagrams (Mermaid/PlantUML or stable checked-in assets) covering every primary flow (`UF-###`/`FR-###`), including failure/async/retry paths.
   - Building blocks `BLK-###`: responsibility, owned data, dependencies, interfaces.
   - Contracts `CON-###`: inputs/outputs, errors, auth, versioning, schemas/types; data model/migrations/retention/ownership.
   - Technology choices + ADRs `ADR-###` with alternatives/trade-offs; NFR mapping to mechanisms (performance, availability, scalability, observability).
   - Security baseline: authn/authz, data classification, secrets, trust boundaries, seed threat model `THR-###`.
   - Verification strategy per block/contract (test levels/tooling/commands), proportional capacity/cost, rollout/migration/feature flag/rollback, open questions, change log.
   - Traceability matrix `FR/AC/UX → BLK/CON`; no orphan requirements/elements.
5. Self-check against ARCH-01..ARCH-14 + universal criteria.
6. Compute SHA-256; update `state.json` (`architecture.status: in_review`, version/hash/history).

## Checker procedure (Architect Checker)
1. Fresh context; lane only `architecture/reviews/*`.
2. Verify target version/hash + lane compliance.
3. Gate review: universal + ARCH-01..ARCH-14; verify upstream verification was genuinely done (blocking gaps returned); findings `F<n>`, `required_changes`, verdict.
4. Interrogation focus: upstream infeasibility/underspec, glossary conflicts, boundaries/trust boundaries, missing diagrams/failure paths, contract gaps (errors/versioning/auth/owner), block cohesion/dependencies, data lifecycle/migration/rollback, NFR mechanisms, rejected alternatives/trade-offs, ADR quality (hard to reverse, surprising, real trade-off), verification determinism.
5. Write `architecture/reviews/arch-review-<nn>.md`; update state/history; increment `makerChecker` on NEEDS_WORK.
6. On PASS: architecture accepted. Assemble G1 Decision Review Package per `operational-modes.md`; apply G1:
   - HITL: synchronous human approval before Development.
   - Autonomous: deliver package asynchronously; Development may proceed unless a class-H decision/flagged blocker is open.
   Record gate in `state.json` `humanGates.G1`; then advance `currentStage` to `development`.

## Exit criteria
- Verdict `PASS` bound to current architecture hash; all blocking findings resolved; upstream blockers closed.
- G1 recorded per operational mode.
- `currentStage` advances to `development`.

## Key rubric criteria
ARCH-01..ARCH-14 + UNIV-01..UNIV-08.

# Changelog

## 0.4.0 — 2027-01-02

- Added `templates/pr-body.md` (Smallest-Visual Summary, Before/After Evidence, Merge Danger with door classification, blast radius, rollback plan, reviewer attention); wired into PR review inputs/checker audit, skill README, state/design template inventories, package validator required files, and deterministic tests.
- Added TDD anti-pattern and test-seam guidance to the Development rubric (`references/rubrics.md` §4.1): refined DEV-12/DEV-14 and added DEV-16 pre-agreed seams, DEV-17 implementation-decoupled behavior tests, DEV-18 non-tautological assertions, DEV-19 mock fidelity/no drift, DEV-20 refactoring isolated/owned by review; kept `docs/rubrics.md` byte-identical, aligned development stage/execution references, and added pre-agreed test seam slots to architecture/dev-report templates.
- Clarified UX skip approval in `references/stages/ux.md`: explicit approval must be a named human reviewer decision or recorded constitution pre-authorization, not agent inference or a general task instruction.
- Added evidence-portability guidance (`references/state-and-artifacts.md`, dev-report template) and advisory machine-local absolute-path warnings in `eval/graders/artifact_validator.py`.

## 0.3.0 — 2027-01-01

- Added `references/two-axis-review.md`: Standards × Spec PR review axes with isolated inputs (fresh parallel subagents or sequential fallback), repository standards overriding the fixed Fowler smell baseline (`judgement call`), tooling-enforced rules excluded, separate Standards/Spec sections with one-line summaries, no cross-axis merging or reranking, and PR-13/PR-14 rubric criteria.
- Added `references/development-execution.md`: task graph of vertical tracer-bullet slices with declared acyclic blocking edges, prefactors first, expand-contract for wide refactors (shared integration branch + integrate-and-verify ticket when batches cannot stay green alone), and optional capability-gated parallel worktree execution with sequential fallback; added DEV-14/DEV-15 rubric criteria.
- Updated `SKILL.md` pointer table/router, development and PR review stage references, `templates/pr-review.md` (Standards/Spec sections), `templates/dev-report.md` (task graph, execution metadata, final-head evidence), shared `rubrics.md`, package validator required files, scenario expectations/graders (`require_pr_sections`, `require_task_graph`), and deterministic tests.
- Added `docs/host-adapters.md`: Pi, Claude Code, and generic Agent Skills host adapter guidance (fresh contexts, worktrees, optional permissions/hooks, enforced-vs-audited records, sequential fallback); host-specific syntax stays out of the portable skill core.

## 0.2.0 — 2027-01-01

- Refactored `SKILL.md` into a thin router with a branch-based "read only what is needed" pointer table, concise maker/checker loops, positive instructions, and explicit completion criteria; duplicate mode/PR/state detail now lives in references only.
- Documented invocation choice: single model-invoked entry skill with trimmed trigger description; added `agents/openai.yaml` UI metadata.
- Strengthened interrogation protocol with design-tree/frontier rounds, fresh-context fact lookup, "yes accepts recommendation", and empty-frontier termination.
- Added `references/domain-modeling.md`: host-project `GLOSSARY.md` + `docs/adr/` discipline wired into Product and Architecture stages.
- Added `references/roles-and-capabilities.md`: full role lane matrix, portable role-agent dispatch contracts, model profiles, and host enforcement matrix with enforced vs audited lane records.
- Updated state layout, review-report template, universal criterion UNIV-04, package validator required files, and design spec/packaging docs.

## 0.1.0 — 2026-12-26

- Initial release of the `sdlc-harness` Agent Skill package.
- Personas/stages: Product Owner, UX Designer, Architect, Developer (QA + Security embedded), PR Reviewer, Delivery.
- Maker/checker contracts, universal + stage rubrics, interrogation protocol.
- Autonomous default operational mode with agent-triggered/human-requested HITL.
- Decision register (`DEC-###`), constitution, human gates G1/G2, hash/commit-bound verdicts.
- Independent PR Reviewer workflow in a separate git worktree, Low/Medium/High risk rating, risk-based approval policy.
- Templates for all artifacts and `state.json` schema v3.

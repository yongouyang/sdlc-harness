# Changelog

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

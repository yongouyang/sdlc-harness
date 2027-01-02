# SDLC Harness Skill

Persona-based software delivery workflow packaged as an Agent Skill:

`Product Owner → UX Designer → Architect → Developer (QA + Security embedded) → PR Reviewer → Delivery`

Every persona has a maker/checker role with explicit acceptance criteria, evidence-bound verdicts, recorded decisions, a project constitution, a decision register, and two operational modes (`autonomous` default; `hitl` on uncertainty or explicit request). The PR Reviewer works in a separate worktree and assigns Low/Medium/High risk with risk-based human approval.

## Install

This directory is the `sdlc-harness` skill package (Agent Skills `SKILL.md` format).

- **Pi:** copy/symlink this directory to `~/.pi/agent/skills/sdlc-harness/` (user) or `.pi/skills/sdlc-harness/` / `.agents/skills/sdlc-harness/` (project), then `/reload` or restart Pi.
- **Other Agent Skills hosts:** place this directory in the host's skills location (e.g., `.claude/skills/`).
- **Try without installing:** point the host at this directory or pass it via the host's skill path flag.

No runtime dependencies. Host tools used when available: git (separate worktree for PR review), project build/test/lint commands from `docs/constitution.md`, optional PR integration (`gh`/API/MCP) for posting review feedback.

## Usage

Ask the agent to run the SDLC workflow for a feature/change, e.g.:

```text
Use the sdlc-harness skill to deliver FEAT-001: <description>.
```

Artifacts are written in the **host project**, not here:

```text
<host repo>/
├── GLOSSARY.md                          # domain vocabulary (created lazily)
├── docs/
│   ├── constitution.md
│   ├── adr/                             # durable project-level ADRs (created lazily)
│   └── artifacts/<feature-id>/
│       ├── brief.md, state.json, decisions.md
│       └── product/, ux/, architecture/, development/, pr-review/, delivery/
```

Defaults: `operationalMode: autonomous`, `artifactRoot: docs/artifacts`.
HITL is engaged only when the model has a question/uncertainty it cannot resolve from artifacts/workspace/tools, or when the human explicitly requests it. Mode transitions are recorded in `state.json` history.

Domain terms live in the host project's `GLOSSARY.md`; durable architecture decisions live in `docs/adr/` (see `references/domain-modeling.md`). Role lanes, fresh-context checkers, host enforcement options, and role-agent dispatch contracts live in `references/roles-and-capabilities.md`.

PR risk policy:
- **Low:** all checks/tests pass + no blocking findings → PR Reviewer may approve as the human (G2 auto-approved).
- **Medium:** additional PR feedback; targeted human review + explicit approval required.
- **High:** detailed PR feedback; human review of impact/quality + explicit approval required.
- Any failing checks or blocking findings → `CHANGES_REQUESTED` (returns to Development).

## Contents

| Path | Purpose |
| :--- | :--- |
| `SKILL.md` | Entry point/router with operating rules |
| `references/state-and-artifacts.md` | Layout, schemas, hashes, lanes, traceability, state updates |
| `references/operational-modes.md` | Autonomous default, HITL triggers, gates |
| `references/decision-governance.md` | `DEC-###` decision register rules |
| `references/interrogation.md` | Gate review + frontier-round interview protocol |
| `references/domain-modeling.md` | Host `GLOSSARY.md` + ADR discipline |
| `references/roles-and-capabilities.md` | Lane matrix, role-agent contracts, host enforcement (enforced vs audited) |
| `references/two-axis-review.md` | Standards × Spec PR review axes, isolated inputs, separate reporting |
| `references/development-execution.md` | Task graph of tracer-bullet slices, expand-contract, sequential/parallel execution |
| `references/pr-review-policy.md` | Worktree isolation, risk rubric, approval matrix |
| `references/rubrics.md` | Universal + stage rubrics |
| `references/stages/*.md` | Stage procedures (product, ux, architecture, development, pr-review, delivery) |
| `templates/*` | Artifact and state templates |
| `templates/pr-body.md` | PR body template: Smallest-Visual Summary (diagram/tree/diff), Before/After Evidence, and Merge Danger (one-way vs two-way door, blast radius, rollback plan, reviewer attention; no empty sections/placeholders) |
| `scripts/*` | Optional stdlib helpers: init feature, validate artifacts, risk policy, hash artifact, PR integration (gh/glab) |
| `agents/openai.yaml` | Codex UI metadata (model-invoked skill) |
| `CHANGELOG.md` | Package history |

## Validation

The repository evaluation suite validates the package statically (structure, links, frontmatter, schemas, policy tables) and, in later layers, runs fixture scenarios with model-in-the-loop graders. See the repository `docs/skill-acceptance-criteria.md` and `eval/`.

## License

MIT — see the repository `LICENSE`.

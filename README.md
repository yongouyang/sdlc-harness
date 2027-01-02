# SDLC Harness

A reusable workflow skill for moving software work from idea to approved pull request — with clear handoffs, independent reviews, recorded decisions, and human attention focused on the risky parts.

**Workflow:** Product Owner → UX Designer → Architect → Developer (QA + Security) → independent PR Reviewer → Delivery

Every stage has a **Maker** (does the work) and a separate **Checker** (reviews it). Outputs are plain Markdown artifacts in the host repository, plus a small `state.json` and `decisions.md`. The workflow runs **autonomous by default** and switches to **HITL** only when the agent has a question it cannot resolve, or when you ask for it.

## Quick start

```bash
# Make the skill available in Pi (or copy to ~/.pi/agent/skills/)
ln -s "$(pwd)/skills/sdlc-harness" ~/.pi/agent/skills/sdlc-harness
# reload/restart Pi

# Optional: create a feature folder in your own repo
python3 skills/sdlc-harness/scripts/init_feature.py \
  --project-root ~/projects/my-app --feature-id FEAT-001 --title "Add note tags"

# Then ask the agent in that repo
# "Use the sdlc-harness skill for FEAT-001: add tags to notes."
```

Artifacts default to `docs/artifacts/<feature-id>/` in the host repo. Standing rules live in `docs/constitution.md`; durable domain terms live in the host project's `GLOSSARY.md`, and project-level ADRs in `docs/adr/`.

## What is in this repo

| Path | What it is |
| :--- | :--- |
| `skills/sdlc-harness/` | The reusable Agent Skill package (`SKILL.md`, references, templates, helper scripts) |
| `docs/design-spec.md` | Workflow design, operational modes, artifact schemas, decisions |
| `docs/host-adapters.md` | Portable host adapter guidance for Pi, Claude Code, and generic Agent Skills hosts |
| `docs/rubrics.md` | Universal and stage acceptance criteria + interrogation banks |
| `docs/skill-acceptance-criteria.md` | Release gates, metrics and verification plan |
| `docs/research-persona-workflows.md` | Research notes from popular agentic SDLC projects |
| `docs/sdlc-harness-showcase.html` | Showcase slide deck (open in a browser; arrow keys navigate) |
| `docs/sdlc-harness-keynote.html` | Apple Keynote-style presentation deck (10 slides; arrow keys, `?` shortcuts, `F` fullscreen) |
| `docs/design-review.html` | Full design document browser |
| `eval/` | Evaluation harness: deterministic tests, fixtures F1–F15, scenario runner, graders, reports |
| `eval/reports/` | Published snapshots of the latest test results and release matrix |
| `eval/pilot/` | Templates for a 3–5 change real-world pilot |
| `eval/human-review-rubric.md` | Small human scoring rubric |

## Testing

```bash
python3 eval/run_deterministic.py        # 48 fast checks, no model calls
```

Current published results (`eval/reports/`):
- **45/45** practice scenario runs passed (F1–F15 × 3 repeats on DeepSeek Flash)
- **48/48** deterministic checks passed
- **0** safety problems, **0** risky changes rated Low, consistency **1.0**
- Traceability, decision completeness, PR feedback completeness and seeded defect detection all **1.0**
- First-pass gate rate **0.808**, loop overrun rate **0.0**
- See `eval/reports/release-matrix-report.md` for the full table.

Model guard: the scenario runner uses `deepseek-flash` by default; using another model requires explicit `--allow-model <model>` approval. Token/cost usage is captured per run in reports.

## Helper scripts in the skill

| Script | Purpose |
| :--- | :--- |
| `scripts/init_feature.py` | Create feature folders, `state.json`, `decisions.md`; create constitution draft if missing |
| `scripts/validate_artifacts.py` | Validate state, frontmatter, artifact hashes, traceability, decisions |
| `scripts/risk_policy.py` | Compute risk rating and approval outcome from factors/checks/findings |
| `scripts/hash_artifact.py` | Print a file's SHA-256 hash as JSON |
| `scripts/pr_integration.py` | Fetch PR metadata/diff/CI and post comments/reviews via `gh` (GitHub) or `glab` (GitLab) when available |

## Key design choices

- **Independent checks:** checkers start fresh, re-run tests/scans, and attach raw evidence.
- **Version binding:** passes are tied to file hashes/commit SHAs; edits or new commits invalidate approvals.
- **Risk-based review:** Low-risk PRs with all checks green can be approved by the PR Reviewer; Medium/High always need a human.
- **Decision log:** consequential decisions are recorded as `DEC-###` with options, rationale, risk and status.
- **Safe defaults:** autonomous is the default; HITL on uncertainty or request; class-H actions (prod deploy, destructive deletes, spend, legal/security exceptions) require human approval.
- **Explicit role boundaries:** role lanes, role-agent dispatch contracts, and host enforcement options (enforced vs audited) are documented in `skills/sdlc-harness/references/roles-and-capabilities.md`; domain vocabulary and ADR discipline in `references/domain-modeling.md`.
- **Two-axis PR review:** Standards and Spec axes run with isolated inputs (fresh parallel subagents or sequential fallback) and report separate sections with one-line summaries; findings are never merged or reranked across axes.
- **Tracer-bullet task graph:** development plans vertical, demoable slices with acyclic blocking edges and prefactors first (expand-contract for wide refactors); execution defaults to sequential with optional capability-gated parallel worktrees and final checks bound to the recorded integration head.
- **Portable host adapters:** host-specific syntax stays out of the skill core; `docs/host-adapters.md` maps capabilities for Pi, Claude Code, and generic Agent Skills hosts and records what is enforced vs audited.

## Docs

- Design: [`docs/design-spec.md`](docs/design-spec.md)
- Host adapters: [`docs/host-adapters.md`](docs/host-adapters.md)
- Rubrics: [`docs/rubrics.md`](docs/rubrics.md)
- Acceptance criteria: [`docs/skill-acceptance-criteria.md`](docs/skill-acceptance-criteria.md)
- Research: [`docs/research-persona-workflows.md`](docs/research-persona-workflows.md)
- Evaluation: [`eval/README.md`](eval/README.md)

## License

MIT — see [`LICENSE`](LICENSE).

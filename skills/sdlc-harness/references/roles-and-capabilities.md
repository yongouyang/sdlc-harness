# Roles, Lanes, and Host Capabilities

Portable role contracts and lane rules for any Agent Skills host. The harness states the required boundary; the host enforces as much as it can and the checker audits the rest.

## 1. Role capability matrix

| Role | Allowed writes | Must not write / edit | Fresh context | Preload / read first |
| :--- | :--- | :--- | :---: | :--- |
| PO Maker | `product/prd.md`, `decisions.md` | all other artifacts | no | stage ref, template, brief, constitution, decisions, `GLOSSARY.md` |
| PO Checker | `product/reviews/*` | everything else | yes | stage ref, rubric, review template, PRD, upstream inputs |
| UX Maker | `ux/ux-spec.md`, linked design files under `ux/`, `decisions.md` | all other artifacts | no | stage ref, template, accepted PRD, constitution, decisions, `GLOSSARY.md` |
| UX Checker | `ux/reviews/*` | everything else | yes | stage ref, rubric, review template, UX spec, accepted PRD |
| Architect Maker | `architecture/architecture.md`, ADRs (`docs/adr/` or architecture artifact), `decisions.md` | accepted PRD/UX and other artifacts | no | stage ref, template, accepted PRD/UX, constitution, decisions, `GLOSSARY.md` |
| Architect Checker | `architecture/reviews/*` | everything else | yes | stage ref, rubric, review template, architecture, accepted upstream |
| Developer Maker | implementation paths, all automated test files, `development/dev-report.md`, `decisions.md` | accepted PRD/UX/architecture artifacts | no (per task slice) | stage ref, template, accepted architecture/PRD/UX, constitution, decisions |
| Developer Checker | `development/reviews/*` | everything else | yes | stage ref, rubric, review template, dev report, diff/tests, upstream artifacts |
| PR Reviewer Maker | `pr-review/pr-review.md`, `decisions.md` annotations, PR comments via integration | code, tests, branch, history | yes | stage ref, PR policy, review template, accepted artifacts, PR diff |
| PR Reviewer Checker | `pr-review/reviews/*` | everything else | yes | stage ref, rubric, review template, PR review, evidence |
| Delivery Maker | `delivery/handoff.md` | everything else | no | stage ref, handoff template, accepted artifacts, `state.json` |
| Human reviewer | gate status, PR approval, decision review annotations | code/artifacts unless acting as a maker | n/a | Decision Review Package, PR review, decision register |

The maker/checker split always crosses a context boundary: a checker starts fresh and never inherits the maker's conversation context. In a host with subagents, dispatch a fresh subagent. Otherwise start a new session and load only the listed inputs.

## 2. Role-agent contracts

Use a role-agent dispatch when the host supports subagents or named agents. Each dispatch carries:

- **Role and stage:** e.g. `PO Checker` for `product`.
- **Context pointers:** paths to the stage reference, rubric, template, accepted upstream artifacts, constitution, `decisions.md` filter, and relevant domain docs. Point at artifacts; do not paste their contents.
- **Lane:** exact paths the role may write; everything else is read-only.
- **Tools:** the minimal tool set for the role. Checkers and PR Reviewer Maker must not have edit/write tools for code or upstream artifacts; the PR Reviewer Maker needs a separate worktree and may write only its report and PR feedback.
- **Completion criterion:** the artifact/review report exists, carries required evidence and hash/version bindings, and `state.json`/history is updated.
- **Model profile:** choose per host and stage. Prefer lower-cost/fast models for exploration, mechanical checks, and some checker passes; prefer stronger models for architecture, hard-bug diagnosis, and PR review. Maker and checker may use different models. Never trade away the check's independence or required evidence.

Dispatch prompt skeleton:

```text
Role: <role> for stage <stage>, feature <feature-id>.
Context pointers (read only what is needed):
- <skill-dir>/references/stages/<stage>.md
- <skill-dir>/references/roles-and-capabilities.md
- <skill-dir>/references/rubrics.md (relevant criteria)
- <feature-dir>/<accepted upstream artifacts and state.json>
- <host-repo>/docs/constitution.md, <feature-dir>/decisions.md
- <host-repo>/GLOSSARY.md and relevant <host-repo>/docs/adr/ (when present)
Lane: write only <allowed paths>. Everything else is read-only.
Task: <produce/revise artifact | perform gate review + interrogation>.
Done when: <completion criterion>. Report findings/verdict with evidence and update state/history.
```

Do not embed Claude-specific frontmatter or hook syntax in this skill's portable core. Host adapter details belong in the host project's docs or the host's own agent configuration.

## 3. Host enforcement: enforced vs audited

Deterministic enforcement beats prompt-only rules. For each role, record how lane isolation is achieved in the review report:

| Control | Effect | When the host supports it |
| :--- | :--- | :--- |
| Tool allowlist / denylist | Removes write/edit or network tools from a checker or reviewer | Enforce at agent/subagent definition |
| Read-only mode / filesystem permissions | Prevents writes outside the review folder | Enforce in host session settings |
| Separate git worktree | Isolates PR review and parallel implementer work | Create worktree at recorded base/head SHAs |
| Permission ask/deny rules | Stops destructive commands and out-of-lane operations | Declare in host settings; deny irreversible actions absent approval |
| Lifecycle hooks | Pre/post-tool checks for path or command violations | Use only when the host exposes hooks; document the adapter |
| Fresh subagent context | Prevents checker context contamination | Dispatch fresh subagent; otherwise start a new session |
| Model routing | Cost/quality fit per role | Select model per role contract when the host allows |

If a control is not available, mark it **audited**: the checker inspects `git status` / changed files / command history and reports any out-of-lane modification as a blocking finding. Never claim a lane was enforced when it was only audited.

## 4. Minimum enforcement expectations

- **Checkers:** read-only tools only (no edit/write); write only their review report path.
- **PR Reviewer Maker:** read-only on code/tests/branch/history; may write its report, decision annotations, and PR feedback only; works in a separate worktree at the recorded head commit.
- **Maker vs accepted upstream:** makers never edit accepted upstream artifacts; if upstream is wrong, raise a finding and route it upstream.
- **Class-H actions:** require explicit human approval (or recorded constitution pre-authorization); no host permission setting overrides this invariant.
- **Parallel worktrees (when used):** each implementer uses its own branch/worktree and merges into the integration branch; record branch/worktree and merge commits in the development report.

# Two-Axis PR Review (Standards × Spec)

Adapted from the Standards-vs-Spec split in mattpocock/skills' `code-review` concept and bound to sdlc-harness PR review. Accepted artifacts, `PRF-###` findings, worktree isolation, and the risk/verdict policy in `references/pr-review-policy.md` are unchanged. This reference organises the review; it adds no verdict rules.

## Fixed point

Pin the review before reading code:

- `base_commit_sha` — the PR base commit.
- `head_commit_sha` — the PR head commit under review.

Both SHAs are recorded in the PR review frontmatter, and both axes review exactly that range (`base..head`) inside the isolated worktree. A new commit moves the head SHA and invalidates both axes; never review a moving target, and never substitute the developer's working tree for the pinned commits.

## Axis 1 — Standards

Does the diff follow the project's written standards and code-quality standards, independent of what the feature was meant to do?

Standards sources, in this order; record which ones were consulted:

1. `docs/constitution.md` — standing project principles, stack rules, commands, quality baselines.
2. `CODING_STANDARDS.md` at the repository root, if present.
3. `CONTRIBUTING.md`, if present.
4. `ADR`s and `GLOSSARY.md` — recorded architecture decisions and domain vocabulary usage.
5. Other repository style docs (`STYLE.md`, docs/ conventions, linter/formatter configs that encode conventions).

Only standards that apply to the changed files are in scope. **Repository standards override the baseline below:** where a repository standard contradicts the baseline, apply the repository standard and do not file a smell.

### Skip what tooling already enforces

Do not raise findings for anything a deterministic check in `constitution.md` already enforces and the review re-runs: formatting, lint rules, type errors, import order, test pass/fail. That is evidence (see the independent verification table), not a review opinion. When tooling passes, the convention it enforces is satisfied; report only what tooling cannot see — naming, duplication, cohesion, placement, and design.

### Fowler smell baseline

Where no repository standard covers a quality concern, judge against this fixed baseline (from Martin Fowler's *Refactoring*). Label any finding derived from it as a **judgement call** in the description. The baseline is fixed: do not extend it ad hoc.

| Smell | What it looks like |
| :--- | :--- |
| **Mysterious Name** | A function, variable, or type whose name does not reveal what it does or holds; a name that needs a comment to explain it. |
| **Duplicated Code** | The same logic shape repeated in more than one place in the diff. |
| **Feature Envy** | A function that reaches into another object's data more than into its own. |
| **Data Clumps** | The same small group of values repeatedly passed around together; they want to be a type. |
| **Primitive Obsession** | A domain concept represented as a primitive or string where a type belongs. |
| **Repeated Switches** | The same switch or if-chain on a type or kind repeated in several places. |
| **Shotgun Surgery** | One conceptual change requires edits scattered across many files. |
| **Divergent Change** | One module or file is changed for several unrelated reasons. |
| **Speculative Generality** | Abstractions, parameters, or hooks with no current caller or requirement. |
| **Message Chains** | Long `a.b.c.d` navigation the caller should not have to depend on. |
| **Middle Man** | A layer that mostly delegates and adds no behavior. |
| **Refused Bequest** | A subclass or implementation that ignores or rejects most of what it inherits. |

A baseline-derived finding carries the `judgement call` label and still gets a `blocking`/`advisory` severity supported by file:line evidence, exactly like any other `PRF-###` finding.

## Axis 2 — Spec

Does the diff do what the accepted spec says — no more, no less?

Spec sources, in priority order; record which ones were consulted:

1. Accepted `product/prd.md` — `FR-###` and `AC-###`.
2. Accepted `architecture/architecture.md` — `BLK-###`, `CON-###`, data model, NFR mechanisms, rollout.
3. `decisions.md` (`DEC-###`) and ADRs — recorded deviations and accepted choices.
4. The originating issue, ticket, or spec text, when available.

Check the diff in both directions:

- **Missing:** every `FR-###`/`AC-###`/`BLK-###`/`CON-###` the PR claims to deliver is implemented.
- **Extra:** the diff contains behavior no accepted requirement, block, contract, or decision calls for.
- **Wrong:** behavior differs from the acceptance criteria or contract, including error paths, permissions/roles, and boundary states.

Test adequacy is checked in the `Requirement & Test Adequacy` section and may produce Spec-axis findings.

**No spec available:** when no accepted product/architecture artifact and no linked issue or spec exists, skip the Spec axis and record it — `Spec axis skipped — no accepted spec available (sources checked: <...>)`. Never infer intent from the code or the PR description in place of a spec.

## Running the two axes

When the host supports subagents, run both axes as **fresh parallel subagents**: one Standards reviewer and one Spec reviewer. Each subagent receives only its own axis inputs:

| Standards subagent input | Spec subagent input |
| :--- | :--- |
| Fixed point (`base..head` diff, diff file, changed-file list), the standards sources, and the full Fowler smell baseline pasted into the prompt | Fixed point (`base..head` diff, diff file, changed-file list), the spec sources, and the PR's claimed traceability |

- Paste the complete smell baseline table into the Standards prompt — subagents do not share the parent context.
- Do not give the Standards subagent the spec, and do not give the Spec subagent the standards or baseline; an axis is only honest if it is chosen without the other axis in view.
- Each subagent returns findings in the `PRF-###` shape plus a one-line axis summary. Subagents are read-only and assign no risk rating or verdict.
- **Sequential fallback:** when the host has no subagents, run the Standards axis to completion first, then the Spec axis, keeping the same input separation and not carrying Standards findings into the Spec pass.

The PR Reviewer Maker owns aggregation, findings statuses, risk rating, verdict, and PR feedback.

## Reporting

Report the two axes **side by side** as separate sections of `pr-review/pr-review.md`:

- `## Standards Review` — standards sources consulted, tooling-enforced rules excluded, findings table, one-line Standards axis summary.
- `## Spec Review` — spec sources consulted, findings table, one-line Spec axis summary (or the skip record).

Rules:

- Findings keep the `PRF-###` format: ID, severity (`blocking`/`advisory`), file:line, linked IDs or standard, description, required action. The axis is a label (`standards | spec`), not a new finding shape.
- **Do not merge or rerank findings across axes.** Keep each axis's findings in its own section, in that axis's own order and severity. The combined `Findings` table lists every `PRF-###` with its axis label; ordering there is by severity only, never "which axis matters more".
- When one line breaks both axes, file two findings — one Standards, one Spec — rather than one merged finding.
- End each axis section with one line covering counts and the worst issue:
  - `Standards axis summary: 3 findings (1 blocking, 2 advisory); worst: duplicated retry logic in src/payments/retry.ts:41.`
  - `Spec axis summary: 2 findings (2 blocking); worst: AC-004 error path returns 200 instead of 422 in src/handlers/order.ts:88.`
- Risk rating, approval matrix, `required_changes`, and the verdict are unchanged: they follow `references/pr-review-policy.md`, and blocking findings from either axis feed `required_changes` the same way.

## Axis checklist

- [ ] `base_commit_sha` and `head_commit_sha` pinned and recorded.
- [ ] `base..head` diff captured in the isolated worktree.
- [ ] Spec sources located in priority order, or the skip recorded.
- [ ] Standards sources located; tooling-enforced rules excluded.
- [ ] Full smell baseline pasted into the Standards axis prompt.
- [ ] Both axes run — fresh parallel subagents when supported, sequential fallback otherwise.
- [ ] Standards and Spec reported in their own sections; no cross-axis merging or reranking.
- [ ] One-line summary per axis (counts + worst issue).

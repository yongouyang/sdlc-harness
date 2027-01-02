# Development Execution: Task Graph, Tracer-Bullet Slices, and Execution Modes

How the Developer Maker turns an accepted architecture into a task graph and executes it. Companion to `references/stages/development.md`; role lanes and subagent dispatch contracts are in `references/roles-and-capabilities.md`; required evidence is recorded in `templates/dev-report.md`.

The task graph is built **before** implementation. Implementation, QA, and security work still follow the development stage and remain subject to the same rubric criteria (including DEV-14..DEV-20 in `references/rubrics.md`).

## 1. Task graph of tracer-bullet vertical slices

Each graph node is one `TASK-###`: a single **tracer-bullet vertical slice** that cuts a narrow but complete path through the layers it needs (for example UI → contract/API → domain logic → data) to deliver one observable behavior. Avoid horizontal, layer-only tasks that deliver no verifiable outcome on their own.

Every slice must satisfy all of the following:

| Property | Requirement |
| :--- | :--- |
| Vertical path | Cuts through the layers required by its behavior; does not stop at one layer or block boundary. |
| Demoable / verifiable alone | Produces an observable result that can be demonstrated or asserted in isolation; delivers at least one `AC-###` behavior (or a behavior-preserving prefactor verified by existing tests). |
| Fits one fresh context window | Bounded diff and one coherent purpose, so a fresh implementer subagent can complete it from the graph row + architecture pointers without hidden coupling. Split the task if it does not fit. |
| Traceable mapping | Maps to `TASK-###` and to the `FR-###`/`AC-###`/`BLK-###`/`CON-###` it touches; every upstream `FR/AC/BLK/CON` maps to at least one task and no task is orphaned (DEV-01). |
| Declared edges | Records its incoming blocking edges (`Blocked by` task IDs or `—`) and its architecture blocks/contracts; outgoing edges ("what this task blocks") are the inverse of the other tasks' `Blocked by` entries and must be consistent. |

The task graph is a DAG: blocking edges must be acyclic. A cycle means the split is wrong — re-slice the tasks instead of scheduling around it.

**Ready frontier.** A task is `ready` when all its blockers are `done`; `blocked` when any blocker is not `done`; `in_progress` while being implemented; `done` once its slice is merged/committed and its evidence is recorded. Work the ready frontier **blockers-first**: schedule blocking tasks before their dependents. When several tasks are ready, order by dependency depth/critical path and risk (contract/prefactor work first), not by file order.

**Prefactoring first.** "Make the change easy, then make the easy change." Any preparatory slice that makes the real change small — extract a seam, characterize existing behavior with tests, add an interface or flag, rename/move — is its own `TASK-###` node. Prefactors go before the slices that depend on them. Prefactors are behavior-preserving: the existing suite stays green.

**Parallel-safety.** Two tasks that touch the same files, contract, or schema are serialized with a blocking edge; never mark coupled tasks as independently ready.

Example graph rows (dev-report §2):

| Task ID | Description | Block(s) | FR / AC | Blocked by | Demoable outcome |
| :--- | :--- | :--- | :--- | :--- | :--- |
| TASK-001 | Prefactor: extract billing seam + characterization tests | BLK-001 | AC-001 | — | Existing billing tests still green on the extracted seam |
| TASK-002 | Vertical slice: price preview endpoint → UI badge | BLK-001, BLK-002 | FR-001 / AC-001, AC-002 | TASK-001 | Preview price visible for a cart; AC-001/AC-002 asserted |
| TASK-003 | Vertical slice: invoice generation uses preview pricing | BLK-002 | FR-002 / AC-003 | TASK-002 | Invoice total matches preview for a sample order |

## 2. Wide refactors: expand-contract

Wide, cross-cutting, or hard-to-reverse refactors (shared interface renames, contract/schema migrations, wide call-site changes) are the **exception** to single-slice refactoring. When one slice cannot stay complete, demoable, and green within one context window, use expand-contract:

1. **Expand.** Add the new form beside the old one (new function/endpoint/field/table/column/flag). Both forms coexist; existing call sites are untouched; the full suite stays green. This is its own `TASK-###` slice.
2. **Migrate.** Move call sites to the new form in **blast-radius-sized batches**. Each batch is one `TASK-###` slice with declared blocking edges, bounded by a coherent scope (module, directory, owning team), independently verifiable, and **leaves the suite green**. Do not claim partial completion of a batch's call sites.
3. **Contract.** After all batches are migrated and no consumer still uses the old form (verified by repository search/tests/telemetry), delete or deprecate the old form. The contract slice covers only the old form's removal plus regression tests for the new form.

Blocking edges: every migrate batch is blocked by expand (and by prior batches when they share invariants); contract is blocked by every migrate batch.

**Exception — batches that cannot stay green alone.** If a batch cannot be independently green (shared tests assert the old contract, an atomic contract swap, lockstep consumer change), do not merge intermediate batches to the mainline. Put the whole expand-contract sequence on a **shared integration branch** (or a stacked sequence of tasks on the integration branch) and end with an explicit **integrate-and-verify ticket** `TASK-###` that runs the full deterministic checks on the combined change and confirms no mixed old/new state remains. Record the rationale (and a `DEC-###`/ADR when the refactor affects architecture, contracts, or rollout).

## 3. Execution modes

After building the graph, choose an execution mode and record it in dev-report §2:

- **Sequential** — the default, and the fallback whenever the host lacks the required parallel capabilities.
- **Parallel** — optional, capability-gated; uses a fresh implementer subagent per ready frontier task.

### 3.1 Capability check (before choosing parallel)

Confirm the host supports **both**:
- fresh subagent contexts per implementer (so each slice is implemented independently), and
- git worktree creation plus branch/merge operations.

If either capability is missing, or the graph's frontier is effectively single-threaded (all tasks serialized by blocking edges or shared files), use sequential mode and record the capability check / fallback reason. Never claim parallel mode when implementers share one working tree.

### 3.2 Sequential mode (default and fallback)

- One implementer (the Developer Maker) works the ready frontier blockers-first on the **integration branch** (the current working/feature branch when specific branching conventions are absent).
- For each task: mark `in_progress`; write/run the slice's acceptance tests first and capture RED (assertion failure on behavior; not parse/import/compile/missing-symbol error); implement; capture GREEN; update dev-report §2 and §4; commit the slice; mark `done`; recompute the frontier.
- Re-run affected checks after each slice. After all tasks are `done`, run the **final integrated deterministic checks** (lint, typecheck, unit/component/integration/e2e tests, build, security scans) on the integration HEAD and attach raw output in dev-report §8.
- Record `execution mode: sequential` (or `sequential (fallback)` with the reason), the integration branch, and the final head commit. Per-task branch/worktree and merge-commit fields are `—`.

### 3.3 Parallel mode (optional, capability-gated)

1. **Integration branch.** The Developer Maker (or a merger subagent) creates or identifies the integration branch for the feature and records it. All implementer worktrees are based on its current tip.
2. **Frontier loop.** Compute ready frontier tasks; tasks with unmet blockers stay `blocked`.
3. **Dispatch implementers.** For each ready task (bounded by available implementer slots; prefer non-overlapping task file sets), dispatch a **fresh implementer subagent** with the role dispatch contract from `references/roles-and-capabilities.md`:
   - Role/lane: Developer Maker implementer; writes only implementation and test files for its slice — never `development/dev-report.md`, `decisions.md`, or accepted upstream artifacts.
   - Context pointers: stage reference, this reference, architecture blocks/contracts, relevant `FR/AC`, and the task's graph row (`TASK-###`, `Blocked by`, `Block(s)`, demoable outcome).
   - Base: the recorded integration branch tip.
4. **Worktree/branch isolation.** The implementer creates its own git worktree and branch from the recorded integration branch tip, confirms the worktree base (for example `git rev-parse HEAD` and `git merge-base` against the recorded integration tip) before editing, and reports the branch, worktree, and base commit.
5. **Test-first slice.** The implementer drives RED→GREEN test-first for its slice, captures raw RED/GREEN output and changed files, commits on its task branch, and marks the slice done in its completion report.
6. **Sync before done.** Before reporting done, the implementer merges the current integration branch tip into its task branch, resolves trivial conflicts or reports them, and re-runs its slice checks so it is green against the latest integrated state.
7. **Integrate.** A **merger subagent or the Developer Maker** integrates each completed task into the integration branch: verify changed files are within the slice/lane, merge the task branch, record the merge commit SHA, and re-run the task's checks on the merge result when the merge was non-trivial or resolved conflicts. Update dev-report §2 (`Status`, `Changed files`, `Branch / worktree`, merge commit) and recompute the frontier; newly unblocked tasks become `ready` and may be dispatched.
8. **Failure/conflict handling.** If checks fail or conflicts cannot be resolved cleanly, do not mark the task `done` and do not start downstream tasks. Return it to `in_progress`, re-dispatch/resolve in the task branch, or revert the merge commit into the integration branch and record the revert.
9. **Final integrated verification.** When all tasks are `done`, run the full deterministic checks (lint, typecheck, all test levels, build, security scans) on the **integration HEAD**; attach raw output in dev-report §8 and record the final head commit SHA. If final checks fail, fix through a task/merger flow and re-run the full suite; the recorded final head commit must be the commit that passed.
10. **Review binding.** The Developer Checker and PR Review verify the **integration HEAD commit SHA** (not individual task branches). PR Review checks out that same head commit in its separate worktree.
11. **Cleanup.** Worktrees may be removed after merge, but their recorded paths must have existed and matched the recorded branch/base during execution.

## 4. Evidence recorded in dev-report

- §2 execution metadata: execution mode (`sequential` / `parallel`), integration branch, final head commit, capability check / fallback reason.
- §2 task graph rows: `Blocked by`, `Demoable outcome`, `Branch / worktree`, `Status` (`ready | blocked | in_progress | done`), changed files, and mapping to `BLK/CON/FR/AC`.
- Per-task branch/worktree and merge commits (parallel mode), or `—` markers (sequential mode).
- §4 RED/GREEN evidence per slice/test and §8 final integrated checks run on the recorded final head commit.
- Prefactor and expand-contract usage: which tasks are prefactors or expand/migrate/contract batches, the rationale, and the integrate-and-verify ticket when a shared integration branch was needed.
- Existing QA coverage matrix, defect log, threat model, scan evidence, and security sign-off stay in place; parallel execution never relaxes them.

## 5. Checker verification checklist (DEV-14..DEV-20)

- Slices are vertical, demoable, bounded to one context, and fully mapped to `TASK/FR/AC/BLK/CON`; no horizontal layer-only, oversized, or orphan tasks.
- Blocking edges are acyclic and consistent with the recorded done/merge order; no task started before its blockers were `done`; prefactors precede dependents.
- Wide refactors follow expand-contract (expand beside old → green migrate batches → contract); when batches cannot stay green alone, a shared integration branch and integrate-and-verify ticket exist and are recorded.
- Execution mode is recorded; parallel mode records the capability check, integration branch, per-task branch/worktree bases, merge commits, and final head; sequential fallback records the reason and runs on the integration/current branch.
- Per-slice RED/GREEN evidence exists and the final integrated checks were run on the integration HEAD; that commit SHA matches the dev-report final head commit and the commit the checker re-verified.
- Pre-agreed test seams are recorded in the architecture/contracts or task plan and dev-report execution metadata (`DEV-16`); tests are behavior-focused and implementation-decoupled (`DEV-17`), assertions are non-tautological (`DEV-18`), mocks are contract-faithful with no drift (`DEV-19`), and refactoring is isolated and owned by review (`DEV-20`).
- Failure, conflict, and revert paths are documented where they occurred.

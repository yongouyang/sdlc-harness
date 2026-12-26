# Interrogation Protocol

Every check has two layers: a written gate review and an interactive interrogation interview.

## 1. Gate review (written, deterministic)

- Evaluate every applicable rubric criterion (universal + stage-specific) as `pass`, `fail`, or `n/a` with evidence: artifact section/line, code file:line, raw command output, or screenshot path.
- Re-run deterministic commands yourself (lint, typecheck, tests, build, security scans) in the correct environment/worktree; attach your own output. Never rely only on maker-provided logs.
- Findings are numbered (`F1`, `F2`, …), classified `blocking` or `advisory`, and include location, finding, and required action.
- One unresolved blocking finding prevents `PASS`/`APPROVED`.
- `n/a` requires a one-line rationale. Missing evidence is `fail`.
- Record constitution conformance, decision recording, lane compliance, traceability, version/hash binding, and mode compliance.
- Write the review report from `templates/review-report.md` with `target_version`, `target_sha256`, `commit_sha` (for code stages), evidence, findings, `required_changes` (blocking actions only), and verdict.

## 2. Interrogation interview (round-based)

After the gate review, resolve decisions that cannot be derived from artifacts or workspace.

### Rules

- **Facts are the checker's job.** Look in files, docs, git, tests, and tools before asking. Never ask the author for something derivable from the workspace.
- **Decisions are the owner's job.** Route per operational mode:
  - HITL: class-M/H decisions go to the human.
  - Autonomous: the author agent answers; consequential resolutions are recorded as `DEC-###` (`pending_review`). If the author is uncertain, trigger HITL rather than guessing.
- **One frontier per round.** Batch independent questions in one round. Questions depending on another open answer go to a later round.
- **Question format:**

```text
Q1 — <question title>
<question body, options with trade-offs>
Recommended answer: <option; "yes" accepts this>
```

- **Record everything** in the review report: question, recommended answer, response, resolution (`resolved | deferred (owner, date) | blocking | recorded as DEC-XXX`).
- **Termination:** done when every open decision is settled or explicitly deferred with an owner and date. Unresolved blocking decisions prevent `PASS`/`APPROVED`.

## 3. For PR Review

- Equivalent interaction happens through PR review comments/discussion when a PR integration is available, plus the structured `pr-review/pr-review.md`.
- Findings must reference file:line and be based on the current head commit.
- The PR Reviewer Checker verifies feedback is accurate, specific, actionable, and consistent with the report/verdict.

## 4. Loop feedback

Only blocking findings and the `required_changes` list are returned to the maker. Advisory findings remain in the report and handoff ledger but do not enter the maker's revision prompt. After revision, the maker updates version/hash and the checker re-runs the gate review.

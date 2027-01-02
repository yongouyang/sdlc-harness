# Host Adapters: Running sdlc-harness on Any Agent Host

`sdlc-harness` is a portable Agent Skills package. Its core (`SKILL.md`, `references/`, `templates/`, `scripts/`) states **what** must happen and leaves **how** to the host. Host-specific configuration — skill install paths, agent definitions, tool names, hooks, permission rules, and isolation flags — belongs to the host project or host configuration, never to the portable skill core.

This document gives concrete adapter patterns for Pi, Claude Code, and generic Agent Skills hosts. It does not add workflow rules: role lanes, fresh-context checks, worktree isolation, risk-based approval, and decision authority are defined in the skill and its references.

## 1. Portability boundary

- **Portable core:** one model-invoked entry skill (`SKILL.md`), on-demand references, plain Markdown templates, stdlib helper scripts, and `state.json` schema v3. No Claude-only frontmatter, no host hook syntax, no vendor-specific tool names.
- **Host adapter:** non-portable configuration that maps host capabilities onto the core requirements. Keep it in host settings, project agent definitions, or the host project's docs.
- **Enforced vs audited:** every adapter records which controls the host actually enforces and which are audited by a checker. Never label a prompt-only guardrail as enforced.
- **Invariants are never waived by an adapter.** Missing capabilities degrade to an audited fallback or sequential execution, or escalate to `BLOCKED` when a required control cannot be met. They never relax the invariant.

Invariants that every adapter must preserve:

1. Single model-invoked entry skill; the model can discover and invoke it from the `SKILL.md` description.
2. Checkers run in a fresh context from the maker; the PR Reviewer Maker and Checker are separate contexts.
3. Role lanes hold: checkers write only their review report, makers do not edit accepted upstream artifacts, and the PR Reviewer treats code/tests/branch/history as read-only and never merges.
4. PR Review runs in a separate git worktree pinned to the recorded `base_commit_sha`/`head_commit_sha` and re-runs deterministic checks independently.
5. Evidence-or-fail, hash/SHA binding, risk-based G2 approval, class-H human approval, and loop-budget escalation hold regardless of host features.

## 2. Capability mapping

| Capability | Used for | Required behavior | If unavailable |
| :--- | :--- | :--- | :--- |
| Skill install / model invocation | Entry point | Skill directory discoverable at a host skill path; model invokes from description | Point host at the directory or use its skill-path flag; never split into multiple entry skills |
| Fresh context / subagents | Checker independence, two-axis PR review, parallel implementers | Fresh context per checker; separate Standards and Spec axis inputs when parallel | Sequential fallback: new session per checker; PR axes run sequentially (Standards then Spec) without cross-contamination |
| Git worktree + branch/merge | PR Review isolation, parallel development | Separate worktree at recorded base/head SHAs; per-task worktrees on an integration branch | PR Review without worktree isolation → `BLOCKED` for human resolution; parallel development → sequential fallback |
| Write restrictions / tool allowlist | Role lanes | Checkers and PR Reviewer cannot edit code or upstream artifacts | Audited: checker inspects `git status --porcelain` and `git diff --name-only`; out-of-lane writes are a blocking finding |
| Permission rules / hooks | Class-H protection, lane enforcement | Deny or ask before destructive/irreversible actions; optional path guards | Audited + explicit human approval; record `audited` |
| PR integration (`gh`/`glab`/API/MCP) | Posting PR feedback | Post summary/inline review and record links when available | Set `feedback_posted: false`; deliver the report to the human reviewer |
| Model routing | Role cost/quality fit | Optional per-role model choice | Use the host default; never trade away checker independence or evidence |

## 3. Pi adapter

### Install and entry

Pi discovers skills from `~/.pi/agent/skills/` or a project skill directory. Symlink the package directory as a single entry skill:

```bash
ln -s "$(pwd)/skills/sdlc-harness" ~/.pi/agent/skills/sdlc-harness
# or a project-local location:
#   .pi/skills/sdlc-harness or .agents/skills/sdlc-harness
# then /reload or restart Pi
```

Keep the package's `SKILL.md` frontmatter portable (`name: sdlc-harness`, trimmed model-invocation `description`, no `disable-model-invocation: true`). Do not add Pi-only settings to `SKILL.md`; put them in Pi configuration.

### Fresh context and two-axis PR review

- Use `pi-subagents` (or the host's fresh-session mechanism) to dispatch each checker, the two PR review axes, and any parallel implementers.
- Give each dispatched agent only its own context pointers and lane, following `references/roles-and-capabilities.md` and `references/two-axis-review.md`.
- For the Standards and Spec axes, run two fresh subagents in parallel. Paste the complete Fowler smell baseline into the Standards prompt; do not give Standards the spec or Spec the standards.
- **Sequential fallback:** if `pi-subagents` is unavailable, open a new Pi session for each checker and run the two axes sequentially (Standards to completion, then Spec) with the same input separation. Record the fallback in the review record.

### Worktrees

PR Review and optional parallel development rely on git worktrees. The host needs shell access to `git`, not a special Pi feature:

```bash
# PR Review: isolated, detached at the recorded head commit
git worktree add --detach /tmp/sdlc-pr-review-<feature> <head-sha>
git -C /tmp/sdlc-pr-review-<feature> rev-parse HEAD

# Parallel development: per-task branch from the integration branch tip
git worktree add -b task/TASK-002 /tmp/sdlc-TASK-002 <integration-branch-tip>
git -C /tmp/sdlc-TASK-002 rev-parse HEAD
```

Record the worktree path, branch, base commit, and merge commit in `development/dev-report.md` §2 or the PR review frontmatter. Remove worktrees after merge only if the recorded paths existed and matched the recorded base during execution.

### Permission and extension limitations

Pi's core skill mechanism does not enforce file-path lanes by itself. Depending on the host configuration, you may have:

- subagent tool allowlists/denylists that remove write/edit tools from a checker;
- permission or approval prompts for destructive commands;
- extensions/hooks that guard paths or commands;
- no such controls at all.

Use what exists, and record the rest as **audited**. A prompt that says "do not edit code" is not enforcement. When lane enforcement is audited, the checker inspects `git status --porcelain` and `git diff --name-only`, reports any out-of-lane change as a blocking finding, and records `audited`.

### Sequential fallback for development

Parallel development is optional and capability-gated (`references/development-execution.md` §3). Use `sequential` when Pi lacks fresh implementer subagents or worktree/merge support, or when the task frontier is effectively single-threaded. Record in dev-report §2:

```text
Execution mode: sequential (fallback)
Reason: pi-subagents unavailable for fresh implementer contexts
Integration branch: feat/example
Final head commit: <sha>
```

PR Review still requires a separate worktree via `git`; if worktree creation is impossible, escalate `BLOCKED` rather than reviewing the developer's working tree.

### Example Pi adapter record

```text
Host: Pi
Invocation: model-invoked skill via ~/.pi/agent/skills/sdlc-harness
Fresh context (checkers): enforced — pi-subagents fresh subagent per checker
PR two-axis review: enforced parallel — fresh Standards and Spec subagents
PR worktree isolation: enforced — git worktree add --detach at recorded head
Lane compliance: audited — no write-restricted Pi tools; checker inspected git status/diff
Parallel development: sequential (fallback) — reason recorded in dev-report §2
PR feedback: optional gh/glab via scripts/pr_integration.py; feedback_posted: false when unavailable
```

## 4. Claude Code adapter

Claude Code is an optional adapter target. Its agent definitions, tool restrictions, hooks, and settings are **host-specific configuration**; do not copy them into `skills/sdlc-harness/` or into `SKILL.md`.

### Install and entry

Place the portable package at `.claude/skills/sdlc-harness/` (project) or `~/.claude/skills/sdlc-harness/` (user) as a single model-invoked skill. Keep `SKILL.md` free of Claude-only frontmatter.

### Subagents, fresh context, and writer restrictions

Use host agent definitions or the Task/agent tool to run checkers, PR axes, and parallel implementers in fresh contexts. A checker agent can be restricted to read-only tools for code and upstream artifacts, with writes limited to its review path (for example through `tools`/`disallowedTools` plus path-aware permission rules or hooks):

```yaml
# .claude/agents/developer-checker.md — adapter example, not skill core
tools: Read, Grep, Glob, Bash
disallowedTools: Write, Edit
```

Shell access (`Bash`) can still write files unless the host sandbox, permission rules, or a hook blocks it. If those are absent, treat lane isolation as **audited**, not enforced, and have the checker inspect `git status --porcelain` / `git diff --name-only` and report violations as blocking.

### Skills preload and context pointers

If the host supports preloading skills in an agent definition (for example a `skills` field), preload the portable skill and pass role-specific pointers in the dispatch prompt: stage reference, rubric criteria, accepted upstream artifacts, constitution, and filtered decisions. Do not paste the whole skill or unrelated references into context; point at them. The PR Reviewer Maker/Checker and two-axis subagents must still be independent contexts.

### Isolation worktree

Use the host's worktree isolation option where supported (for example an agent `isolation: worktree` setting) or explicit git worktrees:

```bash
git worktree add --detach /tmp/sdlc-pr-review-<feature> <head-sha>
git -C /tmp/sdlc-pr-review-<feature> rev-parse HEAD
```

For either mechanism, verify and record `base_commit_sha`, `head_commit_sha`, and the worktree path. Worktree cleanup is optional, but the worktree must have existed at those SHAs.

### Hooks and permissions as optional adapters

- **PreToolUse hooks** can block writes outside a role's lane or destructive commands (for example `git push`, `git merge`, production/destructive operations) before they execute.
- **PostToolUse hooks** can append an audit trail of paths and commands touched.
- **Permission allow/deny/ask rules** can deny reviewer merge/push commands, require approval for class-H actions, or restrict shell commands by pattern.
- Keep hook and permission syntax in project settings or host config. The skill only requires the behavior; if hooks are not configured, the control is audited and class-H actions still require human approval.

### Two-axis review and parallel development

Run Standards and Spec as fresh parallel subagents when supported; otherwise sequential fallback. For development, use a fresh implementer subagent and isolated worktree/branch per ready frontier task only when the host supports both; otherwise choose sequential mode and record the fallback reason in dev-report §2.

### Example Claude Code adapter record

```text
Host: Claude Code
Invocation: model-invoked skill at .claude/skills/sdlc-harness
Fresh context (checkers): enforced — dedicated subagent per checker
Lane compliance: enforced for writes via restricted agent tools + PreToolUse path guard
PR worktree isolation: enforced — isolation worktree (or explicit git worktree add)
Two-axis review: enforced parallel — two fresh subagents with isolated inputs
Parallel development: enforced — fresh implementer subagents + worktrees from integration branch
Class-H protection: enforced — permission ask/deny rules for destructive commands
PR feedback: gh via scripts/pr_integration.py; feedback_posted: false when unavailable
```

If any "enforced" row cannot be backed by actual host configuration, record it as `audited` instead.

## 5. Generic Agent Skills host adapter

A generic Agent Skills host may provide only skill discovery and a chat session. That is enough to run the workflow with audited fallbacks.

1. **Install:** place `skills/sdlc-harness` in the host's skills location or pass it as the skill path. One model-invoked entry skill, no wrapper skill.
2. **Fresh sessions:** start a new session for each checker and for PR Review. Use the role-agent dispatch skeleton in `references/roles-and-capabilities.md` with file pointers so the new session loads only what it needs.
3. **Manual worktrees:** create the PR Review worktree with `git worktree add --detach <path> <head-sha>`, verify `rev-parse HEAD`, and keep code/tests read-only. Use the same per-task pattern for parallel development if fresh implementer sessions and worktrees are available.
4. **Audited lane fallback:** with no write restrictions, the checker audits changed paths with `git status --porcelain` and `git diff --name-only`, confirms no edits outside the lane, and records `audited`.
5. **Two-axis review:** run Standards first to completion, then Spec, each with only its own inputs; do not carry Standards findings into the Spec pass. Record that both axes were run sequentially.
6. **Sequential development fallback:** record `Execution mode: sequential (fallback)` and the reason in dev-report §2. Work the ready frontier blockers-first on the integration/current branch.
7. **PR integration:** use `scripts/pr_integration.py` with `gh`/`glab` when available; otherwise set `feedback_posted: false` and deliver the report to the human reviewer.
8. **Class-H actions:** with no host permission enforcement, agents must stop and request explicit human approval; this is never relaxed.

If the host cannot provide a separate git worktree for PR Review, do not substitute the developer's working tree: record `BLOCKED` and escalate the limitation to the human reviewer.

## 6. Recording enforced vs audited

Every review report and dev-report records how controls were realized. Use a compact table in the review report (or the host adapter note it references):

| Control | Status | Evidence |
| :--- | :--- | :--- |
| Fresh context (checker / axes) | enforced / audited | Fresh subagent or new session; sequential axis fallback recorded |
| Lane compliance | enforced / audited | Host write restriction or `git status`/`git diff --name-only` audit |
| PR worktree isolation | enforced | Recorded worktree path + `rev-parse HEAD` matching base/head SHAs |
| Parallel development | enforced / sequential (fallback) | Per-task branch/worktree/merge records or fallback reason |
| Class-H / destructive commands | enforced / audited | Permission/hook rule or explicit human approval record |
| PR feedback | enforced / fallback | Posted review links or `feedback_posted: false` reason |

Rules for the record:

- A control is **enforced** only when the host actually prevents the prohibited action (tool restriction, sandbox/permission, hook, or separate worktree).
- Everything else is **audited**: a checker verifies after the fact and reports violations as blocking findings.
- A missing feature changes the adapter mechanism or triggers sequential fallback; it never removes a required artifact, check, evidence item, or human gate.

## 7. Adapter checklist

- [ ] Single model-invoked skill installed; `SKILL.md` contains no host-specific frontmatter or hook syntax.
- [ ] Skill directory references and templates resolve from the host skill path.
- [ ] Fresh context is scheduled for checkers, PR Reviewer Checker, and two-axis review (parallel where supported; sequential fallback recorded otherwise).
- [ ] PR Review uses a separate worktree at the recorded base/head SHAs and never edits code/tests/branch or merges.
- [ ] Lane controls are recorded `enforced` or `audited`; audited checks inspect changed files.
- [ ] Parallel development capability was checked; sequential fallback reason is recorded when used.
- [ ] Class-H actions require recorded human approval or constitution pre-authorization under every adapter.
- [ ] Optional PR integration falls back to `feedback_posted: false` with the report delivered to the human reviewer.

## 8. Dogfood validation record (2027-01-02)

- Host: Pi 1.12.0, skill installed via `~/.pi/agent/skills/sdlc-harness` symlink; discovered and invoked without `--skill` injection.
- Three parallel autonomous runs on isolated host repos: Low (PR body template), Medium-expected (TDD rubric update), High (token-authenticated PII export).
- All three used sequential development because tasks touched shared files; fresh checker contexts and two-axis PR review worked; the High-risk run paused correctly at `G2 pending` rather than inventing human approval.
- Finding applied: autonomous G1 must be recorded as `pending` after asynchronous package delivery, not `auto_approved` (see `references/operational-modes.md`).

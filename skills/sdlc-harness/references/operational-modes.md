# Operational Modes: HITL and Autonomous

The feature's `operationalMode` is stored in `state.json`. **Default: `autonomous`.**

## Mode definitions

| Mode | Decision model | Human involvement |
| :--- | :--- | :--- |
| **Autonomous** (default) | Agents make class-L and class-M decisions and record them in `decisions.md` as `DEC-###` with rationale, then present the decision register to the human reviewer. If an agent is uncertain or must ask a question, it triggers HITL for that decision instead of guessing. Class-H decisions still require explicit human approval unless pre-authorized in `constitution.md`. | Human reviewer receives the Decision Review Package at G1 (asynchronously) and before G2; may override any decision. Risk-based PR review applies: Low risk may be approved by PR Reviewer; Medium/High require human approval. |
| **HITL** (triggered or requested) | Agents present options + recommendation; humans decide class-M and class-H decisions. Only class-L decisions are agent-made. | Human participates in interviews, approves decisions as they arise, approves G1 synchronously, and performs required human PR review (Medium/High). |

## When to engage HITL

Engage HITL **only** when:

1. **Agent-initiated:** a maker or checker has a question or uncertainty that cannot be resolved from artifacts, workspace, or tools, and an interactive human decision is needed. The agent must present:
   - the specific question and why it cannot be resolved from available evidence,
   - options (with trade-offs),
   - a recommended answer that "yes" would accept,
   - the affected decision class and scope (feature/stage/decision).
2. **Human-initiated:** the human operator explicitly requests HITL mode (for the feature, a stage, or a decision).

Never trigger HITL for facts the agent can look up itself. Never stay silent and guess when genuinely blocked.

## Recording mode changes

Append to `state.json` `history` (append-only):

```json
{ "at": "ISO-8601", "event": "hitl_triggered", "actor": "<role>", "stage": "<stage>", "reason": "<why>", "scope": "decision:...", "question": "<short>" }
{ "at": "ISO-8601", "event": "mode_changed", "actor": "human", "from": "autonomous", "to": "hitl", "reason": "explicit request" }
```

After an agent-triggered HITL question is resolved, return that scope to `autonomous` unless the human chooses to keep HITL. Switching back to autonomous from human-requested HITL is explicit.

## Decision classes

| Class | Definition | Examples | HITL | Autonomous |
| :--- | :--- | :--- | :--- | :--- |
| **L** (low impact) | Reversible, local, derivable from accepted artifacts/constitution. | Naming, formatting, file layout inside a block, low-risk implementation detail. | Agent decides; log if non-obvious. | Agent decides; log if non-obvious. |
| **M** (consequential) | Affects scope interpretation, design approach, UX behavior, architecture option, priorities, test strategy, or cross-stage contracts. | Choosing an API shape among feasible options, selecting a UX pattern, deferring an edge case, choosing a test level. | Human decides before dependent work proceeds. | Agent decides; log `DEC-###`, status `pending_review`; presented at gates. |
| **H** (high impact / irreversible) | Destructive or irreversible actions, production deploy, spend, legal/compliance/privacy risk acceptance, security exception, breaking public API, data deletion, constitution change. | Deploying to prod, deleting data, accepting a high vulnerability, changing auth model. | Human approval required. | Human approval required unless explicitly pre-authorized in `constitution.md` with scope. |

## Decision Review Package

Present to the human reviewer at G1 and G2 (and on request):

- Accepted artifacts with versions and SHA-256 hashes, commit SHAs where applicable.
- `decisions.md` filtered to medium/high-risk and `pending_review` decisions, plus any human overrides.
- Open questions/assumptions and escalation items.
- Gate verdicts and open advisory findings; for PR review: risk rating, findings/feedback, and verdict.
- For Medium/High risk PRs: areas requiring focused human review, impact if wrong, rollback considerations.

## Human gates

| Gate | When | HITL | Autonomous |
| :--- | :--- | :--- | :--- |
| **G1 — Design approval** | After Architecture PASS, before Development. | Human approves PRD + UX + architecture + decisions synchronously before Development starts. | Decision Review Package delivered asynchronously; record `G1.status: pending` (human review/override outstanding) while Development may proceed unless a class-H decision or flagged blocker is open. Do not mark G1 `auto_approved`. |
| **G2 — PR merge / release approval** | After PR Review. | Low risk + checks green + no blocking findings → PR Reviewer `APPROVED` auto-satisfies G2. Medium/High → human review/approval required. | Same risk-based rule: Low may be auto-approved by PR Reviewer; Medium/High require human approval. |

Record gate status in `state.json` `humanGates` (`pending | approved | changes_requested | rejected | auto_approved`, `reviewedBy`, `reviewedAt`, and for G2 `riskRating`, `approvalMode`). `auto_approved` applies only to G2 Low-risk approval per policy; autonomous G1 remains `pending` until the human accepts/overrides the asynchronously delivered package.

## Mode and authority invariants

- Mode affects **decision authority only** — never maker/checker independence, evidence requirements, class-H approvals, or risk-based human PR review.
- Human overrides of any decision, risk rating, or approval must be recorded and re-open affected stages with version bump and PASS/approval invalidation.
- In both modes, the PR Reviewer Checker must validate PR verdicts and risk ratings.

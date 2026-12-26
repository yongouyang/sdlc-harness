# Research: Personas, Roles, and Flows in Popular Agentic SDLC Repositories

**Date:** 2026-12-26
**Purpose:** Survey popular GitHub repos implementing multi-agent / persona-based software delivery to identify patterns worth borrowing into `sdlc-harness` (v0.2 design).
**Method:** GitHub API star counts and README/docs fetched directly. Star counts are a snapshot and change over time. A few small repos are included because their *patterns* are unusually relevant, even though they are not popular.

---

## 1. Repositories Reviewed

### 1.1 Large, widely adopted projects

| Repo | Stars | What it is | Roles / flow highlights |
| :--- | ---: | :--- | :--- |
| [obra/superpowers](https://github.com/obra/superpowers) | ~344k | Composable agent-skills software development methodology | Brainstorm → spec → implementation plan → subagent-driven development with per-task review; strict TDD (RED-GREEN-REFACTOR); verification-before-completion; requesting/receiving code review; git worktrees |
| [github/spec-kit](https://github.com/github/spec-kit) | ~157k | GitHub's Spec-Driven Development toolkit | Constitution → Specify → Clarify → Plan → Checklist → Tasks → Analyze → Implement → Converge; separate bug-fix (assess/fix/test) and idea-assessment (go/clarify/kill) flows; presets, extensions, bundles |
| [Fission-AI/OpenSpec](https://github.com/Fission-AI/OpenSpec) | ~78k | Lightweight spec-driven workflow for AI coding tools | Change folder: `proposal.md`, `specs/` (requirements + WHEN/THEN scenarios), `design.md`, `tasks.md`; explicit "fluid not rigid"; archive completed changes; shared spec stores across repos |
| [FoundationAgents/MetaGPT](https://github.com/FoundationAgents/MetaGPT) | ~72k | Multi-agent framework modeled as an AI software company | Product manager / architect / project manager / engineer roles; SOP-driven handoffs (`Code = SOP(Team)`); structured artifacts: user stories, requirements, data structures, APIs, docs |
| [bmad-code-org/BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD) | ~57k | Agile AI-driven development methodology (v7) | Four activities: **Clarify → Plan → Build & Verify → Learn & Adjust**; agents: analyst, PM, PO, UX designer, system architect, developer; ticket tree (initiative/epic/story), fast lane for small changes, party mode, adaptive elicitation |
| [wshobson/agents](https://github.com/wshobson/agents) | ~44k | Cross-harness plugin/agent/skill marketplace (199 agents, 186 skills) | Granular specialists: `architect-reviewer`, `security-auditor`, `threat-modeling-expert`, `test-automator`, `tdd-orchestrator`, `qa-tester`, `accessibility-expert`, `observability-engineer`, `docs-architect`, C4 context/container/component/code agents; single Markdown source + adapters (incl. Pi) |
| [Yeachan-Heo/oh-my-claudecode](https://github.com/Yeachan-Heo/oh-my-claudecode) | ~41k | Teams-first multi-agent orchestration | Staged team pipeline `team-plan → team-prd → team-exec → team-verify → team-fix (loop)`; evidence-based completion checks; per-role model routing; persistent verify/fix loops |
| [OpenBMB/ChatDev](https://github.com/OpenBMB/ChatDev) | ~35k | Virtual software company multi-agent system | CEO/CTO/programmer/reviewer/tester roles; phase-based chats (design, coding, testing, documenting); human can play reviewer; incremental development (work on existing code); experience refinement across tasks |
| [VoltAgent/awesome-claude-code-subagents](https://github.com/VoltAgent/awesome-claude-code-subagents) | ~28k | 100+ specialized subagent prompts | Broad role taxonomy for engineering, QA, security, docs, DevOps |
| [buildermethods/agent-os](https://github.com/buildermethods/agent-os) | ~5.7k | Standards injection + spec shaping | Extract codebase standards and inject relevant ones into agent context during spec/plan work |

### 1.2 Smaller repos with notable patterns

These have low star counts; they are cited for specific mechanics, not popularity.

| Repo | Notable pattern |
| :--- | :--- |
| [PIsberg/speckit-agents](https://github.com/PIsberg/speckit-agents) | Hooks-enforced role lanes; hash-bound audit gate; test-first evidence; spec-gatekeeper; fast-track `patcher` with line/file budgets |
| [dharmsahu-hash/knowledgewala-agentic-sdlc](https://github.com/dharmsahu-hash/knowledgewala-agentic-sdlc) | "The agent that writes the code is never the agent that judges it"; per-task parallel review (test/security/performance); capped loops; `--lite` mode; read-only analyst roles; run report + audit trail; honest token/cost accounting |
| [tusshaarpd/sdlc-agent-army](https://github.com/tusshaarpd/sdlc-agent-army) | PM + architect + data engineer + project manager + developer + QA + DevOps + security; two human gates; 13-category scenario catalogue; numeric NFRs; architect conformance review; evidence-or-fail; per-loop budgets |
| [JinkzEvol/specSDLC](https://github.com/JinkzEvol/specSDLC) | Narrow agents with hard verdicts; "domain leads prepare evidence, stage agents issue verdicts"; evidence-driven gates; ownership lanes for parallel agents; self-improvement loop |
| [palakornims/sdlc-workflow-ai-driven-development](https://github.com/palakornims/sdlc-workflow-ai-driven-development) | Product-owner validation mode; traceability matrix; validation findings (`VAL-`) |

---

## 2. Borrowable Patterns, Grouped by Theme

### 2.1 Process and workflow structure

| Pattern | Source(s) | How it could fit `sdlc-harness` |
| :--- | :--- | :--- |
| **Project constitution** — standing principles (quality, testing, TDD, API rules, compliance) that every stage and rubric is evaluated against, written once per project | Spec Kit (`/speckit.constitution`); Agent OS standards; specSDLC knowledge files | Add optional `constitution.md` at project root (or feature root) as a required input to every checker. Rubrics gain a "conforms to constitution" criterion. Constitution changes invalidate existing passes. |
| **Size the process to the work (fast lane / lite mode)** — tiny changes skip most stages; full depth only for substantive features | BMAD v7 fast lane; knowledgewala `--lite`; spec-kit bug-fix/assessment entry points; speckit-agents `patcher` | Add a `routes` section to the design: Full, Standard (skip UX when no UI), Lite (bug fix/small change: PO brief → Dev → QA), plus hard budget for fast track. Prevents over-ceremony and token blow-up. |
| **Clarify before planning** — a dedicated pass that asks a bounded set of targeted questions (with options + recommendation) and folds answers into the spec before design starts | Spec Kit `/clarify` (up to 5 targeted Qs); BMAD adaptive elicitation; speckit-agents product-owner hands over up to 5 questions with 2–4 options and recommended first | Keep the interrogation concept but add an explicit **up-front clarify gate** in maker stages (especially PO/UX) before the checker runs, reducing gate-review churn. |
| **Read-only cross-artifact consistency analysis** — after plan/tasks, before implementation, analyze spec ↔ plan ↔ tasks for contradictions, gaps, orphan tasks, and return findings to the owning stage | Spec Kit `/analyze`; `spec-gatekeeper` requirement-to-test table; our traceability rubric | Add a dedicated `analyze` check (meta-checker / orchestrator step) between Architecture and Development, and optionally before Delivery. It never edits artifacts; it produces findings and routes them back. |
| **Converge loop** — after implementation, assess code against spec/plan/tasks; if gaps exist append remaining tasks and re-implement; stop only when "Converged" | Spec Kit `/converge`; Superpowers verification-before-completion; BMAD Learn & Adjust | Add a **convergence check** as the exit criterion for Development/QA (or before Delivery): "no unimplemented requirement, no untested AC, no orphan task." Track `converged` in state. |
| **Learn & Adjust / retrospective** — after an epic, run a retrospective; lessons are promoted into standing rules/constitution/rubrics via human-approved changes, not left in chat | BMAD Learn & Adjust; specSDLC self-improvement loop; ChatDev iterative experience refinement | Add an optional `retrospective.md` per completed feature; promote accepted lessons into `constitution.md` or rubric overlays via a human-approved change. |
| **Living / archived specs** — completed changes are archived and canonical specs updated; artifacts remain editable, with gates re-triggered on change | OpenSpec archive + living specs; Spec Kit update workflow; BMAD ticket as source of truth | Keep the artifact tree, add `delivery/archive/` after acceptance and a rule: editing an accepted artifact bumps its version and invalidates its PASS until re-checked. |
| **Cross-repo spec stores** — requirements/plans can live in a shared repo consumed by multiple code repos | OpenSpec Stores; Agent OS standards | Note as a v0.3+ scaling option: `state.json` and artifacts can live in a spec repo; add `repo` metadata to artifacts. |
| **Bug-fix / idea-assessment flows** — separate entry procedures with their own verdicts (bug: `verified | partial | failed`; idea: `go | needs-clarification | kill`) | Spec Kit extensions | Add route profiles in the skill entry: `assess`, `bugfix`, `feature`. |

### 2.2 Roles, checkers, and authority

| Pattern | Source(s) | How it could fit `sdlc-harness` |
| :--- | :--- | :--- |
| **Standing roles beyond the current 4** — Data Engineer, DevOps/Platform, Performance/Load, Accessibility, Technical Writer, Delivery/Project Manager | tusshaarpd/sdlc-agent-army (data, DevOps, PM); wshobson/agents (accessibility, docs, observability); ChatDev (documenting phase); speckit-agents (`load-tester`) | Add optional personas that activate based on feature triggers: data model/migration work → Data Engineer; deployment/infra change → DevOps; performance NFR or high traffic → Performance/Load; public UI → Accessibility; large surface → Technical Writer; any multi-stage run → Delivery Manager for status/RAG/RAID. |
| **Delivery manager / orchestrator status** — a role (or orchestrator behavior) that maintains plan, RAID log, RAG status, loop budgets, and go/no-go checklist at every handoff | tusshaarpd/sdlc-agent-army; BMAD `bmad` Chief of Staff; knowledgewala run report | Add a `status.md`/RAG summary to `state.json` and have the orchestrator report `GREEN/AMBER/RED` after each gate; stop on RED and ask the human. |
| **Checker roles are strictly read-only; maker writes only its lane** — planner cannot write code; implementer cannot edit tests; checkers write only review reports; write boundaries enforced by tooling/hooks, not prose | speckit-agents (hooks), knowledgewala (tools per agent), specSDLC (lanes); Superpowers TDD separation | Add an explicit **role capability matrix** (read/write paths and tools) to each stage contract. Where the host supports hooks/permissions, enforce it; otherwise the skill must state the lane in the role prompt and the checker must verify out-of-lane changes at stop. |
| **Split "evidence preparation" from "verdict issuance"** — domain leads gather evidence; formal stage agents issue pass/fail verdicts | specSDLC; our Maker/Checker split | Keep the Maker/Checker split but make explicit that the checker may gather its own evidence and must issue a hard verdict; a checker cannot accept maker-provided logs alone. |
| **Architecture conformance review after implementation** — the architect (not only QA) checks the built code against the architecture/ADRs before release | tusshaarpd/sdlc-agent-army (`CONFORMANCE: PASS/FAIL`); BMAD Winston reviews code readiness | Add a second Architecture checkpoint after QA (or fold into QA/Security): `ARCH conform` gate verifying blocks/contracts/ADRs match implementation, deviations logged as ADR. |
| **Opt-in specialist reviews** — security/load/perf reviews join only when requested or triggered by risk | speckit-agents (`--security`, `--load-test`); BMAD optional modules | Support risk-based activation: Security always for auth/PII/payment/external-facing; otherwise opt-in. Load/performance only when NFRs exist. Record skipped-stage rationale in `state.json`. |
| **Human approval gates at irreversible points** — typically two: after design (PRD + architecture + plan) and before shipping/deploy; agents never deploy to prod or spend money alone | tusshaarpd (2 gates); knowledgewala (approve tasks, approve deploy); Spec Kit human review per command; ChatDev human reviewer | Formalize `human_gates` in `state.json`: `G1` design approval (after Architecture), `G2` release approval (before Delivery/deploy). Add explicit rule that agents never perform destructive/irreversible actions without recorded approval. |
| **Party mode / council for high-stakes decisions** — gather multiple specialist agents to debate trade-offs | BMAD party mode; pi-subagents council-mode | Optional for architecture choices, security exceptions, or conflicting checkers: run a bounded multi-advisor review and record the decision + rationale as an ADR. |

### 2.3 Artifacts, rubrics, and evidence

| Pattern | Source(s) | How it could fit `sdlc-harness` |
| :--- | :--- | :--- |
| **Scenario catalogue** — classify scenarios exhaustively (happy path, alternate, edge, failure, abuse, etc. — 13 categories in that repo) | tusshaarpd/sdlc-agent-army PM; Spec Kit user stories + WHEN/THEN scenarios; OpenSpec scenarios | Add a scenario taxonomy to the PO rubric/template; require each `FR` to enumerate scenarios across categories and map `AC` to them; QA must test each scenario. |
| **Numeric NFRs** — non-functional requirements must be concrete numbers ("p95 < 300 ms at 200 RPS"), never adjectives | tusshaarpd; our PO-06 vague-language rule | Tighten PO-06/PO-07: NFRs require threshold + condition + measurement method; otherwise failing finding. |
| **Requirements-quality checklists as "unit tests for requirements"** — reviewer-owned checklists; agents cannot self-approve; implementation reads checklist state as a gate | Spec Kit `/checklist` | Extend rubric design with generated **checklists per feature** (`checklists/requirements.md`), owned by checker, checked only by human/checker; state records unchecked items as gate blockers. |
| **Test-first evidence: RED before GREEN** — committed tests must first fail on an assertion (not parse/import/compile error), then code makes them green; test-writer and implementer are separate lanes | speckit-agents; Superpowers TDD; pi-subagents TDD patterns | Strengthen `DEV-03`/`DEV-04`: require RED evidence (command output showing failure on assertion) for every new/changed AC test, then GREEN evidence. Require QA to independently re-run. |
| **Requirement-to-test traceability matrix** — final gatekeeper produces a requirement ↔ test table and refuses approval on gaps | speckit-agents `spec-gatekeeper`; tusshaarpd QA; palakornims traceability matrix | Make the traceability matrix a first-class artifact (already in rubrics) and require QA's report to contain the full `FR/AC → scenario → test → result` table; a gap is a blocking finding. |
| **"Evidence or it didn't happen" / evidence-driven gates** — missing evidence = gate failure; paste real command output; checkers re-run commands; never trust self-report | tusshaarpd (principle 4); specSDLC (missing evidence = gate failure); Superpowers verification-before-completion; knowledgewala "writes code never judges it" | Add a global rule: no verdict without attached raw output; checker reruns declared commands itself; missing evidence fails the criterion (not `n/a`). |
| **Verdict vocabulary + hard outputs** — `PASS/FAIL`, `APPROVED/REJECTED`, `RED/GREEN/BLOCKED/FIXED`, `SECURITY: CLEAR/BLOCKED`, `NOT MEASURED`, `Converged` | speckit-agents; tusshaarpd; Spec Kit converge | Standardize our verdict markers and require machine-greppable verdict lines in review reports for orchestration/state updates. |
| **Verdicts bound to artifact hash** — a PASS is tied to a hash of constitution/spec/plan/tasks; any edit voids it; late audits of changed files are not recorded | speckit-agents | Add `artifact_sha256` / version pinning to `state.json` and review reports; editing an accepted artifact invalidates its PASS and re-opens the gate. Also bind QA/Security passes to the build/commit SHA. |
| **Review returns a minimal Required Changes list** — feedback loop sends only actionable required changes back to maker, not the full review transcript | knowledgewala; tusshaarpd per-loop caps | Add a `required_changes` list to review reports; the maker loop consumes only blocking findings + required actions; advisory notes stay in the report but do not enter the revision prompt. |
| **Architecture sizing and cost model** — size at launch and 10x; options/trade-offs; ADRs linked to PRD numbers; cost/capacity | tusshaarpd architect | Extend `ARCH` rubric: capacity estimate at launch and 10x (or stated assumption), cost model, options considered. Keep proportional: mark advisory for small features. |
| **Threat modeling + security verification depth** — STRIDE threat model, abuse cases, SAST/SCA/secret/container scans, CVSS, authorized OWASP tests, security requirements in spec phase too | wshobson (threat-modeling-expert, security-auditor); tusshaarpd security; speckit-agents security-reviewer | Enrich `SEC` rubric/template with STRIDE per boundary, abuse cases from scenario catalogue, CVSS severity, and explicit authorized-scope rule (no DoS/destructive payloads; ask before network scans). Ensure Security can review both spec state (early threat model) and implementation result (like speckit-agents). |
| **QA beyond functional tests** — load (k6), resilience, accessibility (axe), AI evals/adversarial tests, cross-browser/device E2E (Playwright) | tusshaarpd; wshobson; speckit-agents load-tester | Add optional QA verification catalog keyed to NFRs: load/perf, resilience, accessibility audit, contract/integration tests, AI eval if applicable. Make optional rows conditional on feature triggers. |
| **Checklist/verification of implementation against spec/tasks (`converge`)** — append-only missing task detection | Spec Kit converge | Already covered under process; add explicit "Converged" state before QA sign-off. |

### 2.4 Governance, safety, cost, and packaging

| Pattern | Source(s) | How it could fit `sdlc-harness` |
| :--- | :--- | :--- |
| **Per-loop budgets and retry caps with hard escalation** — e.g., QA→DEV max 3, architecture deviations max 2, security findings max 2; after 3 REDs in a row only a revised plan/new audit path | tusshaarpd; knowledgewala (max 3 task rounds); speckit-agents retry limit | Replace single `maxIterationsPerStage` with per-loop budgets in `state.json` config and record loop counts; define exact escalation artifacts. |
| **Fast-track patcher budgets** — small changes capped (e.g., 30 production lines / 2 files), protected paths, no commit/push, hook-enforced, automatic escalation if exceeded | speckit-agents `patcher` | Add optional `fast-track` route with configurable budgets and protection list; if exceeded, escalate to full workflow. |
| **Security authorization guardrails** — only scan environments you own; ask before network scans; no DoS/destructive payloads; never auto-deploy to prod | tusshaarpd; knowledgewala; our open decisions | Add a Security rules section to the contract and skill: scope statement required (`SEC-00`), explicit authorization for network/active tests, read-only default. |
| **Model routing per role** — strong model for architecture/security, cheaper for lightweight checks/formats | yeachan oh-my-claudecode role routing; speckit-agents model tiers; BMAD agent model assignment | Add optional `model`/`tier` hints per role in skill/config (`reasoning: high` for Architect/Security checkers, medium for QA etc.); driver-agnostic, not hardcoded. |
| **Cost/token transparency** — multi-agent runs cost several times one session; document and report usage; use lite mode when appropriate | knowledgewala; oh-my-claudecode; original initial-analysis telemetry ideas | Add usage/cost summary per stage to manifest/state (best-effort); include guidance on when not to use full workflow. |
| **Context budget discipline** — short role prompts; rules enforced by tooling where possible; inject only the relevant commands/standards; avoid loading full context into every role | speckit-agents (context budget, short prompts, inject repo commands/CLAUDE.md); wshobson skills reference splitting | Add a `context` section to skill packaging: each stage loads only its contract, rubric, templates, and referenced artifacts; project commands declared once in `constitution.md`/`harness.json`. |
| **Single source, multi-harness adapters** — author Markdown once, generate per-tool formats (Claude, Codex, Cursor, Copilot, OpenCode, Pi) | wshobson/agents; BMAD skills format | Design the skill package in portable Agent Skills format; provide optional adapter/build step for Pi and others; validate generated artifacts. |
| **Static evaluation of the skill itself** — check skill files, run evals and sample runs | wshobson plugin-eval; superpowers evals/writing-skills; Spec Kit version stamping | Add skill self-tests and pilot evaluation (already in §10 validation); include a linter/validator for the skill package and sample feature fixtures. |
| **Ownership lanes for parallel agents** — declare edit boundaries, contracts consumed/changed, dependency budget, stop conditions; cross-lane edits need an integration packet | specSDLC; Superpowers git worktrees; speckit-agents lanes | Add optional `lanes` to Architecture/Development for multi-agent parallel implementation; keep single-agent flow default. |
| **Immutable history/audit trail** — `state.json` history, run reports, live logs, timeline, secrets masked | knowledgewala; speckit-agents state; original initial-analysis trace | Strengthen `state.json` with append-only `history` and optional normalized `trace.jsonl`; log verdicts, loops, artifact version/hash. |

---

## 3. Recommended Changes to `sdlc-harness` (Prioritized)

### P0 — incorporate before building the skill

| # | Change | Borrowed from | Where it lands |
| :--- | :--- | :--- | :--- |
| 1 | **Project `constitution.md`** (standing engineering principles, commands, constraints) required input to all checkers | Spec Kit, Agent OS, specSDLC | Design spec §2/§8; artifact templates; rubric criterion per stage |
| 2 | **Role capability matrix** (read/write/tool boundaries) with checker read-only and test-writer/implementer lane separation; enforce via host hooks if available | speckit-agents, knowledgewala, specSDLC | Design spec §3/§5; skill packaging |
| 3 | **Verdicts bound to artifact version/hash + commit SHA**; edits invalidate PASS; state records hash | speckit-agents audit gate | Design spec §4/§8; review template; state schema |
| 4 | **Evidence-or-fail rule + checker re-execution**; missing raw output is a failed criterion | tusshaarpd, specSDLC, Superpowers | Rubrics cross-stage rules; review template |
| 5 | **RED-before-GREEN test-first evidence** in Development, with separate test and implementation concerns | speckit-agents, Superpowers | DEV rubric + dev-report template |
| 6 | **Minimal `required_changes` list** returned to maker on NEEDS_WORK; per-loop iteration budgets with escalation | knowledgewala, tusshaarpd, speckit-agents | Design spec §7; review template; state config |
| 7 | **Architecture conformance review** after implementation (second Architecture gate: `CONFORMANCE: PASS/FAIL`) | tusshaarpd sdlc-agent-army | Design spec §4; ARCH rubric; state history |
| 8 | **Human gates G1 (design approval after Architecture) and G2 (release approval before Delivery)**; no irreversible agent actions without approval | tusshaarpd, knowledgewala, BMAD | Design spec §4/§7; state schema |

### P1 — high value, next revision

| # | Change | Borrowed from | Where it lands |
| :--- | :--- | :--- | :--- |
| 9 | **Process sizing / routes**: Full, Standard, Lite (bug fix / small change), with explicit skip rules and rationale in state | BMAD, knowledgewala `--lite`, spec-kit bug/assess | Design spec §4; skill entry |
| 10 | **Up-front Clarify step** (bounded targeted questions with recommended answers) inside maker stages before checking | Spec Kit `/clarify`, BMAD AE, speckit-agents | Maker duties / templates |
| 11 | **Cross-artifact consistency analysis gate** (read-only `analyze`) before Development and before Delivery | Spec Kit `/analyze`, `spec-gatekeeper` | New meta-check / orchestrator step; rubric |
| 12 | **Convergence check** (`Converged`) after QA/Security before Delivery; append missing tasks and re-loop | Spec Kit `/converge`, Superpowers verification | Design spec §4; QA/Dev contract |
| 13 | **Scenario catalogue taxonomy** in PRD; every FR enumerates scenarios; QA maps tests to scenarios | tusshaarpd 13-category catalogue; Spec/OpenSpec scenarios | PO/UX/QA rubrics + templates |
| 14 | **Numeric NFR rule** (threshold + condition + measurement) | tusshaarpd | PO rubric/template |
| 15 | **Requirements-quality checklists** (reviewer-owned; agent cannot self-approve; unchecked = gate blocker) | Spec Kit `/checklist` | Artifacts/checker rules |
| 16 | **Optional specialist roles**: Data Engineer, DevOps/Platform, Performance/Load, Accessibility, Technical Writer; triggered by feature flags | tusshaarpd, wshobson, speckit-agents load-tester | Design spec §3; rubric sections |
| 17 | **Delivery Manager/orchestrator status**: RAG status + RAID log + budget tracking at each handoff; stop on RED | tusshaarpd, BMAD Chief of Staff, knowledgewala report | Design spec §4/§8; state schema |
| 18 | **Retrospective / Learn & Adjust**; lessons promoted to constitution/rubrics via human-approved change | BMAD, specSDLC, ChatDev | New optional artifact/protocol |
| 19 | **Expanded Security**: STRIDE per trust boundary, abuse cases, CVSS findings, authorization scope rules (no destructive/active scans without approval), early spec-state review | wshobson, tusshaarpd, speckit-agents | SEC rubric/template |
| 20 | **Model/role hints + cost/usage summary + context-budget rules** | oh-my-claudecode, speckit-agents, knowledgewala | Skill packaging/design §9 |
| 21 | **Standard verdict tokens** (`PASS|FAIL`, `APPROVED|REJECTED`, `RED|GREEN|BLOCKED`, `CLEAR|BLOCKED`, `NOT MEASURED`, `Converged`) in report templates | speckit-agents, tusshaarpd, Spec Kit | Review templates; orchestrator parsing |

### P2 — scaling and ecosystem

| # | Change | Borrowed from |
| :--- | :--- | :--- |
| 22 | Archive/living specs; edit invalidates gate; versioned change history | OpenSpec |
| 23 | Fast-track/patcher route with configurable line/file budgets and protected paths | speckit-agents |
| 24 | Lanes + worktrees for parallel implementation agents | specSDLC, Superpowers |
| 25 | Party mode / advisor council for high-stakes decisions and disagreements | BMAD, pi-subagents council-mode |
| 26 | Cross-repo spec stores / shared specs | OpenSpec Stores |
| 27 | Single Markdown source + adapters for multiple hosts; skill validator/evals | wshobson/agents, Superpowers writing-skills |
| 28 | Append-only normalized telemetry (`trace.jsonl`) + scorecard hooks | original initial-analysis, knowledgewala |

---

## 4. Cautions / Things Not to Copy Blindly

- **Role explosion.** More roles (Data, DevOps, Performance, Accessibility, Writer) increase token cost and coordination overhead. Make them conditional/optional and keep the full-route mandatory set at PO, UX, Architecture, Development, QA, Security.
- **Ceremony for small changes.** Spec Kit is praised for thoroughness but criticized (e.g., by OpenSpec) as heavy and rigid. Adopt routes/lite mode so small fixes do not generate PRD + UX + architecture documents.
- **Prompt-only guardrails.** Repos that enforce lanes with hooks note that prose rules are requests and hooks are guarantees. In a portable skill, state rules clearly and add host-specific enforcement where supported; do not *claim* enforcement the host cannot provide.
- **Gate rigidity vs fluid editing.** OpenSpec's "fluid not rigid" philosophy is a useful counterweight: artifacts should be editable, but any edit must invalidate prior PASS hashes so accepted upstream errors cannot silently flow downstream.
- **Security scope.** Never let a security role run active scans, DoS tests, or destructive payloads against non-authorized targets; require explicit scope/authorization and prefer read-only checks by default.
- **Self-reported success.** Every surveyed high-quality workflow converges on independent verification, attached evidence, and deterministic checks. Avoid letting makers mark their own gates as passed.
- **Multi-agent cost.** knowledgewala documents ~0.5M subagent tokens for a small 4-task demo and warns multi-agent is slower/costlier. Include cost guidance and avoid running checkers in unnecessary stages.

---

## 5. Sources

- [obra/superpowers](https://github.com/obra/superpowers) — README and skills library.
- [github/spec-kit](https://github.com/github/spec-kit) — README; [Agentic SDD command reference](https://github.github.io/spec-kit/reference/agentic-sdd.html).
- [Fission-AI/OpenSpec](https://github.com/Fission-AI/OpenSpec) — README.
- [FoundationAgents/MetaGPT](https://github.com/FoundationAgents/MetaGPT) — README.
- [bmad-code-org/BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD) — README; [Meet the Agents](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/agents/agents.md); [How BMad Works](https://docs.bmad-method.org/start/how-bmad-works/).
- [wshobson/agents](https://github.com/wshobson/agents) — README and [agents documentation](https://github.com/wshobson/agents/blob/main/docs/agents.md).
- [Yeachan-Heo/oh-my-claudecode](https://github.com/Yeachan-Heo/oh-my-claudecode) — README.
- [OpenBMB/ChatDev](https://github.com/OpenBMB/ChatDev) — README.
- [VoltAgent/awesome-claude-code-subagents](https://github.com/VoltAgent/awesome-claude-code-subagents).
- [buildermethods/agent-os](https://github.com/buildermethods/agent-os) — README.
- [PIsberg/speckit-agents](https://github.com/PIsberg/speckit-agents) — README (team, guardrails, audit gate).
- [dharmsahu-hash/knowledgewala-agentic-sdlc](https://github.com/dharmsahu-hash/knowledgewala-agentic-sdlc) — README.
- [tusshaarpd/sdlc-agent-army](https://github.com/tusshaarpd/sdlc-agent-army) — README.
- [JinkzEvol/specSDLC](https://github.com/JinkzEvol/specSDLC) — README.
- [palakornims/sdlc-workflow-ai-driven-development](https://github.com/palakornims/sdlc-workflow-ai-driven-development) — README.

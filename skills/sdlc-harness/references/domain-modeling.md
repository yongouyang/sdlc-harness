# Domain Modeling

Actively build and sharpen the host project's domain language as Product, UX, and Architecture work proceeds. This is the active discipline: challenge terms, test them with concrete scenarios, and write resolved terms and durable decisions down the moment they crystallise.

Merely reading `GLOSSARY.md` for vocabulary is not this skill. This discipline is for changing the model, not just consuming it.

## Where domain docs live

Host project root (not inside the per-feature artifact folder):

```text
<host project root>/
├── GLOSSARY.md          # canonical domain terms, single source of truth
├── docs/
│   ├── adr/             # durable, project-level Architecture Decision Records
│   └── constitution.md
└── ...
```

- **Single bounded context:** one root `GLOSSARY.md` + `docs/adr/`.
- **Multiple bounded contexts:** add a root `GLOSSARY-MAP.md` pointing to each context's `GLOSSARY.md` and `docs/adr/` location.
- Create files lazily: create `GLOSSARY.md` when the first term is resolved; create `docs/adr/` when the first durable ADR is needed.
- Per-feature workflow decisions still go in `decisions.md` as `DEC-###`. Durable architecture decisions use `ADR-###`; when an ADR is project-wide, write it once under `docs/adr/` and link it from `architecture/architecture.md` instead of copying it. Per-feature ADRs may remain in the architecture artifact when they only affect that feature's accepted design.
- `GLOSSARY.md` is a glossary and nothing else: no implementation details, specs, or scratch notes.

## During a session

### Challenge against the glossary

When the user or an artifact uses a term that conflicts with `GLOSSARY.md`, call it out immediately. "The glossary defines *cancellation* as X, but you seem to mean Y. Which is it?"

### Sharpen fuzzy language

When a vague or overloaded term appears, propose a precise canonical term. "You're saying *account*: do you mean the Customer or the User? Those are different things."

### Qualify generic nouns

When a generic noun (action, event, status, type) would mean two things in one context, qualify it with the concept that owns it: **Message Action**, not **Action**. Across bounded contexts, leave it bare because the context already qualifies it.

### Stress-test with concrete scenarios

When domain relationships are discussed, invent edge-case scenarios that force precision about the boundaries between concepts.

### Cross-reference with code

When an artifact or user states how something works, check whether the code agrees. Surface contradictions: "The code cancels entire Orders, but the PRD says partial cancellation is possible. Which is right?"

### Update `GLOSSARY.md` inline

When a term is resolved, update `GLOSSARY.md` right there rather than batching. Each entry states the term, its definition, and optional "avoid" synonyms. Use the project's existing glossary format when one exists; otherwise:

```markdown
**Term**:
Definition in domain language.
_Avoid_: synonym that causes confusion
```

### Offer ADRs sparingly

Create or offer an ADR only when all three hold:

1. **Hard to reverse:** changing the decision later has meaningful cost.
2. **Surprising without context:** a future reader will wonder why it was done this way.
3. **A real trade-off:** genuine alternatives existed and one was chosen for specific reasons.

If any condition is missing, skip the ADR and record a `DEC-###` if a record is still needed. When an ADR is written, capture status, context, decision, alternatives considered, consequences, and links to evidence (prototype, code, tests, or spec). Record the ADR ID in the stage artifact and in `decisions.md` when it resolves a workflow decision.

## Stage integration

- **Product:** use the glossary vocabulary in the PRD; resolve ambiguous requirement terms before accepting criteria; record resolved terms in `GLOSSARY.md`.
- **UX:** use canonical terms in flows, screens, and microcopy; flag terms that conflict with the glossary.
- **Architecture:** maintain the glossary where architecture exposes new domain boundaries; record durable architecture choices as ADRs; cross-check contracts and data model names against the glossary.
- **Checkers:** verify glossary consistency and ADR quality where relevant; check that `GLOSSARY.md` has not become a spec or implementation note.

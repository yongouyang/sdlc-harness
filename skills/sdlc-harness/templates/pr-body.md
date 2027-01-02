# Pull Request Body

> Replace every placeholder before merging (text in `<...>`). No section may be left empty; if a section truly does not apply, state `N/A — <reason>` instead of deleting the section.

## Smallest-Visual Summary

Choose the smallest sufficient visual for this change: a diagram, tree, or diff. Use one primary visual and keep it focused on the behavior that changed.

- **Diagram** (when flow, components, or boundaries changed): `<Mermaid/PlantUML diagram or short description>`
- **Tree** (when files, modules, or ownership changed): `<compact file/directory tree with one-line annotations>`
- **Diff** (when the change is small and localized): `<smallest relevant diff snippet>`

One-line summary: `<what changed and why, in one sentence>`

## Before/After Evidence

Show concrete before/after evidence that a reviewer can reproduce or inspect. Include the exact command, output, or diff excerpt that proves the change; do not paste only a claim.

**Before**
- Environment / conditions: `<branch or commit, setup, test data>`
- Evidence: `<command and observed output, or artifact excerpt>`

**After**
- Environment / conditions: `<branch or commit, setup, test data>`
- Evidence: `<command and observed output, or diff excerpt>`

**Verification commands**
- `<command>` → `<exit code and result summary>`

## Merge Danger

State the merge danger explicitly before requesting review.

- **Door classification:** `<one-way door or two-way door>` — one-way door means hard or costly to reverse (destructive/irreversible migration, data deletion, breaking public contract, auth/security/IAM change); two-way door means easily reverted with a normal git revert/rollback.
- **Blast radius:** `<who and what is affected if this is wrong: users, surfaces, modules, environments, data>`
- **Rollback plan:** `<revert/feature-flag/migration rollback steps>`
- **Reviewer attention:** `<specific files, risks, or open decisions requiring focused human review>`

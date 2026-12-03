---
name: write-spec
description: >-
  Use this after an approved brief: the same agent that explored the code and
  wrote the brief (proposal.md) now writes the delta specs with one
  scenario per acceptance criterion, a design only if needed, and tasks with
  a test per scenario at its level, using the configured spec engine (OpenSpec by default). Owns
  "Writing the spec".
---
# Write the spec

State: **Writing the spec**. Engine: `spec_engine` in `.factory/factory.yaml` (default `openspec`). Read `engines/<engine>.md` for the real file and command names. This skill uses the OpenSpec names.

You are the same Developer who wrote the brief. Do not start from scratch: reuse the exploration and the approved brief.

## Steps

1. Read the approved `proposal.md` (the brief), the answers in `.factory/decisions.md`, and your exploration notes.
2. The change folder and `proposal.md` already exist (`write-brief`). Do not rewrite the proposal; if the scope has to change, that is a scope change back to `Writing the brief`.
3. `/opsx:continue` until `specs/`, `design.md` and `tasks.md` are complete, or `/opsx:ff` if the change is small.
4. One requirement per criterion in the brief. Each requirement with its happy scenario **and at least one error or edge scenario** (Given/When/Then or the engine's format). Each scenario ends with its test level: `Test level: unit | integration | e2e`. The meaning of each level is in the test rule (`skills/build-with-tests`, step 2).
5. `design.md` only if the how is not obvious (two real paths, a migration, a contract that changes). Otherwise one line: "No design: a direct change in <file>".
6. `tasks.md`: for each scenario, a code task and a test task at its level, in any order. On a bugfix, the first task is the test that reproduces the failure. If the change really needs no test, write `No tests needed: <reason>` in `proposal.md`.
7. `openspec validate <id>`. If it fails, fix and repeat.
8. `move-state` to `Building with tests`.

## Done when (checklist)

- [ ] `proposal.md` is unchanged since the OK: same what, why, criteria and out of scope.
- [ ] Each criterion in the brief has a requirement and a scenario. None are extra.
- [ ] Nothing in "Out of scope" appears in the spec.
- [ ] Every requirement has a happy scenario and at least one error or edge scenario.
- [ ] Every scenario declares its test level, or the proposal says `No tests needed:` and why.
- [ ] `openspec validate <id>` passes.

## Anti-patterns

- A spec that describes code ("add function X") instead of behavior ("when A happens, the system does B").
- A three-page design for a twenty-line change.
- Changing the scope in the proposal after the brief was approved.
- Inventing your own format instead of using the engine's.

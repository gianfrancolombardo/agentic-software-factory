# Spec engine: OpenSpec by default, swappable

## The line between the two things

- **SDD (spec-driven development)** is the method: before writing code you write what should happen, you build against that, and when you close, the spec remains the source of truth for the system. That is what defines the states of this factory.
- **OpenSpec** is a tool that implements that method. It is the default engine here because it already provides the artifacts, the commands and the archive. We do not invent equivalents.

The states, the owners and the gates do not depend on the engine. The engine only decides **what the files and the commands are called**.

## What the factory uses from OpenSpec

Verified against the README and `docs/` of [Fission-AI/OpenSpec](https://github.com/Fission-AI/OpenSpec) (November 2026).

| What the factory needs | In OpenSpec | State where it is used |
|---|---|---|
| Change folder | `openspec/changes/<id>/` (`/opsx:new` or `openspec new change <id>`) | Intake |
| Why and what | `proposal.md` (Why, What Changes, Capabilities, Impact): **it is the brief** | Writing the brief |
| Think before committing | `/opsx:explore` | Writing the brief (the Developer explores first) |
| Requirements with scenarios | `specs/<capability>/spec.md` (delta) | Writing the spec |
| How, if needed | `design.md` | Writing the spec |
| Task list | `tasks.md` | Writing the spec, Building with tests |
| Create missing artifacts | `/opsx:continue` (one at a time) or `/opsx:ff` (all at once) | Writing the spec |
| Shape check | `openspec validate <id>` | Gate of Writing the spec |
| Implement the tasks | `/opsx:apply` | Building with tests |
| Revise artifacts if something changed | `/opsx:update` | Any step back |
| Code against the spec | `/opsx:verify` (CRITICAL, WARNING, SUGGESTION) | Self-check of Building with tests |
| Close and update the living spec | `/opsx:archive` → `openspec/changes/archive/YYYY-MM-DD-<id>/` and `openspec/specs/` | Archiving the spec |
| Change metadata | `.openspec.yaml` accepts `x-*` keys | Optional |

The only files the factory adds inside the change folder: `metrics.jsonl` (the history of the change) and `gate-report.md` (and `review-report.md` if you want to keep it).

The **brief** the human approves is `proposal.md`, not a second document. The Developer writes it after exploring (the human gets the short format (b) that links it), and once it is approved the same Developer adds the specs, design and tasks around it. There is no `brief.md` and no copy in the ticket.

### Profile and how to invoke commands

- `/opsx:new`, `/opsx:continue`, `/opsx:ff` and `/opsx:verify` are in the **expanded profile**. Turn it on with `openspec config profile` and then `openspec update` in the repo. The `core` profile ships `/opsx:propose`, `explore`, `apply`, `update`, `sync` and `archive`.
- The docs use `/opsx:<command>` as the canonical name. Each tool spells it differently: Cursor and Copilot `/opsx-propose`, skill-only tools `/openspec-propose`, Codex `$openspec-propose`. `openspec init` prints the right form for your tool.
- In Grok Bot or OpenBot the agent uses the CLI (`openspec list`, `status`, `validate`, `new change`, `instructions`, all with `--json`) and the skills that `openspec init` installs, or asks for the work in plain words.

### Project rules

Copy `skills/write-spec/engines/openspec-config.yaml` into `openspec/config.yaml` (or merge it with yours). OpenSpec injects those rules every time it generates an artifact.

## Switching engines

1. In `.factory/factory.yaml`, set `spec_engine: spec-kit` (or another name).
2. The skill `write-spec` reads `skills/write-spec/engines/<engine>.md`. That file is the adapter: a table that says what each row above is called in the new engine.
3. If your engine is missing a piece, the adapter says what to do (for example, spec-kit has no archive: close with a line in the spec and the commit).

For a new engine, copy `engines/other-engine.md` and fill in the table. If a required row stays empty and has no replacement, that engine is not enough for this factory without extra work; stay with OpenSpec.

## No engine

There is no homemade markdown fallback. If you do not want to install anything, OpenSpec is `npm install -g @fission-ai/openspec@latest` (Node 22.20 or higher) and `openspec init`. For a T0 change (docs, tests) you do not need a spec: `.openspec.yaml` with `skip_specs: true`.

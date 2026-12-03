# Optional roles

An optional role is created only if the project needs it. It **does not own a state** of the machine and does not add states: it contributes to states owned by someone else, through a handoff, and the owner decides when the contribution is done. This keeps the machine the same size for every team.

## When `create-agent-team` proposes one

| Role | Proposed when it detects | Or when the person says |
|---|---|---|
| Designer | UI code (`*.tsx`, `*.vue`, `*.svelte`, `*.swift`, `*.kt` with layouts, `templates/`, `components/`), a design system folder, or screenshots in pull requests | "we ship screens" |
| Copywriter | Locale files (`locales/`, `*.po`, `i18n/`), email templates, a marketing site, store listings, release notes | "users read our text" |
| Project lead | More than five open tickets toward one goal with a date | "we have a deadline" |
| Production watcher | A deploy target and log or error sources (CloudWatch, Sentry, Datadog, Grafana) | "this runs in production" |

Ask once, as a single yes or no listing what was detected. Default: no.

## Pattern for any optional role

Write `agents/optional/<role>.md` with these six parts, nothing more:

1. **Contributes to:** the states and the owner it hands back to.
2. **Trigger:** which flag on the brief or which files in the diff call it in (for example `ui: yes` in the brief).
3. **Inputs:** what it reads.
4. **Outputs:** one artifact, in the change folder, with a fixed name.
5. **Done when:** a checklist the owner can verify.
6. **Never:** what it must not do (usually: write application code, publish, approve).

If a role needs to own a state, it is not optional: change the state machine first, on purpose, with a decision in `.factory/decisions.md`.

Other examples that fit the pattern: Data analyst (metric definitions for a change), Security reviewer (T2 only, auth and data paths), Accessibility checker.

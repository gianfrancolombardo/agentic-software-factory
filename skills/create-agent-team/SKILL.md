---
name: create-agent-team
description: >-
  Use this when someone wants to set up a software factory of agents for a
  repo ("set up the factory", "create the agent team"): asks at most six
  questions, detects or asks which ticket tracker the team uses and which
  optional roles the project needs (designer, copywriter, project lead,
  production watcher), proposes the team for the size, creates each agent with
  its profile, skills, start-up reads and paused routines after an explicit
  yes, sets up OpenSpec and measurement, and prepares .factory/ as a draft
  pull request the person merges.
---
# Create the agent team

Leaves the factory ready for the first run. Does not merge or publish anything. Entry point for people and platforms: `START-HERE.md`.

The human is the architect and verifier. The Chief of staff orchestrates. Say this to the person in one line before asking anything.

## 1. Ask (at most six questions, with defaults)

Detect what you can before asking: the current repo and default branch; a `.github/` folder or existing issues (GitHub); a Jira or Linear project in the workspace connectors or in repo config; an existing `openspec/` folder; test commands in the README or CI.

| Question | Default |
|---|---|
| How many people work in the repo? | Infer first: unique owners in `CODEOWNERS`, GitHub collaborators (`gh api repos/<owner>/<repo>/collaborators`, skip bots), or git authors. If you see more than one person, use that count (not `solo`) and confirm. If nothing is found, 1 → `solo` |
| Which repo and which base branch receive pull requests? | the current one, `main` |
| Where do tickets live? (GitHub Issues, Jira, Linear, or none) | whatever you detected; if nothing, `none` (state in `metrics.jsonl`) |
| Spec engine? | OpenSpec |
| Which commands test a change? | the ones you find in the repo; show them for confirmation |
| Which areas are sensitive? (money, personal data, permissions) | none extra |

"Go with the defaults" is enough to continue.

**Optional roles: one yes or no.** Detect signals (`agents/optional/README.md`): UI code, locale files or email templates, a goal with a date and more than five tickets, a deploy target with log sources. List only what you detected, with the reason, and ask once: "I also suggest Designer (found `src/components/`) and Production watcher (found a deploy workflow). Add them? yes / no / pick". Default: no.

If the tracker is Jira or Linear, also confirm the existing workflow status names and fill `tracker.statuses` with those names, not invented ones. Confirm how the exact factory state will be stored (`comment` by default).

## 2. Propose the team

**Day 1 skills depend on the number of people**, not only on the variant name:

- **One person:** load `build-with-tests`, `verify-change` and `sign-tests-by-sha`. Do not create a Reviewer or load `compute-risk-tier` unless the person asks. They read the diff and merge.
- **More than one person:** those three, plus a separate Reviewer agent (`review-by-tier`) and `compute-risk-tier`, from day 1.

The rest of the skills wait until weeks 2 to 4, or until their absence hurts. If a solo setup later becomes a team, add the Reviewer and `compute-risk-tier` then.

| Size | Agents (when you go past day 1, or on day 1 for a team of more than one person) |
|---|---|
| solo | One agent as Chief of staff, Developer and Test runner. A separate Reviewer only if the person asked for one on day 1, or later. Plus the optional roles accepted |
| small | Chief of staff, Developer, Test runner, Reviewer. Plus the optional roles accepted |
| large | Per team: Chief of staff, Developer(s), Reviewer. Test runner in CI. One Production watcher for all. One Project lead per project with a date |

For each agent show one row: role in one line, states it owns (or contributes to), what it reads on start, skills, triggers, what it cannot do. The rows are in the table in `START-HERE.md` and the detail in `agents/<role>.md`. Ask for an explicit yes.

## 3. Create

With the yes, following `docs/adapters/<platform>.md`:

1. Each agent with the profile from its card (`agents/<role>.md` or `agents/optional/<role>.md`, "Profile to paste"), with `{PROJECT}`, `{TEAM}` and the other placeholders filled.
2. Only the skills on its card (each profile ends with "Load only these skills: ..."). Never the whole folder.
3. What it reads on start, written into its profile or memory (one line).
4. Routines **paused**: Chief of staff board and metrics, Project lead check-in, Production watcher. No fixed schedule: say how to turn each one on and let the human pick the frequency. Until they are on, nothing moves by itself.
5. Tell each agent who the others are and how to send a handoff (`templates/handoff.md`).
6. Write down what this platform can measure (tokens per change, per role, or only shares) in `.factory/decisions.md`, from `docs/metrics.md`.

## 4. Prepare the repo as a draft pull request

On a new branch:

- `openspec init` (if it is not there) and the expanded profile: `openspec config profile`, `openspec update`.
- `openspec/config.yaml` with the rules from `skills/write-spec/engines/openspec-config.yaml`.
- `.factory/factory.yaml` from `factory.example.yaml` with the answers, including `tracker`.
- `.factory/risk.yaml` from `skills/compute-risk-tier/risk.yaml`, with the sensitive areas in `t2_domains`.
- `.factory/gate.cmds` with the confirmed commands.
- `.factory/decisions.md` from `templates/decisions.md`.
- `roles.optional` in `factory.yaml` with what the person accepted.
- `AGENTS.md` from `AGENTS.example.md`.

Open the pull request as a draft and ask the person to review and merge it. Never merge it yourself.

## 5. Trial run

The guided T1 trial in `START-HERE.md` step 7 (single source). Report where it got stuck.

## Report

Agents created with their skills (core and optional), paused routines, tracker chosen and how the exact state is stored, what can be measured on this platform, link to the pull request, result of the trial run, and what is still left to decide (format (a), one at a time). Point the person to `docs/team-guide.md` to share with teammates.

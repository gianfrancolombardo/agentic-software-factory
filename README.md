# agentic-software-factory

**A lightweight software factory of agents: a state machine that takes a request from intake to production, with skills, agent cards and three deterministic scripts. It runs on the agent app you already use.**

> Version 1.0.0. MIT license.
>
> **Setting this up, or giving it to an agent? Open [START-HERE.md](START-HERE.md).** Sharing with teammates: [docs/team-guide.md](docs/team-guide.md).

## Why

Agents write code quickly. What slows teams down is everything around it: unclear tickets, tests nobody signs, reviews with no criteria, and a human who ends up carrying messages between agents.

This repository gives that work a shape. Each change moves through named states. Each state has one owner and one condition to leave it. Scripts decide what is not up for debate (did the tests pass on this exact commit, how risky is this diff, which transitions exist). The human is the architect and the verifier: they set the rules and decide at a few fixed moments, with a short format for each.

It is not an orchestrator and not a platform. It reuses [OpenSpec](https://github.com/Fission-AI/OpenSpec) as the default spec engine (proposal, specs, design, tasks, archive), and other engines plug in through an adapter.

## How it works

```mermaid
stateDiagram-v2
    direction LR
    state "Intake" as A
    state "Writing the brief" as B
    state "Brief awaiting OK" as C
    state "Writing the spec" as D
    state "Building with tests" as E
    state "Tests running" as F
    state "In review" as H
    state "Archiving the spec" as I
    state "Ready to merge" as J
    state "Integrated, awaiting deploy" as K
    state "In production" as L
    [*] --> A
    A --> B: routed
    B --> C: proposal.md and draft PR
    C --> D: human OK
    D --> E
    E --> F
    F --> H: pass, T1 or T2
    F --> I: pass, T0
    F --> E: fail
    H --> I: APPROVE
    H --> E: changes
    I --> J
    J --> K: human merge
    K --> L: deploy OK
    L --> [*]
```

- **One owner per state.** The Chief of staff handles intake and routing, the Developer explores, writes the brief (`proposal.md`) and builds, the Test runner runs the gate, the Reviewer reviews by risk tier. Details per role: [agents/](agents/).
- **The brief is `proposal.md`.** The Developer opens a branch and a draft pull request from it, and the human answers `ok`, `changes` or `no`.
- **Tests sign the exact commit.** `gate.sh` runs the project's tests and signs the SHA. No tests, no signature. Its rules, and those of `risk_tier.py`, are read from the base branch, so a change cannot loosen what judges it.
- **Risk decides the effort.** `risk_tier.py` gives T0, T1 or T2 from the diff. T1 and T2 get a Reviewer; T2 adds SAST and mutation evidence. T0 auto-merge is off by default and starts in shadow mode: the factory records `would-have-auto-merged` and the human still approves.
- **Verified by running it.** The Developer starts the app, exercises the change and attaches the evidence, or writes `Not verified: <reason>`.
- **Three rounds, then a human.** After 3 gate failures or 3 review rounds, the change goes to Decision pending with a summary.
- **One history.** `metrics.jsonl` in the change folder has one line per transition, with its evidence, stamped by a script. The ticket carries one label per state.
- **Humans approve merge and deploy.** No agent merges or deploys.

Overview in one page: [docs/overview.md](docs/overview.md). Every state in detail: [docs/state-machine.md](docs/state-machine.md).

## Quick start

1. **Install OpenSpec** (prerequisites are in [START-HERE.md](START-HERE.md)):

   ```bash
   npm install -g @fission-ai/openspec@latest
   openspec init --tools none --no-animation --no-copilot-cloud .
   ```

2. **Copy the skills** from `skills/` into your agent app (as bot skills in Grok Bot or OpenBot, or as files the agent reads in a generic tool).
3. **Ask the agent that will be Chief of staff to follow [START-HERE.md](START-HERE.md).** It runs `create-agent-team`: up to six questions plus one yes or no for optional roles. It detects your tracker and proposes the team for your size.
4. **Accept the proposal.** It creates the agents with their profiles and paused routines, and prepares a draft pull request with `.factory/` and `openspec/config.yaml`. You merge it and turn on the protections it lists.
5. **Run a short guided trial** with one T1 change through every state, review included ([START-HERE.md](START-HERE.md), step 7). Then turn routines on, one at a time.

## Start with 3 skills

The repository has 15 skills. Do not load them all.

- **One person:** day 1 is **`build-with-tests`, `verify-change` and `sign-tests-by-sha`**, plus an `AGENTS.md` and a `gate.cmds`. You read the diff and merge.
- **More than one person:** those three, plus a separate Reviewer (`review-by-tier`) and `compute-risk-tier`, from day 1. The setup agent asks, or infers the count from `CODEOWNERS` or repository collaborators.

| When | Add |
|---|---|
| **Day 1, one person** | the 3 skills above and `gate.sh` |
| **Day 1, more than one person** | those three, plus `compute-risk-tier` and a separate Reviewer |
| **Weeks 2 to 4** | if you started solo, the Reviewer and `compute-risk-tier`; then `write-spec` and `write-brief`, `move-state`, `measure-flow`, `decision-formats`, `archive-and-release`. T0 auto-merge stays in shadow mode until a review window is clean (see [docs/risk-policy.md](docs/risk-policy.md)) |
| **When it hurts** | `coordinate-changes` and `create-agent-team`, `watch-production`, `drive-project-to-goal`, T2 extras (semgrep, mutation), the gate in CI, Designer and Copywriter |

Each agent loads only the skills on its card.

## Repository structure

```text
START-HERE.md             give this to your agent platform: how to create and configure the team
README.md                 this file
CHANGELOG.md              release notes
CONTRIBUTING.md           how to contribute
SECURITY.md               how to report a vulnerability
AGENTS.example.md         what goes in the AGENTS.md of your repo
factory.example.yaml      configuration (goes to .factory/factory.yaml)
agents/                   one card per role (states, inputs, outputs, done, permissions, profile to paste), human.md
agents/optional/          designer, copywriter, and the pattern for any optional role
docs/                     overview, state machine, spec engine, risk, metrics, feedback loop, team guide, variants, glossary, adapters
skills/                   the skills the agents load (three scripts, copied to `.factory/bin/`: gate.sh, risk_tier.py, metrics_report.py)
templates/                decisions, ticket, gate-report, review-report, handoff, development-impact, CODEOWNERS.example
```

| Skill | What it is for | States |
|---|---|---|
| `create-agent-team` | Creates the team for the size and leaves the repo ready | (setup) |
| `coordinate-changes` | Receives requests, keeps the board, routes, talks to the human | Intake, Blocked, In production |
| `write-brief` | Explores the code and writes the brief as `proposal.md`, with a branch and a draft pull request | Writing the brief |
| `write-spec` | Writes the specs, design and tasks after the brief is approved (OpenSpec by default) | Writing the spec |
| `build-with-tests` | Implements by the test rule (levels, error and edge cases, flaky policy) and leaves the pull request with a trace | Building with tests |
| `verify-change` | Starts the app, exercises the change, attaches evidence or `Not verified: <reason>` | Building with tests (end), checked in In review |
| `sign-tests-by-sha` | Runs the tests and signs the exact SHA (`gate.sh`, rules from the base); no tests, no signature; SAST and mutation on T2; then the tier | Tests running |
| `compute-risk-tier` | T0, T1 or T2 from the diff (`risk_tier.py`, `risk.yaml` from the base) | Building with tests (proposed), Tests running (final) |
| `review-by-tier` | Review with the effort the tier needs; checks test levels and error cases, reads mutation on T2 | In review |
| `archive-and-release` | Archive before merge, merge and deploy requests, ticket status | Archiving the spec, Ready to merge, Integrated, awaiting deploy |
| `decision-formats` | The short formats for the human (single source of the list) | Brief awaiting OK, Decision pending, Ready to merge, Integrated, Blocked |
| `move-state` | How a change moves from one state to the next, one line with evidence in `metrics.jsonl` and one label on the ticket | All |
| `drive-project-to-goal` | Optional steward: pushes a goal with a date until there is evidence | (watches all) |
| `measure-flow` | One metrics line per transition; report with `metrics_report.py` | All |
| `watch-production` | Production watcher routine: read-only logs and errors, requests through Intake | (after In production) |

## Team-size variants

Pick the smallest one that works and step up when a missing piece hurts. Full table: [docs/variants.md](docs/variants.md).

| | Solo | Small (2 to 6) | Large (more than 6) |
|---|---|---|---|
| Agents | One agent as Chief of staff, Developer and Test runner, plus a separate Reviewer | Chief of staff, Developer, Test runner, Reviewer | Per team, with the Test runner in CI and one Project lead per project |
| States | The same 11 | The same 11 | The same 11 |
| Tracker | The one you already use, or only `metrics.jsonl` | The team tracker | The organization tracker |
| Merge | Human | Human; T0 auto-merge off by default (shadow mode), on only after a clean review window | Same |

## Principles

- **One way, not the way.** This is a way to build a software factory, not the way. Tomorrow a single instruction may replace several of these states. What stays stable is the states and their exits, not the tools: OpenSpec, spec-kit, Grok Bot or OpenBot are plugs.
- **Do not reinvent the wheel.** If a tool already covers a piece, use the tool.
- **Enough quality for each case.** A docs change does not need a reviewer; a migration does.
- **What is deterministic is done by code.** Risk and the test signature come from a script, not from an agent's opinion. A correction that repeats becomes a check, not a longer prompt.
- **Humans approve merge and deploy.** The human decides at fixed moments with short formats, one decision per message, and does not reread agent chatter.
- **Garbage in, garbage out.** A ticket that is not ready is fixed at Intake, before anyone explores code.
- **Files before chat.** State lives in `metrics.jsonl` and the ticket label, not in a conversation.
- **Proactive, not on call.** Agents move their own work and use every connector before asking. Routines ship **paused**: the human turns them on and picks the frequency.
- **Measure two things:** where the time goes and where the tokens go. Tokens only if the platform shows them, never invented.
- **Start small.** Add a piece when its absence hurts.

## FAQ

**Is this a framework I install?** No. It is a set of skills, agent cards, templates and three scripts that you copy into the agent app you already use.

**Do I need OpenSpec?** It is the default engine. [spec-kit](https://github.com/github/spec-kit) has an adapter, and [docs/spec-engine.md](docs/spec-engine.md) explains how to add another.

**Which agent platforms work?** Any whose agents can read files and run commands. Adapters for [Grok Bot](docs/adapters/grok-bot.md), [OpenBot](docs/adapters/openbot.md) and a [generic tool](docs/adapters/generic.md) are included.

**Can an agent merge or deploy?** No. Merge and deploy need a human OK. T0 auto-merge is off by default. In shadow mode the factory records `would-have-auto-merged` and you still approve. Turn it on only after a clean review window (`metrics_report.py t0-shadow`); the platform's auto-merge does the merge, not an agent.

**What if I cannot start the app to verify a change?** Write `Not verified: <reason>`. The Reviewer judges whether the reason holds.

**Can I run it without an agent app?** Yes: terminal agents on servers follow the same state machine, and a process or a webhook fires each transition instead of a routine. See the alternative path in [docs/variants.md](docs/variants.md).

## Influences

- [OpenSpec](https://github.com/Fission-AI/OpenSpec) (Fission AI): the default spec engine.
- [spec-kit](https://github.com/github/spec-kit): the alternative engine, through an adapter.
- Lauren Tan, ["All Code Is Slop (Except Mine)"](https://ai.engineer/talks/O_zcc6Xl12g-all-code-is-slop-except-mine), AI Engineer CODE 2026: put decisions in code and deterministic checks before prose, verify behavior by running the app, and automate the outer loop only after the inner loop is reliable. Her skills pack is [pstack](https://github.com/cursor/plugins/tree/main/pstack).

## Contributing

Issues and pull requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). To report a vulnerability, see [SECURITY.md](SECURITY.md).

## License

MIT. See [LICENSE](LICENSE). Release notes: [CHANGELOG.md](CHANGELOG.md).

# Overview

One page. If you understand this, you understand the factory. The detail of each step is in [state-machine.md](state-machine.md) and in `agents/`.

## The idea in three lines

1. A change moves through states with clear names. Each state has one owner and one exit condition.
2. Agents do the work; scripts decide what is not up for debate (whether the tests passed on that SHA, how risky the diff is).
3. The human decides at a few fixed moments, each with a short format (see "The human moments" below).

## States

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

From any state the change can go to **Decision pending** or **Blocked** and come back. The history is `openspec/changes/<id>/metrics.jsonl`; the ticket carries one label per state. See [state-machine.md](state-machine.md).

## Roles

| Role | In one line | Owns | Never |
|---|---|---|---|
| Chief of staff | Orchestrates: receives requests, routes work, keeps the board, measures, talks to the human | Intake, Blocked, In production | Writes the brief, writes code, or merges |
| Developer | Explores the code, writes the brief (`proposal.md`), builds with tests, verifies in runtime, archives | Writing the brief, Writing the spec, Building with tests, Archiving the spec | Reviews their own pull request, or touches production credentials |
| Test runner | Runs the tests, signs the result by SHA and sets the tier | Tests running | Fixes code so the tests pass |
| Reviewer | Reviews by risk and proposes, does not publish | In review | Builds, merges, or publishes comments |
| Production watcher | Read-only: looks at production logs and errors, opens requests that enter through Intake | None | Fixes, reverts, or deploys |
| Project lead (optional) | Steward: pushes a goal with a date until there is evidence it is reached | None: watches every change in the project | Approves in the human's name, implements |
| Designer, Copywriter (optional) | UI flows and screen states; user-facing text. Only if the project needs them ([agents/optional/](../agents/optional/)) | None: contribute to brief, spec and review | Write application code, publish |
| Human | Architect and verifier: designs the rules, decides at four gates | Brief awaiting OK, Decision pending, Ready to merge, Integrated, awaiting deploy | Orchestrates or relays messages between agents |

On a solo team, the same agent can be Chief of staff, Developer and Test runner. The Reviewer and the Production watcher are always someone else.

The Developer explores the code, writes the brief as `proposal.md`, surfaces decisions for the human and then writes the rest of the spec: the context from the code that was just read is not handed off.

## The human moments

| Moment | Format (in `skills/decision-formats`) | Expected answer |
|---|---|---|
| Approve a brief | (b) Brief to approve | `ok`, `changes: …` or `no` |
| Resolve a decision | (a) Decision to make | one letter |
| Merge (T1, T2) or deploy | (c) Merge or deploy OK | `merge`, `deploy` or `wait` |
| Unblock | (d) Blocker summary | whatever the "I need" field asks |
| Approve a ticket rewrite at Intake | (f) Ticket rewrite to approve | `ok` or the answers |

The full list, with line limits, is in `skills/decision-formats`.

## Pieces you can swap without touching the model

- **Spec engine:** OpenSpec by default. spec-kit or another engine with an adapter ([spec-engine.md](spec-engine.md)).
- **State store:** the tracker you already use, or a file ([state-machine.md](state-machine.md#where-the-state-lives)).
- **Agent platform:** Grok Bot, OpenBot, or any tool that reads skills ([adapters/](adapters/)).
- **Team size:** solo, small or large ([variants.md](variants.md)).
- **Risk rules:** `.factory/risk.yaml` ([risk-policy.md](risk-policy.md)).

## Garbage in, garbage out

Before anyone explores code, the Chief of staff checks that the ticket is ready (what, why, checkable criteria, out of scope, how to verify, dependencies). A ready ticket passes in one read; a vague one is rewritten without invented requirements and approved by the human. Good tickets are what let you automate and still build a good codebase.

## Measuring and improving

Every transition writes one metrics line; a weekly report shows where time and tokens go ([metrics.md](metrics.md)). Repeated review findings become checks, not longer prompts ([feedback-loop.md](feedback-loop.md)).

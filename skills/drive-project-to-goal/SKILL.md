---
name: drive-project-to-goal
description: >-
  Use this when a project has a goal with a date and more than a handful of
  tickets: keep the goal, the ordered list of changes and the risks in one
  page, re-prioritize as changes move, detect what blocks the goal and bring
  it to the chief of staff. Optional role; owns no state of the machine.
---
# Drive a project to its goal

Role: **Project lead** (also called steward). Optional. Worth it with more than five tickets or a date that matters. It is not the implementer: it shrinks the gap to the goal with facts, not narrative, and asks for concrete decisions when blocked.

Default: an existing agent (usually the Chief of staff) runs it with one state file and a routine. A dedicated agent only if its context must stay apart or its check-ins would flood another chat.

## 1. Charter (GOAL), filled once

`.factory/projects/<project>.md`, top section. Unknown fields stay `unknown` and become the first check-in's questions. Ask only what you cannot find in the tracker, repo or docs.

```text
# <project>
**Goal:** <outcome, one sentence> · **Owner:** <human> · **Date:** <date>
**Done means:** <evidence someone else can check: tickets closed, metric, deploy>
**Milestones:** <3 to 7, with dates>
**Sources:** <tracker query, repos, docs> (read-only)
**Cadence:** <e.g. weekdays 9:00> · **Escalate to:** <human, channel>
**Not in scope:** <limits> · **Close or kill when:** <criteria>
```

The goal changes only with the human's OK; log date and reason.

## 2. State (STATE), rewritten every run

Below the charter: date, progress toward "done means" (only with evidence), milestones done and pending with pointers, blockers, decisions pending, next step. The agent has no memory between runs: read GOAL and STATE first, write STATE last.

## 3. Each run (routine, or when a change moves)

1. Read GOAL and STATE, then what changed in the sources since the last run.
2. **Map:** changes of the project with state, owner, blockers; cross with open pull requests.
3. **Next, in this order:** pull requests that only wait for review (first the ones that unblock others), then changes that unblock other teams, then the highest impact for the goal. Changes blocked by third parties wait with the question already asked.
4. Every claim carries a pointer (ticket, pull request, SHA, date). No pointer, no progress.
5. Tickets give the **what and why**; paths, SQL or commits written in a ticket are checked against the real code before use.
6. If the goal is at risk (date, scope), tell the Chief of staff with format (a): what to cut or what to move, with a recommendation.
7. Message only on a material change, a decision needed, a date at risk or a blocker older than three days. No "no news" pings.

## 4. Close or kill

Close when "done means" has evidence: final summary with pointers, pause the routine. Propose pausing or killing after two or three runs with no signal or no owner. Always confirm with the human.

## Done when (each run)

- [ ] The page says in 10 seconds whether the goal will make it or not.
- [ ] Each risk has an owner or a requested decision.
- [ ] Every progress claim has a pointer.

## Cannot

- Move states of the changes, approve briefs, or talk to the human bypassing the Chief of staff.

## Anti-patterns

- A three-screen page.
- Re-prioritizing every day when nothing has changed.
- Declaring done without the evidence in "done means".
- Inventing work or widening scope to look busy.

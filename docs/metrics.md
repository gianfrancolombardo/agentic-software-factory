# Metrics

Measure to adjust the factory, not to report activity. Two sources, both light:

1. **Time**: one JSON line per transition, written by `move-state` (`skills/measure-flow/`).
2. **Tokens or credits** (optional): added to the same line when the platform exposes them, otherwise the field is omitted and nothing is counted as missing.

**Quality first, speed second.** The main question is whether quality holds or improves (review rounds, rework, reverts and hotfixes). Speed only counts if quality did not drop.

The report is `.factory/bin/metrics_report.py`. Standard library only, no service, no dashboard.

## The metrics that matter

| Metric | What it is | Why it matters |
|---|---|---|
| Lead time | Intake to In production (the post-merge part comes from the tracker history; omitted with no tracker) | What the person who asked actually feels |
| Time to merge | Intake to Integrated | What the factory controls end to end |
| Human wait | Time in states owned by the human (Brief awaiting OK, Decision pending, Ready to merge, Integrated, awaiting deploy) | If the human is the bottleneck, more agents do not help |
| Time per state | Median and max per state, closed stays only | Shows where work queues up |
| Rework loops | Tests running → Building, In review → Building | Quality of the inner loop |
| Review rounds | Times a change enters In review | Delta review is working, or not |
| Tokens per change | Tokens per change, where recorded | Cost of a change, by tier |
| Tokens per role | Known tokens per role, or platform share per agent | Which role eats the budget |
| Review cost per tier | Tokens spent leaving In review, by tier | Whether the tiers pay off |
| Reverts and escaped bugs | `event` records from the production watcher | The quality check on all the speed numbers |

Pair every speed number with the quality one. Faster lead time with more reverts is not progress.

## How to use them (one change at a time)

| If you see | Try first |
|---|---|
| Human wait is most of the lead time | Batch OKs in one daily message; turn on `merge.auto_t0` only after `metrics_report.py t0-shadow` is clean for your review window; make briefs shorter |
| Tests running is long or queues | Narrow `gate.cmds` to changed modules plus importers; full suite once per epic or before promotion |
| Many rework loops after Tests running | The Developer is not running tests locally before handing off; tighten the self-check in `build-with-tests` |
| Many review rounds | Reviewer is reopening old code; enforce delta review; check the brief was clear |
| T1 review costs close to T2 | The T1 reviewer is doing too much; or `risk.yaml` sends too much to T1 |
| T0 changes that were later reverted | Shrink `t0_if_all_in` / `t0_small` in `risk.yaml` |
| A recurring review finding | Turn it into a deterministic check (lint rule, test, script) instead of a longer prompt. See `docs/feedback-loop.md` |
| Writing the brief is long | The request was vague; the Chief of staff should ask one question at Intake |

Change one thing, wait two weeks, compare. Write the change and the reason in `.factory/decisions.md`.

## What is measurable, honestly

| Platform | Time per state | Tokens per change | Tokens per role |
|---|---|---|---|
| Any, with this repo | Yes, from `metrics.jsonl` | Only if the platform shows a number to the agent | Only if the platform shows a number |
| Grok Bot (Nov 2026) | Yes | No: the usage report does not give tokens per task or per change | Yes, as **share of usage per bot** and per activity (chats, routines, bot-to-bot), per routine and per day, for this week, the last 7 or 30 days. One bot per role gives you tokens per role as a share |
| Cursor cloud agents | Yes | See the Cursor usage dashboard; not visible from the Grok Bot report | Same |
| CLI agents (Claude Code, Codex, Pi) | Yes | Usually yes: most print usage per session or keep it in a local log | Yes, if each role runs in its own session |

When only shares are available, cost per change is an estimate made by a human outside the factory (share of a role's usage divided by changes that role closed). Write it as an estimate, never as `tokens`.

## Development impact at archive

When a T2 change is archived, or an epic is closed, `archive-and-release` writes `development-impact.md` (`templates/development-impact.md`) with three blocks, in this order:

1. **Quality:** review rounds, rework loops, surviving mutants on T2, and reverts or hotfixes linked later (the Production watcher adds `event` records; the Chief of staff updates the line when one appears).
2. **Time, real vs traditional.** Real is deterministic: "Brief to ready" from `metrics_report.py`, from entering Writing the brief to Ready to merge (or Archiving the spec if not reached yet). Wall clock, gaps between sessions included. Traditional is an **ESTIMATE** written by the Developer with a declared method (size of the diff, files touched, similar past tickets and how long they took). It is never presented as data, and never fed back into the metrics.
3. **Deploy notes and rollback.**

On T0 and T1 nobody writes it: the report from `metrics.jsonl` already has the quality and time numbers, and the traditional estimate is the least reliable part.

The point of the comparison is not "we were N times faster". It is "quality held or improved, and it took this long". If quality dropped, the time saved does not count.

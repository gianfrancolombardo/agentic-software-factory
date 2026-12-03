---
name: measure-flow
description: >-
  Use this to record and read factory metrics: one JSON line per state
  transition (written by move-state), tokens only when the platform exposes
  them (otherwise the field is omitted), and a weekly report with
  metrics_report.py (time per state, lead time, human wait, quality signals,
  tokens per role and tier when present). Every agent records through
  `metrics_report.py record`; the Chief of staff reports.
---
# Measure the flow

Two questions only: **where does the time go** and **where do the tokens go**. Everything else is optional. Detail and how to act on the numbers: `docs/metrics.md`.

## 1. Record (every agent, every transition)

`move-state` calls the script; **nobody writes the time by hand**:

```bash
python3 .factory/bin/metrics_report.py record --change <id> \
  --from "Tests running" --to "In review" --role test-runner \
  --evidence "gate-report a1b2c3d pass" [--tier T1] [--tokens 1000]
```

It takes the time from the system clock with its zone, checks both states and the transition against the state machine, checks that `--from` is the last recorded state, and appends to `openspec/changes/<id>/metrics.jsonl` (`--file` to change it). Exit 1 means the transition was refused: do not move the state. The file lives under `openspec/`, so it does not invalidate the test signature and travels into the archive.

```json
{"ts":"2026-11-20T17:25:00+01:00","change":"<id>","from":"Tests running","to":"In review","by":"test-runner","evidence":"gate-report a1b2c3d pass","tier":"T1","tokens":1000}
```

- The time in a state is the gap to the next line. `by` is the role leaving the state. `evidence` is required on every line but the first: this file is the one history of the change.
- `tokens` is **optional**: pass it only if the platform shows the number for the state you are leaving. Otherwise omit it; the report does not treat it as missing. Never estimate.

Extra records, optional:

```json
{"type":"usage","ts":"...","change":"<id>","role":"reviewer","state":"In review","tokens":12000,"source":"platform"}
{"type":"usage_share","period":"2026-11-20/2026-11-27","role":"reviewer","share_pct":9,"source":"platform usage report"}
{"type":"event","ts":"...","change":"<id>","event":"revert"}
```

- `usage`: work that is not a transition (a helper subagent, the production watcher, a second session in the same state).
- `usage_share`: when the platform only reports shares per agent (for example Grok Bot, see `docs/adapters/grok-bot.md`). The Chief of staff copies them once a week into its own file (any path; not into a change folder).
- `event`: `would-have-auto-merged` (T0 shadow at Ready to merge), `revert`, `hotfix`, `escaped-bug`. Record with `metrics_report.py event`. The production watcher records incidents when it links them to a change.

After the merge the branch is gone. Post-merge times (Integrated, awaiting deploy, In production) are read from the tracker history, with no new commits. With `tracker.type: none` they are omitted.

## 2. Report (Chief of staff, weekly routine)

```bash
python3 .factory/bin/metrics_report.py                       # openspec/changes/**/metrics.jsonl
python3 .factory/bin/metrics_report.py "openspec/changes/**/metrics.jsonl" usage-shares.jsonl
python3 .factory/bin/metrics_report.py --json ...            # for other tools
```

T0 shadow mode (default): on each T0 at Ready to merge, record the call, then still ask the human. To decide whether to turn `auto_t0` on, pick a review window and run:

```bash
python3 .factory/bin/metrics_report.py event --change <id> --event would-have-auto-merged --tier T0
python3 .factory/bin/metrics_report.py t0-shadow --since YYYY-MM-DD --until YYYY-MM-DD
```

The report is **agreed** when the human merged and there was no later revert, hotfix or escaped bug; **disagreed** when they did not merge it as proposed, or an incident was linked later; **pending** while it still waits. Turn `auto_t0` on only when the command exits 0. Detail in `docs/risk-policy.md`.

Try it from this repo: `python3 skills/measure-flow/metrics_report.py skills/measure-flow/example-metrics.jsonl`.

Output: lead time, time to merge, human wait, time per state; one row per change with quality first (review rounds, rework loops, linked reverts or hotfixes), then "brief to ready" time, lead time and tokens if any; tokens by role and tier; platform shares; events; warnings for gaps. Exit codes: 0 ok, 1 no records, 2 bad input.

Send the human a summary only when a number moved (at most five lines, no question; format (a) if it needs a decision): the top state by time, the human wait, one proposed adjustment from `docs/metrics.md`.

## Rules

- One line per transition, append only. A mistake is corrected with a new line.
- No number is a valid answer. A made-up number is not.
- Metrics serve the team, not the ranking of people or agents. Do not compare individuals.
- If recording costs more than a line per transition, it is too much. Cut it.

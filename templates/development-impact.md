# Development impact: <change id>

Full version only for T2 changes and when closing an epic (T0 and T1: the automatic metrics are enough). Written at archive time by the Developer. Quality first; speed is secondary. Pointers for every claim.

## Quality
- Review rounds: <n> · Rework loops: <n> · Surviving mutants (T2, from `mutation-report.txt`): <n or "not run">
- Reverts or hotfixes linked after merge: <n> (updated by the Chief of staff when the Production watcher links one)

## Time
<!-- Real comes from: python3 .factory/bin/metrics_report.py openspec/changes/<id>/metrics.jsonl -->
- Real, brief to ready: <duration from the report> (wall clock, includes gaps between sessions)
- Traditional: **ESTIMATE** <duration>. Method: <diff size, files touched, similar tickets and their times>
- Tokens: <total, only if recorded; otherwise leave this line out>

## Deploy notes
- Order: <e.g. workers before scheduler; migration before code>
- New jobs, schedules or flags: <name, default>
- Migrations: <none | name, rolling-safe: yes/no and why>
- Config or secrets needed: <none | names only, never values>

## Rollback
- <how to undo, and whether data written in between survives>

## Follow-ups
- <ticket links for anything deliberately left out>

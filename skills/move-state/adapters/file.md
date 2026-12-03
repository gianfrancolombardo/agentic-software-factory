# Tracker adapter: none (and fallback)

Use when `tracker.type` is `none`, or when the tracker is unreachable and you must not lose the transition (then put the label on the ticket later, from `metrics.jsonl`).

**Source of truth:** `openspec/changes/<id>/metrics.jsonl`. The current state is its last line. There is no second file.

**How to write:** only `metrics_report.py record` (with `--evidence`), then commit touching only `openspec/`. If the new state waits on the human, send them the matching format.

There is no coarse status map to apply and no label.

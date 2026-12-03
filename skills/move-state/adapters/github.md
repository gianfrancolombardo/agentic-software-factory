# Tracker adapter: GitHub Issues

Use when `tracker.type` is `github`. Talk to GitHub with the tools you already have (the platform's GitHub connector, `gh`, or the API). Do not invent a new service.

**Source of truth:** the issue linked in `metrics.jsonl`.

**Coarse status (`tracker.statuses`):**

- If the repo uses GitHub Projects, move the issue to the column named in the map.
- If it does not, use labels for the coarse status (for example `status:in-progress`) or leave the issue open/closed only for In production (closed, Done) and Discarded (closed, Cancelled).
- Never close an issue just because the brief was approved.

**Exact state (`tracker.exact`):**

| Value | How |
|---|---|
| `label` (default) | Replace the previous `factory:<slug>` label with the new one (slug: lowercase, spaces to hyphens, for example `factory:in-review`) |

The evidence of each transition goes to `metrics.jsonl`, not to a comment on the ticket.

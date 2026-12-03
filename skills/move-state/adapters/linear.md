# Tracker adapter: Linear

Use when `tracker.type` is `linear`. Talk to Linear with the tools you already have (the platform's Linear connector or the API). Do not invent a new service.

**Source of truth:** the Linear issue linked in `metrics.jsonl`.

**Coarse status (`tracker.statuses`):** move the issue to the workflow state named in the map (for example Backlog, In Progress, In Review, Done, Canceled, Blocked). Use only states that already exist in the team.

**Exact state (`tracker.exact`):**

| Value | How |
|---|---|
| `label` (default) | Replace the previous `factory:<slug>` label |
| `field` | Write the exact state into the custom field named in `tracker.field` |

The evidence of each transition goes to `metrics.jsonl`, not to a comment on the ticket.

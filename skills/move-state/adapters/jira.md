# Tracker adapter: Jira

Use when `tracker.type` is `jira`. Talk to Jira with the tools you already have (the platform's Jira connector or the REST API). Do not invent a new service.

**Source of truth:** the Jira issue linked in `metrics.jsonl`.

**Coarse status (`tracker.statuses`):** transition the issue to the workflow status named in the map (for example "In Progress", "In Review", "Done", "Blocked"). Use only statuses that already exist in the project's workflow. If the map names a status the project does not have, stop and ask the human to fix `factory.yaml`; do not force a transition.

**Exact state (`tracker.exact`):**

| Value | How |
|---|---|
| `field` | Write the exact state into the custom field named in `tracker.field` (create that field in Jira once, by hand; the factory does not create it) |
| `label` (default) | Replace the previous `factory-<slug>` label |

The evidence of each transition goes to `metrics.jsonl`, not to a comment on the ticket.

Do not publish customer-facing comments. The factory leaves no comment per transition; if the project treats labels as public, use `field`.

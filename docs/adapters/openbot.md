# Adapter: OpenBot

Based on the public documentation of OpenBot 1.0 (`CopilotKit/OpenBot`, docs/how-openbot-works.md and docs/routines.md), as of November 2026.

| Piece of the model | Primitive in OpenBot |
|---|---|
| Role | One Bot per role, with its job and its memory |
| Skill | A Bot skill, invoked with `/` |
| Trigger | Routine: by time, by event (for example, when a pull request opens) or once. It can act or only notify |
| Goal with a date (Project lead) | A routine with a result to reach (goal) |
| Production watcher | A check-in or a routine that only notifies, plus read-only access to logs |
| Parallel work | The Bot's subagents (up to five) |
| Handoff between agents | A conversation with several Bots, each taking its part, using `templates/handoff.md` |
| State of a change | `metrics.jsonl` in the change folder, and a label on the team's ticket |
| Human moments | `decision-formats` templates; external sends also go through Approvals |
| Audit trail | Activity |
| Enforced permissions | Each Bot's git access with the minimal scope in `START-HERE.md`; no Bot gets merge rights. Routines created paused |

## Measurement

Time per state comes from `metrics.jsonl` on any platform. For tokens, use whatever usage view the platform shows per Bot; check what OpenBot exposes before relying on it. If an agent cannot read a number, it omits the field.

## Limits to keep in mind

- A routine runs at most every 15 minutes.
- Up to 20 routines on at once per person. With six roles, that is enough.

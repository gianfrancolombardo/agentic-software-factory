---
name: move-state
description: >-
  Use this every time a change moves from one state to another: checks that
  you own the current state, that the exit condition is met with evidence and
  that the transition is allowed, then writes the new state to the team's
  tracker (Jira, Linear, GitHub Issues) as a label, and appends the line with its evidence to metrics.jsonl, the one history.
---
# Move the state of a change

The state lives where `.factory/factory.yaml` says, under `tracker`. The table of states is in `docs/state-machine.md`. Adapters: `adapters/<type>.md`.

## Steps

1. **Read the config.** `tracker.type` (`github`, `jira`, `linear`, `none`), the `statuses` map and `exact`.
2. **Verify reality, then read the current state.** Check live where the code is (open pull request, merged into the base, present in each environment's branch or deploy record). Do not trust memory or a relayed message. Then read the state: the last line of `openspec/changes/<id>/metrics.jsonl` (before the merge) or the state label on the ticket (after it).
3. **Are you the owner?** If the owner of **Now** is not you, do not move it: send a handoff to the owner.
4. **Is the exit condition met?** Check the condition for the current state in the table. You need concrete evidence: a link, a SHA, the output of a command.
5. **Is the transition allowed?** It must be in the diagram of `docs/state-machine.md`, generated from `metrics_report.py`; `record` refuses anything else. If it is not, do not invent it: Blocked with format (d).
6. **Write:**
   - **First**, the history line: `python3 .factory/bin/metrics_report.py record --change <id> --from "<now>" --to "<next>" --role <you> --evidence "<link, SHA or command>" [--tier] [--tokens]`. It stamps the clock time and validates the transition; if it refuses (exit 1) or lacks evidence (exit 2), do not move the state. Never write the time by hand. After 3 gate failures or 3 review rounds it accepts only `Decision pending` (or `Blocked`).
   - The coarse ticket status, using the `statuses` map (see the adapter).
   - The exact state: replace the ticket's `factory:<slug>` label (or set the field), using `exact`. No comment per transition.
7. **Commit** the metrics line, touching only `openspec/`: `state(<id>): <from> -> <to>`.
8. **Handoff** to the new owner with `templates/handoff.md`. If the new owner is the human, send them the format.

## Rules

- History is not edited or deleted. A mistake is corrected with another line.
- One transition per line. If you skipped a state (for example T0 from Tests running to Archiving the spec), that is one line, and the evidence says why.
- After the merge the branch may be gone: Integrated, awaiting deploy and In production are reflected on the ticket. With no tracker, use the merged pull request and the deploy record.
- If two agents want to move the same change at once, the owner wins; the other sends a handoff.
- Never move a change back past where its code really is, unless the code was reverted. Merged into the base is never In production.
- Report each move in one line: ticket key, what it does, previous → new state.

## Anti-patterns

- Moving the state "to unblock" without meeting the exit condition.
- Vague evidence ("tests ok") instead of a pointer ("gate-report a1b2c3d pass").
- Writing the state in a second place (a comment, a file, chat, memory) and letting it drift from `metrics.jsonl` and the label.
- Inventing tracker statuses that the project does not have. Use the map in `factory.yaml`.

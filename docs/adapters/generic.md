# Generic adapter

For any tool with agents that read files (Claude Code, Codex, Pi, Cursor, or another).

| Piece of the model | How to set it up |
|---|---|
| Role | One instruction file per role (`agents/<role>.md`) that you paste as a system prompt or reference from `AGENTS.md` |
| Skill | A folder `skills/<name>/SKILL.md`. If your tool supports skills, load them; if not, reference them from `AGENTS.md` |
| Trigger | cron, a CI workflow or a webhook that starts the agent with the handoff |
| Parallel work and isolation | One worktree and one container per task |
| Handoff and state | `metrics.jsonl` in the change folder (last line) and the label on the ticket: the next agent reads the current state and starts |
| Human moments | The enforced permissions in `START-HERE.md` (minimal token, branch protection, CODEOWNERS, no merge for agents) |
| Measurement | `metrics.jsonl` via `move-state`. Most CLI agents print or log usage per session: run each role in its own session and copy the number into `tokens` with `tokens_source: log` |

Minimum viable setup: an `AGENTS.md` that says "follow docs/state-machine.md", OpenSpec installed, the three scripts in `.factory/bin/` and a Reviewer that runs in a different session.

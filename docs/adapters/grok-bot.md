# Adapter: Grok Bot

How each piece of the factory maps to Grok Bot, as of November 2026.

| Piece of the model | Primitive in Grok Bot |
|---|---|
| Role (Chief of staff, Developer, Test runner, Reviewer, optional roles) | **One bot per role.** Its profile is the "Profile to paste" block of `agents/<role>.md` |
| What a role knows | Its profile, its skills, and one line in its memory with the files it reads on start (table in `START-HERE.md`) |
| Skill | A bot skill (SKILL.md). Load only the ones on the role's card |
| State of a change | `metrics.jsonl` in the change folder, and a label on the team's ticket. The bot's memory is support, not the source |
| Handoff between agents | A bot-to-bot message using `templates/handoff.md` |
| Time or event trigger | A routine on the bot (scheduled or webhook), created paused |
| Parallel or isolated work | Subagents; to write to git, cloud agents of the repo |
| Human moments | A `decision-formats` block as text, then the question card with the recommended option marked |
| External sends | The app's approval cards |
| Enforced permissions | Each bot's git connector or token with the minimal scope in `START-HERE.md`; no bot gets merge rights |
| Signed tests | `gate.sh` on the bots' shared computer or in CI |
| Production logs | The Production watcher's connectors or CLI, read-only |

## Setup, step by step

1. Create (or pick) the bot that will be **Chief of staff**. Give it this repo and say: *"Set up the software factory for this repo, following START-HERE.md."*
2. It runs `create-agent-team`, shows one row per bot, and waits for your yes.
3. With the yes it creates one bot per role with its profile, skills, start-up reads, and paused routines; and tells each bot the names of the others for bot-to-bot handoffs.
4. It opens the draft pull request with `.factory/`. You merge it.
5. Routines are created **paused**. Turn them on one at a time (Chief of staff board first) and pick each frequency; until then nothing moves by itself.

## Measurement in Grok Bot

What the platform exposes (as of November 2026):

- **Usage per bot, as a share** of all Grok Bot usage, broken down by activity (chats with the user, routines, bot-to-bot), by routine and by day. Periods: this week, last 7 days, last 30 days (or the current billing cycle on Enterprise). Plus the percent of the weekly limit used, for the current week only.
- **Not exposed:** tokens or credits per task, per change or per message; absolute token counts; earlier weeks' limit usage. Cursor cloud agents launched by a bot are counted in the Cursor usage dashboard, not in this report.

So, with one bot per role:

| Metric | Available | How |
|---|---|---|
| Time per state, lead time, human wait | Yes | `metrics.jsonl`, written by `move-state` |
| Tokens per role | As a share | Chief of staff asks for the weekly usage report by bot and copies it as `usage_share` records |
| Tokens per change, per tier, review cost per tier | No | Omit the field. A human may estimate outside the factory: a role's share divided by the changes it closed that week |

Tip: keep one bot per role and avoid using the role bots for unrelated chats, or the shares stop meaning anything.

## Caveats

- The bots share one computer: use one worktree and one Docker project per pull request, with unique ports. Watch disk and inodes; full suites run once per epic, not per change.
- Never store tokens in git remotes or in repo files. Never print them.
- If cloud agents have no Docker, the Test runner signs on the shared computer; static spec review in the cloud is not blocked by that.

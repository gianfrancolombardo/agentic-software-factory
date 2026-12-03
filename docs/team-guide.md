# Team guide

One page for a teammate who joins a project that runs this factory. You do not need to read the rest to start.

## The deal

- **Agents do the work, scripts decide the facts, people decide.** Tests are signed by SHA (`gate.sh`); risk is computed from the diff (`risk_tier.py`). Nobody argues with either; if a rule is wrong, change the rule.
- **The Chief of staff is your single entry point.** Ask it for anything; it opens the ticket and routes it. You do not need to know which agent does what.
- **After three failed rounds a change comes to you.** Three gate failures or three review rounds on the same change stop it in Decision pending, with a summary of what was tried. Nobody retries a flaky test until it passes.
- **You get short formats, one decision per message.** Answer with the word or letter it asks for. If you need more context, ask; the format will not grow.

- **The agents are proactive.** They know what to review and when, push their own work forward so nothing stalls, and use every connected tool before they ask you. If something sits still, that is a bug in the factory: tell the Chief of staff.

## Routines: off until you turn them on

Every agent ships with its routines (board, metrics, production watch, project check-in) **created paused**. Nothing moves by itself until a person turns each one on and picks how often it runs. There are no fixed schedules. Ask the Chief of staff which routines exist and which are on.

## How to ask for a change

Tell the Chief of staff what and why, with a link if there is one. Not how. "Admins need a CSV export of active users because support builds it by hand" is a perfect request.

## What you will be asked

Each message is one of the formats in `skills/decision-formats` and ends with the answer it expects (a word or a letter).

Rules that make the formats work: read only the format; check the pointers if something looks off; an agent's APPROVE is input, your answer is the decision.

## If you write code yourself

Your pull request goes through the same states: brief (`proposal.md`, can be two lines), tests signed by SHA, tier computed, evidence that you ran it, review by tier. If your name is in `human.always` or `authors_always_human`, a person still approves it on every tier.

Same self-check as the agents (`skills/build-with-tests`): minimal, one change per pull request, migrations safe for a rolling deploy, tests on the merge with the current base, spec scenarios covered, error or edge cases tested, not only the happy path (the test rule is in `skills/build-with-tests` step 2). The gate does not sign code without tests unless the proposal says `No tests needed:` and why.

## Where things are

| You want to know | Look at |
|---|---|
| Where a change is | The label on the ticket, or the last line of `openspec/changes/<id>/metrics.jsonl` |
| Why something was decided | `.factory/decisions.md` |
| What the system does today | `openspec/specs/` |
| How long things take | Ask the Chief of staff for the metrics, or run `python3 .factory/bin/metrics_report.py` |
| What each agent may do | `START-HERE.md`, table "Who knows what and owns what" |

## Changing how the factory works

Say it once to the Chief of staff ("always do X"). The skill gets edited and the change is recorded in `decisions.md`. If you notice the same review comment twice, ask for a check instead of a rule (`docs/feedback-loop.md`).

## What never happens without a person

Merging T1 or T2, any deploy, running against real data, messages outside the team. See `human.always` in `.factory/factory.yaml`.

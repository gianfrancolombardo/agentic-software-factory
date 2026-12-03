# Variants by team size

Pick the smallest one that works. Step up when a missing piece actually hurts.

| | Solo | Small (2 to 6) | Large (more than 6) |
|---|---|---|---|
| Agents | 2: one agent as Chief of staff, Developer and Test runner; a separate Reviewer. Optional roles if detected | 4: Chief of staff, Developer, Test runner, Reviewer. Optional roles if detected (Production watcher once you deploy, Project lead for a goal with a date, Designer, Copywriter) | Per team: Chief of staff, Developer(s), Reviewer. Test runner in CI, shared. One Production watcher. One Project lead per project |
| States | The same 11 | The same 11 | The same 11 |
| Spec engine | OpenSpec | OpenSpec (or spec-kit if the team already uses it) | One engine for the whole organization |
| Tracker | The one you already use, or only `metrics.jsonl` if there is none | The team tracker (GitHub Issues, Jira, Linear) | The organization tracker; exact state in a label or a field |
| Gate | `gate.sh` locally | `gate.sh` on the Test runner's machine or in CI | CI mandatory, with attestations |
| T2 extras | SAST if semgrep is installed; mutation optional | SAST and `mutation_cmd` on T2 | Same, in CI, cached |
| Risk | Base `risk.yaml` | Plus `authors_always_human` for newcomers | Plus rules per service and code owners for T2 zones |
| Review | T1 and T2 | T1 and T2, round 2 is delta only | On large T2 changes, subagents by angle (security, data, tests) and one that tries to refute the findings |
| Merge | Human | Human; T0 auto-merge off by default (shadow mode), on only after a clean review window, and only to the base branch | Same |
| Routines (created paused; you turn them on and pick the frequency) | Metrics; Production watcher if on | Chief of staff board and metrics; Production watcher and Project lead, if on | Same, per team |

A mid-size team: start with the small variant and add two things from the large one, the gate in CI and review angles on T2.

## Day 1 skills

- **One person:** `build-with-tests`, `verify-change`, `sign-tests-by-sha`. The human reads the diff and merges.
- **More than one person:** those three, plus a separate Reviewer and `compute-risk-tier`, from day 1. Infer the count from `CODEOWNERS` or collaborators, or ask.

## What to turn on, and when

- **Project lead:** when a goal has more than about five tickets or a date that matters.
- **Test runner as a separate agent:** when the Developer cannot run the tests (for example, cloud agents without Docker).
- **Review angles and a refuter:** only when you see T2 mistakes that a single reviewer let through. They cost many tokens.
- **T0 auto-merge:** stays off until `metrics_report.py t0-shadow` shows every decided shadow call in your review window was correct. Then set `auto_t0: true` only toward the base branch. How to read the report is in `docs/risk-policy.md`.

## What not to do (over-engineering)

- Four reviewers on every pull request. It multiplies the cost and barely finds more on T0 or T1.
- Re-running the tests in the review when the signature is still valid.
- One agent per role just because the list exists: more agents means more tokens and more handoffs. Split only when the contexts cannot be mixed.
- A separate Analyst role: the Developer already explores, writes the brief and writes the proposal. Split only if a team later feels that planning and building cannot share a context.
- A homemade orchestrator or dashboard before the flow is stable.
- Auto-merge to staging or production.
- Dogmatic TDD, or e2e tests for everything. The test rule is in `skills/build-with-tests` step 2.
- Mutation testing as a blocking gate, or on every tier. It is T2 evidence.
- Full review rounds repeated over process nits.
- A homemade spec format when OpenSpec already covers it.

## Alternative path

Terminal agents in the cloud (Pi, Claude Code or Codex on a CLI) with an orchestrator (Orbi, on-par/software-factory, owainlewis/software-factory). Same state machine; more autonomy and real isolation of the Developer; more infrastructure to keep.

# Changelog

All notable changes to this project are documented in this file. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## 1.0.0 (2026-12-03)

First release of `agentic-software-factory`.

### Added

- A state machine of 11 states from Intake to In production, with one owner and one exit condition per state, plus Decision pending, Blocked and Discarded.
- 15 skills: `create-agent-team`, `coordinate-changes`, `write-brief`, `write-spec`, `build-with-tests`, `verify-change`, `sign-tests-by-sha`, `compute-risk-tier`, `review-by-tier`, `archive-and-release`, `decision-formats`, `move-state`, `measure-flow`, `drive-project-to-goal` and `watch-production`.
- Agent cards for the Chief of staff, Developer, Test runner, Reviewer, Production watcher and Project lead, with optional Designer and Copywriter cards. Each agent loads only its own skills.
- Three scripts: `gate.sh` (signs the tests by SHA, with a secret scan, a dependency audit, and SAST and mutation evidence on T2), `risk_tier.py` (T0, T1 or T2 from the diff) and `metrics_report.py` (validated transitions, a flow report, `event` and `t0-shadow`). The gate and the tier read their rules from the base branch.
- A test rule with unit, integration and e2e levels, error and edge scenarios, and a flaky-test policy; verification evidence by running the change, or `Not verified: <reason>`; a limit of 3 gate failures or review rounds before a human decides.
- Day 1 skills by team size: one person loads `build-with-tests`, `verify-change` and `sign-tests-by-sha`; a team of more than one person also turns on the Reviewer and `compute-risk-tier` from day 1.
- T0 auto-merge off by default, in shadow mode: each T0 records a `would-have-auto-merged` event in `metrics.jsonl`, and the human still approves. Turn `auto_t0` on only after `metrics_report.py t0-shadow` shows every decided shadow call in the review window was correct.
- A single history per change (`metrics.jsonl`, one line per transition with evidence) and one tracker label per state.
- OpenSpec as the default spec engine, with a spec-kit adapter and a template for another engine.
- Adapters for Grok Bot, OpenBot and a generic platform; tracker adapters for GitHub, Jira, Linear and plain files.
- Short decision formats for the human, templates (ticket, handoff, gate report, review report, decisions, development impact, CODEOWNERS), and example configuration.
- Documentation: overview, state machine, risk policy, spec engine, metrics, feedback loop, team guide, variants and glossary.
- Community files: contributing guide, code of conduct, security policy, issue and pull request templates.

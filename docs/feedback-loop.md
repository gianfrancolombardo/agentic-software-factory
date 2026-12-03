# Feedback loop

How the factory keeps or raises quality instead of only getting faster. Three loops, each with one owner and one place to write.

## 1. A correction repeats: move it down the ladder

Every time a reviewer or the human corrects the same thing twice, move the rule to the cheapest layer that can enforce it:

| Layer (cheapest and strongest first) | Example |
|---|---|
| Code or API that makes the mistake impossible | One helper for dates; a framework that forbids the risky call outside one module |
| Deterministic check | Lint rule, type check, test, a line in `risk.yaml`, a check in `gate.cmds` |
| Runtime evidence | The agent runs the app or the endpoint and attaches the output or a screenshot (`skills/verify-change`) |
| Prose | A line in a skill or in `AGENTS.md`, only for judgment calls a check cannot make |
| Human review | Last, for what is left |

- **Owner:** the Reviewer labels the finding `recurring` in its report. The Chief of staff opens one small ticket ("add a check for X") that goes through the factory like any other change.
- **Clean up old examples** in the same ticket or the next one. Agents copy what they see in the codebase; a workaround left in place becomes the pattern.
- A skill that grows a new rule every week is a sign the rule belongs in a check.

## 2. The human corrects a format or a habit: update the skill, not the chat

If the human says "always do X" or "never do Y", the agent that received it edits the skill (or the agent card) and records the change in `.factory/decisions.md` with the date and the reason. Next week the rule is in the file, not in someone's memory. The Chief of staff checks that no two skills now contradict each other.

## 3. The numbers move: adjust one thing

Weekly, the Chief of staff runs `metrics_report.py` (`docs/metrics.md`) and proposes at most one adjustment with format (a). Production watcher events (`revert`, `escaped-bug`) count more than speed: a revert on a T0 change is a reason to tighten `risk.yaml` that same week.

## What not to do

- Do not add a reviewer agent to catch what a check could catch. Adversarial review rounds spend tokens on opinions; deterministic checks and runtime evidence spend them on facts.
- Do not ask for "the smallest possible change" if it means a workaround. Ask for the smallest change **that fits the existing design**; if a workaround is unavoidable, it gets a follow-up ticket.
- Do not write rules as code comments. They go stale and nothing enforces them.

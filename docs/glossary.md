# Glossary

| Term | What it means here |
|---|---|
| Change | One unit of work: a ticket, a brief, a branch, a pull request. It has one state |
| State | Where a change sits in the machine (for example, "Tests running"). The last line of `metrics.jsonl`, and a label on the ticket |
| Owner | The only role that can move a change out of its current state |
| Gate | The condition for leaving a state. If it is not met, you do not leave |
| Brief | The request turned into something a human can approve: what, why, criteria, out of scope, risk, doubts. Written after exploring the code. Format (b) |
| Proposal | OpenSpec's `proposal.md`. It is the brief: the same file holds the "why and what" before and after the human approves it |
| SDD | Spec-driven development: first you write what should happen, then you build against it |
| Spec engine | The tool that implements SDD. OpenSpec by default; spec-kit or another engine with an adapter |
| Delta spec | What a change adds, changes or removes from the requirements (`openspec/changes/<id>/specs/`) |
| Living spec | The current requirements of the system (`openspec/specs/`). Updated when you archive |
| Archive | Close a change in the engine: the delta spec is merged into the living spec and the folder moves to `archive/` |
| SHA | The identifier of a commit. "Signed by SHA" means: these tests passed on this exact commit |
| Verification evidence | The output, request and response or screenshot the Developer attaches to the pull request after running the changed behavior, or `Not verified: <reason>` (`skills/verify-change`) |
| Rounds | Gate failures or review rounds on one change; the third goes to Decision pending with a summary |
| Test signature | `gate-report.md`, written by `gate.sh`. VALID until there is new application code after the SHA |
| Base branch | Where pull requests land (for example, `main` or `dev`) |
| Tier | Risk level of the change, computed by a script: T0 (no reviewer), T1 (light review), T2 (full review) |
| Over-engineering | More code, layers or flexibility than the brief asks for |
| Review round | One pass by the Reviewer. From the second onwards, only what changed (the delta) is reviewed |
| Handoff | A short message from one agent to another when ownership changes (`templates/handoff.md`) |
| Format | A short template for asking the human for something (`skills/decision-formats`) |
| Shadow mode | Default for T0: the factory records `would-have-auto-merged` in `metrics.jsonl` and the human still approves. Turn `auto_t0` on only after a clean review window (`metrics_report.py t0-shadow`) |
| Routine | A scheduled or event-triggered task on the agent platform |
| Tracker | The ticket or Scrum system the team already uses (Jira, Linear, GitHub Issues, or none) |
| Chief of staff | The agent that orchestrates: intake, routing, board, metrics, the only voice to the human |
| Architect and verifier | The human's role: designs the rules (`factory.yaml`, `risk.yaml`, decisions) and decides at a few fixed moments (`skills/decision-formats`). Does not orchestrate |
| Optional role | A role that contributes to states owned by others and owns none (Designer, Copywriter, Project lead, Production watcher) |
| Steward | Another name for the Project lead: drives a goal with a date using a charter and evidence |
| Metrics line | One JSON line per transition in `metrics.jsonl`; time in a state is the gap to the next line |
| Lead time | From Intake to In production |
| Human wait | Time a change spends in states owned by the human |
| Development impact | `development-impact.md`, written at archive: time summary, deploy notes, rollback |
| Recurring finding | A review finding seen before; it becomes a check, not a longer prompt (`docs/feedback-loop.md`) |

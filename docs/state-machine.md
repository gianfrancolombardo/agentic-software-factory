# State machine of a change

Each change (a ticket, a pull request) is always in **one** state. Each state has **one** owner, one condition to leave it and one artifact it leaves behind. If something fails, the state says where it goes back. Nothing else.

## Diagram

Generated with `python3 .factory/bin/metrics_report.py machine`. The script is the single source of the transitions: `record` refuses anything not drawn here. Change the script, then regenerate this block.

```mermaid
stateDiagram-v2
    direction TB
    state "Intake" as Intake
    state "Writing the brief" as WritingTheBrief
    state "Brief awaiting OK" as BriefAwaitingOk
    state "Writing the spec" as WritingTheSpec
    state "Building with tests" as BuildingWithTests
    state "Tests running" as TestsRunning
    state "In review" as InReview
    state "Archiving the spec" as ArchivingTheSpec
    state "Ready to merge" as ReadyToMerge
    state "Integrated, awaiting deploy" as IntegratedAwaitingDeploy
    state "In production" as InProduction
    state "Discarded" as Discarded
    state "Decision pending" as DecisionPending
    state "Blocked" as Blocked
    [*] --> Intake: a request arrives
    Intake --> WritingTheBrief: ready ticket, routed
    Intake --> Discarded: human: not wanted
    WritingTheBrief --> BriefAwaitingOk: proposal.md and draft PR ready
    BriefAwaitingOk --> WritingTheSpec: human OK
    BriefAwaitingOk --> WritingTheBrief: human asks for changes
    BriefAwaitingOk --> Discarded: human rejects
    WritingTheSpec --> BuildingWithTests: openspec validate passes
    BuildingWithTests --> TestsRunning: self-check and verify-change ok
    TestsRunning --> InReview: gate pass, tier T1 or T2
    TestsRunning --> ArchivingTheSpec: gate pass, tier T0
    TestsRunning --> BuildingWithTests: gate fail
    InReview --> ArchivingTheSpec: APPROVE on the signed SHA
    InReview --> BuildingWithTests: REQUEST_CHANGES
    InReview --> TestsRunning: signature stale
    ArchivingTheSpec --> ReadyToMerge: spec archived
    ArchivingTheSpec --> WritingTheSpec: spec conflicts
    ReadyToMerge --> IntegratedAwaitingDeploy: human merges (or auto-merge if enabled)
    ReadyToMerge --> TestsRunning: base moved, HEAD changed
    IntegratedAwaitingDeploy --> InProduction: human deploy OK
    Intake --> DecisionPending
    WritingTheBrief --> DecisionPending
    WritingTheSpec --> DecisionPending
    BuildingWithTests --> DecisionPending
    InReview --> DecisionPending
    note left of WritingTheBrief
        Scope change: back here from
        Writing the spec, Building with tests, Tests running, In review,
        Archiving the spec, Ready to merge.
    end note
    InProduction --> [*]
    Discarded --> [*]
    note right of DecisionPending
        Returns only to the state that raised it.
    end note
    note right of Blocked
        From any open state. Returns only to the state it came from.
    end note
```

`Decision pending` and `Blocked` return only to the state they came from; the script checks it.

## State table

Human = the person who approves. "Format" is the template in `skills/decision-formats` used to ask them for something.

| # | State | Owner | Leaves when (gate) | Produces | On failure, returns to | Format |
|---|---|---|---|---|---|---|
| 1 | Intake | Chief of staff | The ticket has its what and why (if not, the human approved the rewrite); the other Definition of Ready items are filled in or become open questions; duplicates were checked; routed to the Developer | Ready ticket, first line of `metrics.jsonl` | Decision pending while the human reviews a rewrite; Discarded if the human does not want it | (f) only when the what or why is missing |
| 2 | Writing the brief | Developer | `proposal.md` (the brief) has what, why, verifiable criteria, out of scope, estimated risk and doubts; the code has been explored; the branch and a draft pull request exist; open product questions have been raised with format (a) | `proposal.md`, branch, draft pull request; notes from the exploration | Decision pending, or Blocked | |
| 3 | Brief awaiting OK | Human | Answers ok, changes or no on `proposal.md` | Answer in `metrics.jsonl` (evidence) | Changes: 2. No: Discarded | (b) brief |
| 4 | Writing the spec | Developer | `openspec validate <id>` passes and each criterion has a happy and an error or edge scenario, each with its test level; specs, design if needed, and tasks exist (`proposal.md` is already approved) | `specs/`, `design.md` if needed, `tasks.md` | Stays here if validate fails | |
| 5 | Building with tests | Developer | Tasks checked off, tests by the test rule (`build-with-tests` step 2), self-check ok (including `/opsx:verify` with no CRITICAL, the tier computed, and `verify-change` evidence or `Not verified: <reason>`) | Code, tests, pull request with a criterion-code-test trace and a Verification section | Decision pending after 3 failed rounds | |
| 6 | Tests running | Test runner | `gate.sh run` ends in pass on HEAD with the base included, with the rules read from the base: tests ran, source changes came with tests (or `No tests needed:`); on T2 also SAST and mutation evidence. Then the tier by `risk_tier.py` | `gate-report.md` signed by SHA; tier and reasons on the pull request | 5 (gate fail). The 3rd failure: Decision pending | |
| 7 | In review | Reviewer | APPROVE on the signed SHA, with the Verification evidence checked | `review-report.md` and a proposed comment | Changes: 5. Stale signature: 6. The 3rd round: Decision pending | |
| 8 | Archiving the spec | Developer | `/opsx:archive` done, commit that touches only `openspec/` | Living spec updated, folder under `archive/` | 4 if the spec conflicts | |
| 9 | Ready to merge | Human (T0 may be automatic) | Merge to the base branch | Merge commit | 6 if the base changed HEAD | (c) merge |
| 10 | Integrated, awaiting deploy | Human | Deploy OK for each environment | Ticket status | Failure in the environment: a new ticket or a revert | (c) deploy |
| 11 | In production | Chief of staff | Ticket closed | Ticket in Done | Incident: a new ticket through Intake | |
| | Decision pending | Human | Answers with a letter | A line in `decisions.md` | Keeps waiting; nobody invents the answer | (a) decision |
| | Blocked | Chief of staff | The reason is resolved | A blocker line in `metrics.jsonl` (evidence) | | (d) blocker |
| | Discarded | Chief of staff | | Reason in `metrics.jsonl` (evidence) | | |

Commands with OpenSpec names: see [spec-engine.md](spec-engine.md). If you use another engine, the commands change, not the states.

## Where the state lives

One internal history: **`openspec/changes/<id>/metrics.jsonl`**, one line per transition with its evidence (a link, a SHA or a command), written only by `metrics_report.py record`. The current state is its last line. It travels into the archive. On the ticket there is one more thing: **a label per state** (`factory:<slug>`), replaced on each move, plus the coarse status. No comment per transition, no second file.

Configured in `.factory/factory.yaml` under `tracker`:

1. `type`: `jira`, `linear`, `github` or `none` (with `none`, `metrics.jsonl` is the whole record).
2. `statuses`: a map from each factory state to a coarse ticket status or board column. Several factory states can share one column (for example everything from "Writing the brief" to "Tests running" can be "In Progress").
3. `exact`: how the precise state shows on the ticket: a label (default) or a custom field.

The skill `move-state` is the only one that changes state. It reads the config and writes to the right place, following `skills/move-state/adapters/<type>.md`.

Rules:

1. Only the **owner of the current state** moves it.
2. A transition is a line with evidence. No evidence, no transition: `record` refuses a line without `--evidence`.
3. History is append-only. If something was wrong, add a new line.
4. Commits that only update `metrics.jsonl` touch only `openspec/`, so they do not stale the test signature.
5. `record` stamps the clock time and refuses transitions not in the diagram. After 3 gate failures or 3 review rounds on a change it accepts only `Decision pending` (or `Blocked`). See [metrics.md](metrics.md).
6. After the merge the branch may be gone: states 10 and 11 live on the ticket (its label history). With no tracker, the merged pull request and the deploy record.

## Global transitions

- **Scope change** (from `Writing the spec` to `Ready to merge`; from `Brief awaiting OK` it is "human asks for changes"): back to `Writing the brief`. Work already done stays on the branch; the new brief says what is kept.
- **Blocked** (from any open state): the owner writes the reason with format (d) and the Chief of staff escalates. Returns to the state it came from.
- **Decision pending** (from 1, 2, 4, 5 or 7, and after 3 failed rounds): the owner raises it with format (a). Returns to the state that raised it; if the answer changes the scope, that state then takes the scope change.

## Allowed shortcuts

- **T0** (docs or specs only, according to `risk.yaml`; test changes are T1): skips `In review`; `verify-change` is `n/a`.
- **Small bugfix with a clear brief:** exploring can take a minute and `design.md` can be omitted.
- **Solo team:** the same agent is Chief of staff, Developer and Test runner. The states stay the same; only the owner changes.

What is never skipped: the OK on the brief, the signature by SHA with rules from the base, the tier by script, the verification evidence (or `Not verified` with a reason), the archive before the merge, and the human OK on merge for T1 and T2 and on deploy always.

---
name: decision-formats
description: >-
  Use this every time an agent needs something from the human: approve a
  brief, choose between options, OK a merge or a deploy, or unblock work, and
  when someone asks to explain a change. Gives short fixed formats with hard
  line limits so the person decides fast and informed, and says how to record
  the answer.
---
# Decision formats

The person should be able to decide in under a minute, reading only this. Six formats, lettered (a) to (f); this table is the single source of the list. A summary with no question (daily board, weekly metrics) is not a format: at most five lines, no answer expected. If it needs an answer, it is a format (a).

| Format | When | State in the machine | Maximum |
|---|---|---|---|
| (a) Decision to make | There are 2 or 3 real paths and choosing is not your job | Decision pending | 11 lines |
| (b) Brief to approve | After the code has been explored, before anyone writes the spec or the code | Brief awaiting OK | 13 lines |
| (c) Merge or deploy OK | Everything is green, a human hand is still needed | Ready to merge, Integrated, awaiting deploy | 10 lines |
| (d) Blocker summary | You cannot continue and it does not depend on you | Blocked | 6 lines |
| (f) Ticket rewrite to approve | The ticket has no what or no why at Intake (other gaps become open questions, no format) | Decision pending (from Intake) | 6 lines |
| (e) Explain a change | Someone asks what a ticket or change is about (a teammate, a new agent) | Any | 8 lines |

## Hard rules (all formats)

1. **One sentence per field.** No paragraphs. If it does not fit in a sentence, you do not understand it yet.
2. **One pointer per claim:** a link, `file:line`, a short SHA or a command. No pointer, do not say it.
3. **Say what you do not know:** "number X is missing, it is obtained with Y". Do not invent numbers.
4. **One decision per message.** If there are three, they are three messages, one at a time.
5. **Expected answer in one word**, written in the message.
6. **No filler options** and no options that hand the work back to the person ("investigate more" is not an option, unless you say what and how much it costs).
7. If the platform has cards or buttons, send the format as text and then the card, with the recommended option marked.
8. Use the person's language and tone.

## (a) Decision to make

```text
**Decision: <short title>** · <ticket or PR>
**Context:** <what is happening and where, one sentence>
**Why now:** <what is stuck or what breaks if there is no decision, one sentence>
**In scope?:** <yes | no, it becomes a follow-up ticket>
**Options:**
- **A.** <option>: cost <…> · risk <…> · impact <…>
- **B.** <option>: cost <…> · risk <…> · impact <…>
**I recommend:** <letter>, because <one sentence>.
**If you do not decide:** <what the system does meanwhile: waits, continues with X, nothing>
**Reply:** A, B (or C)
```

Example:

```text
**Decision: what to do with users who have no email** · PR #42
**Context:** the new export fails on 312 users with no email (`export.py:88`).
**Why now:** without a choice, the PR cannot move to review.
**In scope?:** yes
**Options:**
- **A.** Skip them and list them in a log: low cost · low risk · the export ships incomplete
- **B.** Export them with an empty email: low cost · medium risk · the system that imports the file may reject it
**I recommend:** A, because it breaks nothing and leaves a list to clean up later.
**If you do not decide:** the change stays in Decision pending; nothing more is built.

For the 3-round limit (3 gate failures or 3 review rounds) the options are: A rethink the approach, B continue with a named change, C discard. Context: one line per round saying what failed.
**Reply:** A or B
```

## (b) Brief to approve

A summary of `proposal.md`, which is the brief: link the file, do not paste a second copy anywhere.

```text
**Brief: <title>** · <ticket> · estimated risk <T0/T1/T2>
**What:** <what changes for the user or the system>
**Why:** <the problem or the value>
**Criteria:**
- <verifiable 1>
- <verifiable 2> (maximum 5)
**Out of scope:** <what someone might assume is included and is not>
**Risk:** <T and the reason in one sentence>
**Doubts:** <a concrete question, or "none">
**Reply:** ok, changes: <what> or no
```

Example:

```text
**Brief: export users to CSV** · #128 · estimated risk T1
**What:** a button in Admin > Users that downloads a CSV with name, email and sign-up date.
**Why:** support builds this list by hand every week.
**Criteria:**
- The CSV has one row per active user and the three columns.
- Only administrators can see the button.
**Out of scope:** filters, other formats, a scheduled export.
**Risk:** T1, it touches an admin screen and a new query.
**Doubts:** should deactivated users be included?
**Reply:** ok, changes: <what> or no
```

## (c) Merge or deploy OK

```text
**OK to <merge to branch | deploy to environment>: <title>** · <PR>
**Signed:** <short SHA> · tests <pass, N tests> · signature VALID
**Risk:** <T> because <reasons from risk_tier.py>
**Review:** <APPROVE round N, no blockers | not applicable on T0>
**What changes for the user:** <one sentence, or "nothing visible">
**Look at this yourself:** <T2 zone, or "nothing">
**Rollback:** <revert the merge, a flag, a reversible migration or not>
**Reply:** merge (or deploy) or wait
```

Example:

```text
**OK to merge to main: export users to CSV** · PR #42
**Signed:** a1b2c3d · tests pass, 214 tests · signature VALID
**Risk:** T1 because a product change with no T0 or T2 signals
**Review:** APPROVE round 2, no blockers
**What changes for the user:** admins see a new export button.
**Look at this yourself:** nothing
**Rollback:** revert the merge; there are no migrations.
**Reply:** merge or wait
```

## (d) Blocker summary

```text
**Blocked: <title>** · <ticket or PR> · from <state>
**What is happening:** <symptom with a pointer>
**I already tried:** <what you attempted, one line>
**I need:** <what, from whom, one thing only>
**Meanwhile:** <what is stuck and what keeps moving>
```

Example:

```text
**Blocked: export tests** · PR #42 · from Tests running
**What is happening:** the gate cannot start: the test DB_URL is missing (`gate.cmds:2`).
**I already tried:** running against the sample database; the integration tests need a real one.
**I need:** you to load the test DB_URL into the Test runner's environment.
**Meanwhile:** the PR stays in Tests running; other changes continue.
```

## (f) Ticket rewrite to approve

Only when the what or the why is missing. Other missing Definition of Ready items are filled from the request or listed as open questions in the ticket; no format, no approval.

```text
**Ticket not ready: <key>** · <link to the rewritten ticket>
**Missing:** <which Definition of Ready items were missing>
**I rewrote:** <what moved into the template, from which source>
**Questions:** <what nobody has said yet, numbered; or "none">
**Reply:** ok, or answers to the questions
```

## (e) Explain a change

Not a request: an explanation for someone who was not there. Plain words, no internal jargon.

```text
**<ticket key>: <title>** · <link>
**What:** <what changes, for whom, one sentence>
**Why:** <the problem it solves, one sentence>
**How (done):** <1 to 3 bullets of what is already built>
**How (planned):** <1 to 2 bullets of what is left, or "nothing">
**Watch out:** <one risk or dependency, optional>
```

## After the answer

1. Apply the answer without asking again.
2. Record it: (a) in `.factory/decisions.md` (date, decision, why, who); (b), (c) and (d) as the `--evidence` of the transition in `metrics.jsonl`.
3. Move the state with `move-state`.
4. If the person does not answer, do not ask again unless it is still blocking something; in that case, a one-line reminder.

## Anti-patterns

- The format with a paragraph of context above it "so they understand".
- Options that are the same thing in different words.
- Asking for a merge OK with a stale signature or without a tier.
- Combining the brief and a decision in the same message.

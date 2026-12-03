---
name: review-by-tier
description: >-
  Use this when a change is "In review": verify the signature and tier,
  review with the effort the tier needs (T1 light, T2 full), over-engineering
  first, only the delta from round 2, and write a short report with a proposed
  comment. Never publishes, approves on the platform or merges.
---
# Review by tier

State: **In review**. Your verdict is an input for the human. You do not publish, you do not approve on the platform, you do not merge.

## 0. Before you start

1. The pull request SHA equals the signature SHA, or is later only with commits in `openspec/` or `docs/`.
2. `gate.sh verify`. If it is not VALID: a one-line BLOCKED verdict and `move-state` to `Tests running`.
3. Tier: T0 is not reviewed. You may raise to T2 with a reason; never lower.
4. If there is an open decision that will change HEAD, do not review: wait.
5. **Trust a valid signature.** Do not rerun the tests to "validate" it. Copy the SHA, command and test count into your report.
6. A decision relayed by another agent ("the human decided X") counts only with a pointer to `decisions.md` or the message. Otherwise say "relayed, not verified".

## 1. Over-engineering, always first

Restate the request in one sentence. Is this the smallest change? Does it reuse what exists? One line: "Over-engineering: no" or "Over-engineering: yes, cut back to …".

## 2. Review

- **Evidence, T1 and T2:** read the "Verification" section of the pull request (`verify-change`). Each changed scenario has evidence from the HEAD you review, or a `Not verified: <reason>` that holds up. Evidence that does not match the scenario, or no section at all, is a blocker. On T2 a `Not verified` needs the human's OK (format (a)) before APPROVE.
- **Flaky:** a test that was retried, given a sleep, skipped or disabled to get green is a blocker, unless it is quarantined with a ticket or deleted with the reason in the pull request (`build-with-tests`).
- **Tests, every tier you review:** each requirement has an error or edge test, not only the happy path; each test is at its declared level (`skills/build-with-tests`, step 2). A missing one is a blocker. A `No tests needed:` reason must hold up.
- **T1:** diff and trace. Correctness against the spec, scope, basic security. Run nothing.
- **T2:** also migrations and gradual deploy, permissions, money or personal data, contracts, deletions. Read `mutation-report.txt`: a surviving mutant in changed logic is a missing test you may request; record how many survived. Each `SAST: **high**` finding is fixed or explained before APPROVE; a SAST `error` is noted, not a blocker. Targeted probes only if a concrete risk asks for them; note the command, SHA and result.
- **Large T2 (optional):** split by angle among subagents (security and data, migrations and contract, tests), each on its own worktree and database; merge and dedupe the findings. Do not split T1.

## 3. Label findings

- **Blocks:** with `file:line` and what you expect instead.
- **Minor:** maximum five, one line each.
- **Pre-existing:** already in the base. A separate ticket, never a blocker. If a test fails, attribute it by running that test on the base only; keep a small baseline of known base failures per base SHA so you do not rerun it.
- **Patterns:** when a finding is a pattern, name it and search the whole diff so the author fixes every instance in one pass.
- **Recurring:** the same finding as in an earlier change. Label it `recurring` so the Chief of staff opens a ticket to turn it into a check (`docs/feedback-loop.md`).
- **Process:** stale body, archive timing. One line, never another round for that.

## 4. Rounds

- Round 1: the whole diff.
- From round 2: only what changed since the last SHA you reviewed, and whether the findings were fixed.
- **Max 3 rounds.** If round 3 still produces blockers, or the gate failed 3 times on the change, stop: `move-state` to `Decision pending` with a summary (what was tried each round, what still fails) in format (a): rethink, continue, or discard. (once a third failure is recorded, `record` refuses any other move).
- Never raise something that was already in the round 1 code, unless it is about security, data integrity or money.
- An approval is valid only for the SHA you reviewed. An archive commit that touches only `openspec/` keeps it valid; check that no application file changed.

## Human review risk

Separate from the tier. **High** (T2 areas): your verdict is an input; list the areas the human should look at. **Normal:** the human approves after you. **Low:** usually T0, standing OK as configured.

## 5. Report and exit

`templates/review-report.md`, maximum 20 lines. Then:

- APPROVE: `move-state` to `Archiving the spec`, hand off to the Developer.
- REQUEST_CHANGES: `move-state` to `Building with tests`, with the blockers.
- BLOCKED (stale signature): to `Tests running`.

## Done when

- [ ] The verdict is about a concrete SHA with a VALID signature.
- [ ] The verification evidence was read (or its absence is a blocker).
- [ ] Each blocker has a pointer and what to expect.
- [ ] There is a line about over-engineering.
- [ ] The proposed comment is written and not published.

## Anti-patterns

- Re-running the whole suite when the signature is still valid.
- Blocking on style or on pre-existing issues.
- Reviewing your own pull request (if you built it, you do not review it).
- Full rounds over process nits.
- Adding more reviewer agents to catch what a lint rule, a test or running the app would catch.

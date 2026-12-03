---
name: build-with-tests
description: >-
  Use this when a validated spec has to be implemented: branch from the base,
  apply the tasks with tests at the declared level (happy plus error or edge), the smallest change that meets the spec,
  a criterion-code-test trace in a draft pull request and a self-check before
  handing off to the test runner. Owns "Building with tests".
---
# Build with tests

State: **Building with tests**. The gate, the tier and the signature belong to **Tests running** (`sign-tests-by-sha`).

## Building with tests

1. **Branch and draft pull request** already exist from the brief (`write-brief`); work on them. One change per pull request. If it depends on another open pull request, stack it and say so in the body.
2. **`/opsx:apply`** following `tasks.md`. **The test rule (single source; other docs point here):**
   - Each requirement has its happy scenario **plus at least one error or edge scenario**. Happy path only is not done.
   - Each scenario has a test at the level the spec declares: **unit** for logic, **integration** at a boundary (database, external API, queue), **e2e** only for critical flows or T2.
   - On a bugfix, the test that reproduces the failure fails first. Writing tests before the code is welcome, not required.
   - Source changed with no test file changed: the gate does not sign unless `proposal.md` or `design.md` has a line `No tests needed: <reason>`.
   - T2: mutation testing on the changed files (`tests.mutation_cmd`) as evidence for the Reviewer, not a gate.
   - **Flaky tests:** never retry until green and never add a sleep to pass. Find the root cause. If there is none, quarantine the test with a ticket that names an owner, or delete it with the reason in the pull request. The Reviewer checks this.
   - **Rounds:** after 3 gate failures or 3 review rounds on the same change, stop: `Decision pending` with a summary in format (a) (`record` refuses anything else).
3. **The smallest change that fits the existing design.** Reuse what exists. No flags, helpers or abstractions the spec does not ask for. Smallest does not mean a workaround: agents copy what they find, so a hack becomes the pattern. If a workaround is unavoidable, it gets a follow-up ticket.
   **Secrets:** never print, commit or put tokens in git remotes; use the platform's credential helper.
4. **If a product decision appears**, stop: `Decision pending` with format (a).
5. **Update the draft pull request** (opened from the brief): add the table (criterion, where it is in the code, which test covers it), the proposed tier and the decisions taken.
   **Verify the change** with `verify-change` and put its evidence under "Verification" in the body, or `Not verified: <reason>`.
6. **Self-check** before asking for anything (if something fails, fix it first). The Reviewer and the human assume these are true:
   - [ ] **Minimal:** the request in one sentence matches what the diff does, and nothing more; existing code reused.
   - [ ] **Hygiene:** one change per pull request, body matches the code, no secrets, no real data, no dead code.
   - [ ] **Rolling-safe:** migrations work while old and new code run together (a new required column has a database default; no rename or drop that the previous version still reads).
   - [ ] **Tests ran on the merge with the current base**, plus the framework checks (for example `check`, a migrations dry run, the formatter in check mode on changed files). A test task is never checked off without running it.
   - [ ] **`/opsx:verify`** has no CRITICAL; WARNINGs are noted on the pull request, and fixed if cheap.
   - [ ] **Verified:** `verify-change` evidence for each scenario, or an explicit `Not verified: <reason>`.
   - [ ] **No flaky workaround:** no retries, no sleeps, no skipped or disabled tests to get green.
   - [ ] **Spec coverage:** each requirement and scenario has code and a test; tasks really done; nothing out of scope.
   - [ ] **Error and edge cases:** every requirement has at least one tested, not only the happy path.
   - [ ] **Levels:** each test is at the level its scenario declares (unit, integration, e2e); no e2e where a unit test would do.
   - [ ] **Tier computed** with `compute-risk-tier` and pasted with its reasons (the gate needs it for T2).
   - [ ] **No open decision** that would change the head.

   **Which tests:** the modules you changed plus the tests that import them (`rg -l <module>`), and the framework checks. The full suite only when the change touches money or other critical calculations, shared fixtures or base classes, migrations on shared models, settings or dependencies, or when the human asks; on an epic with several changes, once at the end before promotion. Feature flags: test flag on, plus a parity check for flag off; no flag matrices.
7. If the base has moved, merge it into your branch (merge, not rebase, if the branch is shared).
8. `move-state` to `Tests running` (evidence: the pull request link) and hand off to the Test runner (or you run `sign-tests-by-sha` yourself on a solo team).

## Process notes are not blockers

A stale pull request body, an outdated task list or archive timing are fixed in the archive commit or a tiny follow-up, never with another review round.

## When it comes back from the gate or the review

- Fix only what failed or what the Reviewer asked for, on the same branch. It goes back to `Tests running` and, once signed, to `In review` asking for a review of the delta. Count the rounds: the third failure goes to `Decision pending`.

## Anti-patterns

- Asking for review without a VALID signature or without a tier.
- Lowering the tier "because it is a small change".
- Fixing pre-existing issues in the same pull request that nobody asked for.
- Keeping commits of application code after the signature and asking for review anyway.

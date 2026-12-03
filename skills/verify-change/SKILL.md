---
name: verify-change
description: >-
  Use this before handing a change to the gate, when it changes behavior someone
  can see (CLI, API, UI, job, config): start the app, exercise the changed
  behavior like a user would, and attach the evidence to the pull request trace,
  or write "Not verified: <reason>". A passing test shows the code runs; this
  shows it does what was asked.
---
# Verify the change

State: end of **Building with tests**. The Developer runs it; the Test runner does it when the Developer cannot start the app. Docs-only changes (T0) write `Verified: n/a (docs only)`.

## Steps

1. **Find how to run the app:** `AGENTS.md`, the README, `.factory/feature-map.md`. If none says how, work it out once and write it in the feature map (below). Never guess commands you did not run.
2. **Start it** with the repo's own commands, on the branch HEAD with the base merged, with test or local data. Never production data or credentials.
3. **Exercise the changed behavior** like a user: the happy scenario and at least one error or edge scenario of the spec. Use the surface that matches: a CLI command, `curl` for an API, a browser or screenshot tool for a UI, a trigger plus its logs for a job.
4. **Attach evidence** to the pull request, under "Verification", one entry per scenario: the command and the relevant lines of its output, the request and response, or the path of a screenshot or recording. Trim noise; do not edit output. Paste the pull request link as `--evidence` of the transition to `Tests running`.
5. **If you cannot verify**, write `Not verified: <reason>` (no environment, needs a credential, only reproducible in production). A reason is honest; silence is not. Never describe output you did not see.
6. **Stop the app** and leave no data or process behind.

## Feature map (optional, short)

`.factory/feature-map.md`, five lines per feature at most: what it is, how to start it, how to exercise it, where to look when it fails. The Developer adds the entry the first time it has to work it out, and fixes it when it is wrong. Without it, every change rediscovers how to run the app.

## Who checks

The Reviewer on T1 and T2 reads the Verification section: evidence for each scenario, or a `Not verified` reason that holds up (`review-by-tier`). Evidence that does not match the scenario is a blocker.

## Done when

- [ ] Each changed scenario has evidence, or an explicit `Not verified: <reason>`.
- [ ] The evidence comes from a run on the HEAD you are handing off.
- [ ] Nothing was left running, and no real data was touched.

## Anti-patterns

- "Tests pass" as the verification.
- Evidence from an old commit, or from only the happy path.
- Starting the app against production.
- A `Not verified` with no reason.

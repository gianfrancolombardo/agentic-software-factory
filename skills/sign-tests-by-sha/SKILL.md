---
name: sign-tests-by-sha
description: >-
  Use this when a change needs its tests run and signed: run gate.sh on the
  HEAD with the base merged, which writes gate-report.md tied to that exact
  SHA, and verify later that the signature still covers the HEAD. Owns "Tests
  running". On a pass it computes the tier and moves to review or archive.
---
# Sign tests by SHA

State: **Tests running**. The signature proves what ran, and on which commit. As long as there are no application commits after the signed SHA, nobody re-runs the tests.

**CI is the default gate when the repo has one** (`tests.runs_on: ci`): a required status check on the pull request, which agents cannot skip. `gate.sh` is the fallback when there is no CI, or to sign locally with the same rules.

## Run and sign

```bash
git fetch origin && git merge origin/<base>         # if the base has moved
bash .factory/bin/gate.sh run \
  --base origin/<base> \
  --cmds .factory/gate.cmds \
  --tier <T0|T1|T2 proposed by compute-risk-tier> \
  --out openspec/changes/<id>/gate-report.md
git add openspec/changes/<id>/gate-report.md && git commit -m "gate(<id>): <short sha>"
```

- **The rules come from the base.** `gate.cmds` and the settings in `factory.yaml` (`tests.test_files`, `source_files`, `audit_cmd`, `sast_cmd`, `mutation_cmd`, in quotes) are read with `git show <base>:path`, so a pull request that weakens them is still judged by the base rules. The report says `Rules from: base <sha>`; on a first install (nothing on the base yet) it says `**branch**`, and the human reviews those rules by hand. Flags override the files.
- `.factory/gate.cmds`: one command per line (tests, linters, tests with the flag on and off if the change has a flag). Each one runs with stdin closed, and all of them run even after a failure; the report says `Commands run: N`.
- The script refuses if there are uncommitted changes or if HEAD does not include the base.
- **No signature without tests:** if no test ran (`Ran N tests` or `N passed` in the output, N > 0), or if source files changed with no test file (`tests.test_files`, `tests.source_files`) and the change has no `No tests needed: <reason>` line in `proposal.md` or `design.md`.
- **T2 only** (pass `--tier` from `risk_tier.py` run before the gate; if the tier rises to T2 afterwards, run the gate again): SAST on the diff (`tests.sast_cmd`, default semgrep) with the same policy as the audit, and `tests.mutation_cmd` on the changed source files as evidence in `mutation-report.txt`. Mutation never blocks.
- The report is written by the script. It is not edited by hand. Logs are not kept; to see output, re-run on that SHA.
- **Security, in the same run:** a secret scan of the lines added since the base (gitleaks if installed, else `grep -E` rules; mark a false positive with `factory:allow-secret` on that line) and, when a dependency manifest changed, an audit (pip-audit, npm audit, or `--audit-cmd`). Options come from `tests.secrets`, `tests.audit` and `tests.audit_cmd` in `factory.yaml`. A missing tool is skipped and the report says so.
- **A secret blocks the signature** (exit 3, result `blocked`, the value is never printed): remove it, rotate it, and run again. A real finding goes to the report as `Dependency audit: **high**`; pass `--gate-report` to `risk_tier.py` and the tier rises to T2. A tool that fails (no lockfile, no network, exit other than 0 or 1) is `error: <reason>`: it does not raise the tier and the Test runner says it in the handoff.

## Verify

```bash
bash .factory/bin/gate.sh verify --change <id>     # finds the report, also under archive/<date>-<id>/
```

`VALID`: the signature covers HEAD (only commits in `openspec/`, `specs/` or `docs/` happened after it). `STALE`: there is new application code, run again. `INVALID`: the report is not a pass or is broken.

## Exit

- Pass: `python3 .factory/bin/risk_tier.py --base origin/<base> --rules .factory/risk.yaml --gate-report <report>` (the rules are read from the base too). If it says T2 and the gate ran without `--tier T2`, run the gate again with it. Paste the tier and reasons in the pull request. Then `move-state` (evidence: the report SHA): **T0** to `Archiving the spec`, **T1 or T2** to `In review`, with a handoff (SHA, report, tier, reasons, what to look at).
- Fail: `move-state` to `Building with tests` with the first lines of the error and the command that failed. Do not fix the code yourself. A flaky test is not retried: it goes back like any failure (rule in `build-with-tests`). The third failure on the same change goes to `Decision pending` with format (a) (`record` enforces it).
- Cannot run (missing Docker, a variable, a service): `Blocked` with format (d).

## Done when

- [ ] `gate-report.md` is committed, result is pass, SHA equals the HEAD that was tested.
- [ ] Every command in `gate.cmds` ran (none skipped "because it takes too long").

## Anti-patterns

- Running only the "relevant" tests and signing anyway.
- Retrying or sleeping until a flaky test passes.
- Editing the report by hand.
- Fixing the code so it passes: that belongs to the Developer.

# Gate report

<!-- This file is written by gate.sh. This template only shows the shape. -->

- Result: **pass | fail**
- Signed head: `<40-character sha>`
- Base included: `<sha>` (<branch>)
- Date: <ISO 8601>
- Rules from: base `<sha>` | **branch** (first install: no gate.cmds on the base)
- Commands run: <N, all of them, even after a failure>
- Tests detected: <Ran N tests | N passed> | **none** (no test ran; no signature)
- Tests changed with the source: yes | not needed (no source file changed) | justified (<No tests needed: reason>) | **no** (no signature)
- SAST (T2): none | **high** | error: <reason> (tool error, not a finding) | skipped (tier)
- Mutation (T2): ran, exit N (evidence, not a gate): surviving mutants in mutation-report.txt | error | skipped
- Secret scan: none (gitleaks | grep -E rules) | **FOUND** at <file:line> (value not printed) | skipped (off)
- Dependency audit: none (<tool>) | **high** (<tool>: N findings, raises to T2) | error: <reason> (tool error, not a finding) | skipped (<reason>)

Logs are not stored: the signature is the SHA plus the exit codes. If you need the output, re-run the gate on that SHA.

| # | Command | Exit |
|---|---|---|
| 1 | `<command>` | 0 |

Validity rule: the signature holds while `git log <sha>..HEAD` has no commits outside openspec, specs and docs.

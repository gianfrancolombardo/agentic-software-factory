# Risk policy decided by code

The most important rule of the factory: **the risk of a change is decided by a script with rules written by people. Agents may raise it, never lower it.**

It applies at the end of **Building with tests** (proposed) and in **Tests running** after the gate passes (final), see `state-machine.md`. The rules are read from the **base** branch, never from the change: a pull request that edits `risk.yaml` is still judged by the old one.

## The three tiers

| Tier | When | Review | Integration |
|---|---|---|---|
| T0 | The entire diff is in docs or specs, or it is a small change in files you marked as low risk. Test changes are never T0 | None | One human click. Auto-merge to the base branch only if you turned `auto_t0` on after a clean shadow window |
| T1 | A product or test change with no T2 signals | Read the diff, short verdict, do not re-run tests | Human |
| T2 | Migrations, money, auth and permissions, API contracts, data deletion, infra, settings or dependencies, the factory's own controls, weaker tests, a high audit finding, or a large diff | Full read, and targeted probes if the risk asks for them | Human, looking at the areas the reviewer flagged |

## How it is computed

`.factory/bin/risk_tier.py` reads `.factory/risk.yaml` and the diff against the base:

1. If the entire diff falls in `t0_if_all_in`, it starts at T0.
2. Any file in `t2_paths` or `t2_domains` raises it to T2.
3. More than `app_files_over` files or `app_lines_over` lines of application code raises it to T2.
4. An added line that matches `t2_patterns` (mass deletes, raw SQL) raises it to T2.
5. A deleted file in `test_files`, or a test file with fewer assertions (`assert_regex`) than before, raises it to T2.
6. `--gate-report` with `Dependency audit: **high**` or `SAST (T2): **high**` raises it to T2. A tool `error` does not.

## Extra checks on T2

On T2 the gate also runs SAST on the diff (semgrep by default) and mutation testing on the changed files. A missing or failing tool is recorded as `error`, never as a finding. A high SAST finding does not block the signature; the Reviewer must see it fixed or explained before APPROVE. Mutation results are evidence for the Reviewer (surviving mutants), never a gate.
7. `--min-tier` lets you raise it by hand. There is no option to lower it.

## The factory's own controls

`.factory/**`, `AGENTS.md`, `skills/**`, `gate.cmds` and `risk.yaml` are T2, so an agent cannot loosen its own gate in a pull request. The tier only asks; the enforcement is `CODEOWNERS` plus branch protection that requires a code owner review (`templates/CODEOWNERS.example`).

## Why this way

- An agent convinced its change is harmless is the worst judge. The script cannot be talked into it.
- The criteria already lived in your head or in a skill. Putting them in YAML makes them reviewable by the team in a pull request.
- The tier also decides how much you spend: T0 does not consume a reviewer, T1 consumes little.

## T0 auto-merge (off by default, shadow first)

`auto_t0` is false and `t0_shadow_mode` is true in `factory.example.yaml`. Leave them that way until a review window is clean.

1. On each T0 at Ready to merge, record the shadow call and still ask the human with format (c):

   ```bash
   python3 .factory/bin/metrics_report.py event --change <id> --event would-have-auto-merged --tier T0
   ```

2. Pick a review window (for example the last two weeks) and check it:

   ```bash
   python3 .factory/bin/metrics_report.py t0-shadow --since YYYY-MM-DD --until YYYY-MM-DD
   ```

   The command lists every shadow call in the window as **agreed** (the human merged, and there was no later revert, hotfix or escaped bug), **disagreed** (the human did not merge it as proposed, or a later incident was linked), or **pending** (still waiting for the human). It exits 0 only when there is at least one decided call, every decided call is agreed, and none are pending.

3. Turn `auto_t0: true` (and set `t0_shadow_mode: false`) only toward the base branch, and only after that check exits 0. Never auto-merge to staging or production.

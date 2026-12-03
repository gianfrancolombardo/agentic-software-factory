# Contributing

Thanks for your interest. Issues and pull requests are welcome.

## Before you start

- For anything larger than a fix, open an issue first to agree on the idea.
- Keep it small. This project prefers fewer pieces over more: a new skill, state or role needs a clear problem that the current ones cannot solve.
- Keep a single source of truth for each fact and link to it instead of repeating it.

## Conventions

- Everything in the repository is written in English.
- Plain, short sentences. Do not use em dashes.
- Skill names are lowercase with hyphens. Each skill lives in `skills/<name>/SKILL.md`.
- Use fenced code blocks with a language.
- Do not add personal or company data, credentials or private names.
- Do not state speed or savings figures that are not measured.

## Checks

Run these before opening a pull request:

```bash
python3 -m py_compile skills/compute-risk-tier/risk_tier.py skills/measure-flow/metrics_report.py
bash -n skills/sign-tests-by-sha/gate.sh
python3 skills/measure-flow/metrics_report.py machine
```

If you change a state or a transition, edit `FLOW` in `skills/measure-flow/metrics_report.py` and paste the output of `machine` into `docs/state-machine.md`. Relative links in the Markdown files must resolve.

## Pull requests

- One change per pull request, with a short description of what and why.
- Explain how you checked it. If you could not run something, say `Not verified: <reason>`.

By contributing, you agree that your contribution is licensed under the MIT license of this repository. This project follows the [Code of Conduct](CODE_OF_CONDUCT.md).

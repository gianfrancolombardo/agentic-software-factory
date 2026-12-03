---
name: compute-risk-tier
description: >-
  Use this to get the risk tier of a change from code, not opinion: run
  risk_tier.py against the base (it reads .factory/risk.yaml from the base too),
  paste tier and reasons in the pull request and the transition evidence. Agents may
  raise the tier, never lower it.
---
# Compute the risk tier

Used twice: by the Developer at the end of **Building with tests** (a proposed tier, which the gate needs for T2 checks) and by the Test runner right after the gate passes, in **Tests running** (the final tier, with `--gate-report`). The tier decides who reviews and how much you spend. The rules are read from the **base** branch (`git show <base>:.factory/risk.yaml`), so a change cannot loosen the rules that judge it; on a first install the output says `rules_from: branch`.

```bash
python3 .factory/bin/risk_tier.py --base origin/<base> --rules .factory/risk.yaml
# raise by hand with a reason:  --min-tier T2
```

JSON output: `tier`, `rules_from`, `reasons`, `files`, `app_files`, `app_lines`, `base`, `head`.

Tiers and what raises them: `docs/risk-policy.md` (single source).

Rules live in `.factory/risk.yaml` (example in `risk.yaml`). Detail and rationale: `docs/risk-policy.md`.

## Anti-patterns

- Arguing about the tier instead of changing `risk.yaml` in a pull request.
- Using `--min-tier` to lower it (that option does not exist).
- Computing the tier before the signature: if the code changes, the tier may change.

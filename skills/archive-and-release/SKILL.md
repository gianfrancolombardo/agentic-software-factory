---
name: archive-and-release
description: >-
  Use this after an APPROVE (or a T0): archive the spec with the engine so the
  living spec is updated before merge, ask the human for the merge and deploy
  OK with format (c), and mirror the coarse state on the ticket. Owns
  "Archiving the spec"; prepares "Ready to merge" and "Integrated, awaiting
  deploy".
---
# Archive and release

## Archiving the spec (Developer)

1. **Only on T2, or when closing an epic:** write `development-impact.md` from `templates/development-impact.md`. On T0 and T1 the automatic metrics are enough; put any deploy notes or rollback in the pull request body. Quality first: review rounds, rework and linked incidents, then real time (copied from `metrics_report.py openspec/changes/<id>/metrics.jsonl`, never typed) next to the traditional time marked **ESTIMATE** with its method, then deploy notes and rollback. See `docs/metrics.md`.
2. `/opsx:archive <id>` (or `openspec archive <id> --yes`). The folder moves to `openspec/changes/archive/YYYY-MM-DD-<id>/` and the living spec in `openspec/specs/` is updated.
3. A commit that touches only `openspec/`. It does not stale the signature and it is not a new review round. Archive **before** the merge, so the base never has code without its living spec.
4. `move-state` to `Ready to merge` (`metrics.jsonl` is already in the archived folder).
5. Handoff to the Chief of staff.

**Done when:** `openspec/specs/` reflects the change, `development-impact.md` exists (T2 or epic close only), the commit touches only `openspec/`, and `gate.sh verify` is still VALID.

## Ready to merge (Chief of staff asks, human decides)

1. Check: signature VALID, tier, verdict APPROVE (or T0), archive done, no conflicts with the base.
2. Send format (c) of `decision-formats`.
3. T0: `auto_t0` is false by default. With `t0_shadow_mode: true` (the default), record a `would-have-auto-merged` event in `metrics.jsonl` (`python3 .factory/bin/metrics_report.py event --change <id> --event would-have-auto-merged --tier T0`) and still ask for the OK with format (c). Only if `auto_t0: true` and shadow mode is off, merge automatically to the base branch (the platform's auto-merge, not an agent token). Never auto-merge to staging or production.
4. If the base has moved and has to be merged, HEAD changes: back to `Tests running`.

## Integrated and deploy

- The branch may be gone; the state lives on the ticket.
- Each environment promotion (staging, production) is asked with format (c), deploy version, including the deploy notes from `development-impact.md`. Never automatic.
- Before promoting a batch of changes from the same epic, run the full suite once on the tip of the base (Test runner), not per change.
- Move the ticket according to where the code really is (merged into the base, in staging, in production), verified live.

## Coarse ticket status

The map lives in one place: `tracker.statuses` in `factory.yaml`, applied by `move-state`. Move the ticket only through `move-state`. Comments on the ticket or in chat are external messages and need an OK when `factory.yaml` says so.

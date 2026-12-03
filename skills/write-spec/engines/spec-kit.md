# Adapter: spec-kit

Source: README and `docs/quickstart.md` of [github/spec-kit](https://github.com/github/spec-kit) (November 2026). Installed with its CLI `specify` (`specify init`). Commands are invoked as `/speckit-<command>`.

| Piece | spec-kit | Note |
|---|---|---|
| Change folder | The feature folder that spec-kit records in `.specify/feature.json` | `metrics.jsonl` and `gate-report.md` go there |
| Project principles | `/speckit-constitution` (once) | Useful for large teams |
| Official why and what | `spec.md` from `/speckit-specify` | It must match the approved brief (criteria, out of scope, risk, doubts) |
| Clarify doubts | `/speckit-clarify` | Product doubts still go to the human with format (a) |
| Design | `plan.md` from `/speckit-plan` | |
| Tasks | `tasks.md` from `/speckit-tasks` | |
| Validate shape | `/speckit-analyze` (read-only: conflicts and gaps between spec, plan and tasks) | Gate of Writing the spec |
| Implement | `/speckit-implement` | |
| Code against the spec | `/speckit-converge` | Self-check of Building with tests: no new tasks |
| Archive | None | Mark the spec as implemented in the final commit and move it if your repo does that |
| Living spec | It does not separate a living spec from the change | If you need a living spec, OpenSpec is a better fit |

When it is a good fit: teams that want an explicit constitution and a guided, phased flow. When it is not: if you care about a living system spec that is updated on every archive.

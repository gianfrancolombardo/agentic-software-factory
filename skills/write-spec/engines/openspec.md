# Adapter: OpenSpec (default)

Source: README and docs of [Fission-AI/OpenSpec](https://github.com/Fission-AI/OpenSpec). Install: `npm install -g @fission-ai/openspec@latest` (Node 22.20 or higher) or `brew install openspec`, then `openspec init` in the repo. Expanded profile: `openspec config profile` and `openspec update`.

| Piece | OpenSpec |
|---|---|
| Change folder | `openspec/changes/<id>/` |
| Create the change | `/opsx:new <id>` or `openspec new change <id>` |
| Official why and what | `proposal.md` with the rules in `openspec-config.yaml` |
| Explore | `/opsx:explore` (used earlier, in Writing the brief) |
| Requirements and scenarios | `specs/<capability>/spec.md` |
| Design | `design.md` |
| Tasks | `tasks.md` |
| Generate artifacts | `/opsx:continue` or `/opsx:ff` |
| Validate shape | `openspec validate <id>` |
| Implement | `/opsx:apply` |
| Revise artifacts | `/opsx:update` |
| Code against the spec | `/opsx:verify` |
| Archive | `/opsx:archive` or `openspec archive <id> --yes` |
| Living spec | `openspec/specs/` |
| Change with no spec (docs, tests, refactor) | `skip_specs: true` in `.openspec.yaml` |
| Artifact status | `openspec status --change <id> --json` |

How to invoke depends on the tool: `/opsx:propose` (canonical), `/opsx-propose` (Cursor, Copilot), `/openspec-propose` (skills only), `$openspec-propose` (Codex).

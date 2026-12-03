# Adapter: another engine (template)

Copy this file as `engines/<your-engine>.md`, fill in the column, and set `spec_engine: <your-engine>` in `.factory/factory.yaml`.

| Piece | Your engine | If it does not exist |
|---|---|---|
| Change folder | | Without this there is nowhere to keep `metrics.jsonl`: it will not work |
| Official why and what (from the approved brief) | | A `proposal.md` written by hand in the folder |
| Requirements with scenarios | | It will not work: this is the heart of the method |
| Design | | Optional |
| Tasks | | A list in the pull request body |
| Validate shape | | The Reviewer checks it by hand |
| Implement | | The agent implements from the tasks |
| Code against the spec | | The self-check in `build-with-tests` |
| Archive | | A commit that marks the spec as closed |
| Living spec | | Accept that there is none, or use OpenSpec |

Rule: if two rows marked "it will not work" stay empty, stay with OpenSpec.

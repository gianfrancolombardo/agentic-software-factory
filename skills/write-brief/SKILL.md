---
name: write-brief
description: >-
  Use this after a request has been routed: explore the code, write the brief
  as the change's proposal.md (what, why, verifiable criteria, out of scope,
  estimated risk, doubts), open the branch and a draft pull request from it,
  surface any product decisions the human must make with decision-formats, and
  ask for OK with format (b). Owns "Writing the brief".
---
# Write the brief

State: **Writing the brief** → **Brief awaiting OK**. You are the Developer. You explore the code first, then write the brief. **The brief is `proposal.md`**: one document, the one the human approves and the one that stays as the official "why and what". You do not write application code, specs, design or tasks yet: that happens in `write-spec`, after the human says OK.

## Steps

1. **Read the request in full** and what surrounds it: the ticket, the thread, screenshots, `.factory/decisions.md`, living specs in `openspec/specs/` for the area.
2. **Explore the code first, always** (`/opsx:explore` or a direct read): which files you would touch, what already exists that you can reuse, what tests are there, what might conflict, and similar past changes. Write a two-line explore summary (approach and why); it goes into the brief and later into the pull request. Skipping explore is the most common cause of rework.
   List mismatches between the ticket, the code and recorded decisions. Ticket text gives the what and why; paths or code written in the ticket may be wrong, check them.
3. **Look for duplicates:** open tickets or changes under `openspec/changes/` that already cover this. If there are, say so and stop.
4. **Surface product decisions now.** If the code or the request leaves 2 or 3 real paths (what should happen, not how to implement it), do not guess. Raise each one with format (a) and `move-state` to `Decision pending`. Come back when the answer is recorded.
5. **Write the brief** into `openspec/changes/<id>/proposal.md` (Intake created the folder with `openspec new change <id>`). It has the OpenSpec sections Why and What Changes, plus the sections below; ask for the OK with format (b), which summarizes it and links to the file:
   - What and why, in short sentences.
   - Acceptance criteria: verifiable, one per line, maximum five.
   - Out of scope: what someone might assume is included.
   - Estimated risk: your guess of the tier and why. The real tier is computed by the script later.
   - `ui: yes` or `copy: yes` if an optional Designer or Copywriter should be called in.
   - Doubts: concrete questions, or "none".
6. **Open the branch and a draft pull request** from the brief: the branch is named after the change, the pull request body is `proposal.md` plus the two-line explore summary. Do not copy the brief into the ticket or into another file; link `proposal.md`.
7. **Ask for OK** with format (b) and `move-state` to `Brief awaiting OK` (evidence: the pull request link).

## Done when (checklist)

- [ ] You can say in one sentence which files you would touch and what you would reuse.
- [ ] Someone who was not in the conversation understands what and why by reading only the brief.
- [ ] Each criterion can be checked with a test or a concrete manual check.
- [ ] Out of scope is not empty (if there really is nothing, say so).
- [ ] There is no design or code in the brief, unless the request requires it.
- [ ] Open product questions have already been raised with format (a), or Doubts lists them.

## Anti-patterns

- Writing the brief without opening the code.
- Copying the request as-is and calling it a brief.
- Vague criteria ("it should work well", "improve performance").
- Adding improvements nobody asked for. Those go as a separate ticket.
- Writing specs, design or tasks before the human says OK.
- A second copy of the brief (a `brief.md`, a ticket paste) that drifts from `proposal.md`.
- Resolving a product doubt by guessing.

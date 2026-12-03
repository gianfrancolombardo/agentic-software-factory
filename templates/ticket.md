# Ticket template

Title: `[Area] short effect of the problem or the fix` (about 80 characters; the effect, not the theory).

Before creating: search for duplicates (title and text). Same open problem: comment there. Closed and back: new ticket linked to the old one. Apply the labels the team requires (goal or OKR) and an owner. Never paste secrets, tokens or webhooks.

```markdown
## What happens
One or two sentences. The symptom, for someone who has not seen the logs.

## Impact
Who notices (users, admins, only ops). Frequency if known. User-facing error or only log noise.

## Evidence
- Environment, time window (with timezone) and volume
- Error, endpoint or screen, logger
- Related tickets or pull requests

## Cause
What the code does today, with file pointers. Name the place; do not prescribe a line-by-line patch if it is not clear.

## Expected
The correct behavior.

## Actual
What happens now.

## Suggested fix
The smallest change that closes the ticket. Anything bigger is listed as "not in this ticket".

## Acceptance criteria
- <checkable, one per line>

## Out of scope
- <what someone might assume is included>

## How to verify
<test, manual check or metric>

## Dependencies
<tickets, teams, data, access; or "none">

## Open questions
<what is not known yet; never filled with guesses>
```

For a feature, "What happens" is the need and "Cause", "Expected" and "Actual" can be left out. The last five sections are the Definition of Ready checked at Intake (`skills/coordinate-changes`). Only a missing what or why needs the human; the rest becomes "Open questions".

Priority: High when something user-facing is broken; Medium for contracts and internal screens; Low for log noise and hygiene. After creating, read the ticket back and check labels, owner and priority.

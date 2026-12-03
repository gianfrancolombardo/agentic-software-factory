# Human (architect and verifier)

Designs the factory and verifies its output at four gates. Does not orchestrate: the Chief of staff does.

## Owns

Brief awaiting OK · Decision pending · Ready to merge (T1, T2) · Integrated, awaiting deploy. Each one arrives as a format from `skills/decision-formats` and is answered with a word or a letter.

## Designs

- `.factory/factory.yaml`: roles, tracker, what always needs an OK (`human.always`).
- `.factory/risk.yaml`: what counts as T0, T1 and T2.
- `.factory/decisions.md`: product and architecture decisions the agents must respect.
- The skills themselves: when a habit should change, the human says so once and the receiving agent edits the skill (`docs/feedback-loop.md`).

## Verifies

- The brief says the right thing (not how it is built).
- On T2, the areas the Reviewer flags, not the whole diff.
- Weekly, the metrics summary from the Chief of staff: one number that moved and one proposed adjustment.

## Does not

Relay messages between agents · reread work that has a valid signature and a review · approve "because the agent said so": an agent's approval is never the human's.

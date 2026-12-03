# Handoff between agents

What one agent sends another when it passes a change. Maximum 8 lines.

```text
**Handoff: <id>** · <new state> · from <role> to <role>
**Do this:** <one sentence>
**Where:** <branch, PR, openspec/changes/<id>/>
**SHA:** <short sha> · **Signature:** <VALID/none> · **Tier:** <T or "not computed">
**Look at:** <what the receiver needs to know, one line>
**Return:** <what you expect back, and in which state>
```

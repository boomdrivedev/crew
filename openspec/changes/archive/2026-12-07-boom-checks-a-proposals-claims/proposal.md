# Boom checks a proposal's claims

## Why

crew passed a planner's proposal whose unit named, as its source, a Boom decision at a version the user had not accepted. crew checks a decision record a source names, `docs/adr/<number>`, against its kit's main (`unaccepted`, `proposal_records`), but read nothing of Boom, so a claim cited at its version, `<name>@<12 hex>`, went unchecked, against Boom's own `only-an-accepted-version-binds-work@51a7940397b6`: each reader a plan works from takes accepted versions alone. The user said yes to crew checking Boom (card req_b5349638: "yes crew should check boom").

## What Changes

- Before a proposal is written, crew reads every Boom claim named at a version, `<name>@<12 hex>`, in the sources of each bolt the proposal creates and each unit or chore it makes new to a bolt or the queue, the same work whose decision records it reads.
- Each version is asked of Boom through its CLI alone, `boom show <name>@<version> --json`, run in the work's kit checkout on the drive's main-level host, never from Boom's files.
- When Boom does not hold a version accepted, the proposal is refused naming the work, the version and the status Boom gives. When Boom cannot answer, it is refused with Boom's words. Nothing is written and no card is raised.
- A claim named without a version, and work that names no claim, ask Boom nothing.
- The decision-record check stands as it is; where both refuse, the refusal says both.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `plan-proposals`: a new requirement, "A proposal rests only on claims Boom holds accepted".

## Impact

- `plugin/lib/plan.py`: `proposal_work`, the work a proposal makes new, shared by `record_items` unchanged in outcome; `CLAIM_REF`, `claim_refs`, `claim_items`, `boom_held`, `unproven`, `proposal_claims` and `BOOM_SHOW`; `plan_propose` refuses on either check.
- `README.md`, `plugin/skills/crew/SKILL.md`, `plugin/bin/crew` (usage header): a proposal is refused on a claim Boom does not hold accepted (`docs.2`).
- Unchanged: the decision-record check (`record_refs`, `record_items`' outcome, `unaccepted`, `proposal_records`); approval, which reads neither; `board.agent_views` and crew's mod (`code.8`), since nothing the views draw changes; `docs/architecture/` and `docs/adr/` (`docs.7`).

## Touches

```
plugin/lib/plan.py
plugin/bin/crew
README.md
plugin/skills/crew/SKILL.md
tests/py/test_proposals.py
tests/t-journey-plan.sh
```

# A dropped bolt's branch holds no bolt

## Why

In WilldanGroup/switchboard-kit, the bolt `switchboard-deploys-as-four-boards-by-one-deployer` was held from landing as carrying another bolt's work. The other bolt was `stack-reshape`, which the plan had dropped, its branch kept as kept work. crew's kit read, `gather.kit` (crew main 9e8ad5d8, `plugin/lib/gather.py` about line 719), gave `bolt_lines` every `bolt/*` ref, local and GitHub's, a dropped bolt's among them. So a bolt holding the dropped bolt's commits read as carrying another bolt's work, and stayed held for as long as the dropped branch stood, which a drop keeps it.

The design agent ruled: crew reads a bolt line only for a bolt that its plan holds open. A dropped bolt's commits on another bolt are that bolt's own work. The drop still keeps the dropped branch as kept work, and nothing else deletes or ignores it.

## What Changes

- A kit's read is asked with the bolts the plans crew read hold open in it, `open`, and reads a first-parent line only for those. What a bolt carries is read against the open bolts' lines alone, so a dropped bolt's commits on another bolt hold nothing. Two open bolts, one holding the other's work, hold as before.
- A bolt the read finds that the plan does not hold open, a dropped bolt's kept branch among them, is still read as a branch: whether it exists, its head, its changes and its chores. It gets no `carries` and no `head_landing`, since it is no bolt of the plan's.
- A kit read for no plan says of every bolt that crew can't tell which bolts are open, as `carries_error` and as the error of `head_landing`, and never that a bolt carries nothing (`read.1`).
- A kit's answer a command keeps serves a later read of the kit only when it was read for the same open bolts.
- README, the crew skill and `crew`'s usage header say a dropped bolt's kept branch is no bolt's (`docs.2`).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `bolt-teams`: "A bolt carrying another bolt's work is asked no land": another bolt's work is work of a bolt the plan holds open.

## Impact

- `plugin/lib/gather.py`: the request's `open`, echoed in the answer; `NO_PLAN`; `kit` reads lines for the open bolts alone and gives `carries` and `head_landing` only for them.
- `plugin/lib/plan.py`: `open_bolts`, `kits_open` and `open_served`; `survey` takes `plans`, asks each kit with its open bolts and serves a kept answer by `open_served`; `stages_for`, `bolts_view` and `rail_read` pass their plans.
- `plugin/lib/page.py`: the page's survey passes its plan.
- `README.md`, `plugin/skills/crew/SKILL.md`, `plugin/bin/crew` (usage header).
- Unchanged: `gather.carried_bolts`, the carries check; the drop, which keeps the dropped branch; `board.agent_views` and crew's mod (`code.8`), since nothing the views draw changes; `docs/architecture/` and `docs/adr/` (`docs.7`); the unused `plan.bolts_carried` and its `CARRIES` script, which no command calls.

## Touches

```
plugin/lib/gather.py
plugin/lib/plan.py
plugin/lib/page.py
plugin/bin/crew
README.md
plugin/skills/crew/SKILL.md
tests/contract/test_gather.py
tests/py/test_landings.py
tests/py/test_stages.py
tests/py/test_bolt_commands.py
```

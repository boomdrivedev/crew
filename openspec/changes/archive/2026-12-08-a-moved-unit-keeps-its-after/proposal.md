# A moved unit keeps its After

## Why

On 2026-12-08 the user approved boomdrive's proposal 279 (crew v0.72.1, crew-state commit 819fa71). It ran two commands in this order: `unit after a-layout-counts-a-promotion-only-as-each-apply-counts-its-move a-promotion-that-names-no-askers-kind-counts-for-no-move`, and then `unit move` of the layout unit into the started bolt `timber-keeps-each-drives-releases-in-its-store`. crew printed that it set what the layout unit comes after, but `plan.rec` after the approval holds no `After` for it. The move appended launch 3325 for the layout unit beside launch 3323 for the unit it comes after. Nothing held 3325, so both units were in code at once.

The after's write did land. The move's write dropped it: `op_unit_move` dropped every `After` of the moved unit, because `After` holds within one bolt (`plan.1`) and a unit moving out of a bolt leaves its After work behind. A unit moving into the bolt that holds its After work lost it too. The other order fails as well. The move launches the unit in the approval's own commit, and a later `unit after` in the same proposal is refused as a change of `After` of launched work, though no runner has read that launch. So no order of commands gave a queued unit an `After` on its way into a started bolt.

## What Changes

- A unit or chore moved into another bolt keeps each `After` naming work of that bolt, and drops each naming work elsewhere, as before. Moved into a started bolt, it is launched after the launches of its After work, so the runner holds it until that work has landed on the bolt (`plan.13`).
- A change of `After` of work whose launch the same write appended is not refused. That launch is in no runner's hands yet. The write drops it and launches the work again with its `After`, as reach already does for a launch whose `After` no longer matches the plan. The runner never gives a launch dropped before it is claimed. A launch the branch already holds is still refused, naming drop and add.
- README, the crew skill, `crew`'s usage header and the planner's brief say a moved unit keeps its `After` in its new bolt, in either order of a proposal's commands (`docs.2`).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `bolt-teams`: "Launched work keeps its bolt and order" refuses only a launch the branch holds before the write. A new requirement, "A unit moved into a bolt keeps its After there", covers the move.

## Impact

- `plugin/lib/plan.py`: `Write.requested`, which `request` fills; `check_ops` copies it to its scratch write; `op_unit_move` keeps the `After` its new bolt holds; `op_unit_after` passes the write's own requests to the refusal.
- `plugin/lib/runner.py`: `launched_refusal` takes `own`, the numbers of the requests the write appended, and refuses none of them.
- `tests/py/test_cross.py`: the reproducing cases; `launched` gives a write at a tip that holds the start's launches.
- `README.md`, `plugin/skills/crew/SKILL.md`, `plugin/bin/crew` (usage header), `plugin/roles/planner.md`.
- Unchanged: `requests.rec`'s descriptor and the runner's interface, since a drop of an unclaimed launch is one the runner already takes; `runner.reach`; `board.agent_views` and crew's mod (`code.8`), since nothing the views draw changes; `docs/architecture/` and `docs/adr/` (`docs.7`).

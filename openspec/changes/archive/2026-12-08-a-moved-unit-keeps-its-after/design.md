# Design

## Context

`plan.13` has a dependent launched once each unit it comes after has landed on the bolt. A started bolt's work holds to it through the launch: `runner.reach` writes each launch's `After` as the numbers of its After work's launches, and the runner holds the launch until those places have landed on the bolt (bolt-teams "A dependent launches once its After work has landed"). That is the one way crew holds a dependent, and this change adds no other.

Two acts broke it for a unit moved in. `op_unit_move` dropped every `After` of the moved unit. A proposal checks crew's own rules once, on the plan its last command leaves (`plan.3`, `check_ops`), so a queued unit can hold an `After` between two commands, and the move then dropped one its new bolt satisfies. In the other order, `op_unit_after` refused the change through `runner.launched_refusal`, which counted the launch the move had appended a moment before in the same write.

Rules relied on: `plan.1`, `plan.3`, `plan.13`, `state.1`, `code.7`, `read.1`. Area page touched: `plan.md` (`plugin/lib/plan.py`).

## Decisions

### 1. A move keeps the After its new bolt holds

`op_unit_move` keeps each `After` naming work whose `Bolt` is the bolt the unit moves to, and drops the rest. A move to the queue drops every `After`, since a queued unit comes after nothing. Moved into a started bolt, `reach_places` launches the unit through `runner.reach`, which writes its `After` from the kept field. Every other path is unchanged: within the plan as `check` admits it, a unit's `After` names work of its own bolt only, so a move between bolts still drops all of it.

Considered: refusing a move that would drop an `After`. That would break every plain move of a unit with dependencies, which today drops them by design, and the user would have to clear the `After` first.

### 2. A launch the write appended is no place yet

A change of `After` refuses only a launch the branch held before the write. A launch the same write appended, by a move or an add earlier in the same proposal, has reached no runner, since the commit is not pushed. So `op_unit_after` lets the change through, and `reach_places` does what reach already does for a launch whose `After` no longer matches the plan: it drops that launch and launches the work again with its `After`, in the same commit. The runner never gives a launch whose drop it read before claiming it (boomdrivedev/boomdrive `crates/boomdrive-crew/tests/drops.rs`, "A kit's launch dropped before it is claimed"), so no place is made for the first launch.

Considered: taking the unpushed launch out of `requests.rec`, or rewriting its `After` in place, so the commit holds one launch of the unit. Both are a second way to change a launch beside reach's drop and launch again. The request numbers reach works out ahead would no longer match what `request` appends, and a dependent's `After` already naming the removed launch would point at nothing. A launch and its drop in one commit cost one record each, and every reader already reads them as no place.

Only a change of `After` is let through. A move out of the bolt and a split of work the write itself launched stay refused, as before: neither asks for it, and a move out would leave the launch on its old base, which no reach of that bolt drops.

### 3. The write knows its own requests

`Write.requested` lists the number of each request `request` appends in the write. A replay builds a fresh `Write` at the new tip (`state.1`), so the list is always the write's own. `check_ops` copies it to its scratch write, so a proposal's check reads the same requests as its approval. `runner.launched_refusal` takes the numbers as `own` and stays a function of plain facts (`code.7`).

## After deploy

None: the plan write's outcome, the plan's `After` and the launches in `requests.rec`, is proved in the logic tier, and nothing waits on a live host.

## Task notes

**1.1** `plugin/lib/plan.py`: `Write.__init__` sets `requested`, `request` appends to it, `check_ops` copies it; `op_unit_move` keeps the `After` naming work of `to`; `op_unit_after` passes `w.requested` to `runner.launched_refusal`. `plugin/lib/runner.py`: `launched_refusal(requests, work, how, own=())`. `tests/py/test_cross.py`: `TestAMovedUnitKeepsItsAfter`, after then move, move then after, and a move from another bolt; `launched` returns a write at a tip holding the start's launches, so `TestReach`'s refusals read launches the branch holds.

**1.2** README's paragraph on plan writes reaching places, the crew skill's, `crew`'s usage header beside `bolt start`, and the planner's brief under *Plan writes reach its places by their approval*.

**1.3** The bolt-teams delta, applied by the archive.

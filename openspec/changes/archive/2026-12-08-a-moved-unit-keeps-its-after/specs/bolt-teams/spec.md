## MODIFIED Requirements

### Requirement: Launched work keeps its bolt and order
A move out of a started bolt, a split, or a change of `After` on work whose launch the branch holds SHALL be refused, naming its place and drop then add as the way on, since a place's base and order are fixed at its launch. A change of `After` on work whose launch the same write appended SHALL drop that launch and launch the work again with its `After`, in that write, since no runner has read it.

#### Scenario: A move of launched work
- **WHEN** a proposal moves `a`, launched on started `x`, to bolt `y`
- **THEN** the proposal is refused naming `a`'s place and that it is dropped and added again

#### Scenario: A change of After of launched work
- **WHEN** a proposal puts `b`, launched on started `x`, after `a` and `c`
- **THEN** the proposal is refused naming `b`'s place and that it is dropped and added again

#### Scenario: A change of After of work the same proposal launched
- **WHEN** a proposal moves queued `b` into started `x`, then puts `b` after `a`, launched on `x`
- **THEN** the approval's commit appends `b`'s launch, its drop, and a launch of `b` naming `a`'s as its After

## ADDED Requirements

### Requirement: A unit moved into a bolt keeps its After there
A unit or chore moved into another bolt SHALL keep each `After` naming work of that bolt and drop each naming work elsewhere. Moved into a started bolt, it SHALL be launched naming the launches of its After work, so the runner holds it until that work has landed on the bolt, whichever order a proposal names its after and its move in.

#### Scenario: Put after, then moved in
- **WHEN** the user approves a proposal that puts queued `b` after `a`, launched on started `x`, and then moves `b` into `x`
- **THEN** `plan.rec` holds `b` after `a`, and `b`'s launch names `a`'s as its After, so `b` reads waiting on `a`

#### Scenario: Moved in, then put after
- **WHEN** the user approves a proposal that moves queued `b` into started `x`, and then puts `b` after `a`, launched on `x`
- **THEN** `plan.rec` holds `b` after `a`, and `b`'s standing launch names `a`'s as its After, so `b` reads waiting on `a`

#### Scenario: Moved away from its After work
- **WHEN** `b`, after `c` in bolt `y`, is moved into started `x`
- **THEN** `b` comes after nothing, and its launch names no After

## ADDED Requirements

### Requirement: The planner's band draws each cancel card's work
The planner's band SHALL draw, after the open proposals, a line for each work marked `Cancel`, with its bolt, its kind and name, the proposal that dropped it, and that it waits on the user's word to cancel its place or keep it, with its card's marker in the gutter. The board's `bolt_plan` SHALL carry them as `cancels`.

#### Scenario: A unit waiting on its cancel card
- **WHEN** unit `a` of bolt `x` is marked `Cancel: proposal/4` and its card `cancel/a` is open
- **THEN** `wldn-planner`'s band has a line naming `x`, `unit a`, "proposal 4 drops it" and "waits on your word: cancel its place, or keep it", its card's marker in its gutter

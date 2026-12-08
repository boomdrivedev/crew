# Tasks

Each check is a moon task run through `tests/suite`: `logic` is the `tests` project's logic tier, and `t-journey-cross`, `t-journey-plan`, `t-briefs`, `t-docs` and `t-specs` are its end-to-end tests. Submit nothing: Flume submits the place once its last stage delivers.

## 1. A moved unit keeps its After

- [x] 1.1 A unit moved into a bolt keeps each `After` naming work of that bolt, and a change of `After` of work whose launch the same write appended launches it again with its `After`, so a unit moved into a started bolt is held for its After work whichever order a proposal names the two in (design Decisions 1 to 3; Task notes 1.1). Verify `tests/suite logic t-journey-cross t-journey-plan` ends with "0 failed".
- [x] 1.2 README, the crew skill, `crew`'s usage header and the planner's brief say a moved unit keeps its `After` in its new bolt, in either order of a proposal's commands (`docs.2`; Task notes 1.2). Verify `tests/suite t-briefs t-docs` ends with "0 failed".
- [x] 1.3 The bolt-teams spec, with this change's delta applied by its archive, holds to `openspec validate --specs --strict` (Task notes 1.3). Verify `tests/suite t-specs` ends with "0 failed".

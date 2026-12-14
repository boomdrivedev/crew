# Tasks

Each check is a moon task run through `tests/suite`: `logic` is the `tests` project's logic tier, and `t-journey-plan`, `t-briefs`, `t-docs` and `t-specs` are its end-to-end tests. Submit nothing: Flume submits the place once its last stage delivers.

## 1. The amendment reaches its place

- [x] 1.1 `runner.retried_stage` gives the stage that runs, else the kind's first that Flume's status lists, and none where the runner carried no status crew can read (design Decision 1; Task notes 1.1). Verify `tests/suite logic` ends with "0 failed".
- [x] 1.2 An approved amendment of a launched unit asks a retry of the stage `runner.retried_stage` gives, never `construct` by name (design Decision 1; Task notes 1.2). Verify `tests/suite logic` ends with "0 failed".
- [x] 1.3 An amendment's retry is known by its words alone, whichever stage it names or none, and is asked again with its own stage (design Decision 2; Task notes 1.3). Verify `tests/suite logic` ends with "0 failed".
- [x] 1.4 A proposal's page, the usage and the approval's wiring name the place's own stage (Task notes 1.4). Verify `tests/suite t-journey-plan` ends with "0 failed".
- [x] 1.5 README, the planner's brief and the skill say the place's own stage runs again (Task notes 1.5). Verify `tests/suite t-briefs t-docs` ends with "0 failed".
- [x] 1.6 The bolt-teams, bolt-plan and plan-proposals specs, with this change's deltas applied by its archive, hold to `openspec validate --specs --strict` (Task notes 1.6). Verify `tests/suite t-specs` ends with "0 failed".

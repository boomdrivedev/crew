# Tasks

Each check is a moon task run through `tests/suite`: `logic` is the `tests` project's logic tier, and `t-briefs` and `t-specs` are its end-to-end tests that read the briefs and `openspec/specs/`. Submit nothing: Flume submits the place once its last stage delivers.

## 1. The amendment reaches its place

- [x] 1.1 `runner.amendment_retries_due` asks again an amendment's newest retry that the runner answered refused for the place's live agent alone, once Flume's status of the place, carried after the refusal, reads it live with no stage running, once for each refusal; `plan.again_words` builds its words from `runner.AMENDED` (design Decisions 1 and 2; Task notes 1.1). Verify `tests/suite logic` ends with "0 failed".
- [x] 1.2 The rail's read on the main level's host asks the retries due by one plan write in the planner's name, judged again at its tip, each a `unit.retry` entry naming its request, and its text names them (design Decision 3; Task notes 1.2). Verify `tests/suite logic` ends with "0 failed".
- [x] 1.3 The planner's brief and README say crew asks the refused retry again itself (Task notes 1.3). Verify `tests/suite t-briefs` ends with "0 failed".
- [x] 1.4 The bolt-teams and run-record specs, with this change's deltas applied by its archive, hold to `openspec validate --specs --strict` (Task notes 1.4). Verify `tests/suite t-specs` ends with "0 failed".

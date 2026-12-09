# Tasks

Each check is a moon task run through `tests/suite`. `logic` is the `tests` project's logic tier. `t-journey-review`, `t-hold`, `t-journey-main`, `t-docs`, `t-help` and `t-specs` are its end-to-end tests. Submit nothing: Flume submits the place once its last stage delivers.

## 1. A reviewer's written summary moves its batch on

- [x] 1.1 `crew review` and `crew review --wait` decide what to do with the last batch from the same facts. `--wait` records a summary written after a refused start, and raises its card. It waits on a refused start the reviewer took after all. `crew review` starts no batch over a summary not yet recorded (design Decision 1; Task notes 1.1). Verify `tests/suite logic t-journey-review` ends with "0 failed".
- [x] 1.2 A stop presses nothing into an agent that its `/exit` set to work. A first sending taken late is never sent again. The stub herdr submits `/exit` with what the input holds (design Decisions 2 to 4; Task notes 1.2). Verify `tests/suite logic t-journey-review t-hold t-journey-main` ends with "0 failed".
- [x] 1.3 README, the crew skill and `crew`'s usage header say so (`docs.2`; Task notes 1.3). Verify `tests/suite t-docs t-help` ends with "0 failed".
- [x] 1.4 The review-batches spec, with this change's delta applied by its archive, holds to `openspec validate --specs --strict` (Task notes 1.4). Verify `tests/suite t-specs` ends with "0 failed".

# Tasks

Each check runs as written from the worktree's root. `logic` and `contract` are the `tests` project's tiers, `t-specs` its end-to-end test. Submit nothing: Flume submits the place once its last stage delivers.

## 1. A card's key never asks under a spent revision

- [x] 1.1 Each card's post records the revision of its key it asked, and a key's next revision is past every revision the run record shows spent (design, Decision 1; Task notes 1.1): verify `tests/suite logic contract` ends with "0 failed".
- [x] 1.2 A key with no post in the days a card's reader keeps is read from the host's whole record before its first ask, and a given back moves past every revision crew knows spent in one step (design, Decisions 2 and 3; Task notes 1.2): verify `tests/suite logic` ends with "0 failed".
- [x] 1.3 The rail-cards and run-record specs, with this change's deltas applied by its archive, hold to `openspec validate --specs --strict` (Task notes 1.3): verify `tests/suite t-specs` ends with "0 failed".

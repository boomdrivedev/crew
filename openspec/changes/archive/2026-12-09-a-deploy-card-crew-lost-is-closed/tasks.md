# Tasks

Each check is a moon task run through `tests/suite`. `logic` is the `tests` project's logic tier. `t-cards`, `t-docs`, `t-help` and `t-specs` are its end-to-end tests. Submit nothing: Flume submits the place once its last stage delivers.

## 1. A deploy card crew lost is closed

- [x] 1.1 A close Pending You refuses for a question in the card's thread is sent again once crew has replied in the thread in words that ask nothing, and never replied to twice (design Decision 1; Task notes 1.1). Verify `tests/suite logic` ends with "0 failed".
- [x] 1.2 The rail's sweep closes, by its own id, each card of crew's own posted here that a newer card of its owner's took the place of, saying what moved past it (design Decision 2; Task notes 1.2). Verify `tests/suite logic` ends with "0 failed".
- [x] 1.3 The card hook lets an owner's close pass for a card crew no longer holds as its key's card, and refuses its change (design Decision 3; Task notes 1.3). Verify `tests/suite logic t-cards` ends with "0 failed".
- [x] 1.4 README, the crew skill and `crew`'s usage header say so (`docs.2`; Task notes 1.4). Verify `tests/suite t-docs t-help` ends with "0 failed".
- [x] 1.5 The rail-cards spec, with this change's delta applied by its archive, holds to `openspec validate --specs --strict` (Task notes 1.5). Verify `tests/suite t-specs` ends with "0 failed".

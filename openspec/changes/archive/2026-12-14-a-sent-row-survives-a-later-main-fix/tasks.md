# Tasks

Each check is a moon task: `logic` is the `tests` project's logic tier, run through `tests/suite logic`, and `t-specs` its end-to-end test of the specs. crew's plugin gets checks of its own in bolt `crews-plugin-is-checked-and-released`; until then, these are run by hand through `sluice exec main`. Submit nothing: Flume submits the place once its last stage delivers.

## 1. A sent fix of main stands on the read

- [x] 1.1 `fixes_now` reads each fix of main by the runner's report and the drive's requests, gone only once landed or dropped, and `ticked_gone` judges a fix by it alone (design Decision 1). Verify `tests/suite logic` ends with "0 failed": `TestASentFixOfMainStands` in `tests/py/test_card_commands.py`.
- [x] 1.2 `crew card read land/<kit>` names a sent fix of main's land and request, and says a dropped fix is no fix to land (design Decisions 1 and 3). Verify `tests/suite logic` ends with "0 failed": `TestASentFixOfMainStands`.
- [x] 1.3 The read of an earlier send names a fix of main it still lands at its place's head, and names one whose head crew can't read (design Decision 2). Verify `tests/suite logic` ends with "0 failed": `TestASentFixOfMainStands`.
- [x] 1.4 A send made after a later fix of the kit's main was launched posts one land of the sent fix, and keeps its row (main-level delta). Verify `tests/suite logic` ends with "0 failed": `TestAFixOfMainLeavesItsCardOnlyOnMain` in `tests/py/test_landings.py`.
- [x] 1.5 The rail-cards and main-level specs, with this change's deltas applied by its archive, hold to `openspec validate --specs --strict`. Verify `tests/suite t-specs` ends with "0 failed".

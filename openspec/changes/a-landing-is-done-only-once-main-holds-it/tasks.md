# Tasks

Submit nothing, and never run `wt submit --help`.

## 1. A landing Flume reports is landed only once GitHub's main holds it

- [x] 1.1 `runner.landed_held` reads a landing the runner reports landed as unknown, naming the commit and why, unless git answers that GitHub's main holds Flume's commit. `plan.forge_holds` asks crew's cache of the kit's repository for it (design Decision 1; `tests/py/test_runner.py` `TestLandedHeld`, `tests/py/test_landing.py` `TestForgeHolds`). Verify `tests/suite logic` ends with "0 failed".
- [x] 1.2 `Stages.landing`, `landing_read` and `started_land` take a landing the runner reports landed only through `landing_held`, so nothing records or closes it, and `crew bolt land` refuses, while main lacks its commit (design Decision 1; `TestTheFirstReadActs` and `TestCrewBoltLandOfAStartedBolt` in `tests/py/test_landing.py`). Verify `tests/suite logic` ends with "0 failed".
- [x] 1.3 A bolt whose land the merge queue refused at submit is recorded stopped in Flume's words, stays in the plan, and its row comes back on its kit's card with its box (bolt-teams "A land the merge queue refused at submit"; `tests/py/flume-0.17.0/bolt-submission-refused.json`; `TestTheFirstReadActs` and `TestLandingOf` in `tests/py/test_runner.py`). Verify `tests/suite logic` ends with "0 failed".

## 2. A fix of main stays on its kit's card until GitHub's main holds it

- [x] 2.1 `runner.main_fixes_waiting` carries each fix whose land crew posted, with its landing, until the runner reports it dropped, one crew can't read among them (design Decision 2; `tests/py/test_landings.py` `TestAFixOfMainLeavesItsCardOnlyOnMain`). Verify `tests/suite logic` ends with "0 failed".
- [x] 2.2 `plan.fix_rows` gives a stopped fix its row with its box and stop, holds a refused one in Flume's words, names one in flight, and reads one Flume reports landed against main, only for the fixes the card carries. `landings_raised` keeps a stopped fix's spent send from hiding its row (design Decisions 2 to 4; `TestAFixOfMainLeavesItsCardOnlyOnMain`, `tests/py/flume-0.17.0/main-fix-submission-refused.json`). Verify `tests/suite logic` ends with "0 failed".
- [x] 2.3 The close, the card and the rail's line say a fix's stop and hold in its own words (design Decision 5; `TestAFixOfMainLeavesItsCardOnlyOnMain`). Verify `tests/suite logic` ends with "0 failed".
- [x] 2.4 The rail's line of a fix carries `stopped`, and `landings_unoffered` counts a stopped fix's send as spent, so the rail's read raises its kit's card after the stop (design Decision 4; `TestAFixOfMainLeavesItsCardOnlyOnMain`). Verify `tests/suite logic` ends with "0 failed".
- [x] 2.5 main-level ops's brief and README say when a fix of main's row leaves and what a stopped land does, the brief's words pinned (`tests/t-briefs.sh`). Verify `tests/suite t-briefs t-docs` ends with "0 failed".

## 3. The change as a whole

- [ ] 3.1 The tests the change affects pass. Verify `tests/suite --affected` ends with "0 failed".

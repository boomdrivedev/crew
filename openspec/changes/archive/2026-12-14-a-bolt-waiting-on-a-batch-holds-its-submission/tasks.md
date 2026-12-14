# Tasks

## 1. A refused land holds back no hold of a waiting bolt

- [x] 1.1 `runner.hold_due` posts the hold due of a bolt's base place after the merge queue refused its land, as after a stop, so a bolt whose change waits on an unanswered batch is held under the batch's words and its hold ends at the user's answer (design, Decision 1; Task notes 1.1). Verify `devenv shell -- moon run tests:test-files -- tests/py/test_waiting_holds.py` ends with "passed".

## 2. crew answer of a bolt's base place is refused while a batch of its work waits

- [x] 2.1 `crew answer bolt/<bolt>` is refused, appending nothing, while a review batch holding a change of the bolt's units waits on the user's answer, naming each batch and how the user answers it, and is read by its place's stage once none waits (design, Decision 2; Task notes 2.1). Verify `devenv shell -- moon run tests:test-files -- tests/py/test_cross.py` ends with "passed".

## 3. README and the skill say how a bolt's place is retried

- [x] 3.1 README says a bolt's place is retried only through crew, that a direct `flume retry` of it skips the batch's guard, that a refused land holds back no hold, and that `crew answer` of a bolt's base place is refused while a batch of its work waits, and the skill's row for `crew answer` says the same refusal (design, Decision 3; Task notes 3.1). Verify `tests/suite docs` ends with "0 failed".

## 4. The tiers the change affects

- [x] 4.1 The logic tier passes with the change. Verify `tests/suite logic` ends with "0 failed".

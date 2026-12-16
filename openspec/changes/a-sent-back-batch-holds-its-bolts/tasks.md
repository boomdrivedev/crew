# Tasks

## 1. Which batches' notes wait on the planner

- [x] 1.1 A batch read with notes, by its card's close or crew's own, waits on the planner's answer, holding each unit whose latest change it holds, until `stage.answer` on `batch/<n>` after it, and a read with no notes, a pane answer, a close outside crew and a settled batch hold nothing (design, Decision 1; Task notes 1.1). Verify `devenv shell -- moon run tests:test-files -- tests/py/test_batch_notes.py` ends with "passed".

## 2. The hold is the landing's facts

- [x] 2.1 A bolt with a unit held by a batch's notes is no row of its kit's landings card, so no land of it is posted on proof or on a send, and its land line and `land_facts` say `batch <n>'s notes wait on the planner's answer`; once the planner answers, its land on proof is due, and a batch read with no notes lands on proof at once (design, Decision 3; Task notes 2.1). Verify `devenv shell -- moon run tests:test-files -- tests/py/test_batch_notes.py` ends with "passed".

## 3. The planner's answer

- [x] 3.1 `crew answer batch/<n> "<words>"` records one `stage.answer` on `batch/<n>` with `Batch` and the words' length, the planner's or the user's, refused naming why for a batch whose notes wait on no answer; `crew answer bolt/<bolt>` is refused while its batch's notes wait; `crew card read` says the hold and the command once it records a read with notes (design, Decisions 2, 4 and 5; Task notes 3.1). Verify `devenv shell -- moon run tests:test-files -- tests/py/test_batch_notes.py tests/py/test_cards.py tests/py/test_card_commands.py` ends with "passed".

## 4. crew bolts and the planner's band say why

- [x] 4.1 `crew bolts` prints `landing: held: batch <n>'s notes wait on the planner's answer` under a held bolt, and the planner's band names each such batch, the bolts it holds and `crew answer batch/<n>` (design, Decision 5; Task notes 4.1). Verify `devenv shell -- moon run tests:test-files -- tests/py/test_batch_notes.py tests/py/test_board.py` ends with "passed".

## 5. The brief and the docs

- [x] 5.1 The planner's brief says a batch read with notes holds its bolts until it answers them, and when to run `crew answer batch/<n>`; README, the skill and the usage say the hold and the command (design, Decision 2; Task notes 5.1). Verify `tests/suite t-briefs t-docs` ends with "0 failed".

## 6. The tiers the change affects

- [x] 6.1 The logic tier passes with the change. Verify `tests/suite logic` ends with "0 failed".

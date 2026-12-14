# Tasks

Each check is a moon task of the `tests` project, run through `tests/suite`: `logic` is `tests:logic`. Submit nothing: Flume submits the place once its last stage delivers.

## 1. The decisions

- [x] 1.1 runner.py: the `message` act in `REQUESTS`, `ACTS` and `request_refusal`, of a unit's launch alone; `amending` answers again only where no place can stand, message while a launch stands, refused where crew can't tell or the work is over; `amendment_words`; `cancelling` and `cancel_held_said`; the amendment retry's machinery removed (design Decisions 2, 3, 5, 6 and 7). Passes `tests/py/test_live_place.py` (`tests/suite logic`).
- [x] 1.2 plan.py: an amendment with words as they were changes nothing; one of a unit whose launch stands records `Was` and `Amended` and appends one `message`; `Unit` allows `Was` and `Cancel` (design Decisions 1, 2 and 4). Passes `tests/py/test_live_place.py` and `tests/py/test_amend.py`.
- [x] 1.3 plan.py: a proposal's drop of work whose launch may stand marks it `Cancel` and holds its entry; the user's own drop drops at once (design Decision 6). Passes `tests/py/test_live_place.py` and `tests/py/test_branch_stands.py`.
- [x] 1.4 plan.py and cards.py: the cancel card's row (`cancel_rows`, group `cancels`), its card (`cards.cancel_card`), its raise (`raise_cancel`), the carry of its answer (`cancel_answers`, `cancels_due`, `cancels_change`, `sweep_cancels`, `cancels_said`), its close (`row_gone`) (design Decision 6). Passes `tests/py/test_live_place.py` and `tests/py/test_rail.py`.
- [x] 1.5 board.py: `bolt_plan`'s `cancels` and the planner's band's line for each (`code.8`). Passes `tests/py/test_board.py`.

## 2. The rules, the docs and the tests the change affects

- [x] 2.1 `plan.6` and `plan.15` amended to the decision; README, the planner's brief. Verify `tests/suite t-briefs t-docs` ends with "0 failed".
- [x] 2.2 The logic tier and the end-to-end tests that cover amendments and proposals. Verify `tests/suite logic t-journey-plan` ends with "0 failed".

# Design

## Context

See proposal.md, Why. A kit's landings card's raise (`plan.landings_raised`) reads which bolts the user left (`left_marks`, `left_now`), records the set as `landing.left` when it changes, and asks `lands_by` how each row lands: on proof, on a send, or once a hold lifts. `lands_by` reads a left bolt as landing on a send alone. `left_now` and `left_of` kept a bolt left only `at_head` of the head its leave was recorded at, so a landing fix's take of main ended the leave and the next raise posted a land on proof.

Within the family: Rollway records a bolt's promotion policy, `auto` or `manual`, and a manual bolt lands only at the head a signed approval names; no event sets a manual bolt back to `auto` (`a-bolts-landing-policy-is-auto-or-manual-and-its-approval-is-signed@0d07577fe5e1`); sluice lands a manual bolt only once an approval names its head (`a-landing-is-never-a-persons-act@8915e4e81ed3`); an approval lets through only the artifact it names, and a later one waits for an approval of its own (`an-approval-lets-through-only-the-artifact-it-names@65f106971a42`). crew's drives still land through crew's landings card, so crew holds the same rule for its left bolts: the leave is crew's `manual`, the user's send of the row at a head is the approval of that head. Rollway's signed approval replaces it when a drive moves to Rollway (`a-drives-new-bolts-start-from-one-planner@837d407d84b5`); nothing of sluice's or Flume's changes here.

Rules this design relies on: `state.3` and `roles.2` (a bolt lands on proof or on the user's word, never on an agent's), `plan.16` as record 0067 amends it (a bolt marked ahead of time waits for the send), `plan.1` (a write re-checks its preconditions at the tip), `read.1` (a head crew can't read keeps the leave as recorded), `code.7` (each decision a function of facts), `code.8` (the views: no field the board or the mod draws changes), `docs.2` (README, the skill and the usage together) and `tests.4` (the fix proved in the logic tier). Claims this change cites: the three above, and `a-code-comment-says-its-point-or-names-a-claim@78105795d12c`.

## Goals / Non-Goals

**Goals:**

- A left bolt stays left whatever moves its head, until it lands, and no land of it is posted on proof.
- A left bolt lands only on the user's send at the head that send named, read when crew carries the land.
- The rail, `crew bolts` and the landings card say so.

**Non-Goals:**

- A way to set a left bolt back to landing on proof. The ruling has none for a manual bolt; the user's send of its row lands it.
- A bolt marked to stay. It keeps its own rule: a send stands for its own work across a take of main (record 0031 as amended 2026-10-24).
- Rollway's signed approval, which is Rollway's and sluice's.

## Decisions

### Decision 1: A leave is keyed to the bolt, and only its landing ends it

`left_now` gives every row the card or the record leaves, at its head now, whatever head the leave was recorded at, and a tick on the answered card lifts no leave. The raise keeps the recorded leave of each bolt of the kit the plan still holds that is no row now, its host unread or its work not proven, so a leave survives a fix that makes the bolt unproven for a while. A bolt that lands leaves the plan and the raise's next set. `left_of`, which the rail, `crew bolts` and `crew _reported` read from the record alone, gives the bolt at its head now, or at the leave's head where its head can't be read.

Both ways the user leaves a bolt are one leave: a stop `crew bolt leave` records in ops's pane, and a row cleared on a send, which the raise records in `landing.left`. `left_now` already read them as one, the rail says "left by you" of both, and a cleared row fell into the same lapse: once its head moved, it landed on proof.

Alternative: keep the leave per head and record it again at each move. Not taken: a move between two reads is a window in which the bolt reads not left, the window the signal fell in.

Alternative: hold only `crew bolt leave`'s stop across head moves, as the brief names it. Not taken: a row the user cleared on a send would still land on proof once a fix moved it. That is the same fault, and the person's word is no different.

### Decision 2: A left bolt's send stands at the head it named alone

`left_work` marks each left bolt's own work (`bolt_work`'s) `left`, and `send_stands` (`runner.send_stood`) reads a marked send as standing only where the heads are one. The raise, `landings_step`, `rows_unsent`, `runner.lands_due` and `crew card read land/<kit>` (`landings_earlier`) all judge the send through it, so none posts or names a land of a left bolt at a head its send did not name. `work_said` adds, for a marked bolt, that a send lands it only at the head it names, and that its own work was unchanged where it was, so the card that follows says what changed.

The raise also splits the left set: `left`, every leave, which `lands_by` and the record read; and `unsent`, the left bolts no send names at their head now, which the card shows unticked, `landing_rows` keeps boxed when they would take main first, and `main_told` says. A left bolt the user ticked at its head now takes main first as any ticked bolt, and is asked for again once a fix moves it.

Alternative: lift the leave on the tick and key the send to its head. Not taken: a tick followed by a landing fix's move would read the bolt not left at the new head, and it would land on proof.

### Decision 3: The plan write re-checks the leave at the tip

`lands_change` with `proof` reads `left_marks` of the run record at the tip (`w.entries()`) and posts no land on proof of a bolt any leave names, at whatever head (`plan.1`). A leave recorded between the raise's read and its write holds the land.

### Decision 4: Each reader says the bolt waits for the user's send at its head now

`left_line` gives the words: `left by you: lands only on your send of land/<kit> at <head7>, its head now`. The rail's land line uses it for a left bolt that can land, a stay mark or not, and leaves out "crew asks the runner once none is" after a place live on its branch; its line takes main first, not "takes main first once ticked", once a send names its head now (`card_stand` holds), and `card_stand` holds a left bolt only at the head its send named. `crew bolts` gives each bolt `left` and prints `landing: <left_line>` under its head line. The landings card marks a left row `left by you: lands only on your send, at <head7>`, says in its summary that the left rows land only on the user's send at the head shown, and a left row that would take main first says that, ticked, it takes main in first, then is asked again. The views file keeps its shape (`code.8`).

## Risks / Trade-offs

- A bolt the user left and forgot waits on their send for good; its row stays on the landings card, unticked, saying so.
- A ticked left bolt in conflict with main is asked twice: once to tick it, once at the head its take-main fix leaves it at. That is the ruling's cost: each head is approved on its own.
- A leave recorded before this release, on a bolt whose head moved since, is read left again from the release on, as the person meant it.

## After deploy

None: each behaviour is proved by the logic tier and the brief's and docs' end-to-end tests, and no step outside the code is needed.

## Task notes

**1.1** `plugin/lib/plan.py`: `left_now`, `left_of`, `landings_raised`'s kept leaves. Cases in `tests/py/test_landings.py` `TestWhichBoltsAreLeft` (`test_a_tick_on_the_card_held_ends_no_leave`, `test_a_moved_head_ends_no_leave`), `test_a_bolt_left_whose_head_moved_stays_left_at_its_new_head_and_recorded_so`, `test_a_left_bolt_that_is_no_row_now_keeps_its_leave`, `test_a_tick_on_a_send_ends_no_leave`.

**2.1** `left_work`, `send_stands`, `runner.send_stood`, `work_said`, `unsent` in `landings_raised`, `landings_earlier`. Cases in `tests/py/test_landings.py` `TestALeftBoltLandsOnlyAtTheHeadASendNamed`: a left bolt whose head a fix moved is posted no land on proof; a send naming its head now lands it; a send naming an earlier head does not, the card asking again saying what changed; a bolt not left lands on a send that stands for its work as before.

**3.1** `lands_change`. Case `TestALeftBoltLandsOnlyAtTheHeadASendNamed.test_the_write_at_the_tip_posts_no_land_on_proof_of_a_left_bolt`.

**4.1** `left_line`, `card_stand`'s `left`, the rail's land line, `bolts_data`'s `left` and `bolts_text`'s line, `cards.py`'s left row words. Cases: `tests/py/test_rail.py` `test_a_left_bolt_says_it_waits_for_the_users_send_at_its_head_now_whatever_moved_it` and `test_a_left_bolt_forecast_to_conflict_with_main_takes_main_first_once_ticked_and_is_left_out_of_the_tell`; `tests/py/test_landings.py` `test_a_card_reads_a_send_for_an_earlier_head_of_a_left_bolt_as_holding_it_no_more`; `tests/py/test_bolt_submissions.py` `test_crew_bolts_says_a_left_bolt_lands_only_on_the_users_send_at_its_head_now`; `tests/py/test_cards.py` `TestLandings`.

**5.1** `plugin/roles/main-ops.md`'s paragraph on a bolt the user left; README's landings card paragraph; the skill's `crew bolt leave` row; `plugin/bin/crew`'s usage for `crew bolt leave`.

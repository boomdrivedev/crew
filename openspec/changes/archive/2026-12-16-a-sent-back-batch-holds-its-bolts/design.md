# Design

## Context

See proposal.md, Why. deneb's run record of boomdrive/main holds the sequence:

| At (UTC) | Act | What |
|---|---|---|
| 2026-12-16 14:22:27 | `card.close` of `batch/257` | the planner's `crew card read`, `Outcome: Read; 1 note for its unit`, `Answer: answered with a note` |
| 14:24:57 | land on proof | headwater #33 landed |
| 14:24:59 | `plan.propose` | the planner's proposal to drop the three bolts |
| 14:25:04 | land on proof | eddy #4 landed |
| 14:27:05 | land on proof | flume #154 landed |

A bolt lands on proof once it reads proven and every unit's latest change has been in a batch the user answered (`plan.16` as record 0067 amends it, `briefs.12`). The rail's raise posts a land of each row its kit's landings card holds (`runner.lands_due`), and a bolt is a row only once `land_facts` reads it proven and `landing_facts` finds no unit's latest change due a batch or in one `awaiting_answer` says the user has not answered. `awaiting_answer` reads a batch answered once any card key of it is closed (`batch_closed`), so a close with notes freed the bolts at the planner's read, before the planner could act on the notes.

Within the family: Boom holds a version the person sent back with notes until the elaboration that made it answers them (`a-note-on-a-narrative-reopens-the-elaboration-that-made-it`, `a-send-back-names-each-note-that-its-reject-leaves-open`), and boomdrive-cloud's bolt waits on no review (`a-bolts-close-waits-on-no-review`). crew's review batches are crew's alone: no other tool reads them or lands on them, so this change is crew's and no other tool changes. No accepted claim in Boom says a read with notes frees a bolt (`boom search` for batch, note, read and lands on proof in crew's claims, read 2026-12-16), so no claim needs a new version; crew's statement is not in boomdrivedev/blueprints, which holds no `design/crew/`.

Rules this design relies on: `briefs.12` (a bolt is offered for landing only once each change has been in an answered batch; the planner hands the notes on), `state.3` and `roles.2` (a bolt lands only on the user's word or on proof), `read.1` (a fact crew can't read holds rather than frees), `record.3` (the answer's words are not recorded), `code.7` (each decision a function of facts), `code.8` (the planner's band follows the model), `docs.2` (README, the skill and the usage together) and `tests.4` (the fix proved in the logic tier). Pages of `docs/architecture/` whose areas this change touches: `plan.md` (`plugin/lib/plan.py`), `briefs.md` (`plugin/roles/planner.md`, the skill), `tests.md` (`tests/`) and `docs.md` (README, `openspec/`). `briefs.12`'s text gains the planner's answer by the design agent's hand (`docs.7`), not in this change.

## Goals / Non-Goals

**Goals:**

- A batch read with notes holds every bolt one of its changes is in from landing, on proof or on a send, until the planner records its answer.
- A batch read with no notes, by a tap or an approved session, lands its bolts on proof as now.
- The planner, the rail and `crew bolts` say why such a bolt waits.

**Non-Goals:**

- Holding a batch answered in a pane. The pane answer is the user's words, recorded by the planner or the operator itself, and crew can't tell notes from "fine" in them; the brief already has the planner act on them at once. This departs from the ruling's letter for that one path, and is left to the design agent.
- Telling which unit a note speaks of. The planner reads that; crew holds the whole batch.
- A hold of the bolt's base place in Flume under the planner's words. The bolt is no row, so crew posts no land; `crew answer bolt/<bolt>` is refused (Decision 4).

## Decisions

### Decision 1: A read with notes is read from the close's Outcome

The planner's read closes the card, or records crew's own close of the batch, with `read_outcome`'s words: "Read; no notes", "Read; N notes for their units", or "Read; its notes for their units" where crew can't count them. `read_with_notes` is any read but "Read; no notes"; an older crew's "Read; 2 notes sent to their teams" counts too. A close refused or lost reads nothing, as `batch_closed` has it; "closed outside crew" and a pane's "Answered in …" give no notes.

`notes_waiting(entries)` walks the run record in order: a close with notes of any card key of batch `n` opens its wait, and the planner's answer of `n` (Decision 2) after it ends it, so a card posted again and read with notes once more holds again. A batch that waits on nothing (`batch_settled`: each unit landed, dropped or held by a later batch) waits on no answer. `awaiting_notes(entries, crossed)` gives each unit whose latest change such a batch holds, as `awaiting_answer` reads latest changes, so a unit whose newer change is in a later batch is held by that batch alone.

Alternative: read the card's `Answer` ("answered with a note"). Not taken: a reading's annotations reach the Outcome and not the Answer, and crew's own close has no Answer.

### Decision 2: The planner's answer is `crew answer batch/<n>`, recorded as `stage.answer`

crew already has the act by which the planner answers what waits on it: `crew answer <work> "<words>"`, recorded as `stage.answer`. Naming a batch, `batch/<n>`, it records one `stage.answer` on `batch/<n>` with `Batch: <n>` and the words' length, none of the words (`record.3`), and changes no plan and asks no runner. It is the planner's or the user's (`may_request` already lets the design agent and ops run `crew answer`, so the batch path refuses them, naming the planner), and refused for a batch whose notes wait on no answer, saying which: no such batch, it waits on nothing, its notes were answered already, it was answered in a pane, it waits on the user, or it was read with no notes.

Alternative: a plan change approved for the batch's units as the answer. Not taken: a note may need no plan change, or ask new work in another bolt; the bolts of a batch no note speaks of would wait forever; and a drop the user approves already ends the hold of what it drops (`batch_settled`, Decision 1). A new act name was not taken either: `stage.answer` on `batch/<n>` is told from a place's answer by its object, and no reader of the run record reads `stage.answer` but this one.

### Decision 3: The hold is the landing's facts

`landing_facts` and `batch_waits` take `noted`, `awaiting_notes`'s map, beside `unanswered`. A bolt with a unit in it is no row of its kit's landings card, so the raise posts no land on proof and no land on a standing send (`runner.lands_due` reads rows alone), and `land_facts` says why in `notes_said`'s words: "batch 257's notes wait on the planner's answer". The rail's read keeps `noted` beside `unanswered` in what it holds of a drive (`record_reading`), and a bolt's land line says the same words after any batch the user has not answered. Its wait on the user stays `none` (`user_wait`), since it waits on the planner.

### Decision 4: crew answer of a bolt's base place is refused while its batch's notes wait

`answer_place` refuses `bolt/<bolt>` while a batch holding a change of the bolt's units waits on the planner's answer (`notes_holding`, read from the batches as made, as `batches_waiting` reads the user's), naming the batch and `crew answer batch/<n>` (`notes_retry_refusal`), so no retry of its submission lands it meanwhile.

### Decision 5: Each reader says why

`crew card read batch/<n>`, once it records a read with notes, prints that the notes hold the landing of every bolt the batch's changes are in until the planner answers them, and the command (`notes_held_said`). `crew bolts` gives each started bolt the batches whose notes hold it (`notes`) and prints `landing: held: <notes_said>` under its head line. The board gives each drive `notes`, `[{batch, bolts}]` (`notes_bolts`), and the planner's band draws a line for each, `batch 257  its notes wait on your answer, holding eddy-bolt  crew answer batch/257 once you have acted on them`. The views file keeps its shape, so the mod draws the line as any (`code.8`).

## Risks / Trade-offs

- One answer lets every bolt of the batch land. Where the planner proposes to drop one bolt of several, it answers only once the user has approved or declined that proposal, so the other bolts wait on the user's word too. The brief says so.
- A batch read with notes before this release, whose bolts have not landed, holds them from the release until the planner answers it.
- A planner that never answers holds the bolts. Its band and `crew bolts` name the batch until it does.

## After deploy

None: each behaviour is proved by the logic tier and the brief's and docs' end-to-end tests, and no step outside the code is needed.

## Task notes

**1.1** `plugin/lib/plan.py`, beside `batch_retry_refusal`: `NOTES_ANSWERED`, `read_with_notes`, `notes_waiting`, `awaiting_notes`, `notes_holding`, `notes_bolts`, `notes_said`. Cases in `tests/py/test_batch_notes.py` `TestWhatWaits`: batch 257 of three units closed "Read; 1 note for its unit" holds all three and the answer lifts it; crew's own close with notes holds; "Read; no notes", a pane answer and a close outside crew hold nothing; a refused or lost close and a refused answer or one of another batch count for nothing; notes given again after an answer hold again; a settled batch holds nothing.

**2.1** `landing_facts`, `batch_waits` and `land_facts` take `noted`; `record_reading`'s held facts carry `noted`; the rail's land line adds `notes_said`. Cases in `tests/py/test_batch_notes.py` `TestTheLandingWaits`: closed with a note, no row and no land on proof due (`runner.lands_due` through `test_landings.TestLandsDue`), then due once answered; closed with no notes, due at once; a standing send posts nothing; the words.

**3.1** `notes_answer_refusal`, `notes_answer` and its branch in `answer`; `notes_retry_refusal` in `answer_place`; `notes_held_said` in `batch_card_read`. Cases in `tests/py/test_batch_notes.py` `TestTheAnswer` and `TestABoltsSubmission`; `tests/py/test_cards.py` and `tests/py/test_card_commands.py` expect the read's new line.

**4.1** `bolts_data`'s `notes` and `bolts_text`'s line; `board.board_data`'s `notes` and `board.notes_row` in `planner_view`. Cases: `test_batch_notes.py` `test_crew_bolts_says_why_the_bolt_waits`; `tests/py/test_board.py` `test_the_planner_reads_each_batch_whose_notes_wait_on_its_answer` and the drive's keys.

**5.1** `plugin/roles/planner.md` *Batches* step 3 and the paragraph after step 4, pinned in `tests/t-briefs.sh`; README's Batches paragraph on the read, its `crew answer` paragraph and its `stage.answer` act; the skill's rows; `plugin/bin/crew`'s usage for `crew answer`.

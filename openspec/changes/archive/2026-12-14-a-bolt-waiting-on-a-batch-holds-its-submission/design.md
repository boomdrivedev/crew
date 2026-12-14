# Design

## Context

See proposal.md, Why. The run record of boomdrive/main (afterthought/crew-state, read 2026-12-14) holds the bolt's acts:

| At (UTC) | Act | What |
|---|---|---|
| 2026-12-13 20:14 | `bolt.submit`, Form proof | land 4480 at `0e0b8bc` asked |
| 2026-12-13 21:14 | `bolt.submit`, Refused | sluice #340 in conflict with main; Flume ran its 3 landing fixes, and it waits on ops |
| 2026-12-14 17:00 to 17:07 | `review.start`, `review.batch`, `card.post` | batch 219 made and its card posted |
| 2026-12-14 17:18 | `bolt.submit`, Outcome landed | landed at `aa1e63b` after ops's `flume retry` |
| 2026-12-14 17:32 | `card.close` of `batch/219` | the user's answer, after the landing |

`requests.rec` holds no `hold` request of the bolt's launch, 4273.

crew already holds a bolt's base place under words while the bolt waits on the user (the change `a-bolt-waiting-on-the-user-waits-under-words`). The rail's rows give each bolt its wait (`plan.user_wait`), `batch` among them, and the rail's sweep posts the hold due (`plan.sweep_waits`, `runner.hold_due`). The rows read this bolt correctly. Its landing was refused at an earlier head, so its line was "lands once you have answered batch 219" and its wait was `batch`. But `hold_due` posts nothing while the landing's outcome is anything but `none` or `stopped`. After the merge queue's refusal the outcome stays `refused`, since Flume's status of the base place keeps the conflict verdict while the place waits on its caller. So the hold was never posted.

Within the family: Flume's hold of a submission, `flume hold --submission`, is lifted by any retry that names the submission (flume 47, 49, 203; `flume-core` `acts.rs`, `retry_answering`). Boomdrive's runner carries crew's `hold` request only as `flume hold <place> --waiting --for=<n>s`, its read taking `Of`, `Words` and `Bound` alone (boomdrive main `e3dc5a9d`, `crates/boomdrive-crew/src/read.rs`, `crates/boomdrive/src/hands.rs`). No hold of Flume's refuses `flume retry <place> --submission`. boomdrive-design ruled on 2026-12-14 that the guard belongs to crew: crew owns the review batches and posts a bolt's land, and a retry of a bolt's place is crew's to make. This change is therefore crew's alone. Flume and the runner change nothing.

Rules this design relies on: `state.3` and `roles.2` (a bolt lands only by the user's word or on proof, and crew's land carries either), `roles.5` (the hold is Flume's, which crew only asks for through the runner), `roles.6` (Flume's status, not a message, says why the place waits), `read.1` (a wait crew can't tell posts nothing), `code.2` (a refusal raised through `fail()`), `code.7` (each decision a function of facts), and `tests.4` (each fix proved at the lowest tier). Pages of `docs/architecture/` whose areas this change touches: `plan.md` (`plugin/lib/plan.py`), `tests.md` (`tests/`) and `docs.md` (README, `openspec/`). The batch rule itself is `briefs.12`.

This design departs from `roles.3`, which asks for a check that refuses an act an agent's brief forbids. The act here, ops's `flume retry` of a bolt's place, is Flume's command, and crew refuses nothing of it. boomdrive-design's ruling of 2026-12-14 leaves that retry possible and asks only for a note in README.

## Goals / Non-Goals

**Goals:**

- While a change of a bolt waits on an unanswered review batch, its base place stands under crew's hold with the batch's words, also after the merge queue refused an earlier landing of it.
- crew's own answer of a bolt's base place is refused while such a batch waits, naming the batch and how the user answers it.
- When the user answers the batch, crew's hold ends and the bolt goes on as it does today.

**Non-Goals:**

- A guard on a direct `flume retry` of the place, or any change to Flume or the runner (boomdrive-design's ruling).
- New words for the hold. The batch's words stand as `wait_words` gives them, naming the batch and its card.
- A refusal of `crew answer` for a change that has been in no batch yet. That batch is crew's to make, and the bolt waits on nothing of the user's (bolt-teams, "A change in no batch yet").

## Decisions

### Decision 1: A refused land is spent, as a stopped one is

`runner.hold_due` holds back a hold while a land of the launch is asked or submitted, the move being made. A land that the merge queue refused, in conflict or for a failed check, is spent in the same way as a stopped land: the place waits on its caller again, and only a new land or a fix moves it. So `refused` joins `none` and `stopped` as an outcome that lets a hold be posted.

For a refusal at the bolt's head now, the rail's rows already give the bolt no batch wait (`rail_rows` clears the batches when its landing was refused at this head), so nothing new is posted there. A hold can still be ended there by the existing rule ("A wait that ends ends crew's hold"). The other guards of `hold_due` stand. It posts nothing while the place waits on no move of its caller's, such as while Flume's landing fix is live on the branch, and nothing while an earlier hold waits on the runner's answer.

Alternative: post the hold from the rows alone, whatever the landing's outcome. Not taken: an asked or submitted land is a move made, and Flume refuses a hold of a submission that is made and not decided.

### Decision 2: crew answer of a bolt's base place is refused while a batch of its work waits

`plan.answer_place` refuses a base place, `bolt/<bolt>`, before it reads the place's stage, while a batch of the bolt's units waits on the user's answer. Two decisions of facts make the check, both from the run record at the write's tip, so a replay checks again (`plan.1`):

- `batches_waiting(entries, units)`: each batch with a card that holds one of the units and is neither closed (`batch_closed`: answered, or closed by crew) nor waiting on nothing (`batch_settled`). This is the set of batch rows the rail still shows.
- `batch_retry_refusal(work, batches, label)`: the refusal's words. They name each batch, that the bolt lands only once the user has answered it and that crew lifts its hold then, and how the user answers it: on its card, or in their own words in the planner's or the operator's pane, which that agent records with `crew card answer batch/<n>`.

The check reads the batches from the run record, not each unit's latest change (`awaiting_answer`). A bolt's units are Flume places whose latest change the rail reads from the kits, which a plan write does not read. A batch with an older change of a unit, whose newer change is in no batch yet, still counts. That batch is still a row that waits on the user, and the bolt cannot land meanwhile either.

Once no batch waits, the answer goes on as before, read by its place's stage.

### Decision 3: README says how a bolt's place is retried

README's paragraph on waiting holds says that a bolt's place is retried only through crew, by the land crew posts, and that a direct `flume retry` of it skips the batch's guard. Its paragraph on `crew answer` and the skill's row for it say that an answer naming a bolt's base place is refused while a batch of its work waits.

## Risks / Trade-offs

- A direct `flume retry` of a bolt's place still lands it past an unanswered batch. Flume's status now names the batch the place waits on, which makes the mistake visible before it is made.
- A hold posted after a refused landing renews every three and a half days while the batch waits, as any waiting hold does.

## After deploy

None: each behaviour is proved by the logic tier, and no step outside the code is needed.

## Task notes

**1.1** `plugin/lib/runner.py` `hold_due`: the outcome check becomes `not in ("none", "stopped", "refused")`, and its docstring says why. Cases in `tests/py/test_waiting_holds.py` `TestHoldDue`, on `tests/py/flume-0.19.0/bolt-fixed-landed.json` (the verdict conflict standing, a fix landed at the head, the place waiting on its caller unsubmitted) with land request 2 answered done: the batch's words are due; and with crew's batch hold standing on the place, the user's answer (words None) is due an end. The existing case "A land standing" stays as it is.

**2.1** `plugin/lib/plan.py`: `batches_waiting` and `batch_retry_refusal` beside `awaiting_answer`, and `answer_place` calls them for a `bolt/` work before `runner.piece_stage`. Cases in `tests/py/test_cross.py` `TestAnswer`: x's base place launched with `runner.bolt_launch` and standing at `flume-0.19.0/bolt-fixed-landed`, the run record holding batch 219 of `a`: refused in the words given, nothing appended; once `batch/219` is closed, a batch of another bolt's unit only, or batch 219 after `a` landed: the refusal is the place's stage's, as before. With batch 221 holding a newer change of `a`, batch 219 waits on nothing, so `batches_waiting` gives 221 alone.

**3.1** README's paragraph on waiting holds (The plan) and the paragraph on `crew answer` (Bolts); `plugin/skills/crew/SKILL.md`'s row for `crew answer`.

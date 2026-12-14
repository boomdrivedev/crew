# An amendment never drops a live place

## Why

On deneb on 2026-12-14, proposal 510's approval amended `a-plan-bounds-machine-work-never-machines` while its place stood mid-apply, at 4 of 14 tasks. crew dropped the place (boomdrive/4807, done) and launched it anew (boomdrive/4808), which Flume refused because the dropped place kept the change's name. The place's uncommitted work survived only because Flume keeps a dropped place's files. Proposal 500 did the same to `a-member-who-leaves-leaves-their-open-work-unowned-on-one-card` (boomdrive/4712, then 4713 refused).

Both drops came from one decision. deneb's runner launched boomdrive/4678's place at 19:54:56Z and carried that answer at 20:28:46Z. So the approval at 20:14:02Z read the launch as held, and crew took held as "no place yet": it dropped the launch and made it again. A runner's answer of held, or of nothing yet, is no proof that no place stands (`read.1`).

This breaks the accepted decision `a-changed-claim-reaches-work-in-flight-as-an-amendment@c86ebdebdab2`: an amendment reaches the unit's agent at the end of its session, and a split or a cancel is a card. That decision turned down stopping and relaunching a unit because "a unit loses its work, and the stop costs more than the change". boomdrive-design ruled on what crew does with each unit of an amended proposal whose place is live, and this change builds that ruling.

## What Changes

- **Words as they were change nothing.** An amendment that leaves a unit's words as they were sends nothing to its place and marks nothing.
- **New words are recorded and told, never relaunched.** While a unit's launch stands, held, unanswered or launched, the approval records the amendment with the unit in the plan: its new `Intent`, the words it replaced as `Was`, and its `Amended` mark. It then appends a `message` request of the unit's launch, carrying the new words, what they replace and the planner's case. The runner hands these to the place's agent with `flume message` once the place is launched and its agent waits. The place keeps the brief it launched with, since a launch fixes its input, and crew drops nothing.
- **A unit with no place takes the new words when it starts.** Only a unit with no launch standing, or whose newest launch the runner refused, is launched anew with the new words. It is unmarked and gets no message.
- **An amendment no longer reruns a stage.** crew no longer retries the place's own stage with the amendment's words, and no longer asks such a retry again. The `retry` of an amendment, `runner.retried_stage`, `runner.amendment_retries_due` and the rail's `sweep_retries` go.
- **A proposal's drop of a live place is a card.** A proposal's drop of work whose launch stands is held. The work stays in the plan marked `Cancel: proposal/<n>`, its `unit.drop` entry is marked `State: held`, and nothing is dropped. The rail shows a row for it in a new group, `cancels`, and the rail's sweep raises its card, `cancel/<name>`, in the planner's name: one choice, cancel its place or keep it. Once the user answers, the sweep on the drive's main machine carries the answer by one plan write in the planner's name. Cancel removes the work and drops its place, and Flume keeps the place's branch while it holds work. Keep lifts the mark. The card then closes saying which. The user's own `crew unit drop`, run at a shell, still drops at once. A move or a split of launched work is still refused, naming the drop and the add as the way on.
- **The planner's band** draws each cancel card's work and its card.
- **Records and docs:** `plan.6` and `plan.15` are amended to the decision. README, the planner's brief and the run record's fields say so.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `bolt-plan`: an amendment is told to a live place by a message and never drops it; a proposal's drop of a live place waits on the user's word.
- `bolt-teams`: the amendment's retry and its asking again are removed.
- `crew-rail`: a fifth group, `cancels`.
- `rail-cards`: the cancel card, its raise and the carry of its answer.
- `run-record`: the held drop, the carry's entries; the amendment retry's entry is removed.
- `crew-board`: the planner's band draws each cancel card's work.

## Impact

- `plugin/lib/runner.py`: the `message` act (`REQUESTS`, `ACTS`, `request_refusal`), `amending`, `amendment_words`, `cancelling`, `cancel_held_said`. `retried_stage`, `amendment_retry`, `amendment_retries_due`, `LIVE_REFUSALS` and `instant` are removed.
- `plugin/lib/plan.py`: `HEADER`'s `Unit` (`Was`, `Cancel`), `op_unit_amend`, `amend_place`, `launch_read`, `op_unit_drop`, `cancel_rows`, `cancel_answers`, `cancels_due`, `cancels_change`, `cancels_post`, `sweep_cancels`, `cancels_said`, `raise_cancel`, `row_gone`, `RAIL`, `RAISES`, `CREWS`, `row_owner_name`. `again_words`, `retries_change`, `retries_post`, `sweep_retries` and `retries_said` are removed.
- `plugin/lib/cards.py`: `cancel_card`, `ROWS`.
- `plugin/lib/board.py`: `bolt_plan`'s `cancels`, `cancel_row`, `GLYPH`. The mod (`plugin/hooks/status.js`) draws the view's lines as they come, and none of the keys it reads change (`code.8`).
- `tests/py/test_live_place.py` (new), `tests/py/test_amend.py`, `tests/py/test_refused_amendment.py` (removed), `tests/py/test_branch_stands.py`, `tests/py/test_chores.py`, `tests/py/test_runner.py`, `tests/py/test_rail.py`.
- `docs/architecture/plan.md`: `plan.6`, `plan.15`.
- `README.md`, `plugin/roles/planner.md`.
- **Outside crew:** boomdrive's runner reads no `message` act at boomdrive main 87f7f04a (`crates/boomdrive-crew/src/read.rs` `want`), and gives a request whose act it does not read nothing. Until it carries `message` by `flume message <place> <words>`, the amendment is recorded in the plan and on its request, and no place is dropped, but no agent is told.

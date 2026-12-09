# Design

## Context

A standing reviewer's batch is sent taken or sent again (`teams.15`, `crew.send_taken`). crew sends it once herdr reads the reviewer idle, reads the transcript for it for fifteen seconds, clears the input with Ctrl+C, and sends it once more. If neither sending is read as taken, `review_cmd` records the start refused. Then `crew review <label> --wait` refused on the `Refused` mark alone. `crew review <label>` read the reviewer otherwise (`reviewer_up`): from herdr, from its transcript for "Review batch", and from whether the summary is written since the last start, refused or not.

On deneb, batch 152, the reviewer was still starting when crew sent the batch. Its text stayed in the input past both sendings. The next `crew review` ended the reviewer as idle and typed `/exit`. Claude took the text and `/exit` as one message. The stop's Ctrl+C then interrupted the reviewer at work, a second after it wrote the summary. So the two commands read one batch two ways, and each named the other.

Rules relied on: `teams.2` (a working agent is ended only with `--force`), `teams.15`, `code.7` (a decision is a function of facts), `read.1`, `tests.4`, `tests.11`, `docs.2`. Area pages touched: `teams.md` (`plugin/lib/crew.py`), `plan.md` (`plugin/lib/plan.py`), `tests.md` (`tests/`).

## Decisions

### 1. One decision for both commands, read from the same facts

`review_next(label, agent, wait, start, recorded, written, up)` decides what `crew review` and `crew review --wait` each do with the drive's last batch. It reads four facts. `start` is the last `review.start` on this host, refused or not. `recorded` is whether a `review.batch` records that batch. `written` is whether the summary is written to the batch's report path since that start (`batch_written`). `up` is `reviewer_up_said`'s reading of the reviewer. `last_batch` reads the first three, and `reviewer_up` reads `up` from herdr and the transcript, as crew reads any agent it sends a prompt to.

- `--wait` returns a recorded batch at once. It records a written one. It waits for the summary of a batch started, or of one refused that the reviewer took after all. It refuses only in three cases: with no start; on a reviewer idle having taken no batch; and on a refused start with no reviewer up for it. Each refusal names `crew review`.
- `crew review` refuses a reviewer still reviewing, at a question, or not read, as before. It refuses a summary written and not yet recorded, naming `--wait`. A batch started over it would review the same changes again, or, under a refused start's number, write over the summary. Otherwise it starts the batch's reviewer, ending an idle one first.

Every state of a started batch has one of the two moving it on, but a question in the reviewer's pane, which is the user's. The logic tier checks every state.

Considered: dropping the refused mark once a summary appears, by rewriting the start's entry. The run record is append-only, and the mark is a true record of what crew read then. The batch's `review.batch` is the record that it was reviewed.

### 2. A stop leaves an agent its /exit set to work

`Agents.stop` types `/exit` with `herdr agent prompt`, which Claude adds to whatever its input holds and submits as one message. An agent herdr reads working after that has gone to work on the message. Unless the stop is forced, crew presses nothing more into it and says so (`went_to_work_said`), where before it pressed Ctrl+C twice after thirty seconds. That keeps `teams.2`: a working agent is ended only with `--force`. `review_cmd` then refuses as it did, starting no reviewer over it, and the reviewer's summary moves the batch on through decision 1.

Considered: clearing the input with Ctrl+C before `/exit`. On deneb, crew's own Ctrl+C had already left the batch's text in place while Claude was starting. A stop that relies on Ctrl+C clearing would fail the same way, and would also press a key into every agent it stops.

### 3. A first sending taken late is taken

Before its second sending, `send_taken` reads the transcript for the first sending, past where the transcript ended when that sending was made (`taken_late`). It reads once before it waits for the agent to be ready again, and once after. A first sending received there is `("taken", 1)`, so it is never typed a second time into an agent that has it. A Claude still starting holds a sending until it is ready, as on 2026-10-11 (`teams.15`'s details) and on deneb. Before this change, such an agent got the batch twice if it was quick, and was read as never taking it if it was still at work.

### 4. The stub herdr submits /exit with what the input holds

The stub herdr's `/exit` always ended the agent. With text left typed in the input, it now takes the text and `/exit` as one prompt, and the agent goes to work, as Claude did on deneb (`tests.4`).

## Not in this change

crew still cannot read whether its Ctrl+C cleared the input of a Claude that is still starting. So "nothing is left typed" can be said of an input that holds the batch. This change makes what follows such a start move the batch on. It does not read the input.

## After deploy

None: every outcome is proved in the logic tier, and the review journey runs on the stubs.

## Task notes

**1.1** `plugin/lib/plan.py`: `review_next`, `last_batch`. `review_cmd` decides with `review_next` in both paths. `review_wait(fleet, a, agent, up)` decides with it before its loop. `reviewer_up` reads `written` through `last_batch`. `tests/py/test_review.py`: `TestAReviewersWrittenSummaryMovesItsBatchOn`.

**1.2** `plugin/lib/crew.py`: `Agents.stop`, `went_to_work_said`, `send_taken`, `taken_late`. `tests/py/test_review.py` (the stop), `tests/py/test_prompt_taken.py` (`Starting`, a first sending taken late). `tests/stubs/herdr`: `/exit` after text left typed.

**1.3** README's batches paragraph, the crew skill's main-level paragraph, and `crew`'s usage header for `crew review`.

**1.4** The review-batches delta, applied by the archive.

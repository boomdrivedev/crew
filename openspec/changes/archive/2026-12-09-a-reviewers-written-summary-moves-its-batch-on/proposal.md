# A reviewer's written summary moves its batch on

## Why

On deneb on 2026-12-09 (crew v0.72.1), boomdrive's batch 152 held one change, `millpond-takes-a-sent-note-that-no-place-can-answer-as-a-signal`. Its card was never raised, and its proven bolt waited. The reviewer's transcript (session 75e10dc8) and the run record show what happened:

- At 07:21:34Z `crew review boomdrive` started a fresh boomdrive-reviewer in pane w2:pB8. Claude was still starting, and herdr read it idle. crew sent the batch twice and read neither sending as taken. It recorded the start refused, "did not take batch 152, sent twice; nothing is left typed", at 07:22:14Z. In fact the batch's text was still in the reviewer's input.
- At 07:22:25Z the planner ran `crew review boomdrive` again. crew read the reviewer as idle, with no batch in its transcript, and ended it. The stop's `/exit` was typed after the text in the input. Claude took both as one message at 07:22:30Z, the batch followed by `/exit`, and went to work.
- Thirty seconds later the stop had not seen the reviewer exit, so it pressed Ctrl+C twice, at 07:23:04Z. The reviewer had written the batch's whole summary at 07:23:02Z, and the Ctrl+C interrupted it ("Interrupted · What should Claude do instead?"). The command refused: "did not exit".
- After that, `crew review boomdrive` said the reviewer was still reviewing, because the summary was written, and named `--wait`. `crew review boomdrive --wait` said the batch was not started, because the start was refused, and named `crew review`. Neither moved the batch on.

## What Changes

- `crew review <label> --wait` records the batch from a summary written to its report path since its last start, and raises its card, even when that start was recorded refused. It waits on a refused start that the reviewer took after all, as its transcript and herdr read it. It refuses only when no reviewer is up for the refused start, or the reviewer is idle having taken no batch.
- `crew review <label>` starts no batch over a summary that is written but not yet recorded. It names `--wait`, which records it. From any state of a started batch, one of the two moves it on. The only exception is a question in the reviewer's pane, which waits on the user.
- Before it sends a batch a second time, crew reads the reviewer's transcript for the first sending. A first sending taken after crew's read of it is taken, and is never sent again.
- A stop whose `/exit` the agent takes as a message, after text left in its input, presses nothing more into the agent. The agent is left at work (`teams.2`).
- The stub herdr submits `/exit` with what the input holds, as Claude did (`tests.4`).
- README, the crew skill and `crew`'s usage header say so (`docs.2`).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `review-batches`: "A start whose batch the reviewer does not take is refused and is no batch" no longer refuses `--wait` on a refused start the reviewer took. Two new requirements: "A summary written to a batch's report path is the reviewer's work", and "A batch taken late is never sent again, and a reviewer at work is pressed nothing".

## Impact

- `plugin/lib/plan.py`: `review_next`, the decision both commands make; `last_batch`, the facts it reads; `review_cmd`, `review_wait` and `reviewer_up`, which read and act on them.
- `plugin/lib/crew.py`: `Agents.stop`, `went_to_work_said`, `send_taken` and `taken_late`.
- `tests/py/test_review.py`, `tests/py/test_prompt_taken.py`: the reproducing cases. `tests/stubs/herdr`: `/exit` typed after text left in the input.
- `README.md`, `plugin/skills/crew/SKILL.md`, `plugin/bin/crew` (usage header).
- Unchanged: the run record's acts and fields, since a refused start keeps its `Refused` and its batch is recorded by `review.batch` as any batch is; `board.agent_views` and crew's mod (`code.8`), since nothing the views draw changes; `docs/architecture/` and `docs/adr/` (`docs.7`).

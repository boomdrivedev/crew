# Proposal

## Why

On deneb on 2026-12-16 the user sent review batch 257 back with a note, which rejected the approach all three of its changes take. The planner's `crew card read batch/257` closed the card at 14:22:27Z, `Outcome: Read; 1 note for its unit`, `Answer: answered with a note`. Within five minutes crew posted a land on proof of each of the batch's three bolts, and all three landed: eddy #4 `eddys-pages-are-built-without-nix` at 14:25:04Z, headwater #33 `headwaters-checks-outside-the-gate-run-without-nix` at 14:24:57Z and flume #154 `flumes-checks-outside-the-gate-run-without-nix` at 14:27:05Z. The planner's proposal to drop them came at 14:24:59Z, too late.

`plan.batch_closed` counts a batch card's key closed on any `card.close`, whatever its `Outcome` or `Answer`, and `awaiting_answer` and `batches_waiting` read that set, so a card closed with notes counts as answered and its bolts read free to land on proof. The spec says the same: review-batches "Sending a batch's reading session records the batch read, with or without a card" holds a send with annotations back only until the planner's read, so handing the notes to the planner released the bolts before anyone acted on them.

boomdrive-design ruled on 2026-12-16 that a batch the person sends back must hold its bolts until the planner answers the note. The person lifted their no-crew-fixes rule for this one fault alone (Pending You `req_d85b6dd15c094065b11d`).

## What Changes

- A batch read with notes, its card closed or crew's own close of it recorded with a read that gave notes, holds every bolt one of its changes is in from landing, on proof or on a send, until the planner records its answer to the notes. A read with no notes holds nothing, as now.
- The planner records its answer with `crew answer batch/<n> "<what it did with them>"`, the planner's or the user's, recorded as the act `crew answer` already records, `stage.answer`, on `batch/<n>`. It is refused, naming why, for a batch whose notes wait on no answer.
- `crew card read batch/<n>` says the hold and the command once it records a read with notes. The rail's line of a held bolt and `crew bolts` say the batch's number and that its notes wait on the planner's answer; the planner's band names each such batch, the bolts it holds and the command.
- `crew answer bolt/<bolt>` is refused while a batch of the bolt's work waits on the planner's answer to its notes.
- The planner's brief says when to answer, README and the skill say the hold and the command.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `review-batches`: a send with annotations records the batch read at the planner's read and holds its bolts until the planner answers its notes; a batch read with notes holds every bolt its changes are in; the planner answers with `crew answer batch/<n>`; a held bolt says why.
- `bolt-teams`: an answer to a bolt's base place is refused while a batch of its work waits on the planner's answer to its notes.
- `crew-board`: the planner's band names each batch whose notes wait on its answer.

## Impact

- `plugin/lib/plan.py`: new decisions `read_with_notes`, `notes_waiting`, `awaiting_notes`, `notes_holding`, `notes_bolts`, `notes_said`, `notes_held_said`, `notes_retry_refusal`, `notes_answer_refusal`, and the command `notes_answer` under `crew answer`; `landing_facts`, `batch_waits`, `land_facts`, `record_reading`, the rail's land rows, `bolts_data`, `bolts_text`, `batch_card_read` and `answer_place` read them.
- `plugin/lib/board.py`: the drive's `notes` and the planner's `notes_row`.
- `plugin/roles/planner.md`, README, `plugin/skills/crew/SKILL.md`, `plugin/bin/crew`'s usage.
- No other tool changes: Flume, sluice and the runner carry crew's land as before, and crew posts none while the batch's notes wait.

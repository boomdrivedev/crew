## MODIFIED Requirements

### Requirement: Sending a batch's reading session records the batch read, with or without a card
When the user sends a batch's reading session, approved or annotated, crew SHALL record the batch read whether or not the planner holds a card of it on the main level's host: at the planner's `crew card read batch/<n>`, which prints the notes as it does when it closes the card, and, for a send with no annotations, at the rail's refresh on that host. A send with annotations SHALL be recorded read only by the planner's read, and its notes hold its bolts until the planner answers them.

#### Scenario: Sent with no card on the main level's host
- **WHEN** batch 13's card was posted from mac-studio, the planner's session runs on deneb with batch 13's reading, and the user approves the session with no annotations
- **THEN** the next refresh on deneb, or the planner's `crew card read batch/13` if it comes first, records crew's close of `batch/13` in the planner's name "Read; no notes", ends the session, and the rail no longer shows batch 13

#### Scenario: Notes sent while the planner is down
- **WHEN** the user sends batch 13's session with two annotations while the planner is not up, and the refresh runs
- **THEN** batch 13 is not recorded read, its row stays, no bolt it holds is offered for landing, and once up the planner is told to run `crew card read batch/13`

#### Scenario: Notes read
- **WHEN** the planner's `crew card read batch/13` prints the two annotations and records crew's close of `batch/13` "Read; 2 notes for their units"
- **THEN** batch 13's row is gone, and no bolt it holds lands until the planner answers its notes

## ADDED Requirements

### Requirement: A batch read with notes holds its bolts until the planner answers them
A batch whose card's close, or crew's own close of it, recorded a read with notes SHALL hold every bolt one of its changes is in from landing, on proof or on a send, whatever unit the notes speak of, until the planner records its answer to them. Meanwhile the bolt SHALL be no row of its kit's landings card. A read with no notes, a batch answered in a pane, and a batch that waits on nothing SHALL hold nothing.

#### Scenario: Sent back with a note
- **WHEN** batch 257 holds the latest changes of bolts `x`, `y` and `z`, each proven and not marked to stay, and the planner's `crew card read batch/257` closes its card "Read; 1 note for its unit"
- **THEN** the next raise of their kits' landings cards posts no land of `x`, `y` or `z` on proof, and none on a send of the user's that stands

#### Scenario: The planner answers
- **WHEN** the planner then runs `crew answer batch/257 "Proposed dropping all three; the user declined, so they land."`
- **THEN** the next raise posts the land on proof of each of `x`, `y` and `z`

#### Scenario: Read with no notes
- **WHEN** the user sends batch 257's card back with no note, or approves its session with no annotations, and its card is closed "Read; no notes"
- **THEN** the next raise posts the land on proof of each of its bolts, as before

#### Scenario: Notes given again after an answer
- **WHEN** the planner answered batch 257's notes, a card of it is posted again, and the user sends it back with a note once more
- **THEN** its bolts are held again until the planner answers again

#### Scenario: A later batch holds the change
- **WHEN** batch 257's notes wait on the planner, and `x`'s unit's newer change is in batch 258, read with no notes
- **THEN** batch 257 holds `y` and `z`, and not `x`

### Requirement: The planner answers a batch's notes with crew answer batch/<n>
`crew answer batch/<n> "<words>"` SHALL record the planner's answer to batch `n`'s notes as one `stage.answer` entry on `batch/<n>`, naming the batch as `Batch` and the words' length, and none of the words. It SHALL be refused, recording nothing but the refusal, for any caller but the drive's planner or the user, and for a batch whose notes wait on no answer, naming why.

#### Scenario: Answered
- **WHEN** batch 257's notes wait on the planner, and boomdrive-planner runs `crew answer batch/257 "Started a fix on each."`
- **THEN** the run record holds one `stage.answer` on `batch/257` with `Batch: 257`, and the command names the bolts that land once nothing else holds them

#### Scenario: Nothing to answer
- **WHEN** the planner runs `crew answer batch/257` after it answered batch 257 already, or batch 257 was read with no notes, or it still waits on the user's answer
- **THEN** it is refused saying which, and nothing is recorded but the refusal

#### Scenario: Another agent
- **WHEN** main-level ops runs `crew answer batch/257 "Fine."`
- **THEN** it is refused, saying a batch's notes are the planner's to act on and answer

### Requirement: A bolt held by a batch's notes says why
Once the planner's read records a batch read with notes, it SHALL say that the notes hold the landing of every bolt its changes are in until the planner answers them, and the command that answers them. The rail's land line of a held bolt, and `crew bolts` under its head line, SHALL name the batch and say that its notes wait on the planner's answer.

#### Scenario: The read
- **WHEN** the planner's `crew card read batch/257` closes its card "Read; 1 note for its unit"
- **THEN** it prints that its notes hold the landing of every bolt its changes are in until the planner answers them, and `crew answer batch/257 "<what you did with them>" --label boomdrive`

#### Scenario: crew bolts and the rail
- **WHEN** bolt `x` reads proven and batch 257's notes hold it
- **THEN** `crew bolts` prints `landing: held: batch 257's notes wait on the planner's answer` under `x`, and `x`'s land line on the rail says `batch 257's notes wait on the planner's answer`

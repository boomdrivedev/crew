## MODIFIED Requirements

### Requirement: A start whose batch the reviewer does not take is refused and is no batch
When the second sending of a standing reviewer's batch is not taken either, crew SHALL clear what was left typed in its input, record the start refused, and refuse, naming `crew review <label>`. A refused start no reviewer takes SHALL be no batch, its number taken by the next start. After a refused start, `crew review <label> --wait` SHALL refuse only while no reviewer is up for it, or on a reviewer that took no batch, naming `crew review <label>` and ending nothing.

#### Scenario: A batch taken at neither sending
- **WHEN** the planner runs `crew review wldn` and wldn-reviewer's transcript shows batch 3 received after neither sending, while it sits idle
- **THEN** crew cleared its input after each sending, nothing is left typed, the start is recorded refused, and the command refuses, saying wldn-reviewer did not take batch 3 and that `crew review wldn` ends it and starts the batch's reviewer afresh

#### Scenario: Waiting on a reviewer that took no batch
- **WHEN** wldn-reviewer is up and idle having taken no batch and `crew review wldn --wait` runs
- **THEN** it refuses, naming `crew review wldn`, and ends nothing

#### Scenario: A refused start the reviewer took after all
- **WHEN** batch 3's start is recorded refused, and wldn-reviewer's transcript now holds batch 3 while herdr reads it working, and `crew review wldn --wait` runs
- **THEN** it waits for batch 3's summary, as for any batch started

## ADDED Requirements

### Requirement: A summary written to a batch's report path is the reviewer's work
A summary written to a batch's report path since its last start SHALL be the reviewer's work, whatever crew read of its take. `crew review <label> --wait` SHALL record the batch from it and raise its card, even when the start was recorded refused. `crew review <label>` SHALL start no batch over a summary not yet recorded, and SHALL name `--wait`. From any state of a started batch, one of the two SHALL move it on, unless a question waits in the reviewer's pane.

#### Scenario: A summary written after a refused start
- **WHEN** batch 152's start is recorded refused, its reviewer took the batch after all and wrote its summary, and the planner runs `crew review boomdrive` and then `crew review boomdrive --wait`
- **THEN** `crew review` refuses, saying the reviewer is still reviewing and that `--wait` waits for its summary. `--wait` records batch 152 with the refused start's units, and raises its card

#### Scenario: No batch over a summary not yet recorded
- **WHEN** no reviewer is up, batch 7's summary is written since its start, no `review.batch` records it, and the planner runs `crew review wldn`
- **THEN** crew refuses, naming `crew review wldn --wait`, and starts no batch

### Requirement: A batch taken late is never sent again, and a reviewer at work is pressed nothing
Before crew sends a standing reviewer's batch a second time, it SHALL read the reviewer's transcript for the first sending, past where the transcript ended when that sending was made. A first sending received there SHALL be taken and never sent again. A stop whose `/exit` the reviewer took as a message and went to work on SHALL press nothing more into it, and SHALL leave it running, saying so.

#### Scenario: A batch taken after crew's read of it
- **WHEN** crew's read of wldn-reviewer's transcript finds batch 3 not received after its first sending, and the reviewer takes it a second later
- **THEN** crew reads batch 3 taken before it sends again, and sends it no second time

#### Scenario: An ending /exit taken as a message
- **WHEN** `crew review wldn` ends wldn-reviewer while batch 3's text is still in its input, and Claude takes the text and the `/exit` as one message and goes to work
- **THEN** crew presses nothing more into it, leaves it running, says so, and starts no reviewer over it

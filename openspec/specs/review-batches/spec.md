# review-batches Specification

## Purpose
The user reads a drive's constructed and amended changes in batches, after building has started: each construct makes its change due, the planner starts the drive's reviewer when a batch is due and posts the batch as one card, and the notes the user sends from it reach each unit's conductor, which runs construct again with no approval asked (`briefs.12`, record 0014).

## Requirements

### Requirement: Each construct makes a unit's change due for review
A unit's change SHALL be due for the user's review each time a construct stage of the unit commits, the first construct and every construct run again. A change SHALL stop being due once a batch has included it at the commit its construct left.

#### Scenario: An amended change
- **WHEN** a unit already in a batch is constructed again with the user's notes
- **THEN** its change is due again, and counts toward the next batch

### Requirement: crew raises a batch's one card
When the reviewer delivers a batch's summary and the planner's `crew review --wait` returns, crew SHALL start the batch's one reading session and raise its one card in the planner's name, keyed `batch/<n>`, as `rail-cards` says a batch's card is; the planner SHALL write nothing of it and post nothing. The planner's `crew card read batch/<n>` SHALL give it the notes and close the card.

#### Scenario: A summary delivered
- **WHEN** the reviewer delivers batch 7's summary of four changes and the planner's wait returns
- **THEN** batch 7's session is started, and one card keyed `batch/7` is open in the planner's name

### Requirement: A unit is batched once its change has landed on its bolt
A unit of a started bolt SHALL become due for review when the runner's records read it merged, its change read archived on GitHub's bolt after a fetch, and SHALL be named in its batch with its bolt at the commit of the bolt that holds it, `<unit>:<bolt>@<commit>`, its reading opening its archived folder. A note the user marks fix on such a unit SHALL reach its bolt as a fix place, by the planner's `crew fix`.

#### Scenario: Merged, then batched
- **WHEN** `a` of started `x` lands on `bolt/x` at `9f1c2ab`, its change archived there
- **THEN** `a` counts toward the drive's next batch, named `a:x@9f1c2ab`

#### Scenario: Constructed but not landed
- **WHEN** `b`'s construct has delivered and its place is in code
- **THEN** `b` is not yet due for review

### Requirement: A reviewer's run hands its batch back
`crew review delivered [--label L]`, run in the reviewer's run once each batch its turn took has its summary written, SHALL do for each what the planner's wait did once the summary was written: record the batch, start its one reading session, and raise its one card in the planner's name; and SHALL write an ask of the planner naming `batch/<n>` with the line that adopts its card. A batch whose summary file is not written SHALL be refused by name, and the others delivered.

#### Scenario: A batch delivered
- **WHEN** madswan's reviewer run has written batch 21's summary and runs `crew review delivered`
- **THEN** batch 21 is recorded, its reading session started and its card raised in madswan-planner's name, and an ask of the planner names `batch/21` and the `get_request` line that adopts it

#### Scenario: A summary not written
- **WHEN** the reviewer's turn took batches 21 and 22, only 21's summary is written, and it runs `crew review delivered`
- **THEN** batch 21 is delivered, and batch 22 is refused, naming its file

### Requirement: A batch spans the drive's bolts
A batch SHALL hold the changes due across every bolt of a drive. A batch SHALL be due, at the rail's sweep on the drive's main-level host, once the drive's `after_changes` changes are due across its bolts, or once its `after_hours` hours have passed since the drive's last batch and at least one change is due, whichever comes first.

#### Scenario: Changes from several bolts
- **WHEN** a drive's `review` gives `after_changes` 5 and `after_hours` 4, and two units of bolt `x` and three of bolt `y` have been constructed since its last batch
- **THEN** a batch is due at the rail's next sweep on the main level's host, holding those five changes

#### Scenario: The time is reached
- **WHEN** the drive's `after_hours` is 4, and two changes have been constructed across the drive's bolts since its last batch, four hours ago
- **THEN** a batch is due, holding those two

#### Scenario: Nothing due
- **WHEN** four hours have passed since the last batch and no change has been constructed since
- **THEN** no batch is due

#### Scenario: Swept on another host
- **WHEN** the rail's sweep runs on a host that is not wldn's main-level host
- **THEN** it reckons no batch for wldn

### Requirement: A drive's batch setting is read in changes and hours, and said in them
A drive SHALL have a batch setting, read from its entry in the teams file as `review`: `after_changes`, a count of changes, a whole number of at least 1, and `after_hours`, a number of hours above 0. What crew says of a batch made due SHALL name the setting it reached in those units.

#### Scenario: Due by its count
- **WHEN** a drive's `review` gives `after_changes` 5, and five changes have been constructed across its bolts since its last batch
- **THEN** crew says five changes are due and a batch is due after 5

#### Scenario: Due by its hours
- **WHEN** the drive's `after_hours` is 4, and a change has been constructed since its last batch, four hours ago
- **THEN** crew says 4 hours have passed since the last batch

### Requirement: A batch is reckoned from the drive's branch, never a host
Whether a batch is due, what a review holds, and whether every unit's latest change of a bolt has been in a batch, SHALL be read from the run record on the drive's branch alone, asking no host for it. A host that does not answer SHALL hold none of them. When the branch cannot be read, each SHALL be refused naming the branch, as crew can't tell then which changes have been in a batch.

#### Scenario: The laptop asleep at the rail's sweep
- **WHEN** the rail's sweep on chuck-herdr-alpha, wldn's main-level host, runs while macbook-pro, which holds a wldn operator session, does not answer, and five changes are due
- **THEN** the sweep finds the batch due and the planner is told, and macbook-pro is not asked

#### Scenario: A review while the laptop is asleep
- **WHEN** the planner runs `crew review wldn` while macbook-pro does not answer and a batch is due
- **THEN** the reviewer is started on the batch's due changes, and no earlier batch's summary is returned in its place

#### Scenario: A landing while the laptop is off
- **WHEN** `crew bolt land` runs on mac-studio for a bolt whose every unit's latest change has been in a batch the user answered, while macbook-pro is off the tailnet
- **THEN** the bolt is closed as landed, and nothing names macbook-pro

#### Scenario: The branch cannot be read
- **WHEN** the rail's sweep runs while `wldn/main` cannot be fetched
- **THEN** whether a batch is due is not reckoned, and the sweep says crew can't tell which changes have been in a batch, naming `wldn/main` and why

### Requirement: The planner starts a fresh reviewer for each due batch, which is sent its batch until it takes it
When a batch is due, crew SHALL tell the drive's planner once, and the planner SHALL start the reviewer: a main-level role, run fresh for each batch in its own tab of the main level's workspace, beside the planner, on the main level's host. A standing reviewer SHALL be sent its batch taken or sent again: only once it accepts input, read back from its transcript within a short time, and sent once more when it is not there.

#### Scenario: A batch is due
- **WHEN** a conductor's wait finds a batch due in the wldn drive
- **THEN** wldn-planner is told once, and starts `wldn-reviewer` in the `wldn` workspace

#### Scenario: A batch taken at once
- **WHEN** the planner runs `crew review wldn` and wldn-reviewer's transcript shows its batch received moments after crew sent it
- **THEN** crew sent it once, records the start, and says wldn-reviewer is reviewing the batch

### Requirement: A reviewer its drive runs as its kind gets its batch as an ask
Where the drive runs its reviewer as its kind, `crew review <label>` SHALL instead write an ask of the reviewer carrying the batch, as the reviewer's first message carries it today, open no tab and start no agent, and `crew review <label> --wait` SHALL refuse, saying the batch's delivery reaches the planner as an ask.

#### Scenario: A reviewer that runs as its kind
- **WHEN** madswan runs its reviewer as its kind and the planner's run runs `crew review madswan`
- **THEN** an ask of the reviewer holds the batch's changes, how to read each and the file to write, no tab is opened, and no reviewer is started by crew

#### Scenario: Waiting on a reviewer that runs as its kind
- **WHEN** madswan runs its reviewer as its kind and `crew review madswan --wait` runs
- **THEN** it refuses, saying the batch's delivery reaches the planner as an ask, and waits on nothing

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

### Requirement: A review ends an idle reviewer that took no batch and refuses one still reviewing
When `crew review <label>` finds the reviewer up, idle or done with no question open, its session holding no batch and no summary written since its last start, crew SHALL end it, record the end, say so, and start the batch's reviewer afresh, ending nothing when no batch is due. A reviewer at work, at a question, or that took its batch SHALL be refused, and one whose taking crew cannot read SHALL be refused naming what it could not read.

#### Scenario: An idle reviewer that took no batch
- **WHEN** the planner runs `crew review wldn` while wldn-reviewer is up and idle, its session holding no batch and no summary written since its last start
- **THEN** crew ends it, records the end, says so, starts wldn-reviewer afresh and sends it the batch, taken or sent again

#### Scenario: A reviewer still reviewing
- **WHEN** the planner runs `crew review wldn` while herdr reads wldn-reviewer working, or its session holds its batch, or its summary is written
- **THEN** crew refuses, saying wldn-reviewer is still reviewing a batch and that `crew review wldn --wait` waits for its summary, and ends nothing

#### Scenario: A reviewer at a question or not read
- **WHEN** the planner runs `crew review wldn` while wldn-reviewer waits on a question in its pane, or crew cannot read whether its session holds a batch
- **THEN** crew refuses, saying which, and ends nothing

### Requirement: The reviewer writes one summary of a batch's changes in plain words
The reviewer SHALL read each due change whole and write one summary file holding, for each unit, its bolt, a short opening paragraph saying what the change does and what the user would most care about, then the decisions it took, its risks, what it touches named in words, and anything the user would likely care about, as paragraphs and plain lists with no code block, no table and no path.

#### Scenario: What a change touches
- **WHEN** the reviewer summarizes a change whose Touches lists the card hook and its test
- **THEN** its section names them in words, with no code block and no path

### Requirement: A batch ends at its summary, and the run record names what was read
The batch SHALL end at the reviewer's summary file, its deliverable, and the reviewer SHALL write nothing else. The run record SHALL name the batch, each unit it holds and the commit each unit's change was read at.

#### Scenario: A batch of three
- **WHEN** a batch holds three units' changes from two bolts
- **THEN** the reviewer's file holds one section for each of the three, naming its bolt and opening with its paragraph, and the run record names the three units and their commits

### Requirement: A batch card's face says what the batch is and where notes go
A batch card's title SHALL say what the batch is about, from its units' subjects, with the batch's number after. Its summary SHALL open "N changes to read, nothing to approve", and its words SHALL say that notes go in the reading session or in the card's own note naming the change. It SHALL carry each unit's name, team and opening paragraph as inline Markdown on its face, and one link to one crit reading holding the summary whole and every change.

#### Scenario: The user drills in
- **WHEN** the user opens a batch card holding three units
- **THEN** the card says what it is, that there is nothing to answer and where notes go, shows each unit's paragraph as prose, and has one link, which opens the summary and the three changes as one review

### Requirement: A batch card asks nothing and closes on the user's first answer
A batch card SHALL be a notice that asks nothing, which the user sends back with one tap. The batch's notes SHALL be the session's annotations, the card's own note, and the user's own words when they answer the batch in a main-level pane. The card SHALL close on the planner's read of the tap or the session's send, on the rail's refresh of a send with no words, or on the user's answer in a main-level pane, whichever is first, and the session SHALL end with it.

#### Scenario: Every unit fine
- **WHEN** the user sends a batch card of six units back with one tap and no note, having sent nothing from the session, and the planner, woken, runs `crew card read batch/<n>`
- **THEN** the card is closed, no unit is constructed again, and the user picked and typed nothing

#### Scenario: Notes written in a session
- **WHEN** the user annotates `x1`'s design and `z1`'s tasks in the batch's session and sends the annotations, and the planner, told by the rail's refresh, runs `crew card read batch/<n>`
- **THEN** the read prints them, the planner sends each unit's annotations to its conductor at once, and the card is closed

#### Scenario: Two fine, one with notes
- **WHEN** the user writes notes for one unit of three in the card's note, naming it, and sends the card back
- **THEN** only that unit is constructed again, with the notes, and the other two are fine

#### Scenario: The session approved
- **WHEN** the user approves the batch's session without annotations
- **THEN** nothing is sent for any unit, and the card is closed "Read; no notes", by the planner's read or the next refresh, whichever is first

#### Scenario: Answered in a pane
- **WHEN** the user writes in the planner's pane "Batch 9: x1's design should name the host" and the planner runs `crew card answer batch/9` with those words
- **THEN** batch 9's card is closed as answered, and those words are batch 9's note

### Requirement: A bolt is offered for landing once every unit's latest change is in an answered batch
A bolt SHALL be offered for landing only once every unit's latest change, the commit its last construct left, has been in a batch the user has answered. A batch is answered when its card was sent back with a tap or closed in Pending You, as crew records the card's close, when its reading session was sent, as crew records the card's close or, with no card closed, the batch's, or when the user answered it in their own words in a main-level pane, as crew records from that session's transcript.

#### Scenario: The batch card answered
- **WHEN** the user sends batch 7's card back with no notes
- **THEN** the next rail read on `y`'s team's host raises `y`'s landing card, and its row carries the word to land

#### Scenario: The batch answered in a pane
- **WHEN** the user answers batch 7 in their own words in the planner's pane, and the planner records it with `crew card answer batch/7`
- **THEN** the next rail read on `y`'s team's host raises `y`'s landing card, and its row carries the word to land

#### Scenario: The batch's session sent with no card held
- **WHEN** batch 7's card is held on a host the main level has left, and the user sends batch 7's reading session on the main level's host
- **THEN** crew records batch 7 read, and the next rail read on `y`'s team's host raises `y`'s landing card

### Requirement: A landing row names the changes and batch its bolt waits on, and a chore has neither
When a bolt is otherwise ready to land and some unit's latest change has not been in a batch, a batch SHALL be due at once for those units, and the bolt's landing row SHALL name them. While a batch holding a unit's latest change waits on the user's answer, the landing row SHALL name that batch. A chore SHALL be in no batch and SHALL hold no landing.

#### Scenario: A late amendment
- **WHEN** every unit of a bolt has merged and its verification is green, and one unit's change was constructed again after the last batch
- **THEN** a batch holding that unit is due at once, the landing row names the unit, and no landing card is raised until the batch's card has been answered

#### Scenario: A batch card unanswered
- **WHEN** every unit of bolt `y` has merged and its verification is green, and batch 7, whose card the user has not answered, holds one unit's latest change
- **THEN** `y`'s landing row says it lands once you have answered batch 7, carries no command, and no landing card is raised for `y`

#### Scenario: Notes send a unit back
- **WHEN** the user's notes on batch 7 send one of `y`'s units back to construct, and its new change is in no batch yet
- **THEN** `y`'s landing row names that unit as due a batch, and no landing card is raised until the batch that holds its new change has been answered

### Requirement: Nothing lands a bolt until the user has answered the batches of its changes
No landing card SHALL be raised, the bolt's landing row SHALL carry no word to land, and crew SHALL post no `land` of the bolt's launch, whatever send of its kit's landings card stands, until every unit's latest change has been in a batch the user has answered. `crew bolt land` SHALL be refused while any unit's latest change remains outside a batch. A card Pending You lost to its owner SHALL be no answer, and neither SHALL an agent's own words or another agent's tell of what the user said.

#### Scenario: No land while a batch waits
- **WHEN** the user's send on `y`'s kit's landings card stands at `y`'s head, and one of `y`'s units' latest change is in batch 7, which the user has not answered
- **THEN** the card's raise posts no `land` of `y`'s launch, and `y`'s landing row says it lands once you have answered batch 7

### Requirement: A batch waits on nothing once each unit has landed, been dropped or been held by a later batch
A batch SHALL wait on nothing once each of its units has landed, has been dropped from the plan since the batch was made, or is held by a later batch. A batch with any other unit SHALL stay a row until its card closes.

#### Scenario: A later batch holds the unit
- **WHEN** batch 5 holds `x1`, the user's notes on it were given in the planner's pane, `x1` was constructed again, and batch 7 holds its new change
- **THEN** batch 5 is no row, crew's close of `batch/5` says "its batch waits on nothing: batch 7 holds a newer change of x1", and batch 7 is a row until its own card closes

#### Scenario: One unit landed and another held again
- **WHEN** batch 6 holds `x1`, which has landed, and `y1`, which batch 8 holds again
- **THEN** batch 6 is no row, and crew's close says "its batch waits on nothing: x1 has landed; batch 8 holds a newer change of y1"

#### Scenario: A unit dropped
- **WHEN** batch 4 holds `x1` and `x2`, `x1` has landed, and `x2` is dropped from the plan after batch 4 was made, by `crew unit drop`, by a proposal the user approved, or with its bolt
- **THEN** batch 4 is no row, and crew's close says "its batch waits on nothing: x1 has landed; x2 was dropped"

#### Scenario: A unit dropped and added again before the batch
- **WHEN** unit `x1` was dropped, a unit of the same name was added again and constructed, and batch 10 then holds its change
- **THEN** the earlier drop does not close batch 10, which stays a row until its card closes, or until `x1` lands, is dropped again or a later batch holds it

#### Scenario: A bolt dropped with its units queued
- **WHEN** batch 11 holds `x1`, and `x1`'s bolt is dropped with `--requeue`, so `x1` goes back to the queue
- **THEN** `x1` was not dropped, and batch 11 stays a row until its card closes or a later batch holds `x1`

#### Scenario: One unit still waits on the user
- **WHEN** batch 9 holds `x1`, which has landed, and `y1`, which has not landed, has not been dropped and no later batch holds
- **THEN** batch 9 is a row as it is today, and its card is raised and closed as before

#### Scenario: The unit moves on again
- **WHEN** batch 7 held `x1` again after batch 5, and `x1` is then constructed a third time, its newest change in no batch yet
- **THEN** batch 5 stays closed and is no row, and `x1`'s newest change is due for the next batch

### Requirement: crew reads a batch that waits on nothing closed and records its close once
crew SHALL read a batch that waits on nothing closed from the run record at every read of the rail and the board, so it is no row and crew raises no card for it; the rail's sweep SHALL record crew's close once, in the planner's name, saying why, and SHALL withdraw a card open under its key with the same words.

#### Scenario: Every unit has landed
- **WHEN** batch 3 holds `x1` and `x2`, no card of it was ever closed, and the bolt holding both has landed
- **THEN** the rail and the board have no row for batch 3, no card is posted for it, and the next rail read on the drive's main-level host records crew's close of `batch/3` in the planner's name, "its batch waits on nothing: x1 and x2 have landed"

#### Scenario: Its card is already open
- **WHEN** crew posted `batch/12`'s card in the planner's name on the main-level host, and every unit of batch 12 has landed
- **THEN** the next rail read there withdraws the card "its batch waits on nothing: …" with the words of crew's close, records both, and says so in its sweep's lines

#### Scenario: Read again after the close
- **WHEN** crew's close of `batch/3` is recorded and the rail is read again
- **THEN** no second close is recorded, and nothing is posted under `batch/3`

#### Scenario: crew's close is not the user's answer
- **WHEN** batch 5 is closed by crew because batch 7 holds `x1`'s newer change, and batch 7's card is unanswered
- **THEN** `x1`'s bolt's landing row says it lands once you have answered batch 7, as before

#### Scenario: The record did not answer whole
- **WHEN** the drive's branch cannot be read, so its run record cannot be
- **THEN** the sweep records no close for any batch, says the drive was not swept, and names the branch

#### Scenario: A host does not answer
- **WHEN** macbook-pro, which holds a wldn operator session, does not answer a rail read
- **THEN** each batch is closed as far as the entries on `wldn/main` show it, as when every host answers

### Requirement: A pane's agent answers a batch with the user's words read from its own session
A batch SHALL also be answered by the user's own words in the planner's pane or the operator's pane of its drive. The agent in that pane SHALL run `crew card answer batch/<n> --excerpt "<the user's words>"`. crew SHALL record the batch answered only when it finds the words in that agent's own live session transcript, on the host where the command runs, in a record the session received and that crew reads as the user's under `signals.5`.

#### Scenario: Typed in the planner's pane
- **WHEN** the user types "Batch 13 is fine, approve it" in swancloud-planner's pane, and the planner runs `crew card answer batch/13 --excerpt "Batch 13 is fine, approve it"`
- **THEN** batch 13 is recorded answered, with no words in the run record, and the rail and the board have no row for it

### Requirement: Only a record the user wrote answers a batch from a pane
A record the session received that crew reads as the user's is typing in the pane, or a `crew tell` from `<user>@<host>`. A later echo of the same words, in a tool's output or a tell, SHALL NOT hide the user's record. crew SHALL refuse `crew card answer batch/<n>`, recording no answer, in each of these cases:
- the words are not in the transcript, or are only in what the agent wrote itself;
- the record holding them is a tool's output, crew's own message, or another agent's tell.

#### Scenario: Through the rail's answer command
- **WHEN** the user runs `crew tell swancloud-planner "On batch 14: fine"` at a shell, and the planner runs `crew card answer batch/14 --excerpt "On batch 14: fine"`
- **THEN** batch 14 is recorded answered, since a tell from `<user>@<host>` is the user's

#### Scenario: The agent's own words
- **WHEN** the planner writes "the user approved batch 15" in its own reply and runs `crew card answer batch/15 --excerpt "the user approved batch 15"`
- **THEN** the command is refused, saying the words are not in a record the session received, and batch 15 is not answered

#### Scenario: Words another agent passed on
- **WHEN** swancloud-operator tells the planner "The user says batch 15 is fine", and the planner runs the command with those words
- **THEN** the command is refused, naming swancloud-operator as the one who said them, and batch 15 is not answered

### Requirement: A pane answer is refused where crew cannot check it or the batch takes no answer
crew SHALL refuse `crew card answer batch/<n>`, recording no answer, in each of these cases:
- crew cannot read the transcript, or cannot tell that it is the live session's;
- the caller is not the batch's drive's planner or operator;
- the run record holds no batch `n`;
- the batch was already answered, by a tap, its reading session's send, or a pane;
- the batch waits on nothing.

#### Scenario: Already answered on its card
- **WHEN** the user tapped batch 13's card, and then the planner runs `crew card answer batch/13` with the user's words in its pane
- **THEN** the command is refused, saying batch 13 was answered already, and nothing is recorded

### Requirement: A pane answer is one entry that closes its batch's card keys for good
A batch's answer in a pane SHALL be one run-record entry, `batch.answer`, on `batch/<n>`. It names the batch, the caller, its session, the transcript record the words were read from, and the words' length, and holds none of the words (`record.3`). The answer SHALL close every card key of batch `n` for good: a card posted under one of those keys afterwards does not open the batch again. Answering several batches in one sentence SHALL take one command per batch.

#### Scenario: Three batches in one sentence
- **WHEN** the user writes, in the planner's pane, one sentence approving batches 13, 14 and 15
- **THEN** the planner runs the command once for each batch with that sentence, and each batch is recorded answered on its own

### Requirement: A pane answer closes the batch's card on the host that holds it
`crew card answer batch/<n>` SHALL close the batch's card as answered, naming the user's words, when the planner holds the card open on the host where the command runs. When no card is held there, because it was posted from a host the main level has left, the batch SHALL be answered all the same. Its card SHALL be closed as answered, saying in whose pane and when, by the rail's sweep on the host that holds it, when it is found or raised again.

#### Scenario: The card held on this host
- **WHEN** the planner, on deneb, holds batch 16's card open, and answers batch 16 in its pane
- **THEN** the card is closed as answered with the user's words, and the batch's reading session ends

#### Scenario: The card on a host the main level has left
- **WHEN** batch 13's card was posted from mac-studio, the planner on deneb holds none, and the planner answers batch 13 in its pane
- **THEN** batch 13 is answered, the command says its card is held on mac-studio and is closed there by the rail's sweep, and the next rail read on mac-studio closes it "Answered in swancloud-planner's pane"

### Requirement: A batch answered in a pane is treated as one whose card was tapped
Once a batch is answered in a pane, crew SHALL treat it exactly as a batch whose card the user tapped. The planner's `crew card read batch/<n>` after the answer SHALL say in whose pane it was given, closing the card it holds and ending the batch's reading session. A bolt waiting on the batch SHALL be offered for landing as after a tap: the next rail read on its team's host raises its landing card once every unit's latest change has been in an answered batch.

#### Scenario: The bolt it held is offered
- **WHEN** bolt `y`'s only unanswered batch is 13, every unit has merged, and its verification is green, and batch 13 is answered in the planner's pane
- **THEN** the next rail read on `y`'s team's host raises `y`'s landing card, and its row carries the word to land

#### Scenario: The planner's wait was running
- **WHEN** the operator answers batch 16 in its pane, and the planner then runs `crew card read batch/16`
- **THEN** the read says batch 16 was answered in swancloud-operator's pane, without the words, and the card it holds is closed

### Requirement: The planner is told once that an answered batch card waits to be read
When the rail's refresh finds a batch's card answered and still open, crew SHALL tell the planner once, through `crew tell`, to run `crew card read batch/<n>`, with no word of the user's. It SHALL mark the card told only once the tell goes through, trying again at a later refresh when it does not, and SHALL NOT tell again a planner already told of the batch's reading. crew's refusal of the planner's `ack_answer` on a batch's card SHALL name the same command.

#### Scenario: Answered and not read
- **WHEN** the user taps batch 7's card, the planner replies in its thread and does not read it, and the rail refreshes twice
- **THEN** the planner is told once to run `crew card read batch/7`

#### Scenario: The planner is not up
- **WHEN** batch 7's card is answered and the refresh's tell to the planner fails
- **THEN** the card stays untold, and a later refresh tells the planner once it is up

#### Scenario: The planner acks the card itself
- **WHEN** the planner calls `ack_answer` on batch 7's card
- **THEN** crew refuses it, naming `crew card read batch/7`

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

### Requirement: A read batch whose card is not closed is closed by crew in the planner's name
When crew records a batch read and closes no card on the main level's host, because none is held, the card is lost, or Pending You refused its close, crew SHALL record its own close of the batch in the planner's name, saying what was read ("Read; no notes", "Read; 2 notes sent to their teams"). A batch recorded read so SHALL be closed for every read of batches: no row on the rail, no batch named on a landing row, no card raised for it, until a newer card is posted under its key.

#### Scenario: Sent while the card is lost
- **WHEN** batch 13's card is recorded lost, and the user then sends the session with two annotations, and the planner runs `crew card read batch/13`
- **THEN** the read prints both annotations as written and records crew's close of `batch/13` "Read; 2 notes sent to their teams"

#### Scenario: Sent while the card's close is refused
- **WHEN** the user sends batch 13's session, the planner runs `crew card read batch/13`, and Pending You refuses the close of its card
- **THEN** crew records its close of `batch/13` with what was read, and the card, its row gone, is withdrawn by a later rail read

### Requirement: A batch due is decided at the run record's tip as the planner is told
Before crew tells a drive's planner a batch is due, it SHALL decide again from the run record at the tip of the drive's branch, fetched then, so a batch delivered since the read it reckoned from leaves nothing due that the batch held. When the tip cannot be read, crew SHALL tell nothing, say why, and try again at the follower's next tick. A `batch.due` entry SHALL name each change it tells of, as `<unit>:<bolt>@<commit>`.

#### Scenario: A batch delivered between the read and the tell
- **WHEN** the follower's read finds five of wldn's changes due, and batch 7, holding those five, reaches wldn's branch before the planner is told
- **THEN** wldn's planner is not told and no `batch.due` is recorded, and once later changes make a batch due, the planner is told of them

#### Scenario: The tip cannot be read
- **WHEN** the follower's read finds a batch of wldn's due and `wldn/main` cannot be fetched
- **THEN** the planner is not told, crew says why, and the follower reckons wldn's batch again at its clock's next tick

### Requirement: A tell keeps the next one back only while its changes are due
A `batch.due` entry after a drive's last batch SHALL keep the next tell back only while a change it names is still due. An entry naming only changes a batch has since held, or that are no longer due, SHALL keep nothing back. An entry written before a `batch.due` named its changes SHALL be judged by the units it names.

#### Scenario: A tell that stands
- **WHEN** wldn's planner was told of five due changes and no batch has been delivered since
- **THEN** the planner is not told again while one of those five is still due

#### Scenario: An entry naming only changes a batch held
- **WHEN** wldn's record holds, after batch 7, a `batch.due` naming only changes batch 7 held, and five changes made since are due
- **THEN** wldn's planner is told a batch of the five is due

### Requirement: A summary written to a batch's report path is the reviewer's work
A summary written to a batch's report path since its last start SHALL be the reviewer's work, whatever crew read of its take. `crew review <label> --wait` SHALL record the batch from it and raise its card, even when the start was recorded refused. `crew review <label>` SHALL start no batch over a summary not yet recorded, and SHALL name `--wait`. From any state of a started batch, one of the two SHALL move it on, unless a question waits in the reviewer's pane.

#### Scenario: A summary written after a refused start
- **WHEN** batch 152's start is recorded refused, its reviewer took the batch after all and wrote its summary, and the planner runs `crew review boomdrive` and then `crew review boomdrive --wait`
- **THEN** `crew review` refuses, saying the reviewer is still reviewing and that `--wait` waits for its summary. `--wait` records batch 152 with the refused start's units, and raises its card

#### Scenario: No batch over a summary not yet recorded
- **WHEN** no reviewer is up, batch 7's summary is written since its start, no `review.batch` records it, and the planner runs `crew review wldn`
- **THEN** crew refuses, naming `crew review wldn --wait`, and starts no batch

### Requirement: A wait for a batch never started is refused
When the last batch is recorded and a change is still due a batch, `crew review <label> --wait` SHALL refuse, exiting non-zero and printing no summary, saying no batch is started for what is due and naming `crew review <label>`. With nothing due, it SHALL give the recorded batch's summary.

#### Scenario: The due batch was never started
- **WHEN** batch 7 is recorded, `x1`'s latest change has been in no batch, no batch is started since, and `crew review wldn --wait` runs
- **THEN** it refuses, naming `x1` and `crew review wldn`, and prints no summary

#### Scenario: Nothing due
- **WHEN** batch 7 is recorded, no change is due a batch, and `crew review wldn --wait` runs
- **THEN** it gives batch 7's summary at once

### Requirement: A batch taken late is never sent again, and a reviewer at work is pressed nothing
Before crew sends a standing reviewer's batch a second time, it SHALL read the reviewer's transcript for the first sending, past where the transcript ended when that sending was made. A first sending received there SHALL be taken and never sent again. A stop whose `/exit` the reviewer took as a message and went to work on SHALL press nothing more into it, and SHALL leave it running, saying so.

#### Scenario: A batch taken after crew's read of it
- **WHEN** crew's read of wldn-reviewer's transcript finds batch 3 not received after its first sending, and the reviewer takes it a second later
- **THEN** crew reads batch 3 taken before it sends again, and sends it no second time

#### Scenario: An ending /exit taken as a message
- **WHEN** `crew review wldn` ends wldn-reviewer while batch 3's text is still in its input, and Claude takes the text and the `/exit` as one message and goes to work
- **THEN** crew presses nothing more into it, leaves it running, says so, and starts no reviewer over it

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

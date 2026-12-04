# card-sessions Specification

## Purpose
A card that asks the user to read something links a plannotator session on that document, started by the card's owner on its own host without opening a browser there, reachable wherever the card is answered; what the user decides in the session reaches the owner as the card's answer, and the session ends when the card closes.

## Requirements

### Requirement: One session per card key
While a session started for a key, and for an old batch key a unit, is running, `crew card session` with that key and unit SHALL start nothing and print that session's link again.

#### Scenario: Run again after a restart
- **WHEN** the planner restarts and runs `crew card session batch/3` while the session it started before is still running
- **THEN** the command prints the same link, one session runs for batch 3, and the batch's folder is not written again

### Requirement: A batch's session opens its summary and every change whole, as one review
A `batch/<n>` card's session SHALL be one crit review of several files, in this order: the reviewer's summary, then for each unit in the batch's order its proposal, design, specs and tasks and any other Markdown file of its change, as read at the commit the batch read it at. Each file SHALL be opened whole, as its own path, never through a folder whose files the user must open one by one, and each file's name SHALL carry its unit.

#### Scenario: Two units from two teams
- **WHEN** batch 3 holds `x` of swb-1, on the box, and `z` of atl-1, on mac-studio, and the planner starts its session on mac-studio
- **THEN** the batch's folder holds `00-summary.md`, then `01-x-proposal.md` and the rest of `x`'s change, then `02-z-proposal.md` and the rest of `z`'s, each as it stood at the commit batch 3 read it at, and crit was given those files in that order

#### Scenario: A change's metadata
- **WHEN** a unit's change folder holds `.openspec.yaml` beside its Markdown files
- **THEN** the batch's folder and its session hold the Markdown files only

### Requirement: A batch's session is written on the main level's host
crew SHALL write a batch's session's files into the batch's own folder on the main level's host before it starts the session, and SHALL patch nothing of crit's.

#### Scenario: Written before the session starts
- **WHEN** the planner starts batch 3's session on mac-studio
- **THEN** every file crit is given is in batch 3's folder on mac-studio before crit starts

### Requirement: The rail says which sessions it ended
After its groups and its open cards with no row, `crew rail` SHALL list each session it ended on that read, with its card key, the unit for a batch card's, its drive, its host and whether its card was closed or its row gone, and SHALL name each host whose sessions it could not check, with why. When it ended nothing and checked every host, it SHALL print nothing about sessions.

#### Scenario: Two sessions ended
- **WHEN** a rail read ends the sessions of `proposal/4` and `batch/3`
- **THEN** the rail lists both, each with its host and why it was ended

#### Scenario: Nothing to end
- **WHEN** every recorded session's row and card are open
- **THEN** the rail says nothing about sessions

### Requirement: A session crew can't judge is kept
A rail read SHALL end no session whose row or card it cannot tell: none on a host that does not answer, which it names; no session for a card closed, and no batch card's, while the drive's run record cannot be read from its branch; and no session started less than two minutes before its host is checked, which a later read judges. A host that does not answer SHALL keep only the sessions on it: a card it posted or closed SHALL be judged from the branch like any other.

#### Scenario: The team's host is asleep
- **WHEN** chuck-herdr-alpha does not answer
- **THEN** the rail ends no session there, names chuck-herdr-alpha as not checked, and ends what it can judge elsewhere

#### Scenario: The record is read in part
- **WHEN** the drive's branch cannot be read
- **THEN** the rail ends no session for a card closed and no batch card's session, and still ends a session whose proposal's row is gone

#### Scenario: The host that closed a card is asleep
- **WHEN** a card the planner closed on macbook-pro is on `wldn/main` as closed, its session runs on mac-studio, and macbook-pro does not answer
- **THEN** the rail ends that session on mac-studio, its card read as closed

#### Scenario: A session just started
- **WHEN** the planner starts a session for a proposal opened after the rail's read began
- **THEN** that read leaves it running

### Requirement: A batch's or a long proposal's raise tries its reading twice
When a batch card's or a long proposal card's reading refuses to open as crew raises or changes the card, crew SHALL try it once more before building the card, at every point that raises or changes it. The card SHALL carry the second try's link, and be raised without its reading only when both tries refuse, with the second's reason. The first refusal SHALL be said in the command's output.

#### Scenario: The first start fails and the second opens
- **WHEN** `crew review --wait` raises batch 3's card, crit's first start of its reading ends before it gives its link, and its second start comes up
- **THEN** one session runs for `batch/3` on the main level's host, the posted card carries its link, and its `card.post` entry holds no reason

#### Scenario: Both starts fail
- **WHEN** both starts of proposal 4's reading end before they give their link as `crew plan propose` raises the card of proposal 4, which adds sixteen units
- **THEN** the card is raised without its reading, saying so with the second start's reason and naming `crew card session proposal/4`, no session of `proposal/4` is recorded, and the card's `card.post` entry holds that reason

#### Scenario: Every raise and change tries again
- **WHEN** proposal 4's card is changed by a rewrite or a conductor's agreement, or batch 3's card is posted again by the rail's sweep, and the first start of its reading fails
- **THEN** crew tries the reading a second time before it posts or changes the card

### Requirement: Starting a batch's or a proposal's reading changes its card
When `crew card session batch/<n>` or `crew card session proposal/<n>` starts the reading anew because none runs, crew SHALL change the card the planner holds open under the key in place to carry the new link while it waits on the user, with a change note saying its reading is open again, and SHALL leave a card the user has answered as it is, printing the link alone.

#### Scenario: A batch card raised without its reading
- **WHEN** batch 3's card was raised saying its reading could not be opened, and the planner runs `crew card session batch/3` once the cause has passed
- **THEN** a session starts on batch 3's folder, its link is printed, and the card, changed in place, carries that link

#### Scenario: A proposal card already answered
- **WHEN** the user has answered proposal 4's card, its session no longer runs, and the planner runs `crew card session proposal/4`
- **THEN** a new session starts and its link is printed, and the card is not changed and no new card follows it

#### Scenario: A session that still runs
- **WHEN** the planner runs `crew card session batch/3` while its session runs
- **THEN** the same link is printed and the card is not changed

### Requirement: The rail's refresh tells a reading's owner once that the user sent it
On each rail read and follower refresh, crew's sweep on each host SHALL tell the owner of each reading there that the user sent, approved or annotated, and the owner has not read, once, through `crew tell`, naming `crew card read <key>` and no word of the user's; it SHALL mark the reading told once the tell goes through, and try again at the next refresh when it does not. A reading closed undecided, read or told SHALL be told nothing.

#### Scenario: A landing's reading sent
- **WHEN** the user sends bolt `y`'s reading with one annotation, and the follower on swb-1's host refreshes
- **THEN** swb-1-conductor is told once that `land/y`'s reading was sent and to run `crew card read land/y`, the tell holds none of the annotation's words, and the next refresh tells nothing

#### Scenario: The owner is down
- **WHEN** the user sends batch 3's reading with notes while the planner is not up, and the refresh's tell to it fails
- **THEN** the reading stays untold, and the first refresh after the planner is up tells it

#### Scenario: Read before the refresh
- **WHEN** the planner runs `crew card read batch/3` after the user sent its reading and before any refresh
- **THEN** no refresh tells the planner of it

#### Scenario: Closed with no decision
- **WHEN** the user closes proposal 4's reading without approving or sending feedback
- **THEN** no refresh tells the planner anything

### Requirement: crew starts a reading session as it raises a batch's, a long proposal's or a landing's card
crew SHALL start a crit reading when it raises a batch's card, on the batch's folder, the reviewer's summary whole and every unit's whole change as read at its commit, given as one review, on the drive's main level's host; when it raises the card of a proposal with more than fifteen new units, on the proposal's page; and when it raises a bolt's landing card, on what the bolt brings to main, on the team's host.

#### Scenario: A batch card's session
- **WHEN** crew raises batch 3's card on the main level's host, for a batch of `x` and `z` from two teams' hosts
- **THEN** one crit review is running there on the batch's summary and both units' changes, no browser has opened, and the card carries its link on the host's link host

#### Scenario: A proposal card's session
- **WHEN** crew raises the card of proposal 4, which adds sixteen units
- **THEN** a session is running on proposal 4's page as `crew plan proposed 4` prints it, and the card carries its link

### Requirement: A card's reading session is linked first on its card and opens no browser
crew SHALL put the reading session's link in the card's words first and among its links. The session SHALL take the user's comments and Finish Review, and SHALL NOT open a browser on the host.

#### Scenario: A landing card
- **WHEN** crew raises bolt `y`'s landing card on swb-1's host, mac-studio, once `y` reads proven
- **THEN** one crit review is running there on what `y` brings to main, no browser has opened, and the card carries a link of the form `http://<mac-studio's link host>:<port>`

### Requirement: The session command gives a card's running link again and refuses a key with nothing to read
`crew card session <key>` SHALL print the running session's link for a batch's, a long proposal's or a landing's card key again, and SHALL refuse any other key, saying that card has nothing to read. A batch card posted before one card per batch was built, keyed `batch/<n>-<k>`, SHALL keep its sessions as they were until its card closes.

#### Scenario: A unit named with a batch's key
- **WHEN** the planner runs `crew card session batch/3 x`
- **THEN** it is refused, saying a batch has one reading session, on the whole batch, and no session is started

#### Scenario: A batch card posted under an old key
- **WHEN** the planner runs `crew card session batch/2-2 x` for an open card of batch 2 posted under that key before this change, and `x` is among its units
- **THEN** the session on `x`'s change runs as before on `x`'s team's host, and its link is printed

#### Scenario: A review card's session
- **WHEN** swb-1-conductor runs `crew card session review/x/abc1234`
- **THEN** it is refused as not a card key, since there is no review row, and no session is started

#### Scenario: A verify report's key
- **WHEN** swb-1-conductor runs `crew card session verify/x/20261013-1200`
- **THEN** it is refused, saying no row of the rail has that key, and no session is started

#### Scenario: A landing card's session asked for again
- **WHEN** swb-1-conductor runs `crew card session land/y` while that session runs
- **THEN** the command prints the same link, one session runs for `land/y`, and its files are not written again

### Requirement: No session is started for a key with no row or on a host other than its own
crew SHALL start no session, and SHALL say why, when the key is no row's or the row has nothing to read, when the batch's session would run on any host but the main level's, and when a landing's session would run on any host but the one its bolt's work runs on, as the runner that took it reported.

#### Scenario: A key whose row is gone
- **WHEN** the planner runs `crew card session batch/3` after batch 3's card was closed
- **THEN** it is refused as a key with no row, and no session is started

#### Scenario: A batch's session on another host
- **WHEN** wldn-ops on the box runs `crew card session batch/3 --label wldn`, and the drive's main level is on mac-studio
- **THEN** it is refused, naming mac-studio, and no session is started

#### Scenario: A landing's session on another host
- **WHEN** the planner on mac-studio runs `crew card session land/y --label wldn`, and the runner that took `y`'s work runs on the box
- **THEN** it is refused, naming the box as where `land/y`'s reading runs, and no session is started

### Requirement: No session is started for an unproven bolt, an unread document or a host with no link host
crew SHALL start no session, and SHALL say why, when a landing's bolt is not started or does not read proven, when the document is not on the host the session would run on or crew cannot read it whole, and when the host's teams file names no `link_host`.

#### Scenario: A landing card
- **WHEN** wldn-ops runs `crew card session land/y` while unit `b` of `y` has not merged
- **THEN** it is refused, saying `y` does not read proven and why, so its landing card is not raised and has no session

#### Scenario: No link host
- **WHEN** the planner runs `crew card session batch/3` on a host whose teams file gives no `link_host`
- **THEN** it is refused, saying the host's teams file names no link host for review links, and no crit is started

### Requirement: A card raised without its reading says why on its face, in the output and in the run record
When crew raises a batch's card, a long proposal's or a landing's and its session could not start, crew SHALL raise the card all the same, saying after its summary's first paragraph that its reading could not be opened, and why first in its details, and SHALL say why in the command's output. The run record's entry for the card's post or change SHALL hold why, as crew's own message.

#### Scenario: A unit's change crew cannot read
- **WHEN** crew raises batch 3's card and the host of `z`'s team does not answer
- **THEN** no session is started on the rest of the batch, and the card says `z`'s change could not be read and the reading could not be opened

#### Scenario: A link only the host can open
- **WHEN** crew raises batch 3's card on a host whose teams file gives `link_host` `localhost`, and crit gives the reading `http://localhost:19432`
- **THEN** crew keeps the session and raises the card carrying that link, saying nothing of a reading not opened

#### Scenario: A host with no link host
- **WHEN** crew raises batch 3's card on a host whose teams file gives no `link_host`
- **THEN** no crit is started, and the batch's card is raised saying its reading could not be opened, since the host names no link host for review links, and the command says so

#### Scenario: Why is kept in the run record
- **WHEN** bolt `y`'s landing card is posted, or changed when a merge moves its head, and its reading could not open because crit gave no link within its start time
- **THEN** the run record's `card.post` or `card.update` entry for `land/y` holds that reason in crew's words, beside the card's id and key

#### Scenario: A card whose reading opened records no reason
- **WHEN** bolt `y`'s landing card is posted and its reading opens
- **THEN** its `card.post` entry holds no reason, and the card carries the reading's link

### Requirement: A landing's card raised without its reading names how its conductor starts it
A landing's card raised without its reading SHALL also say that crew tries the reading again when the rail is read and name `crew card session land/<bolt>` as how the bolt's conductor starts it, the card then changing to carry its link, and the command's output SHALL name it too.

#### Scenario: A landing whose reading could not open
- **WHEN** crew raises bolt `y`'s landing card and crit is not on the team's host's path
- **THEN** the landing card is raised all the same, an approval as before, saying its reading could not be opened and why, that crew tries it again when the rail is read, and that the bolt's conductor starts it with `crew card session land/y`, after which the card carries its link; and the merge's wait says so, naming `crew card session land/y`

### Requirement: A batch's or a long proposal's card raised without its reading names how the planner starts it
A batch's card and a long proposal's, raised without their reading, SHALL say that crew tries the reading again when the rail is read and name `crew card session <key>` as how the planner starts it, the card then changing to carry its link, and the command's output SHALL name it too.

#### Scenario: A batch whose reading could not open
- **WHEN** crew raises batch 3's card and crit is not on the main level's host's path
- **THEN** the batch's card is raised all the same, saying its reading could not be opened and why, that crew tries it again when the rail is read, and that the planner starts it with `crew card session batch/3`, after which the card carries its link; and `crew review --wait` says so, naming `crew card session batch/3`

### Requirement: A batch's or a long proposal's read gives its session's decision beside the card's answer
`crew card read <key>`, run by the card's owner, SHALL give what the user decided in the key's session beside the card's answer, and print which: for a batch, the card's note and every annotation word for word, closing the card with the outcome and ending the session; for a long proposal, approved, annotated with every annotation, or closed by the user with no decision, the planner acting on it as on the card, and a decided session forgotten.

#### Scenario: Approved in the session
- **WHEN** the user opens the link on the card of a proposal of more than fifteen new units on the phone and presses Approve, and the planner runs `crew card read proposal/4`
- **THEN** the read prints `approved` for its reading beside the card's answer, and the planner acts on it as an approval on the card

#### Scenario: Annotated in the session
- **WHEN** the user annotates two passages of a proposal's page and sends them as feedback, and the planner runs `crew card read proposal/4`
- **THEN** the read prints `annotated` with both annotations and the user's words

#### Scenario: Annotated in a batch's session
- **WHEN** the user sends batch 3's session with two annotations and the planner runs `crew card read batch/3`
- **THEN** the command prints both annotations word for word, the card is closed "Read; 2 notes sent to their teams", and the session is ended

#### Scenario: Closed with no decision
- **WHEN** the user closes a long proposal's session without approving or sending feedback, and the planner runs `crew card read proposal/4`
- **THEN** the read says the session was closed with no decision, and the card is still the user's to answer

### Requirement: A landing's read gives its session's decision alone and leaves its card
`crew card read <key>`, run by the card's owner, SHALL give what the user decided in the key's session beside the card's answer, and print which: for a landing, `land/<bolt>`, run by the bolt's conductor on the team's host, the session's decision alone, annotations word for word as notes on the bolt's row and an approval said to land nothing, the card left as it is and the decided session forgotten so the next `crew card session land/<bolt>` starts it anew.

#### Scenario: Annotated in a landing's session
- **WHEN** the user annotates a line of bolt `y`'s diff in its landing's session, "this drops the retry", and sends it, and swb-1-conductor runs `crew card read land/y`
- **THEN** the read prints the annotation word for word as a note on `y`'s landing row, the landing card is still open and unanswered, and `crew card session land/y` then starts a new session

#### Scenario: Approved in a landing's session
- **WHEN** the user presses Approve in bolt `y`'s landing's session and swb-1-conductor runs `crew card read land/y`
- **THEN** the read says the reading was approved and that this lands nothing, the card's approval being the word to land, and nobody is told to land `y`

#### Scenario: Nothing decided yet
- **WHEN** swb-1-conductor runs `crew card read land/y` while its reading runs and the user has sent nothing from it
- **THEN** the read says the reading waits on the user, and nothing is forgotten or ended

### Requirement: A decision waits for the next read, and no process waits on a session
A decision reached in a key's session while nobody read SHALL be given by the next read of that key. crew SHALL keep no process waiting on a session or a card: `crew card wait` SHALL be refused at once, naming `crew card read <key>`, with nothing started.

#### Scenario: Decided while the owner was down
- **WHEN** the user taps batch 3's card while the planner is restarting, and the restarted planner runs `crew card read batch/3`
- **THEN** the read prints the card's note, if any, at once and closes the card

#### Scenario: The old wait run
- **WHEN** an agent runs `crew card wait batch/3`
- **THEN** it is refused at once, naming `crew card read batch/3`, and no process is left running

### Requirement: A card's session ends when crew closes or withdraws the card
When crew closes or withdraws a card, the session started for its key SHALL be ended, and the rail's sweep SHALL end the session of any closed card or gone row. `crew card end <key>` SHALL end it as well.

#### Scenario: A review card closed after approval
- **WHEN** batch 3's card is closed by the planner's `crew card read batch/3` after the user's comments
- **THEN** the crit review for `batch/3` is no longer running, and its link no longer opens

#### Scenario: A card withdrawn when its row ends
- **WHEN** crew withdraws the card of a long proposal because the planner dropped it
- **THEN** the session for its key is ended

#### Scenario: A batch card tapped on the phone
- **WHEN** the user taps batch 3's card, the planner is woken, and it runs `crew card read batch/3`
- **THEN** the session for `batch/3` is no longer running, and its link no longer opens

#### Scenario: A bolt landed
- **WHEN** `crew bolt land y` closes `y`'s landing card on swb-1's host
- **THEN** the session for `land/y` is no longer running there, and its link no longer opens

#### Scenario: A landing held for a fix
- **WHEN** swb-1-conductor starts a fix on bolt `y` and crew withdraws its landing card, held for the fix
- **THEN** the session for `land/y` is ended with it, and the card raised once `y` reads proven again carries a new session's link

### Requirement: Each rail read ends the sessions crew started for closed cards and gone rows
Each time `crew rail` runs, and each time the host's follower refreshes after a state tip or a kit it read has moved, whether a job of the host's or a rail tab runs it, crew SHALL end, on every host of each drive read, each session it started for a card key whose row is gone, or whose card the run record holds as closed with no card open under the key. It SHALL end only sessions it recorded, by the processes it recorded at their start.

#### Scenario: A verify card's session from before
- **WHEN** the session crew started for `verify/x/20261009-1412`, before a verify report had no row, still runs on chuck-herdr-alpha
- **THEN** the next `crew rail`, run on mac-studio, ends that session, since no row has its key, and its link no longer opens

#### Scenario: A proposal approved in the app
- **WHEN** the user approves proposal 4 on its card, the planner runs `crew plan approve 4` but its session lost Pending You's tools before it closed the card
- **THEN** the next rail read ends the session for `proposal/4`, since its row is gone

#### Scenario: A card closed while its row stays
- **WHEN** the planner closed card `proposal/4` with `ack_answer`, its hook could not end the session, and proposal 4 is still open
- **THEN** the next rail read ends that session

#### Scenario: A row with no card yet
- **WHEN** the planner started the session for `proposal/4` and has not yet posted its card
- **THEN** a rail read leaves the session running

#### Scenario: A session crew did not start
- **WHEN** the user runs crit by hand on a closed proposal's page on mac-studio
- **THEN** no rail read ends it

#### Scenario: A batch card's sessions on another host
- **WHEN** the planner closed card `batch/3-1` on mac-studio, and the session for its unit `y` still runs on chuck-herdr-alpha
- **THEN** the next rail read ends `y`'s session there

#### Scenario: Swept with no tab open
- **WHEN** the planner closed card `proposal/4` and its session still runs, and the host's follower runs as a job of the host's with no rail tab open
- **THEN** the follower's next refresh ends that session

### Requirement: A refresh with nothing moved sweeps only the hosts whose readings moved or went unchecked
A refresh after no state tip and no kit moved SHALL sweep sessions only on a host whose card readings folder moved since its last read, as the follower's check last asked it, or that the last refresh could not check, and on no other host.

#### Scenario: A host the last sweep missed
- **WHEN** the follower's last refresh could not check chuck-herdr-alpha's sessions, and nothing has moved since
- **THEN** the next refresh asks chuck-herdr-alpha alone to end its sessions, and asks no other host

#### Scenario: A reading sent on one host
- **WHEN** the user sends back a reading on chuck-herdr-alpha, and nothing else has moved since mac-studio's follower last read
- **THEN** the follower's next refresh that asks chuck-herdr-alpha, at the next move there or within ten minutes, asks chuck-herdr-alpha alone to sweep its card sessions, and asks no other host

### Requirement: A landing's reading runs on its bolt's host and moves with its head
A bolt's reading, keyed `land/<bolt>`, SHALL run on the host its work runs on, as the runner that took it reported, in the kit's folder there, while the bolt is a row of its kit's landings card, and its link SHALL be carried on that row. When a merge moves the bolt's head, crew SHALL end the session on the old head and start one on the new head before the row changes, and the card, changed in place, SHALL carry the new link.

#### Scenario: A merge moves the head
- **WHEN** bolt `y` is a row of `land/crew` with a session on head `abc1234`, and a fix merges into `y` at `def5678`
- **THEN** the session on `abc1234` is no longer running, one on `def5678` is, and `land/crew`, changed in place saying `y`'s head is now `def5678`, carries the new session's link on `y`'s row

#### Scenario: A bolt that is no row
- **WHEN** wldn-ops runs `crew card session land/y` while `y` does not read proven
- **THEN** it is refused, saying `y` is no row of crew's landings card and what it waits on, and nothing is started

### Requirement: The session command puts a landing's link on its card while the card waits
When `crew card session land/<bolt>` starts the session anew because none runs, or gives a running session's link again while the run record shows the kit's card standing without a row's reading, crew SHALL change the kit's open card in place to carry the link while it waits on the user, and SHALL leave a card the user has answered as it is, printing the link alone.

#### Scenario: Started again after a restart
- **WHEN** the bolt's host restarted, `land/y`'s session no longer runs, and wldn-ops runs `crew card session land/y` while `land/crew` waits on the user
- **THEN** a new session starts on `y` at its head, its link is printed, and `land/crew`, changed in place, carries that link on `y`'s row

#### Scenario: A card raised before landings had a reading
- **WHEN** bolt `y`'s row on `land/crew` carries no link, and wldn-ops runs `crew card session land/y`
- **THEN** a session starts on `y` at its head, and the open card is changed in place to carry its link on `y`'s row

#### Scenario: A card already approved
- **WHEN** the user has sent `land/crew`, `y`'s session no longer runs, and wldn-ops runs `crew card session land/y`
- **THEN** a new session starts and its link is printed, and the card is not changed and no new card follows it

#### Scenario: A running session whose row never got its link
- **WHEN** `land/crew` was posted with `y`'s row standing without its reading, a later try started `y`'s session but the card's change was refused, and wldn-ops runs `crew card session land/y` while that session runs and the card waits on the user
- **THEN** the same link is printed, no new session starts, and `land/crew`, changed in place, carries that link on `y`'s row

#### Scenario: A running session on a card that carries it
- **WHEN** wldn-ops runs `crew card session land/y` while its session runs and `land/crew` already carries every row's link
- **THEN** the same link is printed and the card is not changed

### Requirement: A landing's row tries its reading once more on the bolt's host
When a bolt's reading refuses to open as crew puts its row on the kit's landings card or changes it, crew SHALL try once more as `crew card session land/<bolt>` would, on the host the bolt's work runs on: the kit's main fetched in its folder there, the bolt's landing read afresh, and its reading opened again. A failed fetch SHALL be said and SHALL NOT stop the second try.

#### Scenario: The bolt no longer reads proven at the second try
- **WHEN** the first start of bolt `y`'s reading fails and, read afresh, `y` no longer reads proven
- **THEN** crew does not try again, and `y` is no row of the card

#### Scenario: Every raise and change tries again
- **WHEN** `y`'s row is put on the card again after a fix, by the rail's sweep, or at a preview's end, and its first start fails
- **THEN** crew tries the reading a second time before the card is posted or changed, as at a merge's end

### Requirement: A landing's row carries the second try's link, and stands without a reading only when both refuse
The bolt's row SHALL carry the second try's link, and be on the card without a reading only when both tries refuse, with the second's reason.

#### Scenario: The first start fails and the second opens
- **WHEN** the merge's end makes bolt `y` a row of `land/crew` and crit's first start of its reading ends before it gives its link, and its second start comes up
- **THEN** one session runs for `land/y` on the bolt's host, and `y`'s row on the posted card carries its link

#### Scenario: Both starts fail
- **WHEN** both starts of bolt `y`'s reading end before they give their link
- **THEN** `y`'s row is on the card without a reading, saying so with the second start's reason and naming `crew card session land/y` as main-level ops's act, and no session of `land/y` is recorded

### Requirement: Each rail read tries the reading of a waiting card on this host that stands without it
On each rail read, crew's sweep SHALL try the reading of each batch card, long proposal card and kit's landings card posted on this host that waits on the user and that the run record shows standing without its reading, or a row's, its last post, change or try of the reading having refused to open it. A card whose last try refused under ten minutes before SHALL be left for a later read. The rail SHALL list each such try with what came of it.

#### Scenario: A try that fails is left for later
- **WHEN** a rail read tries proposal 4's reading and it refuses, and another rail read comes five minutes later
- **THEN** the first read lists `proposal/4` as left with why, and the second does not try it

#### Scenario: A landings card's try that fails is left for later
- **WHEN** a rail read raises `land/crew` again and `y`'s reading still refuses, and another rail read comes five minutes later
- **THEN** the first read lists `land/crew` as left with why, the card's change records why, and the second read does not try it

#### Scenario: A card whose reading opened since
- **WHEN** batch 3's card was posted without its reading, and the planner's `crew card session batch/3` has since changed it to carry its link
- **THEN** no rail read tries batch 3's reading

#### Scenario: A card the user has answered
- **WHEN** batch 3's card was posted without its reading and the user has sent it back
- **THEN** no rail read tries its reading

#### Scenario: A landings card on another host
- **WHEN** `land/crew` stands without a row's reading, posted on the box, and the rail is read on mac-studio
- **THEN** that read does not try it

### Requirement: The sweep tries a reading as the session command does, and a landings card's by raising it again
crew's sweep SHALL try a batch's and a proposal's reading as `crew card session <key>` does, a landings card's by raising it again, which tries each row's reading as `crew card session land/<bolt>` does, on the host of the team holding the bolt with the bolt read afresh; each changing the card to carry the link.

#### Scenario: A batch card raised without its reading
- **WHEN** batch 3's card was posted with its reading refused twenty minutes ago, the card waits on the user, and crit now starts on the planner's host
- **THEN** the next rail read on that host starts batch 3's reading, changes the card in place to carry its link, and lists `batch/3` as its reading opened

#### Scenario: A landings card raised without a row's reading
- **WHEN** `land/crew` was posted on the main level's host with `y`'s reading refused twenty minutes ago, the card waits on the user, and crit now starts on swb-1's host, which holds `y`
- **THEN** the next rail read on the main level's host raises `land/crew` again, which starts `y`'s reading at its head on swb-1's host, changes the card in place to carry its link, and lists `land/crew` as its rows' readings opened

### Requirement: A try of a card's reading outside its card's post or change appends one entry
Each try of a batch's, a long proposal's or a bolt's reading that is not part of its card's post or change, by `crew card session` starting it anew or by the rail's sweep, SHALL append one `card.reading` entry to the run record on the reading's key, in the name of its owner, the planner's for a batch's and a proposal's and main-level ops's for a bolt's, `land/<bolt>`, done, or refused with crew's own message saying why.

#### Scenario: A try that refuses
- **WHEN** the rail's sweep tries batch 3's reading and crit gives no link within its start time
- **THEN** a `card.reading` entry for `batch/3` holds that reason in crew's words, and the card is not changed

#### Scenario: A link given again
- **WHEN** the planner runs `crew card session batch/3` while its session runs
- **THEN** no entry is appended

#### Scenario: A landing's reading started by hand
- **WHEN** wldn-ops runs `crew card session land/y`, no session of `land/y` runs, and the reading opens
- **THEN** a done `card.reading` entry for `land/y` is appended in wldn-ops's name

#### Scenario: A landing's try off the host its work runs on
- **WHEN** the planner on mac-studio runs `crew card session land/y --label wldn`, and the runner that took `y`'s work runs on the box
- **THEN** it is refused as before, and no entry is appended, since no reading was tried

### Requirement: The sweep's try of a landings card is its raise, recorded as the card's change
The sweep's try of a kit's landings card SHALL be its raise, recorded as the card's change.

#### Scenario: The sweep tries a landings card by raising it
- **WHEN** the rail's sweep tries the reading of `land/crew`, a kit's landings card, and the reading of `batch/3`
- **THEN** it raises `land/crew` again, its note saying its reading is open again, and tries `batch/3`'s reading as `crew card session batch/3` does

### Requirement: A reading's link names the host's link host
crew SHALL start a card's reading as a crit review that opens no browser, listening where the teams file's `link_host` names: on loopback for `localhost`, its link `http://localhost:<port>`, and on the named host otherwise, its link `http://<link_host>:<port>`. A reading on `localhost` SHALL never be refused for its link, and no variable of the environment crew runs in SHALL move where a reading listens, the link it gives or its port.

#### Scenario: A Mac that keeps its links local
- **WHEN** the teams file gives `link_host` `localhost` and crew raises batch 3's card
- **THEN** one crit review runs on batch 3's files, no browser has opened, and the card carries `http://localhost:<port>`

#### Scenario: A host on the tailnet
- **WHEN** the teams file gives `link_host` `mac-a.tail1234.ts.net` and crew raises batch 3's card
- **THEN** the crit review listens on that name and the card carries `http://mac-a.tail1234.ts.net:<port>`

#### Scenario: An environment naming crit's listen host, link or port
- **WHEN** the teams file gives `link_host` `localhost` and crew raises batch 3's card from a shell that sets `CRIT_HOST=0.0.0.0`, `CRIT_PUBLIC_URL=http://elsewhere.example:9`, `CRIT_ALLOW_UNAUTHENTICATED_NETWORK=1` and `CRIT_PORT=19440`
- **THEN** crit is started with none of the four, its review listens on loopback, and the card carries `http://localhost:<port>` on a port of crew's range

### Requirement: A reading's decision is the user's Finish Review in crit
crew SHALL read a reading's decision from its crit review's end: `approved: true` is approved, `approved: false` is annotated, its unresolved comments read as the reading's notes, and a review that ended with neither is dismissed. A review still running SHALL have no decision.

#### Scenario: Finished with comments
- **WHEN** the user leaves two comments on batch 3's reading and clicks Finish Review
- **THEN** the planner's `crew card read batch/3` gives the reading annotated, with both comments as its notes

#### Scenario: Finished with none
- **WHEN** the user clicks Finish Review on bolt `y`'s reading with no comment
- **THEN** `crew card read land/y` gives the reading approved, and lands nothing

#### Scenario: Ended unfinished
- **WHEN** batch 3's crit review ends without the user finishing it
- **THEN** the reading is dismissed, and the next session crew starts for `batch/3` is a new one

### Requirement: A reading takes a free port of crew's range wherever it is started
crew SHALL start every card's reading on the first port of its own range, 19432–19451, that no reading crew recorded on the host holds and that is free, whether crew runs in an agent's pane, in a shell outside any agent, or in a raise within another command. No environment variable SHALL change the range.

#### Scenario: Started from a shell outside any agent
- **WHEN** the user runs `crew card session batch/13` on the main level's host from a shell, while a landing card's reading holds port 19432
- **THEN** batch 13's reading starts on 19433, and the command prints its link on that port

#### Scenario: Started from an agent's pane
- **WHEN** a conductor's merge puts bolt `y` on its kit's landings card in an agent's pane, while two other readings hold 19432 and 19433
- **THEN** `y`'s reading starts on 19434, and its row on the card carries that link

#### Scenario: An environment naming a port
- **WHEN** crew starts a batch's reading where the environment gives `CRIT_PORT=19440`
- **THEN** the reading starts on the first free port of crew's range, 19432 when none is held

### Requirement: A review never outlives its card
crew SHALL keep the pids of the processes a card's reading starts, the crit command it runs and crit's review, and SHALL end the reading by them, each with its process group, SIGTERM then SIGKILL after a grace, when its card closes or its row goes, whatever crit lists. A recorded process that no longer runs, or no longer leads the session it was started as, SHALL be left alone; a key with no reading ends nothing and is not an error.

#### Scenario: A reading finished with comments
- **WHEN** the user finishes batch 3's reading with comments, so crit's command ends and its review serves on, and the planner's `crew card read batch/3` closes its card
- **THEN** crew ends the review by the pid it recorded, its process group with it, and no process of batch 3's reading runs

#### Scenario: A review that ignores SIGTERM
- **WHEN** the review crew ends is still there five seconds after SIGTERM
- **THEN** crew sends its process group SIGKILL

#### Scenario: A process that is not crew's
- **WHEN** the pid recorded for a key no longer runs, or now names a process that leads no session of its own
- **THEN** crew signals nothing and forgets the key's session

### Requirement: A landing's reading is the bolt's range against main, as one review
A `land/<bolt>` card's reading SHALL be one crit review of the bolt's commit range in the folder its head is in, from where the bolt last met main to its head, so its diff, every unit's and chore's change among it, opens as crit shows it, cut nowhere.

#### Scenario: A bolt of two units and a chore
- **WHEN** bolt `y` holds units `a` and `b`, both archived on its branch, and chore `c`, and crew raises its landing card at head `def5678`
- **THEN** the reading is one crit review of `y`'s range to `def5678`, which holds `a`'s and `b`'s changes and `c`'s code

#### Scenario: Main moved since the bolt was cut
- **WHEN** main has had two landings since bolt `y` last met it
- **THEN** `y`'s reading holds only what `y` brings, from where `y` last met main to its head, and none of those landings' changes

#### Scenario: A large change
- **WHEN** bolt `y` changes `vendor/bundle.js` by 2.5 MB
- **THEN** `y`'s reading is the one review of its range, and crew writes no file of the diff

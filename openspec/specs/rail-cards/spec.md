# rail-cards Specification

## Purpose
Each decision on the rail reaches the user as one Pending You card from the agent that owns it, answered on the Mac or the phone, kept true by crew's own events, and shown on the rail so a stale card is seen at once.

## Requirements

### Requirement: The rail names an open card whose row is gone
After its groups, `crew rail` SHALL list each card its sweep withdrew or closed on this read, with its key, its owner and why (its row is gone, its asker ended), and each card it posted again as lost. An open card whose row is gone that the sweep did not close SHALL be listed with what keeps it: the words of the refusal of its last close, where its last close was refused, else that a later rail read on its host closes it.

#### Scenario: A forgotten card
- **WHEN** proposal 4 was approved from the planner's pane and its card `proposal/4` is still open
- **THEN** the next rail read closes it with the approval's outcome and lists it, "closed: its proposal was applied"

#### Scenario: A withdrawn card
- **WHEN** bolt `y` was dropped while `land/y`'s card was open
- **THEN** the rail withdraws the card and lists it, "withdrawn: its bolt was dropped"

#### Scenario: A card whose close was refused
- **WHEN** `batch/40`'s card is open with its batch answered, and its last close was refused "Pending You refused the close: the service is down"
- **THEN** the rail lists `batch/40` among the open cards whose row is gone with those words, and does not say a later read closes it

### Requirement: The check refuses what it cannot read, and only for crew's sessions
crew's hook SHALL run only in a session with `CREW_AGENT` set, and SHALL refuse a card's post, change or close, or an area's making, when it cannot read the agent's drive, the teams file, or crew's record of its cards, the run record on this host that holds the key of the card a change or close names, naming what it could not read and saying to try again later, never letting a call through on a guess. It SHALL read no plan and fetch no state branch. The user's own sessions SHALL be untouched.

#### Scenario: The plan cannot be read
- **WHEN** swb-1-conductor posts a question under `ask/swb-1-conductor/hold-the-macs` while the drive's state branch cannot be fetched
- **THEN** the call goes through: the hook reads no plan, and judges the key by its form alone

#### Scenario: crew's record of its cards cannot be read
- **WHEN** swb-1-conductor calls `cancel_request` for its card `req_q1` and the hook cannot read the drive's run record on this host
- **THEN** the call is refused, "crew could not check this card: <why>. Try it again later.", and nothing is closed

#### Scenario: The user's own session
- **WHEN** a session with no `CREW_AGENT` calls `post_request`
- **THEN** the hook does nothing, and the call goes through as Pending You ships it

#### Scenario: The agent's role cannot be read
- **WHEN** a crew session's `CREW_AGENT` names no role the teams file knows and the agent calls `post_request`
- **THEN** the call is refused, naming the agent and saying only a conductor, the planner, main-level ops and the design agent ask the user on a card, and nothing is posted

### Requirement: crew's card commands refuse what they cannot do, in the words that say why
A card act Pending You refuses SHALL be refused in Pending You's own words and recorded as the act refused, and SHALL refuse nothing of the event it was raised for. When the host is not signed in to Pending You, or Pending You cannot be reached or does not answer within 60 seconds, the act SHALL be recorded as not posted, the command SHALL say so, and the event SHALL stand. A reply that lacks the card's or the area's id SHALL be recorded as unread, never taken as empty.

#### Scenario: Pending You refuses the card
- **WHEN** Pending You refuses a card crew posts with "Approve requests give their risk in approve.risk."
- **THEN** the command says so in those words, the run record has a `card.post` entry with that refusal and no card, and the event it was raised for stands

#### Scenario: The host is not signed in
- **WHEN** the host has no Pending You sign-in and `crew ops offer` runs
- **THEN** the offer is recorded, no card posts, and the command says this computer is not signed in to Pending You

### Requirement: A batch's card names every unit and links its session
A batch's card's words SHALL name every unit of the batch with its team and hold each unit's opening paragraph from the reviewer's summary as prose, with no code block, and it SHALL have one link, to the batch's reading session, in its words first and among its links.

#### Scenario: Six units named
- **WHEN** crew raises the card for batch 2 holding six units of two teams
- **THEN** its background names all six with their teams and paragraphs as prose, and its one link opens the batch's session

### Requirement: No card of crew's asks a question in words
None of the six cards crew builds SHALL ask a question in words: no `text` field and no question of kind `text`, since Pending You makes every question required and the card's note is where the user's words go. A question card an agent asks is its asker's and may.

#### Scenario: A proposal card with a text question
- **WHEN** crew builds the card for proposal 4
- **THEN** it has no question of kind `text`: the approval, the unit questions and the note

### Requirement: A card's picture is uploaded
A picture a crew card needs, the proposal's drawing of each bolt once approved, SHALL be an artifact of kind `image` posted with `upload: true`, the file then put to the upload URL Pending You returns for it with the file's content type, so the user sees the picture; never an artifact of kind `path`. A question card's image SHALL be uploaded the same way by its asker.

#### Scenario: A screenshot on a card
- **WHEN** a conductor's question card needs a screenshot of a page
- **THEN** the card holds one artifact of kind `image` posted with `upload: true`, the conductor puts the image to the upload URL the post returned with its content type, and the user sees the picture on the card, with no path of the image anywhere on it

### Requirement: A proposal's card carries its change as text
A proposal's card SHALL carry its change as an artifact of kind `code` with lang `text`, its lines crew's text of the change, each at most forty characters, so it reads in monospace on a phone without wrapping.

#### Scenario: A proposal's change as text
- **WHEN** crew raises the card for proposal 4, which drops a unit and adds two
- **THEN** the card carries the new and dropped units' paragraphs as Markdown, the uploaded picture, and a `code` artifact of lang `text` holding the change, each line at most forty characters, and no link to a session

### Requirement: A row's card lost to its owner is posted again
A card Pending You answers "not found" to the host's connection is lost: the host signed in anew. On the next rail read, while the row still waits, crew SHALL post the row's card again under the row's key, in the row's form, its summary saying that an older copy is dead, to dismiss it in the app, and that this card is the one to answer, and SHALL take the newer card as the row's. A lost card whose row is gone SHALL be posted again by nobody.

#### Scenario: The host signed in again
- **WHEN** the host runs `pendingyou-signin` while `proposal/17`'s card is open, and the rail is read
- **THEN** crew posts a new card under `proposal/17`, whose summary says an older copy of this card is dead, to dismiss it in the app, and to answer this one, and the rail shows the new card's id as the row's

#### Scenario: A close that finds nothing
- **WHEN** `crew plan approve 9` closes proposal 9's card and Pending You answers "not found"
- **THEN** crew posts no card for it, since the row no longer waits, records the close as lost, and goes on

#### Scenario: A lost landing card
- **WHEN** bolt `y` waits to land and `land/y`'s card reads "not found" when a fix moves the head and crew changes the card
- **THEN** crew posts the landing card again under `land/y`, an approval of risk high naming the bolt, its summary saying the older copy is dead and this one is the one to answer

#### Scenario: A lost operations card
- **WHEN** `deploy/dev`'s card reads "not found" while the deploy's offer still waits
- **THEN** the next rail read posts the deploy's card again under `deploy/dev`, its summary saying the older copy is dead and this one is the one to answer

### Requirement: The design agent posts a record's card under its record key
A record's card SHALL be raised by crew through `crew record <kit> <number> --proposed`, keyed `record/<kit>/<number>`, where `<kit>` is the name of a kit one of the drive's teams builds and `<number>` the record's four digits, in the design agent's name; the design agent SHALL post none itself, and no agent SHALL post under a record key. A kit that is not the drive's SHALL be refused naming the drive's kits.

#### Scenario: The design agent posts a record's card
- **WHEN** wrnl-design runs `crew record atlas-kit 21 --proposed`, and atlas-kit is built by one of wrnl's teams
- **THEN** one card keyed `record/atlas-kit/0021` is open in wrnl-design's name, and the run record has a `card.post` entry on `record/atlas-kit/0021` with that key

#### Scenario: A kit outside the drive
- **WHEN** wrnl-design runs `crew record flywheel-next 3 --proposed`, and no team of wrnl builds flywheel-next
- **THEN** the command is refused, naming wrnl's kits, and nothing is posted

#### Scenario: Another agent posts under a record key
- **WHEN** wrnl-planner or a conductor calls `post_request` with a key `record/atlas-kit/0021`
- **THEN** the call is refused before it reaches Pending You, saying a record's card is crew's

#### Scenario: The design agent posts under any other key
- **WHEN** wrnl-design calls `post_request` with the key `proposal/1`
- **THEN** the call is refused, saying a proposal's card is crew's; a key of its own for a question goes through

### Requirement: A record key is checked against the teams file alone
`crew record`'s check of the kit SHALL read nothing beyond the teams file.

#### Scenario: Checked with the plan unread
- **WHEN** wrnl-design runs `crew record atlas-kit 21 --proposed` while wrnl's plan can't be read
- **THEN** the card is raised on the teams file alone

### Requirement: A record card's acts are recorded on the record
A record card's acts SHALL be recorded in the run record on `record/<kit>/<number>` with the card's key in `Key`, and closing one SHALL end no reading.

#### Scenario: A record's card closed
- **WHEN** wrnl-design runs `crew record atlas-kit 21 --accepted` once the user said yes
- **THEN** the run record has a `card.close` entry on `record/atlas-kit/0021` with that key, and no reading is ended

### Requirement: The rail lists open record cards apart
After its groups, `crew rail` SHALL list each open record card under a heading of its own, with its key, the design agent and when it was raised, and SHALL NOT list it among the cards whose row is gone.

#### Scenario: A record waiting on the user
- **WHEN** `record/atlas-kit/0021`'s card is open
- **THEN** `crew rail` lists it under the record heading, in wrnl-design's name, and not among the cards whose row is gone

#### Scenario: A record answered
- **WHEN** that card has been closed
- **THEN** `crew rail` no longer lists it

### Requirement: A deploy's card is a high approval
A deploy's card SHALL be an `approve` of risk high, not reversible, because irreversible, naming the environment and the commit; its summary SHALL count the landings since the environment's last deploy and name the environments before and after it, and its details SHALL hold the landings' subjects. It SHALL follow its environment's last deploy card when the user declined that card, and otherwise no card.

#### Scenario: Three landings since srv's last deploy
- **WHEN** the deployer offers srv `c882cff` with git-cliff's notes for `6aed25c..c882cff` and two steps, and srv runs `6aed25c`
- **THEN** the card's approve block has risk high and reversible false, its summary counts three landings and says the box follows on its own and mac-studio is offered after srv, its face holds the notes as handed and the two steps with their doers, and its details name landings #16, #17 and #18

#### Scenario: A head a landing card put on main
- **WHEN** crew raises srv's deploy card for a head that landing #24's card put on main
- **THEN** the card follows no card, and its details name landing #24

### Requirement: A raised card is adopted by its owner
The command that raises a card SHALL print the card's id and the line that adopts it, `call get_request (requestId <id>, name <role>)`, and when the card is raised outside its owner's turn, a landing found on a rail read or the deployer's offer, SHALL tell the owner that line with `crew tell`.

#### Scenario: A deploy offered by the deployer
- **WHEN** the deployer runs `crew ops offer srv --to abc1234`
- **THEN** one card keyed `deploy/srv` is open in main-level ops's name, and main-level ops is told `call get_request (requestId <id>, name <role>)` by `crew tell`

#### Scenario: A proposal's card in the planner's own shell
- **WHEN** the planner's `crew plan propose` raises proposal 4's card
- **THEN** the command prints the card's id and `call get_request (requestId <id>, name <role>)`, and no tell is sent

### Requirement: A question whose asker is gone is withdrawn
On each rail read crew SHALL withdraw, under the host's connection, every open question card whose asker herdr no longer lists as an agent, with the reason naming the asker, and SHALL say so.

#### Scenario: A conductor's question outlives it
- **WHEN** crw-3-conductor's question card is open and crw-3's team is closed
- **THEN** the next rail read withdraws it with "crw-3-conductor ended; ask again if it still matters"

### Requirement: A deploy's card carries the kit's release notes and steps as the deployer hands them
A deploy's card's face SHALL carry the kit's release notes for exactly the range since the environment's last deploy, as the deployer hands them to `crew ops offer --notes <file>`, as inline Markdown, and the range's after-deploy steps with their doer, the user's, an agent's or held, as a text list, as the deployer hands them with `--steps <file>`; crew SHALL write no notes of its own, and an offer handed none SHALL give the landings' subjects alone.

#### Scenario: A kit that hands no notes
- **WHEN** the deployer offers mac-studio `c882cff` with no `--notes` and no `--steps`
- **THEN** the card's face gives the landings since mac-studio's last deploy by subject, and says the kit handed no release notes

### Requirement: A held step's card is a choice of when
A step an agent can do that the change marked held for the user's word SHALL be a choice between now, when the host is quiet (recommended) and skip, each with its consequence; the agent SHALL do it at once or at the quiet moment as the user picks, or record it declined on skip.

#### Scenario: A restart held for the user's word
- **WHEN** the deployer records a step with doer main-ops marked held
- **THEN** the card is a choice of now, when quiet and skip, when quiet recommended with "no stage is cut", now with the stages it cuts, and the step runs when the user picks

### Requirement: crew raises a row's card at its event
crew SHALL build and post each rail row's card itself, from the facts of the event that makes the row, by the command that makes or reads the event, through the fleet's `pendingyou mcp --app claude-code` under the host's sign-in, in the name of the role whose row it is, with the row's key as the card's idempotency key. No crew agent SHALL write, post or close a row's card.

#### Scenario: A proposal accepted into the plan
- **WHEN** the planner runs `crew plan propose <file>` and the proposal is accepted as number 4
- **THEN** one card keyed `proposal/4` is open, asked in the planner's name, built by crew from the plan and the proposal, and the command prints its id and `call get_request (requestId <id>, name <role>)`

#### Scenario: A bolt reads proven at the merge's end
- **WHEN** the merge of bolt `y`'s last unit is recorded, every unit's latest change has been in a batch the user has answered and sluice's verdict at `y`'s head is green
- **THEN** one card keyed `land/y` is open in `y`'s conductor's name, and a rail read moments later posts nothing more

#### Scenario: A batch's summary delivered
- **WHEN** the reviewer delivers batch 7's summary and the planner's `crew review --wait` returns
- **THEN** crew starts the batch's reading session and one card keyed `batch/7` is open in the planner's name

#### Scenario: Pending You refuses the card
- **WHEN** `crew plan propose` accepts proposal 5 and Pending You refuses its card
- **THEN** the proposal is in the plan, the run record has a `card.post` entry on it marked refused in Pending You's words, the command says so, and the rail shows the row with no card and the refusal

#### Scenario: The host is not signed in
- **WHEN** the host has no Pending You sign-in and a batch's summary is delivered
- **THEN** the batch is recorded, no card posts, and the command and the rail say the host is not signed in

### Requirement: A card is closed by crew at the event that ends it
crew SHALL close each of its cards at the event that ends what it asks, with a one-line outcome, and SHALL withdraw a row's card whose row is gone on the next rail read, with the reason. A declined approval SHALL be closed with the user's words when its owner reads it with `crew card read`. The outcome or reason crew sends with a close SHALL be cut to Pending You's 200 characters, and the run record SHALL keep it whole.

#### Scenario: An outcome longer than Pending You takes
- **WHEN** an approval's outcome, naming every unit it added and every one the user left out, runs past 200 characters
- **THEN** the card is acked with the outcome cut to 200 characters, ending with …, and the run record's close holds it whole

#### Scenario: A proposal approved from the phone
- **WHEN** the user approves `proposal/4` on the phone with its new unit `c` unticked, and the planner runs `crew plan answer 4 rows-1 b`
- **THEN** crew applies the proposal with `c` left out and closes the card "Applied: added b. Left out on your word: c.", and the rail's proposal row is gone

#### Scenario: A proposal dropped
- **WHEN** the planner runs `crew plan drop 4 "the user: not this quarter"`
- **THEN** the card is withdrawn with those words

#### Scenario: A bolt landed
- **WHEN** `y` is the one bolt the user ticked on `land/crew`, the runner's report carries `y`'s base place landed at its commit, and crew's next raise of `land/crew` reads it
- **THEN** `y` is closed in main-level ops's name, and `land/crew`'s card is closed naming `y` landed on GitHub's main at that commit and that each host's folder follows as that host updates it, naming no fleet's timer

#### Scenario: A deploy fails
- **WHEN** the deployer records the end of srv's deploy of `abc1234` with its `guests` step failed
- **THEN** `deploy/srv`'s card is closed "The deploy of abc1234 to srv failed at guests; its log: <its log>."

#### Scenario: A step done
- **WHEN** the user answers `op/srv/1` Done and main-level ops runs `crew ops step srv --key <key> --state done`
- **THEN** the card is closed "Done."

#### Scenario: A landing declined
- **WHEN** the user declines `land/y` with "not before the demo" and the conductor runs `crew card read land/y`
- **THEN** the command prints the decline and its words, and the card is closed with them

#### Scenario: A row gone under an open card
- **WHEN** `proposal/4`'s card is open and the proposal is dropped without its card closing
- **THEN** the next rail read withdraws the card, "its proposal was dropped", and says so

### Requirement: The planner closes the old batch cards it posted
The planner's close, `cancel_request` or `ack_answer`, of a card under `batch/<n>-<k>`, which it posted itself before a batch was one card and which crew never raises, SHALL pass, and its post or change there SHALL be refused.

#### Scenario: The planner closes an old batch card
- **WHEN** wrnl-planner calls `cancel_request` for `req_bat-2`, which this host's run record holds as its own post under `batch/2-1`
- **THEN** the call goes through; a `post_request` or `update_request` of the planner's under `batch/2-1` is refused, saying a batch's card is crew's

### Requirement: A crew agent's Pending You call names only the agent itself
In a crew session, crew SHALL refuse a call to any Pending You tool that names anyone but the agent's `CREW_AGENT` as its caller, before the call runs and before any check of the agent's role or the call's key, which narrows apart from it, in words naming the agent's own name and saying the call would reroute another agent's answers to this session; a call that names no caller SHALL pass, and an area's name SHALL be taken as no caller's.

#### Scenario: Another agent's card read in its name
- **WHEN** swb-1-conductor's session calls `get_request` with the name `swancloud-ops`
- **THEN** the call is refused before it reaches Pending You, naming swb-1-conductor as the session's own name and saying swancloud-ops's answers would wake this session instead

#### Scenario: A whoami under another agent's name
- **WHEN** the planner's session calls `whoami` with `previousName` `swb-1-conductor`
- **THEN** the call is refused, naming the planner's own name, and swb-1-conductor's cards stay with its session

#### Scenario: A question in another agent's name
- **WHEN** the planner, which may ask, calls `post_request` under a key of its own with `session.label` `swb-1-conductor`
- **THEN** the call is refused for its name, though its role and its key would let it through

#### Scenario: A call that names no caller
- **WHEN** a conductor's session calls `list_areas`, or `create_area` with the area's name `switchboard-kit`
- **THEN** the name check lets it through: it names no caller

### Requirement: A deploy waiting at its gate has the user's do card with the gate's link
A step that is the user's whose words are one link alone SHALL be read as a deploy waiting at its gate. Its card, keyed `op/<env>/<n>` and raised by crew in main-level ops's name as every step's card is, SHALL be a `do` asking the user to approve the deploy at its gate, naming the environment and, when the step names one, the commit; its one step and its *where* SHALL be the gate's link, and it SHALL say the approval at the gate is the word to deploy.

#### Scenario: swb-4's break-glass stand at dev's gate
- **WHEN** the step `gate-38612817613` on dev, for the commit `4f2a9c1`, is recorded waiting with doer user and the text `https://github.com/WrenleyGroup/switchboard-kit/actions/runs/38612817613`
- **THEN** crew raises the card `op/dev/<n>` in wrnl-ops's name, a `do` titled "Approve the deploy of 4f2a9c1 to dev at its gate", its one step and its *where* that link, its summary saying the approval at the gate is the word to deploy and nothing else asks for it, with Done, Skip and Later

#### Scenario: A gate whose step names no commit
- **WHEN** the gate's step is recorded with no commit
- **THEN** its card is titled "Approve the deploy to dev at its gate"

#### Scenario: A gate with a why
- **WHEN** the gate's text is its link followed by a `- why:` line
- **THEN** the card's summary gives the why after saying what waits

#### Scenario: A user's step whose words are more than a link
- **WHEN** a step that is the user's says "Open https://example.com and rotate the key"
- **THEN** it is an after-deploy step, and its card is the user's `do` as before

#### Scenario: An agent's step whose words are a link
- **WHEN** a step whose doer is main-ops, held for the user's word, has a link alone as its words
- **THEN** it is no gate: its card is the choice of when, as for every held step

### Requirement: A card Pending You has ended reads closed to crew
crew SHALL read a card of its own as ended once Pending You reports it `resolved`, `cancelled` or `expired`, recording a resolved card closed and a cancelled or expired one withdrawn, and SHALL send it no change and no close from then on. A change SHALL post the card's next version as a new card under its key's next revision, following the old card if it was resolved and nothing if it was cancelled or expired.

#### Scenario: A card the user dismissed while crew held it open
- **WHEN** crew goes to change or close its card under `land/b1`, and Pending You reports it `cancelled`
- **THEN** crew records the card withdrawn as ended in Pending You already, sends no `update_request`, `ack_answer` or `cancel_request`, and a change posts its new version under `land/b1:2`, following nothing

#### Scenario: A question already ended when its asker is gone
- **WHEN** the rail's read withdraws crw-3-conductor's question after crw-3's team closed, and Pending You reports the question `resolved`
- **THEN** crew records it closed as ended in Pending You already, and sends no `cancel_request`

### Requirement: A post that follows an open card reads it
When crew posts a card that follows a card of the same owner the run record still holds open, it SHALL read that card once the post is made, and SHALL record it closed if Pending You has ended it, as Pending You does for an answered card a new card follows. A read that fails SHALL leave the post standing and the followed card as the record holds it.

#### Scenario: A deploy card picked up by its step's card
- **WHEN** the user has approved `deploy/mac-studio`'s card, its deploy records a step that is the user's, and crew posts `op/mac-studio/1`'s card following the deploy's card, which Pending You then reports `resolved`
- **THEN** the run record holds the deploy's card closed, and the rail shows mac-studio with no open deploy card

#### Scenario: The deploy's end after its card was picked up
- **WHEN** the deployer records the end of that deploy
- **THEN** crew finds no open card under `deploy/mac-studio`, sends Pending You nothing, and records no refused close

#### Scenario: The next offer to that environment
- **WHEN** the deployer then offers mac-studio d35fbf2
- **THEN** crew posts a new card under `deploy/mac-studio`'s next revision, following the card a deploy's card follows when its last one closed, and the user can approve it, as they could deneb's offer of d35fbf2

#### Scenario: A card followed while it still waits
- **WHEN** crew posts a card following one of its own that Pending You still reports `pending` or `answered` after the post
- **THEN** the followed card stays open in the run record, for the event that ends it to close

### Requirement: A card carries what the user reads and the row's answers
A proposal's card SHALL hold the proposal whole, picture, text and case, linking a reading session only when it holds more than fifteen new units. A batch's card SHALL link its one session. A landing's card SHALL link its one session, on what the bolt brings to main, first in its details and among its links, saying the reading lands nothing. A deploy's, a step's and a record's card SHALL link no session: each holds what the user decides from.

#### Scenario: A review card's options
- **WHEN** a unit's change is due for a batch
- **THEN** no review card offers its approval; the batch's card asks nothing and its notes go to the unit's team

#### Scenario: A review card's link
- **WHEN** a unit's change is read in batch 3
- **THEN** the batch's card carries the one link to batch 3's session, and no card carries a link to the unit alone

#### Scenario: Answered in the session rather than on the card
- **WHEN** the user annotates a unit's change in the batch's session and sends the annotations
- **THEN** the rail's refresh tells the planner to read batch 3, its `crew card read batch/3` prints them, they go to the unit's conductor as the user's words, and the batch's card is closed

#### Scenario: A proposal's card holds the proposal whole
- **WHEN** crew raises the card for proposal 4, which adds two units
- **THEN** the card carries the picture, the text and the case, and no session link

#### Scenario: A landing card links its reading
- **WHEN** crew raises bolt `y`'s landing card
- **THEN** it names the units and chores that land, sluice's verdict and when, and how far main has moved, as before; its details open with the link to `land/y`'s session and say the reading lands nothing; the link is among its links, after which sluice's pull request when it has one; and it is an approval of risk high, the approval being the word to land

#### Scenario: A landing approved without opening its reading
- **WHEN** the user approves `land/crew`'s card, its one row `y`, without opening `y`'s reading
- **THEN** crew's raise posts `y`'s land on that approval as on any send, and nothing waits on the reading

### Requirement: A card follows only a card in its owner's name
A card crew posts SHALL follow only a card the run record shows posted in the same owner's name, since Pending You takes `follows` only to a card of the asker's own. When the card its thing would follow is another owner's, it SHALL follow nothing and be posted all the same. A deploy's card SHALL never follow a landing's card; the landings it carries are named on its face.

#### Scenario: A deploy of the head a landing left
- **WHEN** swc-2-conductor's landing card for `the-box-works-in-wrnl-prod` is closed, its landing left swancloud's main at `ddcf2cb`, and the deployer offers deneb `ddcf2cb`
- **THEN** crew posts deneb's deploy card in swancloud-ops's name under `deploy/deneb`'s key, following no card, and its face names the landings it carries, the-box-works-in-wrnl-prod's among them

#### Scenario: Five environments offered that head
- **WHEN** the deployer offers deneb, mac-studio, macbook-pro, chuck-herdr-alpha and swancloud-srv `ddcf2cb`, as it did from 23:54Z on 2026-10-19
- **THEN** none of the five posts follows swc-2-conductor's card, and none is refused as another agent's

#### Scenario: A newer head after the user declined
- **WHEN** the user declined srv's deploy card `req_d1` and the deployer offers srv a newer head
- **THEN** the new card follows `req_d1`

#### Scenario: A deploy after one that ran
- **WHEN** srv's last deploy card closed with its deploy's outcome and the deployer offers srv a newer head
- **THEN** the new card follows nothing

#### Scenario: A step after its deploy
- **WHEN** swancloud-ops's deploy card for srv was posted and the deploy's first step for the user waits
- **THEN** the step's card follows that deploy card, as before

#### Scenario: A landing raised again on a team that did not post the last one
- **WHEN** bolt b7's last landing card was withdrawn in swb-1-conductor's name and b7 is now held by swb-2, whose conductor raises it again
- **THEN** the new card follows nothing

### Requirement: A row's card that Pending You refused is owed until it posts
A post of a row's card that Pending You refuses SHALL be recorded as a `card.post` on the row's object, under the row's key, in its owner's name, marked refused in Pending You's words, and SHALL refuse nothing of the event it was raised for. The row SHALL stay on the rail, owing its card, with no card open and those words on its card line, until a later post of it is made: by the event raising it again, a deploy's by the next offer of its commit, or by the rail's sweep.

#### Scenario: Pending You refuses a deploy card
- **WHEN** Pending You refuses deneb's deploy card
- **THEN** the run record has a `card.post` on `env/deneb` under `deploy/deneb`, in swancloud-ops's name, marked refused with Pending You's words, `crew rail` shows deneb's row with no card open and those words, and the offer stands

#### Scenario: The next offer of that commit
- **WHEN** deneb's card for `ddcf2cb` was refused and the deployer offers deneb `ddcf2cb` again
- **THEN** crew posts the card, and the rail's card line for `deploy/deneb` names it open, swancloud-ops's

### Requirement: A row that can land is a box, ticked as crew proposes
With two or more rows, a landings card SHALL be one list of at most five boxes in the rows' order. Each box SHALL be ticked as crew proposes but a row taking main first, which SHALL be unticked, and labelled with its row's place and its bolt, its detail what the row carries, its consequence its forecast. Clearing a box SHALL leave that bolt waiting. The face SHALL say one send lands the ticked bolts in the order shown and a note may move one.

#### Scenario: Three bolts
- **WHEN** `y`, `z` and `w` of crew read proven in that order
- **THEN** `land/crew` is one list of three ticked boxes, `1. y`, `2. z`, `3. w`, and its summary says the send lands the ticked ones in that order

#### Scenario: Seven bolts
- **WHEN** seven bolts of crew, `b1` to `b7`, read proven in that order
- **THEN** `land/crew` is one list of five ticked boxes, `1. b1` to `5. b5`, and `b6` and `b7` are on its face with no box

### Requirement: A bolt's own landing card gives way to its kit's
An open landing card under `land/<bolt>`, in a conductor's name, SHALL be withdrawn by the rail's sweep on the team's host, saying the bolt is now a row of its kit's landings card, and that card SHALL be raised for the bolt. crew SHALL raise no card under `land/<bolt>`. A bolt SHALL NOT be added to the plan under a name that is a kit's of its drive.

#### Scenario: A card from before
- **WHEN** swc-1-conductor holds an open card under `land/y`, raised before this change, and the rail is read on swc-1's host
- **THEN** that card is withdrawn saying `y` is now a row of crew's landings card, and `land/crew` holds `y`

#### Scenario: A bolt named as a kit
- **WHEN** a proposal adds a bolt named `crew` to swancloud's plan, whose teams build the kit crew
- **THEN** its approval is refused, naming the kit, and nothing is written

### Requirement: A ticked bolt's approval stands while its own work is unchanged
The user's send on a kit's landings card SHALL stand for each bolt they ticked and had not left, at any later head whose own work is the same as at the head they ticked. A bolt's own work SHALL be the non-merge commits its head holds that GitHub's main does not. A bolt whose send stands SHALL be no row of any later landings card, and crew SHALL post its land on that send once it reads proven at its new head, with no card asking for it.

#### Scenario: A refused bolt takes main in
- **WHEN** the user sent `land/crew` with `z` ticked at `abc1234`, Flume refused `z`'s landing in conflict with main, and `z`'s take-main fix, resolving the conflict in its merge, merged into `z`, which reads proven at `def5678`
- **THEN** no landings card asks for `z`, crew posts `z`'s land at `def5678` on that send, and `crew card read land/crew` names `z` among the bolts the user's earlier send lands, with that land's request

#### Scenario: The head moves by taking main in before the landing
- **WHEN** the user sent `land/crew` with `y` and `z` ticked, `y` is landing, and a take-main fix moves `z`'s head before crew posts its land
- **THEN** the card is left as it is, and once `z` reads proven at its new head crew posts its land on the same send

#### Scenario: The host's copy is brought level
- **WHEN** the user ticked `z` at the host copy's head `abc1234`, and the copy is brought level with GitHub's `def5678`, whose merges bring in only main's commits
- **THEN** the send stands for `z` at `def5678`

#### Scenario: Two take-main fixes in a row
- **WHEN** the user ticked `z` at `abc1234`, and two take-main fixes later `z` reads proven at `0a1b2c3`, holding the same commits of its own as at `abc1234`
- **THEN** the send stands for `z` at `0a1b2c3`

### Requirement: A ticked bolt whose own work changed is asked again, saying what changed
A bolt the user ticked whose head now holds commits of its own the ticked head did not, or lacks some it held, SHALL be a row of the next landings card, and that card SHALL say the head the user sent, the head now, and the subjects of the commits gained and lost, five at most, with how many more. A bolt whose own work crew cannot compare SHALL be asked again the same way, the card saying why crew could not tell.

#### Scenario: A fix adds a commit
- **WHEN** the user ticked `z` at `abc1234`, and a fix that commits `fix: keep the lease` merges into `z`, which reads proven at `def5678`
- **THEN** `z` is a row of the card that follows, and its note says `z`'s head is now `def5678`, with work of its own since the user's send at `abc1234`: `fix: keep the lease`

#### Scenario: A take-main fix that also commits a change
- **WHEN** the user ticked `z` at `abc1234`, and its take-main fix merges main and then commits `test: wait for the new lock`
- **THEN** `z` is asked again, the card naming `test: wait for the new lock`

#### Scenario: crew cannot compare the heads
- **WHEN** the user ticked `z` at `abc1234`, `z` reads proven at `def5678`, and GitHub's main cannot be fetched where the kit's forecasts are made
- **THEN** `z` is asked again, and the card says crew could not tell whether `z`'s own work changed since the send, in git's words

### Requirement: A bolt the user left stays left whatever moves its head
A bolt SHALL be left when the user cleared it on their send of its kit's landings card, or when main-level ops recorded the user's words in its pane stopping its landing. It SHALL stay left at whatever head a fix, a take of main or Flume's landing fix moves it to, until it lands, shown unticked on each card while no send names its head. crew SHALL post no land of a left bolt on proof, and SHALL start no take-main fix for it while it is left.

#### Scenario: Cleared on a send
- **WHEN** the user sends `land/swancloud` with `x` ticked and `builds-reach-the-phone` cleared
- **THEN** `builds-reach-the-phone` is left, and the card that follows shows it unticked

#### Scenario: Left again
- **WHEN** the user sends the card that follows with `builds-reach-the-phone` cleared again
- **THEN** it stays left, unticked on the next card

#### Scenario: Main moves under it many times
- **WHEN** main moves five times while `builds-reach-the-phone` is left, each move conflicting with it
- **THEN** no take-main fix is started for it, its head stays where it was, and it stays left on the card, asked for no more than any other row

#### Scenario: Its head moves
- **WHEN** Flume's landing fix takes main into `y`, not marked to stay and left at `abc1234`, and `y` reads proven at `def5678`
- **THEN** no land of `y` is posted on proof, its leave is recorded at `def5678`, and the card asks for `y` unticked at `def5678`

#### Scenario: A fix makes it no row for a while
- **WHEN** a fix builds on `z`, left, so that `z` is no row of its kit's landings card while the fix runs
- **THEN** `z`'s leave is kept as recorded, and `z` is left again once it reads proven

### Requirement: A bolt stopped in ops's pane is shown as left
A bolt whose landing main-level ops recorded the user's words stopping SHALL be shown on its kit's landings card unticked, as a bolt the user left, at its head now, and SHALL be treated as left until it lands, whatever moves its head.

#### Scenario: Stopped, then the card is raised
- **WHEN** ops records the user's words stopping `z`'s landing, and `land/crew` is raised
- **THEN** `z`'s row is unticked, the card's note says `z` was stopped on the user's words, and no take-main fix is started for it

#### Scenario: Ticked after a stop
- **WHEN** the user then ticks `z` on a send of `land/crew` showing `z` at its head now
- **THEN** `z` lands on that send at that head, or takes main first as any ticked bolt, and stays left until it lands

### Requirement: A landing row carries what brings its bolt's preview up
Each bolt's row on its kit's landings card that can land SHALL carry what brings a preview of its head up, the bolt's branch and its head, and SHALL say that the preview comes up only when the user asks for it on the card and goes when they are done. crew SHALL read no file of the kit's to tell whether the kit declares a preview: a kit that declares none answers in sluice's words when the preview is asked for. crew SHALL write no request when it posts or changes the row.

#### Scenario: A kit that declares a preview
- **WHEN** bolt `y` reads proven at head `abc1234` in a kit whose policy at `abc1234` declares `[preview]`
- **THEN** `y`'s row on `land/crew` names `bolt/y` at `abc1234` as what brings its preview up and says to write on the card to bring it up, `requests.rec` gains no request, and crew reads no `.config/sluice.toml` for it

#### Scenario: A kit that declares none
- **WHEN** bolt `y` reads proven in a kit whose policy at its head has no `[preview]` table
- **THEN** `y`'s row carries what brings its preview up as any row does, nothing is asked until the user asks for it, and the runner's answer then says, in sluice's words, that there is none

#### Scenario: The policy can't be read
- **WHEN** the kit's policy at `y`'s head can't be read on the host where `y`'s work runs
- **THEN** `y`'s row carries what brings its preview up as any row does, since crew reads no policy for it, and `y` keeps its box

#### Scenario: Approved without a preview
- **WHEN** the user sends `land/crew` with `y` ticked and never asked for its preview
- **THEN** crew posts `y`'s land as for any ticked row, and `requests.rec` holds no preview of `y`

### Requirement: The user asks for a preview by writing on the card
A card that carries a thing that must run SHALL say, in its words, that the user brings it up by writing on the card naming it, and puts it away by writing that they are done. The card's owner, woken by the user's words, SHALL run `crew card preview <key> <thing>` to ask for it and `crew card preview <key> <thing> --done` to put it away, `<thing>` a landings row's bolt or a batch line's `<unit>/<name>`. No card SHALL ask the user to run a command.

#### Scenario: The user asks on the landings card
- **WHEN** the user writes "bring up y's preview" on `land/crew` while it waits on them
- **THEN** swancloud-ops is woken, runs `crew card preview land/crew y`, and the card stays open waiting on the user's send

#### Scenario: A thing the card does not carry
- **WHEN** `crew card preview land/crew w` is run and `w` is no row of `land/crew`
- **THEN** crew refuses, naming the rows that carry a preview, and writes no request

#### Scenario: Asked by anyone but the owner
- **WHEN** a conductor runs `crew card preview land/crew y`
- **THEN** crew refuses, naming swancloud-ops as the card's owner, and writes no request

### Requirement: A moved head releases the preview of the old one and asks for none
When a merge moves a bolt's head while it is a row of its kit's landings card, crew SHALL change the row in place to name the new head as what brings the preview up, SHALL put away, by its done, a preview it asked for at the old head, and SHALL say so on the row; it SHALL ask for no preview at the new head until the user asks again.

#### Scenario: The head moves with a preview up
- **WHEN** a fix's merge moves bolt `y`'s head from `abc1234` to `def5678` while crew's ask of `y`'s preview of `abc1234` stands
- **THEN** the raise of `land/crew` writes the done of `abc1234`'s preview, `y`'s row names `bolt/y` at `def5678` and says its preview of `abc1234` was released as the head moved, and `requests.rec` holds no preview of `def5678`

### Requirement: A batch's card carries what each unit's stages recorded as made
A batch's card SHALL carry, under each unit, every line its stages recorded as made, named by the stage that recorded it, each with its name, what it is and its address or its branch and revision, exactly as the run wrote them. crew SHALL make, check and rewrite none of it. A unit whose stages recorded nothing SHALL carry no such line and no word of one.

#### Scenario: A spike recorded by a code stage
- **WHEN** unit `a`'s code stage recorded `{"name": "spike", "kind": "page", "address": "https://example.test/spike"}` and `a` is in batch 7
- **THEN** batch 7's card names, under `a`, the code stage's `spike`, a page, at `https://example.test/spike`, as written

#### Scenario: A thing that must run
- **WHEN** unit `a`'s code stage recorded `{"name": "demo", "kind": "preview", "branch": "bolt/y", "revision": "abc1234"}`
- **THEN** batch 7's card names under `a` the `demo` preview, brought up from `bolt/y` at `abc1234`, says to write on the card to bring it up, and lists no address

#### Scenario: A line crew cannot read as a made thing
- **WHEN** a line of `a`'s is not a JSON object naming a name and what it is
- **THEN** the card carries the line's text as written, saying crew could not read it as a made thing, and the card is raised all the same

#### Scenario: Nothing recorded
- **WHEN** no stage of unit `b` recorded anything as made
- **THEN** batch 7's card says nothing of made things under `b`

### Requirement: A batch's card changes in place as lines are added
When a stage of a unit in a batch whose card waits on the user records a line its card does not yet carry, crew SHALL change that card in place, its note naming the unit and the line's name. A card the user has answered SHALL be left as it is.

#### Scenario: A line added while the card waits
- **WHEN** batch 7's card waits on the user and unit `a`'s code stage, still running, records a page `notes`
- **THEN** batch 7's card is changed in place with a note that `a` recorded `notes`, and carries it under `a`

#### Scenario: A line added after the user answered
- **WHEN** the user has answered batch 7's card and `a`'s stage records another line
- **THEN** batch 7's card is left as it is

### Requirement: A card about a landed revision carries its commit and no preview
A card about a revision that has landed, a deploy's card and the close of a landings card's row that landed, SHALL carry the commit it landed as, and SHALL carry no preview and no word of bringing one up.

#### Scenario: A deploy's card
- **WHEN** main's head `9f8e7d6` is offered to `prod`
- **THEN** `deploy/prod`'s card names `9f8e7d6`, and carries no preview, no branch to bring one up and no word of one

#### Scenario: A landed row
- **WHEN** `y` lands on GitHub's main as `1a2b3c4` and its card closes
- **THEN** the close names `1a2b3c4` as the commit it landed as, and says nothing of a preview

### Requirement: A question is asked by three roles in their own name
The planner, main-level ops and the design agent MAY post a card for a question of their own through Pending You's own tools in their session, under an idempotency key of their own that is no row's, shaped as they see fit. The operator agent SHALL post none, the user being in its pane.

#### Scenario: The planner asks
- **WHEN** wrnl-planner calls `post_request` with the key `ask/wrnl-planner/hold-the-macs` and three options
- **THEN** the call goes through, and the run record has a `card.post` entry on the planner with that key and the card's id

#### Scenario: A question with a words answer
- **WHEN** the design agent's question card asks for the user's words in a `text` question
- **THEN** the call goes through: a question's form is its asker's

### Requirement: crew refuses a question card from any role but the three, or under a row's key
crew SHALL refuse a post, change or close from any role but the three, naming them, and a crew agent's own post, change or close under a row's key or of a row's card, naming the card as crew's; it SHALL refuse nothing else of a question's form. A post's key SHALL be judged by its form alone, with or without `:<n>` or the fill of a short key; a change's or a close's, which carries a request id, by the card this host's run record holds under that id, crew's raises and the agents' own posts alike.

#### Scenario: An agent posts a landing card by hand
- **WHEN** wrnl-ops calls `post_request` with the key `land/y`
- **THEN** the call is refused, saying the landing card is crew's and is raised when the bolt reads proven

#### Scenario: An agent posts under a row's key as crew sends it
- **WHEN** wrnl-ops calls `post_request` with the key `land/b1_`, or wrnl-planner with `batch/7_` or `batch/7:2`
- **THEN** the call is refused, saying the card is crew's

### Requirement: A row carrying another bolt's work is held
A bolt whose kit's read says it carries another bolt's work that main lacks SHALL be held on its landings row with no box, as a conflict holds one, whatever else holds it, and not marked as taking main first. The row SHALL name each bolt and its landings, and say it lands once main holds that work. No landing card SHALL be raised for it. A bolt whose carried work can't be read SHALL be held the same way, saying why.

#### Scenario: A bolt built on another bolt's landing
- **WHEN** bolt `y`'s branch holds bolt `breadboard-shows-a-deleted-app-as-deleting`'s landing `f5e67f35`, which main lacks
- **THEN** `y`'s row has no box and says "held: carries bolt breadboard-shows-a-deleted-app-as-deleting's work, its landing f5e67f3, which main lacks", and no landing card is raised for it

#### Scenario: Held with a take-main fix in flight
- **WHEN** `y` carries another bolt's work and a take-main fix place is in flight on it
- **THEN** `y`'s row is held for the work it carries, not marked as taking main first

#### Scenario: What it carries can't be read
- **WHEN** the kit's read could not list another bolt's own commits beyond main
- **THEN** `y`'s row has no box and says crew can't tell whether it carries another bolt's work, with why

### Requirement: A failed deploy's card closes naming what the user does
A deploy's card closed by its end recorded failed SHALL name the step that failed and its log, then the words of what the user does that the deployer handed that end with `--does <words>`, as it wrote them. `crew ops record` SHALL take `--does` on every act and keep the words on its entry. Handed no words, or ending well, the card SHALL close as it did before.

#### Scenario: A deploy fails naming what the user does
- **WHEN** the deployer records the end of srv's deploy of `abc1234` failed, its `guests` step failed, with `--does "run clan vars generate srv, land vars/ on main, then ask ops to offer this deploy again"`
- **THEN** `deploy/srv`'s card is closed "The deploy of abc1234 to srv failed at guests; its log: <its log>. What you do: run clan vars generate srv, land vars/ on main, then ask ops to offer this deploy again.", and the run record's end entry holds the words as its `Does`

#### Scenario: A deployer's record handed what the user does is never refused for it
- **WHEN** the deployer runs `crew ops record srv --act end --outcome failed --does <words>`
- **THEN** crew records the end, refusing nothing for `--does`

#### Scenario: A failed deploy handed no words
- **WHEN** the deployer records the end of srv's deploy of `abc1234` failed, its `guests` step failed, with no `--does`
- **THEN** `deploy/srv`'s card is closed "The deploy of abc1234 to srv failed at guests; its log: <its log>."

#### Scenario: A deploy that ends well is handed words
- **WHEN** the deployer records the end of srv's deploy done, every step ok, with `--does <words>`
- **THEN** `deploy/srv`'s card is closed with each step's outcome, naming no words of what the user does

### Requirement: A card whose role left the fleet is withdrawn
On each rail read crew SHALL withdraw, in its owner's name, each open card of its own six posted on that host whose owner is `<label>-planner`, `<label>-ops` or `<label>-design` for a label no drive of the teams file has now, saying the owner left the fleet and how whoever holds the work now raises it again. The close SHALL be recorded, withdrawn, and the rail SHALL no longer show the card. Any other card SHALL keep the paths it has.

#### Scenario: A drive's label changed under an open deploy card
- **WHEN** the teams file labels the drive `wrnl`, and its run record holds `deploy/dev`'s card posted on this host in `wrenley-ops`'s name and open while the offer waits
- **THEN** the rail's read withdraws the card in `wrenley-ops`'s name with "wrenley-ops left the fleet, so an answer here reaches nobody. The deploy is offered again in the name of the ops of the drive that holds dev now.", records the close withdrawn with those words, and lists it among the cards it withdrew

#### Scenario: The drive stays
- **WHEN** the teams file labels the drive `wrnl` and `deploy/dev`'s card is open in `wrnl-ops`'s name while the offer waits
- **THEN** the rail's read leaves the card open and posts no other

#### Scenario: A deploy whose word stands
- **WHEN** `deploy/dev`'s card is open in `wrenley-ops`'s name and the user's word on the deploy is recorded
- **THEN** the card is withdrawn with "wrenley-ops left the fleet, so an answer here reaches nobody. Your word on dev's deploy stands, and the deploy goes on."

#### Scenario: A record's card in a former design agent's name
- **WHEN** `record/atlas-kit/0021`'s card is open in `wrenley-design`'s name
- **THEN** it is withdrawn, saying "Record 0021 of atlas-kit is carded again with crew record by the design agent of the drive that holds it now."

#### Scenario: A question and a conductor's card are no drive role's
- **WHEN** a question card is open in `wrenley-planner`'s name, and `land/y`'s card in `swb-1-conductor`'s
- **THEN** the sweep judges neither as a role that left the fleet: the question is judged by its asker's pane and the landing card by its row

### Requirement: A card in a former name cards no row
A card whose owner left the fleet SHALL card no row. A row whose only open card is such a card SHALL be posted through its kind's raise in its owner's name, as a row with no card open is. crew SHALL map no former name onto a new one, carry no card across, and take no drive as another's successor.

#### Scenario: The deploy row is carded in the standing ops's name
- **WHEN** `deploy/dev`'s card is open in `wrenley-ops`'s name, the offer of dev's deploy still waits, and the teams file labels the drive `wrnl`
- **THEN** the rail's read posts `deploy/dev`'s card through its raise in `wrnl-ops`'s name, following no card

### Requirement: crew records the user's answer the first time it reads it
When an act of crew's reads a card the run record holds open answered in Pending You, it SHALL record a `card.answer` entry on the card's object, in the card owner's name, with `Card`, `Key` and `Answer` in crew's words made from names alone, and for a kit's landings card `Heads`, the bolts ticked at the heads the card showed. It SHALL record one per card. Those acts are the rail's sweep, a landings card's raise and `crew card read`.

#### Scenario: The sweep finds a row's card answered
- **WHEN** the rail's sweep asks after `proposal/57`'s card `req_57`, which the run record holds open, and Pending You gives it answered, approved
- **THEN** the run record has one `card.answer` on `proposal/57` with `req_57`, `Key: proposal/57` and `Answer: approved`

#### Scenario: A landings card's raise reads it answered
- **WHEN** a raise of `land/sluice` reads its card `req_e9` answered with `land:a` ticked and `land:b` cleared, the card showing `a@1111111 b@2222222`
- **THEN** the run record has a `card.answer` on `kit/sluice` with `Answer: ticked a, left b` and `Heads: a@1111111`

#### Scenario: Read answered again
- **WHEN** a later read finds `req_57` answered again
- **THEN** nothing more is recorded

#### Scenario: A question answered
- **WHEN** the sweep asks after agentplot-design's question `req_q2` and Pending You gives it answered
- **THEN** the run record has a `card.answer` on `agent/agentplot-design` with `req_q2` and its key

### Requirement: A card the user answered is closed, never withdrawn
crew SHALL close a card the user answered by acking it with an outcome, its close's `State` closed and its `Answer` recorded, whatever ends it: an event's outcome, or, where the event gives only a reason, the reason as the outcome. crew SHALL NOT withdraw a card the user answered.

#### Scenario: A landings card answered whose row the sweep finds gone
- **WHEN** the user approved `land/sluice`'s card and the sweep closes it as its row is gone, the ticked bolt having been dropped
- **THEN** the card is acked with "nothing waits to land on sluice's main", its close's State is closed and its Answer approved, and no close of it is recorded withdrawn

#### Scenario: A card still waiting
- **WHEN** the sweep closes `land/sluice`'s card, which waits on the user, as its row is gone
- **THEN** it is withdrawn with the reason, as before

### Requirement: A kit's landings card's close keeps the user's send
Every close of a kit's landings card the user answered SHALL carry as `Heads` the bolts they ticked, at the heads the card showed. This holds whichever act closes it: the raise, the sweep, `crew bolt land`, or a read that finds it ended in Pending You. The card that follows then asks for no bolt the send still lands at a head whose own work is the same. A send so kept SHALL hold no bolt once a land it posted of that bolt was stopped.

#### Scenario: The sweep closes an answered landings card
- **WHEN** the user ticked `a` at `1111111` on `land/sluice`'s card and the sweep closes it with `a` not landed
- **THEN** the close holds `Heads: a@1111111`

#### Scenario: The next card
- **WHEN** `land/sluice`'s next card is raised while `a` stands at `1111111`
- **THEN** it has no row for `a`, the send standing for it

#### Scenario: A send closed in Pending You by its owner
- **WHEN** ops's session acked `land/sluice`'s answered card in Pending You, and the next raise reads it resolved
- **THEN** crew records it closed as ended in Pending You already, with its Answer and `Heads: a@1111111`, and the card it posts has no row for `a`

#### Scenario: A kept send a stop spent
- **WHEN** `land/sluice`'s answered card closed holding `Heads: a@1111111 b@2222222`, and the runner stopped the land of `b` that send posted
- **THEN** no raise reads that send as standing for `b`, at `2222222` or at a later head whose own work is the same, while it still stands for `a`, and `crew card read land/sluice` names `a` and not `b` among what an earlier send still lands

### Requirement: The sweep leaves an answered landings card while a bolt it ticked waits to land
The rail's sweep SHALL NOT close a kit's landings card the user answered while a bolt they ticked on it has neither landed, been dropped nor had the land that send posted stopped, even when the kit's row is gone from the read. It SHALL leave the card, saying it waits on the runner to land what was ticked. The event that ends the send closes it.

#### Scenario: The row is gone for a moment
- **WHEN** the user approved `land/sluice`'s card ticking `a`, `a` has no `bolt.land` or `bolt.drop` since, and the rail's read finds no `land/sluice` row
- **THEN** the sweep leaves the card open and says it waits on the runner to land `a`; nothing is withdrawn

#### Scenario: The ticked bolt landed
- **WHEN** `a` has landed and no other ticked bolt waits, and the read finds no `land/sluice` row
- **THEN** the sweep closes the card as answered, saying `a` landed

#### Scenario: The ticked bolt's land was stopped
- **WHEN** the user approved `land/sluice`'s card ticking `a` and `b`, `a` has landed, the runner stopped the land of `b` that send posted, and the read finds no `land/sluice` row
- **THEN** the sweep closes the card as answered; a stop of a land of `b` posted on proof or on another card's send would have left it waiting on `b`

### Requirement: A card Pending You has ended is recorded on the read that finds it
When the rail's sweep asks Pending You after an open card of crew's and is told it is resolved, cancelled or expired, it SHALL record the card's close on that read: closed as ended in Pending You already when resolved, with what the user answered, and withdrawn when cancelled or expired. It SHALL send Pending You nothing for it. The card then leaves the rail, and a row that still waits is a row with none, raised as such.

#### Scenario: A card the user dismissed
- **WHEN** `proposal/57`'s card is open in the run record and the sweep's ask finds it cancelled
- **THEN** the run record holds its close, withdrawn, ended in Pending You already; the rail no longer names it open; and the sweep raises `proposal/57`'s card as a row with none

#### Scenario: A question its asker acked
- **WHEN** a question's card is open in the run record and the sweep's ask finds it resolved
- **THEN** the run record holds its close, closed, ended in Pending You already, and the rail lists it nowhere

### Requirement: A card Pending You holds in another assistant's name is lost to its owner
A card whose read, change or close in the name of the owner the run record gives Pending You refuses as another assistant's card SHALL be lost to that owner, as a card Pending You no longer finds is. Its row's card SHALL be posted again in the owner's name, saying the older copy is dead. With its row gone, it SHALL be recorded lost and posted by nobody. In either case it SHALL leave the rail's open cards.

#### Scenario: A batch card posted under another name
- **WHEN** madswan-planner's card `req_ea` under `batch/16` is open in the run record, its batch was answered in a pane, and the sweep's close is refused "This is swancloud-planner's card; leave it. You're "madswan-planner": act only on the cards you posted."
- **THEN** the card is recorded lost to madswan-planner, nobody posts it again, and the rail lists it no more among the open cards whose row is gone

#### Scenario: A row's card posted under another name
- **WHEN** `proposal/12`'s card is open in the run record in wrnl-planner's name, and Pending You refuses the sweep's read of it in wrnl-planner's name as swancloud-planner's card
- **THEN** the card is recorded lost, and `proposal/12`'s card is posted again in the planner's name, saying the older copy is dead

### Requirement: The user's send on a kit's landings card posts one land for each row it lands
When an act of crew's that raises a kit's landings card reads the user's send on it, the raise SHALL post one `land` request for each row the send lands, a bolt's or a fix of main's, of that row's launch, in the card's order with the fixes of main first, by one plan write before it acts on the card, each land recorded in the run record as asked with its request (record 0056 points 3 and 6). No agent SHALL run anything for the landing (record 0056 point 5).

#### Scenario: Two bolts sent
- **WHEN** the user sends `land/crew` with `y` and `z` ticked, `y` first, and crew's next raise of `land/crew` reads the send
- **THEN** that raise appends to `requests.rec`, in one plan write, a land of `y`'s launch and then one of `z`'s, each recorded in the run record as asked with its request, and no agent is told to run anything

#### Scenario: A fix of main beside a bolt
- **WHEN** the user sends `land/crew` with `y` and `fix main--a-test-reads-its-fixture` ticked
- **THEN** the raise posts the fix's land first, of the fix's launch, and then `y`'s

### Requirement: A landings row is due one land for each send and head
A row of a landings card SHALL be due a land when its box was ticked on a send that stands for it at its head now, it can land, and no land of it stands undecided or was posted at that head, but one that waited on its branch or was stopped there on proof or on another send, which bars no send. A send read twice SHALL post once, and one standing through a take-main fix SHALL post again once the bolt is proven at its new head. A write replayed on a tip holding them SHALL write nothing.

#### Scenario: The send read again
- **WHEN** a later raise reads the user's send on `land/crew` with `y` and `z` still at the heads they were ticked at, their lands posted
- **THEN** it posts no land

#### Scenario: A ticked bolt taking main in
- **WHEN** the user ticked `z` at `abc1234`, Flume refused `z`'s landing in conflict with main, and `z`'s take-main fix merged, so `z` reads proven at `def5678` with its own work unchanged
- **THEN** no land of `z` is posted while it takes main in, and the first raise after it reads proven at `def5678` posts one land of `z` on that send

#### Scenario: A stopped row on the same send
- **WHEN** the runner answered `z`'s land on the user's send refused
- **THEN** no raise posts another land of `z` on that send

#### Scenario: A send at the head of a stopped land on proof
- **WHEN** crew's land on proof of `y` at `abc1234` was stopped by the runner, and the user sends `land/crew` ticking `y`, still at `abc1234`
- **THEN** the next raise posts one land of `y` at `abc1234` on that send

#### Scenario: A later card at the head of a stopped land
- **WHEN** `z`'s land on the user's send of one card was stopped at `abc1234`, and they send the card that follows it ticking `z`, still at `abc1234`
- **THEN** the next raise posts one land of `z` at `abc1234` on that later send
- **AND** that later card is left as answered, its send not read as spent, and no card follows it asking for `z` again
- **AND** `crew card read` of it says the earlier card's send is the one spent and the user's send of this card lands `z`

#### Scenario: A write replayed
- **WHEN** the plan write posting `y`'s land is applied again to a tip that already holds that land
- **THEN** it writes nothing

### Requirement: A send's lands are posted by the first act that reads it
The lands of a send SHALL be posted by whichever act of crew's first reads it: the host's follower, `crew card read land/<kit>` or any act that raises the card, so nothing waits on an agent's session (`roles.6`, `teams.24`).

#### Scenario: Read by the card's read
- **WHEN** the user sent `land/crew` with `y` ticked, no raise has read the send, and main-level ops runs `crew card read land/crew`
- **THEN** that read posts `y`'s land and prints it with its request

#### Scenario: Read with no session of ops's running
- **WHEN** the user sends `land/crew` with two rows ticked, no session of main-level ops runs, and a rail read on the main level's host raises the card
- **THEN** that raise posts the two lands in the card's order, and a second raise posts none

### Requirement: The landings card's read prints the lands crew posted
`crew card read land/<kit>`, once the user has sent the card, SHALL print the rows the send lands in the card's order, those an earlier send still lands first, each with the land crew posted for it and its request, or why none is posted: it takes main first, its land was stopped, or it landed or left the plan since, a fix of main only once landed or dropped. A send ticking no row SHALL print that nothing lands. The read SHALL print no command for any agent to run (record 0056 point 5).

#### Scenario: Two bolts sent
- **WHEN** the user sent `land/crew` with `a` and `c` ticked and `b` cleared, and crew's raise posted `a`'s land as request 57 and `c`'s as request 58
- **THEN** `crew card read land/crew` prints `a` then `c`, each with its request, and no `crew bolt submit` or other command

#### Scenario: A ticked bolt taking main first
- **WHEN** the user ticked `z` on `land/crew`, and the run record holds `z` forecast to conflict with main at the head the card showed
- **THEN** the read says `z` takes main first and the user's send stands for it, and names no land of `z`

#### Scenario: Nothing ticked
- **WHEN** the user sent `land/crew` with no box ticked
- **THEN** the read says nothing lands, and no land is posted

#### Scenario: A fix of main sent after a later fix was launched
- **WHEN** the user sent `land/crew` with `main--red` ticked, ops having launched `main--blue`, a fix of crew's main, after the card was posted, and crew's raise posted `main--red`'s land as request 7
- **THEN** the read names `main--red` to land, with request 7, and never says that it left the plan

#### Scenario: A fix of main dropped since the send
- **WHEN** the user sent `land/crew` with `main--red` ticked, and `requests.rec` now holds a drop of its launch
- **THEN** the read says `main--red` was dropped and is no fix to land

#### Scenario: A fix of main an earlier send lands
- **WHEN** the user's send of `land/crew` ticked `main--red`, crew posted its land as request 7, and the card that followed waits on the user
- **THEN** the read names `main--red` among what an earlier send lands, with request 7, at the head Flume's status names its place at; where crew can't read that head, it says it can't tell, and why

### Requirement: A bolt started before bolts were base places has no box
A started bolt with no launch of `bolt/<bolt>` in the drive's requests SHALL land under the crew that started it. Once it reads proven, and while its kit's main does not hold its work, its row on its kit's landings card SHALL have no box and SHALL say it was started before bolts were base places and lands under the crew that started it, and crew SHALL post no land for it (record 0056). Once main holds its work, it is no row (bolt-teams).

#### Scenario: Beside a bolt that can land
- **WHEN** crew's bolts `y` and `w` read proven, `y` launched as a base place and `w` started by an older crew, with no launch of `bolt/w`, and crew's main does not hold `w`'s work
- **THEN** `land/crew` shows `y` ticked and `w` with no box, `w`'s row saying it was started before bolts were base places and lands under the crew that started it, and no raise posts a land of `w`

#### Scenario: Landed by the crew that started it
- **WHEN** `w`'s landing by an older crew has landed, and GitHub's main holds `w`'s work
- **THEN** `land/crew` shows `y` ticked and no row for `w`

### Requirement: A landing the runner or Flume stopped keeps its box
A bolt whose land the runner answered refused, Flume naming no place on its branch, or whose submission Flume reports withdrawn or refused and waiting on its caller, as the runner's report carries it, SHALL keep its box while its kit's main does not hold its work. Its row SHALL say what stopped its landing at that head, in the runner's or Flume's words, nothing of the bolt's. The send that ticked it SHALL be spent for good: crew SHALL post no land of it on that send again, at any head.

#### Scenario: The runner refuses the land
- **WHEN** the user sent `land/crew` with `z` ticked, crew posted `z`'s land, and the runner answered it refused, Flume naming no place on `bolt/z`
- **THEN** `z` keeps its box, its row says its landing at that head was stopped, in the runner's words, nothing of the bolt's, and no raise posts another land of `z` on that send

#### Scenario: Flume's submission withdrawn
- **WHEN** the runner's report carries `z`'s base place with its submission withdrawn, waiting on its caller
- **THEN** `z` keeps its box, and its row says its landing was stopped, in Flume's words, nothing of the bolt's

#### Scenario: A new card while it is stopped
- **WHEN** `z`'s landing was stopped and a card of crew's landings follows the one the user answered
- **THEN** the closed card's outcome names `z` as stopped, with what stopped it, and the card that follows has `z` as a row with its box, ticked as crew proposes, saying what stopped its last landing

#### Scenario: The head moves
- **WHEN** `z`'s landing was stopped at `abc1234` and `z`'s head moves to a new head that reads proven
- **THEN** `z`'s row says nothing of the stop

#### Scenario: A stopped landing that landed
- **WHEN** `z`'s landing was stopped at `abc1234`, and GitHub's main holds `abc1234` and the commit each of `z`'s units landed at on `bolt/z`
- **THEN** `land/crew` has no row for `z`, and no word of the stop is said on the card

#### Scenario: A later land stopped too
- **WHEN** the land of `y` the user's send on `land/crew` posted was stopped at `abc1234`, `y`, not marked to stay, reads proven at `def5678` with its own work unchanged, and crew's land of `y` on proof at `def5678` is stopped too
- **THEN** no land of `y` is posted on that send, at `def5678` or any head, and the card asks for `y` at `def5678` with its box, saying its land on proof was stopped

### Requirement: A row held by Flume's landing fix says so
A row whose bolt's base place has a landing fix live SHALL be held with no box, saying which fix and what it does: taking main in for a forecast or a conflict, the row taking main first, or making the failed checks pass for a failed submission, in Flume's words. A row whose landing was refused and whose landing fix is due SHALL be held at the refused head, saying Flume launches its landing fix. A row past the bound SHALL be held, saying Flume ran its landing fixes and the bolt waits on ops.

#### Scenario: Taking main in by Flume's fix
- **WHEN** `y`'s base place lists `y-1`, for a conflict, live, and `x` can land
- **THEN** `land/crew` shows `y` unticked, taking main first, naming `y-1` taking main in, and `x` ticked

#### Scenario: A failed check's fix
- **WHEN** `y`'s base place lists `y-1`, for a failed check, live
- **THEN** `y`'s row has no box and says it is held for Flume's landing fix `y-1`, which makes the failed checks pass, in Flume's words

#### Scenario: Due
- **WHEN** `y`'s landing was refused for a failed check at its head and its landing fix is due
- **THEN** `y`'s row has no box and says Flume launches its landing fix

### Requirement: A card is changed in place when the runner reports its preview anew
At each rail read on the drive's main machine, a card there that waits on the user and carries a standing ask SHALL be changed in place when the runner's report changes what the card says of that preview, its note naming the thing and what the preview now is. crew SHALL keep on that host what it last told each card of each preview, a cache whose loss costs one more change, and SHALL change no card for a report that changes nothing it says. A card the user has answered SHALL be left as it is.

#### Scenario: The runner reports a preview brought up
- **WHEN** `land/crew` waits on the user saying `y`'s preview is asked, and deneb's runner reports it up
- **THEN** the rail's read changes `land/crew` in place once, its note saying `y`'s preview is up, and the next read, with the report unchanged, changes nothing

#### Scenario: A report that changes nothing the card says
- **WHEN** deneb's runner carries sluice's listing of `y`'s preview again, up at the same addresses, at a later time
- **THEN** the rail's read leaves `land/crew` as it is

#### Scenario: The user answered the card
- **WHEN** the user has sent `land/crew`, and deneb's runner then reports `y`'s preview failed
- **THEN** the rail's read leaves `land/crew` as the user answered it

#### Scenario: What was told is lost
- **WHEN** the main machine's record of what `land/crew` was told of `y`'s preview is gone, and the rail is read
- **THEN** `land/crew` is changed in place once, saying what the runner now reports, and the record is kept again

### Requirement: Each rail row has a card key for its thing, not its version
Each rail row SHALL have one card key for its thing, not its version: `proposal/<n>` for a proposal chain, `n` its first proposal; `batch/<n>`; `land/<bolt>`; `deploy/<env>` for an open offer; `op/<env>/<n>` for a step that waits on the user, of the card that carries it or of its first-recorded environment; `record/<kit>/<number>`. A question's card has no row. There SHALL be no review row and no verify row.

#### Scenario: A bolt proven again on a new head
- **WHEN** bolt `y` was ready to land at head `abc1234`, a note on its landing card named a defect, and a fix landed on the bolt at `def5678` with its verification green
- **THEN** its landing row's key is still `land/y`, and crew raises a new landing card under it, following the one the fix held

#### Scenario: A unit built again
- **WHEN** unit `u` was constructed at head `abc1234`, and construct runs again and commits `def5678`
- **THEN** no review row or key exists for either head; the unit's revised change is due for the drive's next batch, whose card's key is the batch's

#### Scenario: A verify report saved
- **WHEN** unit `u`'s verify saves its report `verify-u-20261013-1200.md`
- **THEN** the rail has no row for it, and a card keyed `verify/u/20261013-1200` belongs to no row

#### Scenario: A proposal replaced
- **WHEN** proposal 4 is replaced by proposal 5
- **THEN** the rail's row for proposal 5 has the key `proposal/4`, and its card is the chain's

#### Scenario: The first host's step leaves a shared step on its own
- **WHEN** `op/mac-studio/7` is open naming mac-studio, macbook-pro and deneb, and mac-studio's step is recorded done on its own
- **THEN** the row keeps the key `op/mac-studio/7`, its card's, now naming macbook-pro and deneb

### Requirement: A row's card is posted under its key, filled out to eight characters
crew SHALL post the row's card with its card key as its idempotency key, filled out at its end with `_` to Pending You's eight characters when it is shorter, the same on every post of it, and SHALL record the post under the row's key.

#### Scenario: A key shorter than Pending You takes
- **WHEN** crew raises review batch 7's card, `batch/7` being seven characters, and raises it again after its first post had no answer within a minute
- **THEN** both posts are under `batch/7_`, so Pending You gives the second the card the first made, and the run record holds it under `batch/7`

### Requirement: A batch's row lasts until its card closes or it waits on nothing
A batch's row SHALL last until its card closes or the batch waits on nothing (`review-batches`). A batch whose cards were posted under `batch/<n>-<k>` before one card per batch was built SHALL keep a row for each of those keys until its card closes or the units it holds wait on nothing, and SHALL have no `batch/<n>` row.

#### Scenario: A batch of seven
- **WHEN** review batch 3 holds seven changes and no card has been posted for it
- **THEN** the rail has one batch row for it, keyed `batch/3`, holding all seven units

#### Scenario: A batch posted as two cards before
- **WHEN** the run record holds the planner's posts of batch 2's cards under `batch/2-1` and `batch/2-2` from before one card per batch, and `batch/2-1` has closed
- **THEN** the rail has one row for batch 2, keyed `batch/2-2`, holding its units as before, until its card closes

#### Scenario: An old batch card whose units have landed
- **WHEN** batch 2's cards were posted under `batch/2-1` and `batch/2-2`, neither has closed, and every unit `batch/2-2` holds has landed while one unit of `batch/2-1` has not
- **THEN** the rail has one row for batch 2, keyed `batch/2-1`, and the sweep withdraws `batch/2-2`'s card, saying its units have landed

### Requirement: A card is asked in the name of the role whose row it is
crew SHALL ask each card in the name of the role whose row it is, with the host as the session's machine and the kit's checkout as its folder; a question's card SHALL be asked in its asker's crew name by the asker's session. A card's title SHALL be the question, read cold, naming the thing.

#### Scenario: A review card
- **WHEN** a unit's change is due for a batch
- **THEN** no review card is asked for it; the batch's card, asked in the planner's name, names the unit and its team

#### Scenario: A landing card
- **WHEN** crew raises bolt `y`'s landing card for swb-1's team in switchboard-kit
- **THEN** the card is asked as `swb-1-conductor` on the team's host, sits in switchboard-kit's area in the `wrnl` group, and its title asks whether to land bolt `y` on the kit's main

### Requirement: A card is filed in its kit's area, in its drive's group
A card SHALL be filed in the area of its kit, found by the kit's git remote, in the group named for its drive; crew SHALL create a kit's area that does not exist with the key `create-area:<owner>/<kit>`, and an agent SHALL create one under no other key and never a group.

#### Scenario: The first card in a kit
- **WHEN** crew raises the first card in switchboard-kit and Pending You matches no area to its remote
- **THEN** crew makes the area under `create-area:WrenleyGroup/switchboard-kit`, named `switchboard-kit`, in the drive's group, and files the card there

### Requirement: A landings card of one row is approved only by holding the button
A kit's landings card SHALL never be landed from a key in Herdr's popup. With one row, a bolt that can land, it SHALL be an `approve` of risk high, not reversible, approved by holding the button in the Pending You app, and SHALL NOT carry the `highStakes` flag, which Pending You refuses on an approval.

#### Scenario: Landing from the popup
- **WHEN** the user presses the approve key on a landings card of one row in Herdr's popup
- **THEN** Pending You refuses it as high risk, and the bolt does not land

### Requirement: An answer on a crew card is acted on by its row's role alone
An answer on a crew card SHALL be acted on by the role whose row it is, woken in its session by the card it adopted, and by no other: the planner applies or rewrites the proposal, and reads a batch's answer with `crew card read batch/<n>`; main-level ops passes a note on a kit's landings card naming a defect in a bolt to that bolt's conductor, who starts a fix on it; main-level ops runs the deploy's approval or the step's state; the design agent sets the record's status.

#### Scenario: A proposal approved from the phone
- **WHEN** the user approves the card for proposal 4 on the phone
- **THEN** the planner is woken, runs `crew plan answer` and `crew plan approve 4`, which closes the card with what was applied, and the rail's proposal row is gone

#### Scenario: Changes asked for on a review card
- **WHEN** the user writes a note on a batch's card asking for changes to unit `x`
- **THEN** the planner is woken, `crew card read batch/<n>` prints the note and closes the card, the conductor runs construct again with its words, and no approval is asked

#### Scenario: A defect noted on a row
- **WHEN** the user's note on `land/crew` names a defect in bolt `b`
- **THEN** swancloud-ops tells `b`'s conductor the note's words, the conductor starts a fix on `b`, and `b`'s row is held for the fix

### Requirement: No role lands what the user ticked, and no process of crew's waits on an answer
No role SHALL land the bolts and fixes of main the user ticked on a kit's landings card: crew's own raise of the card posts their lands, as "The user's send on a kit's landings card posts one land for each row it lands" has it. crew SHALL then close the card at that act's event. No process of crew's SHALL wait on a card's answer.

#### Scenario: Landing approved
- **WHEN** the user leaves `a` and `c` ticked on `land/crew`, clears `b`, and sends
- **THEN** crew's next raise of `land/crew` posts a land of `a` and then one of `c`, `crew card read land/crew` prints them with their requests and no command, and no agent is asked to land or pass anything on

### Requirement: A role running as its kind is asked to act on its card's answer
Where the role runs as its kind, the host's follower SHALL write an ask of the role for each change Pending You's notice names on a card in the role's name, once per version of the card, reading nothing of the card, and the role's next run SHALL read the card in the role's own name and act on it as the woken session would.

#### Scenario: A proposal approved while the planner runs as its kind
- **WHEN** madswan's planner runs as its kind, no run of it is live, and the user approves proposal 12's card on the phone
- **THEN** the host's follower, told by Pending You's notice, writes one ask of the planner naming the card's request, and the planner's next run reads the card in madswan-planner's name and runs `crew plan answer` and `crew plan approve 12`

### Requirement: An agent adopts crew's card by get_request and runs no pendingyou command
An agent crew started SHALL adopt a card crew posted by calling Pending You's `get_request` with the card's id under its own name, as the line crew prints or tells it says, from which the fleet's wake mod adopts the card and wakes the agent's session once the card is answered and the session is idle; it SHALL run no `pendingyou` command, `hold` and `watch` among them, none through `npx`, and wait on no hold.

#### Scenario: A brief that asks the user forbids Pending You from npm
- **WHEN** the planner's, main-level ops's or the design agent's brief is printed for wrnl
- **THEN** it says never to run `npx pendingyou` or `pendingyou hold`

### Requirement: An agent adopts its open cards from the rail after a fresh start
After a fresh start an agent crew started SHALL read `crew rail` for its open cards and adopt each by calling Pending You's `get_request` with the card's id under its own name.

#### Scenario: Restarted with an answered card
- **WHEN** a conductor restarts while the user has answered its landing card
- **THEN** at its start `crew rail` names the card and its id, the conductor adopts it and acts on the answer

### Requirement: Each card act is an entry in the run record naming its card and key
Each card crew posts, changes, withdraws or closes, each answer of the user's on one of them that crew reads, and each card a crew agent posts, changes or closes through Pending You's tools, SHALL be an entry in the drive's run record naming the row's object or the asker, the card's id in `Card` and the key in `Key`, crew's read from Pending You's own reply, an agent's from the tool's result. An entry SHALL NOT hold a card's title, summary or other text.

#### Scenario: A card posted and closed
- **WHEN** crew raises `land/y`'s card `req_l1` and later closes it at the landing
- **THEN** the run record has a `card.post` entry on `bolt/y` with that key and `req_l1`, and a `card.close` entry with the same id

#### Scenario: A card posted through crew
- **WHEN** `crew ops offer srv --to abc1234` runs and Pending You answers with the card `req_d1`
- **THEN** the run record has a `card.post` entry on `env/srv` with the key `deploy/srv` and the card `req_d1`, and nothing written on the card

#### Scenario: A card the user answered
- **WHEN** crew reads `land/crew`'s card `req_l2` answered, ticking `y`
- **THEN** the run record has a `card.answer` entry on `kit/crew` with the key `land/crew`, `req_l2` and the answer in crew's words, and none of the user's own words

#### Scenario: The user's own sessions
- **WHEN** a Claude session crew did not start posts a Pending You card
- **THEN** nothing is written to crew's run record

#### Scenario: A question posted
- **WHEN** swb-1-conductor's `post_request` under `ask/swb-1-conductor/hold-the-macs` returns `req_q1`
- **THEN** the run record has a `card.post` entry on swb-1-conductor with that key and `req_q1`

### Requirement: An agent's card act whose result names no card is recorded unread
An agent's act whose result names no card SHALL be recorded on the agent with `State: unread`, and `crew rail` SHALL list each such act of the last 14 days with its agent, its act and its time.

#### Scenario: A question whose reply names no card
- **WHEN** swb-1-conductor's `post_request` under `ask/swb-1-conductor/hold-the-macs` returns a result that names no card
- **THEN** the run record has a `card.post` entry on swb-1-conductor with that key and `State: unread`, and `crew rail` lists it with swb-1-conductor, the act and its time

### Requirement: The rail prints each row's card under it and the open questions after
`crew rail` SHALL print, under each row, the row's card key, whether a card with that key is open, its id and whose it is, and whether the user has answered it, and after the groups the open question cards, each with its key, which names it, its asker and its age, and the open record cards apart.

#### Scenario: A row with its card
- **WHEN** bolt `y` reads proven and crew's card `req_l1` under `land/y` is open
- **THEN** the row's card line names `land/y` as open, `req_l1`, the conductor's

#### Scenario: A row without a card
- **WHEN** a proposal is open and its card's post was refused
- **THEN** the row's card line names `proposal/<n>` with no card open and the refusal's words

#### Scenario: A row with its card and a question open
- **WHEN** `proposal/4`'s card `req_p4` is open and swb-1-conductor's question `req_q1` is open
- **THEN** the proposal row's card line names `proposal/4`, open, `req_p4`, the planner's; and after the groups `req_q1` is listed with its key, swb-1-conductor and its age

#### Scenario: A row's card the user answered
- **WHEN** `land/crew`'s card `req_l2` is open and the run record holds the user's answer on it
- **THEN** the row's card line names `land/crew`, `req_l2`, answered, with when and what, and whose act it waits on

### Requirement: A row's card is the one open in its owner's name, others named apart
A card is open from its `card.post` entry until a `card.close` entry for the same card, or until a later `card.post` under the same key names another card, which is then the row's card while the older is taken as lost. A row's card is the one open in the row owner's name; another card open under its key, in another name, SHALL be named apart on the row as a copy that is not the row's, with whose it is.

#### Scenario: A card posted again under its row's key
- **WHEN** crew's card `req_1` under `proposal/17` read not found after the host signed in again, and the rail read posted `req_2` under `proposal/17`
- **THEN** the row's card line names `req_2` as its open card, and `req_1` is listed as lost

#### Scenario: Two cards open under one row's key
- **WHEN** afterthought's `proposal/508` row is the planner's, afterthought-planner's card `req_51` is open under it, and swancloud-planner's card `req_69` is open under it too
- **THEN** the row's card line names `req_51`, afterthought-planner's, as its card, and the row names `req_69` apart, swancloud-planner's, as a copy that is not the row's

### Requirement: A card's words are prose the phone wraps, in the document's own words
A crew card's words SHALL be prose the phone wraps, in short paragraphs, cut at whole sentences to Pending You's budget, with nothing the user has to read as raw Markdown; where a card speaks for a document, a proposal's case, a unit's opening paragraph, a record's opening sentences, it SHALL use the document's own words, never reworded.

#### Scenario: A review card
- **WHEN** unit `x`'s change is read in batch 3
- **THEN** the batch's card carries `x`'s reviewer paragraph in the reviewer's words, and no card carries `x`'s Why alone

#### Scenario: A verify card
- **WHEN** a unit's verify saves a report that raised two warnings
- **THEN** no card carries it: a verify report waits on no one, and its findings are fixed in one round

#### Scenario: A change too long for the summary
- **WHEN** a batch's paragraphs run past what the summary holds
- **THEN** the summary ends at the last whole sentence that fits, and the background holds every paragraph

#### Scenario: A proposal card
- **WHEN** crew raises the card for proposal 4
- **THEN** its title, summary, background, questions and artifacts are built from the plan and the proposal, the case and each change in the proposal's words

#### Scenario: A batch card's summary
- **WHEN** crew raises batch 7's card for four units
- **THEN** each unit's paragraph is the reviewer's opening paragraph as prose in its summary and details, with no code block in its words, the reviewer's summary rides its face as inline Markdown, and the card wraps on the phone

### Requirement: A list the user scans is an artifact on the card's face
A list the user scans, the units that land, a deploy's steps, a proposal's change, SHALL be an artifact on the card's face, one thing a line and no line over forty characters, never a comma run in the summary or the background; the background SHALL hold only what is read when the face is not enough. A path SHALL appear only inside a step's command or a deploy's log name.

#### Scenario: Six units on a landing card
- **WHEN** crew raises the landing card of a bolt of six units
- **THEN** the six names are a text artifact on the face, one a line, and the background names none of them

#### Scenario: A card follows the card its thing follows
- **WHEN** crew raises the card of srv's first step for the user after swancloud-ops's deploy card for srv
- **THEN** the step's card follows that deploy card, and the phone shows it in that card's thread

### Requirement: Each kit has one landings card in main-level ops's name, its rows in plan order
crew SHALL keep one landings card for each kit with a row it asks about waiting on its main, or a bolt landed on proof to tell, keyed `land/<kit>`, in the name of the drive's main-level ops, posted on the drive's main host. Rows SHALL be in the plan's order. The card SHALL ask only for the landing.

#### Scenario: Sluice's pull request
- **WHEN** sluice's submission at `y`'s head has pull request #23 on the kit's GitHub
- **THEN** `y`'s row links it, titled as sluice's pull request for `y`'s landing, on the card's face and in its details

#### Scenario: No pull request
- **WHEN** the kit's sluice opens no pull request for a submission
- **THEN** the row carries no link, and says nothing of one

#### Scenario: Two green bolts of one kit
- **WHEN** bolts `y` and `z` of crew, both marked to stay, read proven, `y` first in the plan
- **THEN** one card keyed `land/crew` is open in swancloud-ops's name, its rows `y` then `z`, and no card is open under `land/y` or `land/z`

#### Scenario: Bolts of two kits
- **WHEN** bolt `y` of crew and bolt `w` of swancloud, both marked to stay, read proven
- **THEN** `land/crew` holds `y`, `land/swancloud` holds `w`, and each is its own card

#### Scenario: A row carries what the bolt's card carried
- **WHEN** bolt `y` of swc-1, marked to stay, holding units `a` and `b` read in batch 7 and chore `c`, reads proven at `abc1234`, the landing of its work there made at 10:02, with pull request #23, main moved two landings since `y` was cut
- **THEN** `y`'s row names swc-1-conductor, `a`, `b` and `c (chore)`, batch 7, `abc1234` green since 10:02, two landings, pull request #23 linked, and `y`'s reading's link

#### Scenario: A second bolt is proven while the card waits
- **WHEN** `land/crew` waits on the user with one row, `y`, and bolt `z` of crew, marked to stay, reads proven
- **THEN** the card becomes a list of `y` and `z`, posted following the one it replaces since a card's kind does not change in place, with a change note naming `z`

#### Scenario: A row's head moves while the card waits
- **WHEN** `land/crew` waits on the user as a list of `y` and `z`, and a fix's merge moves `z`'s head to `def5678`
- **THEN** the card is changed in place, its note saying `z`'s head is now `def5678`, and `z`'s row carries its reading of `def5678` and `bolt/z` at `def5678` as what brings its preview up

#### Scenario: A yes frees the team for its next bolt
- **WHEN** swc-1's bolt `y` is a row of `land/crew`, and the last unit of swc-1's other bolt `z`, marked to stay, merges with sluice green at its head, and `d` is the next planned bolt of swc-1's kit
- **THEN** `y`'s row says a yes frees swc-1 for `d`

#### Scenario: Only bolts landed on proof
- **WHEN** no bolt of crew waits to land, and `y` landed on proof, unseen by the user
- **THEN** `land/crew` is open in swancloud-ops's name as a notice telling `y`, asking nothing

### Requirement: A bolt is a row that can land once its work is merged, read and verified
A bolt SHALL be a row that can land once every unit and chore of it has merged, every unit's latest change has been in a batch whose card the user has answered, its verification is green, its head the landing of its work as the runner reports it (merge-gate "A bolt's verification is its work's landing at its head, as the runner reports it alone"), and no fix of it is in flight.

#### Scenario: A green bolt
- **WHEN** every unit and chore of bolt `y` of crew, marked to stay, has merged, each unit's latest change has been in a batch the user has answered, `y`'s head `abc1234` is the landing of its last unit as the runner reports it, and no other bolt of crew can land
- **THEN** one card keyed `land/crew` is open in swancloud-ops's name, an approve of risk high, naming `y`, its units and chores and `abc1234` green

#### Scenario: A fix in flight holds the card
- **WHEN** bolt `y` would read proven, but `fix/y/gap`, started on `y`, has neither merged nor been dropped
- **THEN** `y` has no box on `land/crew`, its row on the card's face says it is held for `fix/y/gap`, and it has a box again once the fix has merged and `y` reads proven

#### Scenario: A landing row before the bolt reads proven
- **WHEN** every unit of bolt `y` has merged and one unit's latest change has not been in a batch
- **THEN** the rail's landing row for crew names `y`, saying it lands once that unit has been in a batch, and `y` is no row of `land/crew`

#### Scenario: A landing row while a batch card waits on the user
- **WHEN** every unit of bolt `y` has merged, its verification is green, and batch 7, whose card the user has not answered, holds a unit's latest change
- **THEN** the rail's landing row for crew names `y`, saying it lands once you have answered batch 7, and `y` is no row of `land/crew` until the user has answered batch 7's card

#### Scenario: A defect noted on the card
- **WHEN** the user sends `land/crew` with a note naming a defect in `y`, and `y`'s conductor runs `crew fix` on `y` in the note's words
- **THEN** `y` loses its box and its row says "held for a fix: <the note>", and it has a box again once `y` reads proven again

#### Scenario: Not marked to stay
- **WHEN** `y`, not marked to stay, reads proven as in "A green bolt"
- **THEN** no card asks for `y`: its land is posted on proof

### Requirement: A batch's card is a notice that asks nothing, the reviewer's summary on its face
A batch's card, keyed `batch/<n>`, SHALL be a Pending You notice (`fyi`) crew raises when the reviewer delivers the batch's summary, that asks nothing: no options, no question, no approval and no steps. The reviewer's summary SHALL ride the face as inline Markdown, a paragraph per unit under its name and team.

#### Scenario: A card of six units
- **WHEN** crew raises the card for batch 2 holding six units
- **THEN** the card is one `fyi` titled with batch 2, whose summary opens "6 changes to read, nothing to approve", whose words say the units go on building, whose face and background name all six units with their teams and paragraphs, and whose one link opens the batch's session

### Requirement: A batch's card's title and words say what it is about and where notes go
A batch's card's title SHALL say what the batch is about, drawn from its units' subjects, with the batch's number after; its summary SHALL say first "N changes to read, nothing to approve", since the batch before it when there is one; its words SHALL say where notes go, the reading session or the card's own note, that each reaches its unit's team as the user's words, and that the units go on building whatever the user does with the card.

#### Scenario: A batch's title and the opening of its summary
- **WHEN** crew builds batch 7's card for four units, batch 6 the batch before it
- **THEN** its title says what the four units are about, with "(batch 7)" after, and its summary opens "4 changes to read, nothing to approve, since batch 6."

### Requirement: A card carries a document's substance as inline Markdown, never a file
A document's substance shown on a crew card beyond its words SHALL be inline Markdown, an artifact of kind `code` with lang `markdown` and the text as its lines, never an uploaded file or HTML: a record's card carries the record whole so, a proposal's its new units' paragraphs, a batch's the reviewer's summary, a deploy's the kit's release notes.

#### Scenario: A document's substance on a card
- **WHEN** crew raises record 32's card
- **THEN** its one artifact is the record as Markdown, its lines the record's text, and no file is attached

### Requirement: A crew card carries only a picture, Markdown, text lists, links and steps
The only artifacts a crew card carries SHALL be an uploaded picture, inline Markdown, a list as text (a landing's units, a deploy's steps, a proposal's change), a link as a `url` artifact (sluice's pull request, a batch's reading), and a step's commands as action steps.

#### Scenario: A card with nothing to show
- **WHEN** crew raises a landing card
- **THEN** its artifacts are the units that land as text and, when sluice opened one, the pull request's link, and it carries no reading session

### Requirement: A record's card is an approval of risk low carrying the record whole
A record's card SHALL be an `approve` of risk low, reversible, with no options and no steps, titled "Accept record <number> in <kit>: <title>", its summary the record's opening sentences, its background the record's decision and, when the record quotes the user's words from the design talk, "Your own words, recorded as your decision:" and the quote, and one artifact, the record whole as Markdown; it SHALL link no reading session.

#### Scenario: A record card marked high risk
- **WHEN** crew raises record 21's card with no alternatives file
- **THEN** it is an approval of risk low, reversible true, with the record's opening sentences and the Markdown, and no options

### Requirement: A record a rule decided between alternatives is carded as a choice
When the design agent runs `crew record … --proposed --alternatives <file>`, because a rule of the user's decided the record between alternatives, the record's card SHALL be, instead of an approval, a choice asked once: loosen the rules as drafted and take the other path, accept the record as ruled, or send it back with a note. crew builds both, so no other form arises.

#### Scenario: A record card as a choice
- **WHEN** the design agent runs `crew record switchboard-kit 32 --proposed --alternatives alternatives.md`, the file naming two ways, `ops.3` and `ops.7` as the rules that chose, and each loosened
- **THEN** the card is a choice of loosen, as ruled, or send back, with the file's Markdown on its face before the record, and the user's answer reaches the design agent as the record's status

### Requirement: A record's choice carries its alternatives before the record and recommends the user's own path
The choice's face SHALL carry the alternatives file as inline Markdown, the alternatives, the rules that decided and each rule as it would read loosened, before the record whole, and the recommended option SHALL be the one the user's own quoted words point to, else accepting as ruled.

#### Scenario: An alternatives file crew cannot read
- **WHEN** `--alternatives` names a file that is not there
- **THEN** the command refuses, naming the file, and raises nothing

### Requirement: crew changes its card in place while it waits on the user
When crew changes one of its own cards because its thing changed, it SHALL change the card in place while the card waits on the user.

#### Scenario: A card waiting on the user
- **WHEN** crew changes its card `req_1` under `land/b1`, which waits on the user
- **THEN** `req_1` is changed in place with the change note

### Requirement: An answered card is acked with the change note and followed by a new card
Once the user has answered a card crew changes, which Pending You no longer changes, crew SHALL ack it with the change note as its outcome and post the new version as a new card that follows it, in the same owner's name, saying first that the user answered the earlier card, when and with what, and what changed since, as every card that follows one the user answered says it. The run record SHALL hold the answered card's close, with the answer, and the new card's post, both under the row's key.

#### Scenario: A card the user answered
- **WHEN** crew changes its card `req_1` under `land/b1` after the user has answered it
- **THEN** `req_1` is acked with the change note, and a new card following `req_1` is posted, its summary opening with what the user answered on `req_1` and what changed. The run record has `req_1`'s close, with the answer, and the new card's post under `land/b1`, and `crew card read land/b1` finds the new card

### Requirement: A card posted under a key whose last card closed takes the key's revision
Every card crew posts under a row's key after a card of the owner's under that key has closed SHALL take the key with its revision, `<key>:<n>`, as its idempotency key, so Pending You never gives the closed card back. The revision SHALL be past every revision crew knows spent under the key, however long ago: each it posted a card under, and each Pending You gave a card back for. A post given back SHALL move past them all in one step.

#### Scenario: A card raised again after its last card closed
- **WHEN** crew raises b1's landing card after the user declined the last one under `land/b1`, or follows an answered one with its new version
- **THEN** it is posted under `land/b1:2` as a new card

#### Scenario: A key whose earlier cards are older than the days crew reads a card's record from
- **WHEN** crew raises `land/swancloud`'s card after its card posted under `land/swancloud@afterthought:121` closed, the cards that spent `:1` to `:116` being older than the thirty days of its run record a card's raise reads
- **THEN** it is posted under `land/swancloud@afterthought:122` as a new card, and asks no revision before it

#### Scenario: A key whose record is behind several spent revisions
- **WHEN** the run record's last thirty days show `land/b1`'s cards up to `land/b1@wrnl:2`, the host's older record holds the cards that spent `:3` to `:5`, and Pending You gives back `req_3`, ended, for `land/b1@wrnl:3`
- **THEN** crew records that post given back with its revision, asks `land/b1@wrnl:6` in the same raise, and that new card is the row's card

#### Scenario: A key with no post in the days crew reads
- **WHEN** crew raises `land/b1`'s card after none in the last thirty days, the host's older record holding the cards that spent `land/b1@wrnl` to `:3`
- **THEN** it is posted under `land/b1@wrnl:4` as a new card, with no post given back

### Requirement: A card still open under its key keeps its key and is recorded once
A card still open under a row's key SHALL keep its own key, so posting it again gives it back, and the run record SHALL hold one post of it: a post Pending You answers with the card this host's record already holds open under the key and owner is that card, printed with the line that adopts it and recorded no second time.

#### Scenario: A card posted again while it is open
- **WHEN** crew posts its card under `land/b1` again while `req_1` is open there
- **THEN** it is posted under the key its first post took, `land/b1_`, and Pending You gives `req_1` back

#### Scenario: Two rail reads raise a row's card at once
- **WHEN** two rail reads on mac-studio, from two agents' starts, sweep at once, each posts `op/srv/1`'s card, and Pending You gives both `req_1`
- **THEN** the run record holds one `card.post` of `req_1` under `op/srv/1`, written by the read that recorded it first, and the other read prints `req_1` and `call get_request (requestId req_1, name <role>)`

### Requirement: A user's step is a do card, and an agent's own step has none
A step whose doer is the user SHALL be a `do` card with the step's words, where it is done, each command whole as an action step, what is seen when it worked, and the options Done, Skip and Later. A step an agent runs on its own SHALL have no card.

#### Scenario: A password only the user can rotate
- **WHEN** the deployer records a step with doer user and two commands
- **THEN** the card keyed `op/srv/1` is a `do` with both commands whole, where to run them, when it is done, and Done, Skip and Later

#### Scenario: A step an agent runs on its own
- **WHEN** the deployer records a step with doer main-ops, when quiet, not held
- **THEN** no card is raised, and the step runs at the quiet moment

### Requirement: A deploy's steps for the user are carded one at a time
When steps for a card wait on an environment, crew SHALL raise one card at a time there: the first following the deploy's card, each next one following the one before, raised when crew closes it. A card naming several environments SHALL be the open step card on each. The next card SHALL be the earliest-recorded step whose environments have none open. A step recorded again while its own card is open changes that card.

#### Scenario: Two steps after one deploy
- **WHEN** srv's deploy ends with a step that is the user's and a step held for the user's word
- **THEN** one card is open, following the deploy's card, and the second is raised following the first when the first is closed

#### Scenario: A shared step's card holds a host's own step back
- **WHEN** `op/mac-studio/7` is open naming mac-studio and deneb, and deneb's deploy ends with a step of the user's of its own
- **THEN** deneb's step has no card until `op/mac-studio/7` is closed, and is then raised following it

#### Scenario: Two shared steps recorded in opposite orders
- **WHEN** steps a and b, each the user's, are recorded on mac-studio and on deneb, a before b on mac-studio and b before a on deneb, and a's record on mac-studio is the earliest of the four
- **THEN** a's card is raised, naming both hosts, and b's is raised following it once it is closed, neither waiting on the other's host for ever

### Requirement: A row's card is changed in place with a note the user sees
When what a row's card asks changes while it is open, crew SHALL change the one card in place with a change note the user sees, and SHALL post no second card under a new key. A proposal chain's card SHALL be the first proposal's, and the rail's row for the replacing proposal SHALL carry it.

#### Scenario: A proposal rewritten while its card waits
- **WHEN** proposal 4's card, its rows in one list, is open and unanswered, and the planner runs `crew plan propose <file> --replaces 4` and proposal 5 is accepted
- **THEN** the card keyed `proposal/4` is changed in place to proposal 5's, with the change note "Rewritten as proposal 5 after your note", and the rail's row for proposal 5 names it as its card

#### Scenario: A merge moves a bolt with an open landing card
- **WHEN** the landing card `land/y` is open and unanswered, and a merge into bolt `y` moves its head to `def5678`
- **THEN** crew changes the card in place, "Its head is now def5678", and posts no second card

#### Scenario: A newer head offered
- **WHEN** `deploy/srv`'s card is open for `abc1234` and the deployer offers `def5678`
- **THEN** the same card is changed to `def5678`, with the change note "Now offering def5678, which includes abc1234"

#### Scenario: A conductor agrees
- **WHEN** `proposal/4`'s card says it waits on crw-2's conductor and that conductor runs `crew plan agree 4`
- **THEN** the card is changed in place, "No longer waits on crw-2-conductor"

#### Scenario: A step recorded again with new words
- **WHEN** `op/srv/1`'s card is open, raised from the deployer's text for its step, and main-level ops records that step again waiting on the user with new words
- **THEN** the same card is changed in place, "Recorded again: its words changed", and the command prints its id and `call get_request (requestId <id>, name <role>)`; recorded again with the words the card shows, the card is not changed and the command prints the same line

### Requirement: A card that asks questions is withdrawn and followed, never changed in place
A card that asks questions, a proposal's whose rows fill more than one list, SHALL never be changed in place, since Pending You's `update_request` changes no card's questions: while it waits crew SHALL withdraw it with the change note and post its new version following it, under the key's next revision.

#### Scenario: A proposal whose rows fill more than one list rewritten while its card waits
- **WHEN** proposal 4's card asks its seven rows as `rows-1` and `rows-2`, is open and unanswered, and the planner runs `crew plan propose <file> --replaces 4` and proposal 5 is accepted
- **THEN** the card is withdrawn, "Rewritten as proposal 5 after your note", and proposal 5's card, asking proposal 5's rows, is posted under `proposal/4:2` following it, since Pending You changes no card's questions in place; the rail's row for proposal 5 names the new card

### Requirement: A card whose form changes is withdrawn and followed
A rewrite that moves a proposal's card to another form, a hold-to-approve, a choice, one list or lists, read from the replaced proposal's commands, SHALL be followed the same way as a card that asks questions, since Pending You changes no card's kind in place.

#### Scenario: A rewrite that moves a proposal's card to another form while it waits
- **WHEN** proposal 4's card asks its seven rows as `rows-1` and `rows-2`, is open and unanswered, and proposal 5, which replaces it, has three rows, one list
- **THEN** the card is withdrawn, "Rewritten as proposal 5 after your note", and proposal 5's one list is posted under `proposal/4:2` following it; so is a hold-to-approve rewritten to a list, or a list to lists

#### Scenario: A step's card that changes in kind
- **WHEN** `op/srv/1`'s card, the user's `do`, is open and its step is recorded again with main-level ops its doer, held for the user's word
- **THEN** the card is withdrawn, "Recorded again: its doer and its hold changed", and the step's choice is posted under `op/srv/1:2` following it, since Pending You changes no card's kind in place

### Requirement: A preview refused or not there yet is said on its row and holds nothing
A preview the runner refuses, in its own words or in sluice's as it carried them, or one crew cannot ask for or cannot read in the runner's report, SHALL be said on its row or line with that reason, the card changed in place while it waits on the user. A preview the runner has not answered yet, or has answered held, SHALL be said as asked and not there yet, naming the host whose runner brings it up. No preview refused, not there yet, failed or no longer listed SHALL hold the landing.

#### Scenario: The runner refuses the preview
- **WHEN** swancloud-ops has run `crew card preview land/crew y`, writing request 12, and deneb's runner, where `y`'s work runs, answers request 12 refused with the words `its Act preview, which crew's implementation does not read`
- **THEN** at the rail's next read on the drive's main machine `land/crew` is changed in place, `y`'s row saying its preview could not be brought up, in the runner's words, listing no addresses, and `y` keeps its box

#### Scenario: The host's sluice has no preview command
- **WHEN** deneb's runner runs a sluice that refuses `sluice preview`, and answers request 12 refused, carrying sluice's words
- **THEN** `land/crew` is changed in place, `y`'s row saying its preview could not be brought up, in sluice's words, listing no addresses, and `y` keeps its box

#### Scenario: A kit that declares no preview
- **WHEN** deneb's runner answers request 12 refused with sluice's words that the kit's policy at `y`'s head declares no preview
- **THEN** `y`'s row says its preview could not be brought up, in sluice's words, and `y` keeps its box

#### Scenario: A line naming a branch sluice does not land
- **WHEN** the planner has run `crew card preview batch/7 a/demo` for a line naming `unit/a` at `abc1234`, and the runner answers it refused with sluice's words that no `[branches]` table names `unit/a`
- **THEN** batch 7's card is changed in place, saying under `a` that `demo` could not be brought up, in sluice's words

#### Scenario: Not answered yet
- **WHEN** request 12 is written and deneb's runner has not answered it
- **THEN** `y`'s row says its preview of `abc1234` is asked of the runner on deneb and is not there yet, and that nothing waits on it

### Requirement: A card changes in place when its preview fails, goes or comes up
A preview whose addresses were listed and that sluice's listing, as the runner carried it, then shows failed SHALL change the card in place to say it did not come up, its addresses no longer listed; one sluice no longer lists SHALL change the card in place to say so; one that comes up after the card said it was not there yet SHALL change the card in place to list its addresses. A card the user has answered SHALL be left as it is.

#### Scenario: The stack fails to come up
- **WHEN** `y`'s row lists a preview's addresses and deneb's runner then carries sluice's listing of it as failed
- **THEN** the card is changed in place with a note that `y`'s preview did not come up, the row says so and lists no addresses, and `y` keeps its box

#### Scenario: The host is busy when the card is raised
- **WHEN** deneb's runner answers request 12 held, and at a later pass answers it done with sluice's listing of it up
- **THEN** the row says its preview waits for room on deneb, and the card is then changed in place with a note that `y`'s preview is up, listing its addresses

#### Scenario: A preview sluice no longer lists
- **WHEN** `y`'s row lists a preview's addresses and deneb's runner then carries it as no longer listed by sluice
- **THEN** the card is changed in place with a note that `y`'s preview is gone, the row saying sluice on deneb no longer lists it and listing no addresses

### Requirement: A card belongs to its host's sign-in and is asked after only from there
A card belongs to the Pending You sign-in of the host it was posted from, and each row's card is raised and waited on only where its owner runs: a proposal's, a batch's, a deploy's, a step's and a kit's landings card on the drive's main level's host. crew SHALL neither ask after nor close the older copy from a host whose sign-in does not reach it.

#### Scenario: Read on another host
- **WHEN** the rail is read on a host where the row's owner does not run while its card is held on mac-studio
- **THEN** that read posts no card for the row

### Requirement: A row's card held on another host is posted again on its owner's host
When the owner's newest card under a row's key was posted from another host and no close ends it, or its last close is as lost to the owner on any host, and no newer card of the owner's is under the key, the rail's next read on the owner's host SHALL post the row's card again there under the row's key, through its kind's raise, its summary opening with the words that say an older copy was lost and to dismiss it in the app, while the row still waits on its card.

#### Scenario: The main level moved to another host
- **WHEN** batch 13's card was posted from mac-studio, the drive's main level now runs on deneb, the user has not answered the batch where crew can read it, and the rail is read on deneb
- **THEN** crew posts batch 13's card again on deneb under `batch/13` in the planner's name, its summary opening "An older copy of this card was lost: dismiss it in the app.", the rail shows the new card's id as the row's, and the read lists the older card as lost and the new one as posted

#### Scenario: A proposal's card left on the host the main level left
- **WHEN** proposal 13's card was posted from mac-studio in the planner's name, proposal 13 is still open, the main level now runs on deneb, and the rail is read on deneb
- **THEN** crew posts proposal 13's card again on deneb under `proposal/13`, in its form, its summary opening with the words that say an older copy was lost, and the rail shows the new card's id as the row's

#### Scenario: A deploy's and a step's card left behind
- **WHEN** `deploy/dev`'s card, or `op/dev/2`'s, was posted from mac-studio in main-level ops's name, the offer or the step still waits on the user among the operations recorded on deneb, and the rail is read on deneb
- **THEN** crew posts that card again on deneb in main-level ops's name, saying an older copy was lost

#### Scenario: A landings card left on the host the main level left
- **WHEN** `land/crew` was posted from mac-studio in swancloud-ops's name, the main level now runs on deneb, bolt `y` of crew still reads proven, and the rail is read on deneb
- **THEN** crew posts the landings card again on deneb under `land/crew`, with `y` as its row, saying an older copy was lost

#### Scenario: Lost to the planner on the host it was posted from
- **WHEN** batch 13's card was recorded lost to the planner on mac-studio, no card was posted under `batch/13` since, and the rail is read on deneb, the main level's host
- **THEN** crew posts batch 13's card on deneb, its summary saying an older copy was lost

### Requirement: The rail takes a card posted again as the row's, and posts none for a row that no longer waits
The rail SHALL take the new card posted again on the owner's host as the row's. A row that no longer waits SHALL have no card posted again, and the rail's read SHALL say its raise posted none.

#### Scenario: The batch no longer waits
- **WHEN** batch 13's card is held on mac-studio and every unit batch 13 holds has landed
- **THEN** no card of batch 13 is posted on deneb

#### Scenario: The proposal no longer waits
- **WHEN** proposal 13's card is held on mac-studio and proposal 13 was approved since
- **THEN** no card of proposal 13 is posted on deneb

### Requirement: A stranded record's card is posted again on the main level's host while it is proposed
When the design agent's newest card under a record's key was posted from another host and no close ends it, or was lost to it on any host, no newer card of the design agent's is under the key, and the record's last status crew recorded is proposed and not settled in the pane, the rail's next read on the main level's host SHALL post the record's card again there under `record/<kit>/<number>`.

#### Scenario: A record settled since
- **WHEN** record 21's card is held on mac-studio and `crew record atlas-kit 21 --accepted` was recorded since
- **THEN** no card of record 21 is posted on deneb

### Requirement: A record's card posted again is built from the record on the kit's main
A decision record's card has no rail row and is raised in the design agent's name on the main level's host. The record's card posted again SHALL be built from the record as the kit's main holds it, its summary opening with the words that say an older copy was lost.

#### Scenario: A record's card left on the host the main level left
- **WHEN** record 21 in atlas-kit was raised from mac-studio with no alternatives, is still proposed, the main level now runs on deneb, and the rail is read on deneb
- **THEN** crew posts record 21's card again on deneb under `record/atlas-kit/0021` in wrnl-design's name, built from the record on atlas-kit's main, its summary opening with the words that say an older copy was lost, and the rail lists the new card under the decision records

### Requirement: A record's status records whether its card offered alternatives
`crew record --proposed` SHALL record on its `record.proposed` entry whether the card it raised offered alternatives, keeping none of the file's words.

#### Scenario: A record's status says its card offered alternatives
- **WHEN** the design agent runs `crew record switchboard-kit 33 --proposed --alternatives alternatives.md`, after record 32 was proposed with no alternatives file
- **THEN** record 33's `record.proposed` entry records that its card offered alternatives, and record 32's records none

### Requirement: A stranded record card with alternatives is raised again only by its command
A stranded record card raised with alternatives SHALL NOT be posted again by the rail's read, since crew keeps no copy of the alternatives file: the read SHALL say so, naming `crew record <kit> <number> --proposed --alternatives <file>` for the design agent; and `crew record --proposed`, run while its record's card is stranded so, SHALL post the card saying an older copy was lost.

#### Scenario: A record raised with alternatives
- **WHEN** record 32's card was raised from mac-studio with `--alternatives`, the main level now runs on deneb, and the rail is read on deneb
- **THEN** no card is posted, and the read names `crew record switchboard-kit 32 --proposed --alternatives <file>` for wrnl-design

#### Scenario: The command raises it
- **WHEN** wrnl-design then runs `crew record switchboard-kit 32 --proposed --alternatives alternatives.md` on deneb
- **THEN** the card is posted on deneb as a choice, its summary opening with the words that say an older copy was lost

### Requirement: Each landings row carries its forecast conflicts, or why none could be made
Each row of a kit's landings card SHALL carry the conflicts crew forecasts when its bolt is merged onto the kit's main and onto each bolt above it on the card, from their merge base, naming the files and the bolt or main each is with, or saying none is forecast. A forecast crew cannot make SHALL be said on its row with why, and SHALL hold nothing.

#### Scenario: Two bolts touch one file
- **WHEN** `y` and `z` of crew are rows in that order, and both change `plugin/lib/plan.py`'s same lines
- **THEN** `z`'s row says it is forecast to conflict with `y` on `plugin/lib/plan.py`, and `y`'s row says no conflict is forecast

#### Scenario: A bolt behind main
- **WHEN** main has landed a change to `README.md` that bolt `y` also changes
- **THEN** `y`'s row says it takes main first, forecast to conflict with main on `README.md`

#### Scenario: A bolt branch crew cannot read
- **WHEN** bolt `y` was made before gives went through sluice and its branch is on no host crew can read it from
- **THEN** `y`'s row says its forecast could not be made and why, and `y` keeps its box

### Requirement: Forecasts are made again when the card is raised or changed or main moves
Forecasts SHALL be made again whenever the card is raised or changed, and whenever the kit's main moves while the card is open, against GitHub's main after a fetch and each bolt where it lives.

#### Scenario: Main moves under an open card
- **WHEN** `land/crew` is open with `y` as a row forecast against main at `a1b2c3d`, and the rail is read on the main level's host once crew's checkout of the kit reads GitHub's main, as last fetched, at `e4f5a6b`
- **THEN** crew raises `land/crew` again, fetching GitHub's main and forecasting `y` against `e4f5a6b`

#### Scenario: Main has not moved
- **WHEN** `land/crew` is open with its rows forecast against `a1b2c3d`, and the rail is read with GitHub's main still at `a1b2c3d`
- **THEN** the read raises no landings card and fetches nothing for it

### Requirement: A bolt whose landing Flume refused is held at that head with no box
A bolt whose landing Flume refused for its own content, its verdict at that head failed or in conflict as the runner's report carries it, SHALL be held on its row at that head with no box, in Flume's words, while the bolts after it go on (record 0056 point 4). crew SHALL post no land of it again at that head.

#### Scenario: The second of three is refused
- **WHEN** the user sends `land/crew` with `y`, `z` and `w` ticked, and Flume's verdict on `z`'s submission is a conflict with main on `plugin/lib/plan.py`
- **THEN** `y` and `w` land, `z` stays on crew's landing row held with no box, saying in Flume's words that its landing was refused in conflict and that it takes main first, its take-main fix is launched once, and the next landings card raised carries `z` held with no box

#### Scenario: Submitted again with nothing submitted
- **WHEN** `z` was refused for a failed check at `977138a`, and later raises read the runner's report with `z` still at `977138a`
- **THEN** crew posts no land of `z` again, so nothing of it is submitted, and `z` is still held on its row with no box for a fix on the bolt, its row saying nothing of a stop

### Requirement: A refused row says whether it waits for a fix or takes main first
A failed check's row SHALL say its landing was refused and the bolt is open for work, and that it waits for a fix on the bolt, which main-level ops starts with Flume's words. A conflict's row SHALL say it takes main first, its take-main fix launched once however often the refusal is read (bolt-teams "A conflict with no landing fix launches crew's take-main fix"). No row SHALL name a team.

#### Scenario: A check fails
- **WHEN** Flume's verdict on `z`'s submission is failed, waiting on its caller, its words naming `tests:logic`
- **THEN** `z` is held on its row with no box, saying its landing was refused and the bolt is open for work, in Flume's words, and that it waits for a fix on the bolt

### Requirement: A refused bolt proven at a new head lands on its send or has a box again
Once a refused bolt's head moves and it reads proven, crew SHALL post its land on the user's send that ticked it when that send still stands for its work, and it SHALL otherwise have a box again.

#### Scenario: The fix merges
- **WHEN** a fix taking main in, launched on `z`, merges into `z` and `z` reads proven at its new head, its own work unchanged since the user's send
- **THEN** `z` has no box on any landings card, and crew posts its land on that send

#### Scenario: A fix that changes the bolt's work merges
- **WHEN** `z` was refused for a failed check, and a fix on `z` commits a change and merges, and `z` reads proven at its new head
- **THEN** `z` has a box on `land/crew` again, its note naming the fix's commit

### Requirement: A landing whose outcome crew can't tell holds nothing
A landing whose outcome crew can't tell from the runner's report SHALL hold nothing: its row SHALL say its landing can't be told and why, and crew SHALL post no land of it again at that head (`read.1`). A landing that did not land for any other cause SHALL NOT hold its row.

#### Scenario: An outcome crew can't tell
- **WHEN** crew posted `z`'s land, and the branch of the runner that took `z`'s work can't be read
- **THEN** `z` is not held, its row says its landing can't be told and why, and no land of `z` is posted again at that head

#### Scenario: A bolt the user left
- **WHEN** the user cleared `z` on their send of `land/crew`, and main then lands a change `z` also makes
- **THEN** `z` keeps its box on the card that follows, unticked, and is not held taking main first

### Requirement: An answered landings card closes once each bolt it ticked has landed, been held or stopped
A landings card the user has answered SHALL be left as it is until every bolt they ticked has landed, been held or been stopped, then closed naming what landed and where GitHub's main holds it, what was held and why, what was stopped and in whose words, and what was left; a new card SHALL follow it while rows can land. A row proven meanwhile SHALL close it sooner, its send kept. The close SHALL keep the user's send for each ticked bolt held whose send still stands, saying so.

#### Scenario: Everything ticked lands
- **WHEN** the user sent `land/crew` with `y` and `z` ticked and both land
- **THEN** the card is closed saying `y` and `z` landed and where GitHub's main holds them, and no landings card of crew is open

#### Scenario: One left out
- **WHEN** the user sent `land/crew` with `y` ticked and `z` cleared, and `y` lands
- **THEN** the card is closed saying `y` landed and `z` was left, and a new card follows it with `z` as its one row

#### Scenario: A ticked bolt held at the close
- **WHEN** the user sent `land/crew` with `y` and `z` ticked, `y` lands and Flume refuses `z` for a failed check
- **THEN** the card is closed saying `y` landed and `z` was held and why, and that the send stands for `z` while its own work is unchanged

#### Scenario: A ticked bolt stopped at the close
- **WHEN** the user sent `land/crew` with `y` and `z` ticked, `y` lands and the runner answers `z`'s land refused
- **THEN** the card is closed saying `y` landed and `z` was stopped, in the runner's words, and a new card follows it with `z` as a row with its box

### Requirement: A landings card is open only while a row can land or a landing on proof is untold
A send ticking none SHALL close the landings card, landing nothing. With no row that can land and no bolt landed on proof left to tell, no card SHALL be open, and the next row the card asks about, or the next bolt landed on proof, SHALL raise one, following nothing.

#### Scenario: The next proven bolt
- **WHEN** no landings card of crew is open and bolt `w`, marked to stay, reads proven
- **THEN** `land/crew` is posted with `w` as its one row, following no card

#### Scenario: The next landing on proof
- **WHEN** no landings card of crew is open and `y` lands on proof
- **THEN** `land/crew` is posted as a notice telling `y`, following no card

#### Scenario: Nothing to ask and nothing to tell
- **WHEN** `land/crew` waits on the user with `z`, marked to stay, the user lifts `z`'s mark, `z` lands on proof, and the user taps the notice that tells it
- **THEN** no card of crew's landings is open

### Requirement: A follow-on card opens with one paragraph on the user's answer and what changed
Every card crew posts that follows a card the user answered SHALL open its summary, and its details, with one paragraph saying that the user answered the earlier card, when the earlier card was posted and by when crew recorded their answer, what they answered, and what has changed since, before anything else the card says, so a card asked again is never read as a repeat.

#### Scenario: A record revised after the user's note
- **WHEN** the user answered record 0019's card `req_1`, posted 2026-10-23 13:10 UTC, with a note, crew recorded it by 14:02 UTC, and the design agent revises the record at `4be21c0`
- **THEN** the card that follows `req_1` opens "You answered the card before this one, posted 2026-10-23 13:10 UTC, by 14:02 UTC: declined, with a note. Since then: revised at 4be21c0", with the commit's subject, before the record's own opening

### Requirement: A follow-on card gives the answer crew recorded at the earlier card's close
A card the user answered is one the run record shows closed after their answer, declined among them, and one whose follow-on crew withheld (below). What the user answered on the earlier card SHALL be the answer crew recorded at the earlier card's close; where the run record holds none, the opening paragraph SHALL say crew holds no record of what they answered.

#### Scenario: A deploy offered again after the user declined it
- **WHEN** the user declined deneb's deploy of `ddcf2cb` and the deployer offers deneb `e104bcf`
- **THEN** the new deploy card follows the declined one and opens saying the user declined `ddcf2cb`, when, and that the offer is now `e104bcf`

#### Scenario: An answer crew holds no record of
- **WHEN** a card that follows one the user answered is posted, and the run record's close of the earlier card holds no answer, as a close made before crew recorded answers
- **THEN** its opening says the user answered the earlier card, when, that crew holds no record of what they answered, and what changed since

### Requirement: A follow-on card says what changed in the words its event gives
What changed since the user answered SHALL be the sentences the event that raised the card gives: a record's new commit; a proposal's rewrite read against the proposal it replaces; a deploy's newer head; a step's place after the card it follows; what the user's send on a kit's landings card landed, held, stopped and left, and the bolts proven or moved since.

#### Scenario: A proposal rewritten after the user's note
- **WHEN** the user answered proposal 239's card with a note and the planner rewrites it as proposal 241, which adds unit `x` and no longer adds unit `y`
- **THEN** the card that follows says first what the user answered and that proposal 241 adds `x` and no longer adds `y`

#### Scenario: The landings card after a send that left a bolt
- **WHEN** the user sent `land/crew` with `y` ticked and `z` cleared, and `y` lands
- **THEN** the card that follows opens saying the user sent the earlier card, when, ticking `y` and leaving `z`, and that `y` landed and `z`, which they left, waits on this card

#### Scenario: The landings card after a send whose bolt was stopped
- **WHEN** the user sent `land/crew` with `z` ticked, and the runner answered `z`'s land refused
- **THEN** the card that follows opens saying the user sent the earlier card, when, ticking `z`, and that `z`'s landing was stopped, in the runner's words, so `z` waits on this card

### Requirement: A follow-on with nothing changed is recorded as standing, not posted
A card that follows one the user answered, for which the event that raised it gives nothing changed since the answer, SHALL NOT be posted: crew SHALL record it as a `card.post` under the row's key in its owner's name, refused in crew's own words naming the earlier card and saying its answer stands, with that card's id and the state `stands`, and SHALL refuse nothing of the event.

#### Scenario: A proposal rewritten with nothing changed
- **WHEN** the user answered proposal 239's card and the planner rewrites it as proposal 240 with the same commands and the same case
- **THEN** no card is posted for proposal 240; the run record has a `card.post` under the proposal's key, refused in crew's words naming 239's card and saying its answer stands, state `stands`; and `crew rail` shows the row with those words

#### Scenario: A deploy offered again at the head the user declined
- **WHEN** the user declined deneb's deploy of `ddcf2cb` and the deployer offers deneb `ddcf2cb` again with the same notes and steps
- **THEN** no card is posted, and the decline stands

### Requirement: A withheld follow-on is shown on the rail and posted only once something changes
The rail's card line SHALL show a withheld follow-on's words, and the rail's sweep SHALL NOT raise that row's card again; the next post under the row's key SHALL follow the card whose answer stands and SHALL be posted only when its event gives what changed since.

#### Scenario: The sweep meets a withheld card
- **WHEN** proposal 240's card was withheld and the rail is read on the planner's host
- **THEN** the sweep raises no card for proposal 240's row, and records nothing more

#### Scenario: Something changes after a withheld card
- **WHEN** proposal 240's card was withheld and the planner rewrites it as proposal 242, which adds unit `w`
- **THEN** proposal 242's card is posted following 239's card, opening with what the user answered on it and that proposal 242 adds `w`

### Requirement: An answered card's close records what the user answered from names alone
When crew closes one of its own cards that the user answered, it SHALL record on the close's entry what they answered as `Answer`, in crew's own words made from names alone: approved or declined; the options they picked, by the bolt, unit or choice each names; done, a failed step, or that they will handle it themselves; and "with a note" when they wrote one, never the note's words (`record.3`).

#### Scenario: A landings card sent with ticks
- **WHEN** the user sends `land/crew` with `land:y` ticked, `land:z` cleared and a note, and crew closes it
- **THEN** the close's entry holds `Answer: ticked y, left z, with a note`, and none of the note's words

#### Scenario: A deploy declined
- **WHEN** the user declines deneb's deploy card with the words "not tonight" and crew closes it
- **THEN** the close's entry holds `Answer: declined, with a note`

### Requirement: A card answered in a pane records that it was
A card answered in a conversation, closed as answered there, SHALL record that it was answered in a pane.

#### Scenario: A card closed as answered in its owner's pane
- **WHEN** crew closes `land/b1`'s card, waiting on the user, as answered in wrnl-ops's pane
- **THEN** the close's entry holds the state closed and `Answer: answered in wrnl-ops's pane`

### Requirement: A row taking main first stays on the landings card as an unticked box
While any row of a kit's landings card can land, each row taking main first, forecast to conflict with main or with only take-main fixes in flight, SHALL stay on the card as a box, unticked, its detail saying it takes main first and why, its consequence that ticked it lands once a fix on it has taken main in and sluice has proven it, the user's send standing through it; a row taking main first that an earlier send still lands SHALL be held with no box.

#### Scenario: One of two
- **WHEN** `land/crew` waits with `y` and `z` as ticked boxes, and main moves so that `z` is forecast to conflict with it
- **THEN** the card is changed in place, its change note saying `z` takes main first and why, `y` still ticked and `z` unticked, saying why

### Requirement: A row coming to take main first, or back, changes the waiting card in place
When a row comes to take main first while its card waits on the user, or comes back from it, crew SHALL change the card in place saying so, and SHALL NOT withdraw it and post it again: a bolt taking main in keeps the card's rows and so its form. A card left with no row that can land SHALL be withdrawn saying why.

#### Scenario: One of three
- **WHEN** `land/crew` waits with `y`, `z` and `w` as boxes, and main moves so that `w` is forecast to conflict with it
- **THEN** the card is changed in place, its change note saying `w` takes main first and why, `y` and `z` still ticked and `w` unticked

#### Scenario: Back from taking main in
- **WHEN** `land/crew` waits with `y` ticked and `z` unticked taking main first, and `z`'s take-main fix merges and `z` reads proven at `def5678`
- **THEN** the card is changed in place, its change note saying `z`'s head is now `def5678` and `z` can land again, both ticked

#### Scenario: Taking main in and back, one card
- **WHEN** `land/crew` waits with `y` and `z`, main moves under `z`, `z`'s take-main fix runs and merges, and main moves under `z` again, as switchboard-kit's identity-and-access did beside a-deploy-row on 2026-11-06
- **THEN** one card is open throughout, posted once and changed in place at each move, and none is withdrawn and posted again

#### Scenario: Nothing else can land
- **WHEN** `y` lands from `land/crew` and `z` still takes main first
- **THEN** no landings card of crew is open until `z` can land

### Requirement: A landings card is followed only when its form must change
A landings card's form SHALL be read from every row it shows. crew SHALL follow the card, instead of changing it in place, only when its form must change, as when a second bolt joins a card of one row, since Pending You changes no card's kind in place and takes no list of fewer than two boxes.

#### Scenario: Joining a card of one
- **WHEN** `land/crew` waits with `y` alone, and `z`, proven, is forecast to conflict with main
- **THEN** the card is followed by a list of `y` ticked and `z` unticked, taking main first, since a card of one row is an approval

### Requirement: A row taking main first that the user leaves unticked is not a bolt they left
A row the card showed taking main first that the user leaves unticked on their send SHALL NOT be a bolt they left: once it can land, a card asks for it, ticked as crew proposes.

#### Scenario: Unticked on the send
- **WHEN** the user sends `land/crew` with `y` ticked and `z`, shown taking main first, unticked, and `z` then reads proven
- **THEN** `z` is not left: the close names no bolt left, and the card that follows asks for `z` ticked

### Requirement: A send stands for a ticked bolt that takes main first, its card left
When the user has sent a landings card with a bolt ticked, and that bolt then takes main first, by a forecast or a take-main fix in flight, or they ticked it while its row took main first, crew SHALL keep the send standing for it: the card SHALL be left, and SHALL NOT be closed counting that bolt as held, while it takes main in.

#### Scenario: Ticked beside one that lands
- **WHEN** the user sent `land/crew` with `y` and `z` ticked, `z` lands, and `y` takes main first
- **THEN** `land/crew` is left as it is while `y` takes main in, and is not closed saying `y` was held

#### Scenario: Ticked while taking main in
- **WHEN** the user sends `land/crew` with `y` ticked and `z`, shown taking main first, ticked too
- **THEN** `y` lands, the card is left while `z` takes main in, and `z` lands on that send once it reads proven, its own work unchanged

### Requirement: A ticked bolt taking main in lands on its send once it reads proven at a new head
crew SHALL post no land of a ticked bolt taking main in while it still stands at the head the card showed or the run record holds a conflict at its head now, read where the bolt lives; once its take-main fix has moved it, its own work unchanged, and it reads proven, the next raise SHALL post its land on that send, and `crew card read land/<kit>` SHALL name it with that land's request.

#### Scenario: Ticked, then forecast to conflict
- **WHEN** the user sent `land/crew` with `y` ticked, and main moves so that `y` is forecast to conflict with it before a raise posts `y`'s land
- **THEN** `land/crew` is left as it is, its send still standing for `y`, no land of `y` is posted, and no agent is told

#### Scenario: Read after the take-main fix
- **WHEN** the run record holds `z` forecast to conflict with main at `abc1234`, the head the card showed, the user ticked `z`, and `z`'s take-main fix has moved it to `def5678`, with no conflict recorded there, and `z` reads proven
- **THEN** the next raise posts a land of `z` on that send, and `crew card read land/crew` names `z` with that land's request

### Requirement: A row the user left keeps its box and says whether it would take main first
Each row of a bolt the user left SHALL be forecast against main whenever the card is raised, as every row is, and SHALL keep its box. When its forecast against main finds a conflict, the row SHALL say it would take main first if ticked, on which files and at which revision of main, and that once ticked it takes main in first and is then asked for again; otherwise it SHALL say it lands clean.

#### Scenario: Left and clean
- **WHEN** `z` is left and its forecast against main finds no conflict
- **THEN** its row says no conflict is forecast

#### Scenario: Left and in conflict
- **WHEN** `z` is left and its forecast finds a conflict with main on `README.md` at `e4f5a6b`
- **THEN** its row says it would take main first if ticked, forecast to conflict with main on `README.md` at `e4f5a6b`, and that, ticked, it takes main in first, then is asked again

### Requirement: A left row's first conflict with main changes the card in place once
When a left row's forecast first finds a conflict with main at the bolt's head and main's revision while a card waits on the user, crew SHALL change the card in place saying so; the same forecast SHALL NOT change the card again.

#### Scenario: Left, and main conflicts with it
- **WHEN** `z` is left on `land/crew`, waiting on the user, and main moves to `e4f5a6b`, landing a change to `README.md` that `z` also makes
- **THEN** `land/crew` is changed in place, its note saying `z`, which they left, would take main first, forecast to conflict with main on `README.md` at `e4f5a6b`; `z` keeps its box, its row saying it would take main first once ticked; and no agent is told

#### Scenario: Raised again at the same heads
- **WHEN** the card is raised again and neither `z` nor main has moved
- **THEN** the card is not changed for it

### Requirement: crew card preview asks the runner by one request, running nothing of sluice's
`crew card preview` SHALL ask for the thing's preview by one request on the drive's branch: a `preview` naming the host whose runner reported the thing's work, the work it serves, its repository as the plan names it, and the branch and revision the row or line names (drive-state "A preview names its host, its work, its repository, its branch and its revision"). crew SHALL run no sluice command and read no file of sluice's for it.

#### Scenario: Asked
- **WHEN** swancloud-ops runs `crew card preview land/crew y` with `y`'s row at `abc1234`, and deneb's runner took `y`'s work
- **THEN** `requests.rec` gains one request saying `Act: preview`, `Host: deneb`, `Work: bolt/y`, `Repo: crew`, `Branch: bolt/y` and `Revision: abc1234`, with no `Done`; `land/crew` is changed in place, its note saying `y`'s preview of `abc1234` is asked of the runner on deneb; and no sluice command is run

### Requirement: crew card preview answers once its request is written and asks a standing preview no twice
`crew card preview` SHALL answer once the request is written, and change the card in place saying the preview is asked of that host's runner. Asked again while crew's ask of that revision on that host stands, and the runner has neither refused it nor carried it failed or no longer listed, crew SHALL write no second request and give back what the runner reports.

#### Scenario: Asked twice
- **WHEN** `crew card preview land/crew y` is run again while deneb's runner reports `y`'s preview of `abc1234` up
- **THEN** `requests.rec` gains no request, and `y`'s row lists the same addresses

#### Scenario: Asked again after a refusal
- **WHEN** `crew card preview land/crew y` is run again after deneb's runner refused the first request
- **THEN** `requests.rec` gains a second `preview` of `bolt/y` at `abc1234`, and the card says it is asked

### Requirement: A preview brought up is listed on the card while sluice lists it
Once the runner reports the preview brought up, crew SHALL list on the card, while sluice lists it waiting, starting or up as the runner carried that listing, each address sluice named, under the name sluice gave it.

#### Scenario: Brought up
- **WHEN** deneb's runner then answers that request done, with sluice's listing of its preview up at addresses `web` and `api`
- **THEN** at the rail's next read on the drive's main machine `land/crew` is changed in place, its note saying `y`'s preview is up, `y`'s row listing `web` and `api` with sluice's addresses and saying a preview lands nothing

### Requirement: A preview is put away on the user's done and when its row leaves the landings card
crew SHALL put away a preview it asked for from a card by one request on the drive's branch, the same `preview` marked `Done: yes`: when the owner runs `--done` on the user's word; when the bolt's row is held for a fix, lands, is dropped or otherwise leaves its kit's landings card, at that card's raise. The card, while it waits, SHALL say it was put away.

#### Scenario: The user is done
- **WHEN** the user writes "done with y's preview" on `land/crew` and swancloud-ops runs `crew card preview land/crew y --done`
- **THEN** `requests.rec` gains a `preview` naming deneb, `bolt/y`, `crew`, `bolt/y` and `abc1234` with `Done: yes`, and `y`'s row again names `bolt/y` at its head and says to write on the card to bring it up

#### Scenario: The bolt lands with its preview up
- **WHEN** `crew bolt land y` closes `y` while crew's ask of its preview stands
- **THEN** the raise of `land/crew` that follows writes its done, and the close says nothing of a preview

#### Scenario: A fix holds the landing
- **WHEN** a fix started on bolt `y` holds its row while crew's ask of its preview stands
- **THEN** the raise of `land/crew` writes its done, and no preview is asked when `y` reads proven again

### Requirement: A preview is put away when its batch's card closes or its card or row is gone
crew SHALL put away a preview it asked for from a card by one request on the drive's branch, the same `preview` marked `Done: yes`, when a batch's card closes, for its lines no other open card carries; and at a rail read on the drive's main machine, for one whose card is closed or whose row is gone, once its ask is two minutes old.

#### Scenario: A card closed elsewhere
- **WHEN** batch 7's card is closed with no crew command closing it while crew's ask of `a/demo`'s preview stands, and no other open card holds `a`, and the rail is read on the drive's main machine more than two minutes after the ask
- **THEN** the rail's read writes its done, and says so

#### Scenario: A row gone with no raise of its card
- **WHEN** `y` leaves the plan by a write that raises no landings card while crew's ask of its preview stands, and the rail is read on the drive's main machine more than two minutes after the ask
- **THEN** the rail's read writes its done, and says so

### Requirement: crew puts away only a standing preview it asked for
crew SHALL put away only a preview it asked for and has not put away, SHALL write no done for one the runner refused, and SHALL run no sluice command for it.

#### Scenario: Done with none asked
- **WHEN** `crew card preview land/crew y --done` is run and crew's last ask of `y`'s preview at its head was put away already
- **THEN** crew says it asked for no preview of `y` that stands, and writes no request

#### Scenario: A preview crew did not ask for
- **WHEN** a person brought up a preview of an earlier revision of `bolt/y` themselves, and `y` later lands
- **THEN** crew writes a done only for the revision it asked for, and none for the person's

#### Scenario: A preview the runner refused
- **WHEN** deneb's runner refused crew's ask of `y`'s preview, and `y` lands
- **THEN** no done is written for it

### Requirement: A row forecast to conflict with main takes main first, recorded once and telling no one
A row whose bolt is forecast to conflict with what the kit's main holds, by the card's forecast or by one the run record holds at the bolt's present head, SHALL take main first, saying so, the files, and that it does until a fix taking main in moves its head. The raise that first finds the conflict at a bolt head and revision of main SHALL record it once, as a `forecast` on the bolt, and SHALL tell no agent and start nothing. A conflict only with a bolt above it holds nothing.

#### Scenario: Main landed a change the bolt also made
- **WHEN** `x` and `y` read proven, and main has landed a change to `openspec/specs/artifact-buckets/spec.md` that `y`'s own archive also changed
- **THEN** `land/crew` shows `y` unticked, saying `y` takes main first, forecast to conflict with main on `openspec/specs/artifact-buckets/spec.md`, until a fix taking main in moves its head, and `x` ticked; the run record gains one `forecast` on `bolt/y` at `y`'s head and main's revision; and no agent is told

#### Scenario: Raised again at the same heads
- **WHEN** the run record holds `y`'s forecast at `y`'s present head, and the card's own forecast against main could not be made
- **THEN** `y` still takes main first, in the recorded files, and nothing more is recorded

#### Scenario: Only a bolt above it
- **WHEN** `z` is forecast to conflict with `y`, the row above it, and with nothing on main
- **THEN** `z` is ticked, its row naming the conflict with `y`

### Requirement: A fix taking main in is launched by Flume, by crew or by hand
A fix taking main in SHALL be launched in one of three ways:
- by Flume, as the bolt's landing fix, on Flume's own forecast or on its refusal of the bolt's landing, where the bolt's base place names a landing fix;
- by crew, when Flume refuses the bolt's landing in conflict with main and the base place names none, as the runner's report carries it and "A conflict with no landing fix launches crew's take-main fix" has it;
- by a fix launched on the bolt by hand.

#### Scenario: Flume's forecast fix
- **WHEN** `y` is forecast to conflict with main and its base place lists `y-1`, for a forecast, live
- **THEN** `y` takes main first, naming `y-1` taking main in, and crew appends no launch for it

### Requirement: A row taking main first is offered to land again once proven with no conflict
A row taking main first SHALL NOT be ticked or offered to land while it conflicts. Beside a row that can land it SHALL stay on the card as an unticked box, as "A row taking main first stays on the landings card as an unticked box" has it. With none that can land it SHALL be held, and no card raised for it. It SHALL be ticked as crew proposes again once the bolt reads proven at a new head with no conflict forecast.

#### Scenario: The fix merges
- **WHEN** a fix taking main in merges into `y` and `y` reads proven at its new head with no conflict forecast against main
- **THEN** `y` is ticked on `land/crew` again

### Requirement: A row whose bolt the user left does not take main first
A row whose bolt the user left SHALL NOT take main first so: it keeps its box and says it would take main first, as "A row the user left keeps its box and says whether it would take main first" has it.

#### Scenario: A bolt the user left
- **WHEN** the user cleared `z` on their send of `land/crew`, and main then lands a change `z` also makes
- **THEN** `z` keeps its box on the card that follows, unticked, and does not take main first

### Requirement: A landings card of two or more rows is one list carrying highStakes on the card
With two or more rows, those that can land and those beside them taking main first, a kit's landings card SHALL be one list of boxes carrying `highStakes` on the card, which Pending You takes on a list as the same test as risk high, whatever the number of rows. It SHALL ask no questions, since Pending You refuses a card of questions that carries `highStakes`, on the card or on its questions.

#### Scenario: A list of three bolts
- **WHEN** crew raises `land/crew` with three rows that can land
- **THEN** the card is one list of three boxes with `highStakes` set, and no `approve` block

#### Scenario: One that can land beside one taking main first
- **WHEN** crew raises `land/crew` with `y`, which can land, and `z`, which takes main first
- **THEN** the card is one list of two boxes with `highStakes` set, `y` ticked and `z` unticked

#### Scenario: Eight bolts, one list marked
- **WHEN** crew raises `land/crew` with eight rows that can land
- **THEN** the card is one list of five boxes with `highStakes` set on the card, and it asks no questions

### Requirement: A landings card holds five boxes and the rest of its rows wait on its face
A landings card of more than five rows SHALL give boxes to five: first the rows crew would tick, then the others, each in the rows' order. Every other row SHALL stay on the card's face in its place, marked as waiting for a box, and its post or change SHALL record it as having none. A row with no box SHALL be no word to land. The summary SHALL say how many rows wait for a box and that the card that follows the send asks for them.

#### Scenario: Eight bolts, and Pending You refuses questions carrying highStakes
- **WHEN** eight bolts of crew, `b1` to `b8`, read proven in that order, and Pending You refuses a card of questions carrying `highStakes` anywhere
- **THEN** `land/crew` is posted as one list of five boxes, `1. b1` to `5. b5`, `b6`, `b7` and `b8` are on its face marked as waiting for a box, and its post is recorded with nothing refused, its `Heads` marking `b6`, `b7` and `b8` `:next`

#### Scenario: A left row and one taking main first among seven
- **WHEN** crew's seven rows are `b1`, which the user left, `b2`, which takes main first, and `b3` to `b7`, which can land
- **THEN** the boxes are `3. b3` to `7. b7`, all ticked, and `b1` and `b2` are on the face in their places with no box

#### Scenario: Twenty-one bolts
- **WHEN** twenty-one bolts of crew read proven
- **THEN** `land/crew` is one list of five boxes, sixteen rows wait on its face, and the card is posted

### Requirement: A row coming to a box or losing one changes the waiting landings card in place
While a landings card waits, a row coming to have a box or losing one, as rows join, leave or are left, SHALL change the card in place with a note naming the row, and SHALL NOT follow it while it stays one list.

#### Scenario: A boxed row is held for a fix
- **WHEN** `land/crew` waits with eight rows, `b6` to `b8` with no box, and `b2` is held for a fix
- **THEN** the card is changed in place, its note saying `b6` has a box now, its boxes `b1`, `b3`, `b4`, `b5` and `b6`, and no card is posted

#### Scenario: A row waiting for a box moves its head
- **WHEN** `land/crew` waits with `b7` on its face with no box, and a fix's merge moves `b7`'s head to `def5678`
- **THEN** the card is changed in place, its note saying `b7`'s head is now `def5678`, and `b7` still has no box

### Requirement: A send with rows waiting for a box is followed at once by a card asking for them
When the user sends a landings card that had rows waiting for a box, crew SHALL close it at once, naming those rows as having had no box, and post the card that follows, its rows those the send does not land. A row that waited for a box SHALL NOT be counted among the rows the user left. A row the user left SHALL stay left while it waits for a box. The card that follows SHALL say which of its rows had no box on the last card.

#### Scenario: Five ticked, three waiting
- **WHEN** the user sends `land/crew` with `b1` to `b5` ticked and `b6` to `b8` waiting for a box
- **THEN** the card is closed saying the send lands `b1` to `b5` and `b6`, `b7` and `b8` had no box, a card asking for `b6`, `b7` and `b8` as ticked boxes follows it at once, its summary saying they had no box on the last card, and none of them is recorded left

#### Scenario: A left row that waited for a box
- **WHEN** the user left `b1` on an earlier send, `b1` waits on the face of `land/crew` with no box, and the user sends it with `b2` to `b6` ticked
- **THEN** `b1` stays left, unticked on the card that follows

### Requirement: The rail's read raises a landings card that does not show a row as it stands
On the main level's host, the rail's read SHALL raise each kit's landings card open in main-level ops's name whose land row holds a row that can land, held by no send at its head now, a send a stop spent holding none, that the card shows on no row, at another head, taking main first, or, once answered, with no box or ticked by a send whose land of it was stopped. It SHALL raise none for a card that shows every such row as it stands.

#### Scenario: A bolt proven between a send and its landing
- **WHEN** the user sent `land/crew` ticking `y`, whose land the runner has not answered, main has not moved, and `z` reads proven, on no row of that card
- **THEN** the rail's read raises `land/crew` in the same sweep: the card they sent is closed keeping their send for `y`, and a card following it asks for `z`

#### Scenario: A bolt proven while the card waits
- **WHEN** `land/crew` waits on the user with `y`, main has not moved, and `z` reads proven
- **THEN** the rail's read raises `land/crew` for `z`, and the read after it, the card showing `z` at its head, raises none

#### Scenario: A ticked bolt proven at a new head
- **WHEN** the user ticked `z` at `abc1234`, Flume refused its landing in conflict with main, and `z`'s take-main fix merged, so `z` reads proven at `def5678`, main not having moved since
- **THEN** the rail's read raises `land/crew`, whose raise posts `z`'s land on that send while it stands for `z`'s work

#### Scenario: A ticked bolt whose land on the send was stopped
- **WHEN** the user sent `land/flume` ticking `x`, `y` and `z`, `x` and `y` have landed, and the runner stopped the land of `z` that send posted, `z` still reading proven
- **THEN** the rail's read raises `land/flume` in the same sweep: the card they sent is closed naming what landed and `z`'s stop, in the runner's words, and a card following it asks for `z`

#### Scenario: A bolt the user left beside a send still landing
- **WHEN** the user sent `land/crew` ticking `y` and leaving `z`, `y` has not landed, and `z` stands at the head the card showed
- **THEN** the rail's read raises no landings card

#### Scenario: The rail names the card it raised
- **WHEN** the rail's read raised `land/switchboard-kit` for `apex-zones`
- **THEN** `crew rail` says so under the landings cards raised for rows they did not offer as they stand, naming `apex-zones` and the card, or the raise's refusal in its words

### Requirement: A bolt proven while an answered landings card waits on its landings is offered at once
A row that can land and that a kit's answered landings card did not offer as it now stands SHALL be offered at once. crew SHALL close the answered card, keeping the user's send for each bolt it still lands, which lands on that send, and post a card following it that asks for the row, as for a send's rows that waited for a box.

#### Scenario: Proven since the send
- **WHEN** the user sent `land/crew` ticking `y`, `y` has not landed, `z` reads proven, on no row of that card, and crew raises `land/crew`
- **THEN** the card is closed saying the runner was asked to land `y` and that `z` reads proven since, keeping `y` at the head it showed as the send; a card following it asks for `z`; and `y` is no row of that card while its head stands

### Requirement: A proven bolt not marked to stay lands on proof, its land posted by the card's raise
Each raise of a kit's landings card SHALL post, by one plan write in main-level ops's name after its sends' lands, a `land` of each bolt that can land, its forecast made and clear of main, not marked to stay, not left by the user, with no land posted at its head now and no hold on its drive or kit at the write's tip, in the plan's order, at any hour (record 0067, `plan.16`). Such a bolt SHALL be no row of the card, and no agent SHALL run anything for it.

#### Scenario: Proven at night
- **WHEN** bolt `y` of crew, not marked to stay, reads proven at `abc1234` at 03:10, every unit's latest change having been in a batch the user answered, and the raise of `land/crew` forecasts it clear of main
- **THEN** that raise appends one land of `y`'s launch to `requests.rec`, recorded in the run record as asked on proof, no card asks for `y`, and no agent is told to run anything

#### Scenario: Read again
- **WHEN** a later raise reads `y` at `abc1234`, its land on proof posted and not answered
- **THEN** it posts no land

#### Scenario: Forecast to conflict with main
- **WHEN** the raise's forecast finds `y` in conflict with main at `abc1234`
- **THEN** no land of `y` is posted, the conflict is recorded, `y` takes main first, and once it reads proven at a new head forecast clear of main, the next raise posts its land on proof

#### Scenario: A forecast not made
- **WHEN** the raise of `land/crew` cannot make `y`'s forecast against main, git not telling
- **THEN** no land of `y` is posted, the raise says the forecast could not be made and why, and the next raise once a forecast finds `y` clear of main posts its land on proof

#### Scenario: Beside a bolt marked to stay
- **WHEN** bolts `y` and `z` of crew read proven, `z` marked to stay, both forecast clear of main
- **THEN** the raise posts `y`'s land on proof, and `land/crew` asks for `z` alone

#### Scenario: Beside a send
- **WHEN** the user sent `land/crew` ticking `z`, marked to stay, and `y`, not marked, reads proven
- **THEN** one raise posts `z`'s land on the send and then `y`'s on proof, in one plan write each

### Requirement: The rail's read raises a kit whose proven bolt is due a land on proof
On the main level's host, each rail read SHALL raise once each kit whose land row holds a bolt that can land, not marked to stay, not left by the user, with no land posted at its head now, and no hold on its drive or kit. A kit holding none SHALL be raised by none of this.

#### Scenario: Proven since the last read
- **WHEN** bolt `y` of crew, not marked to stay, reads proven on the main level's host, no card of crew open
- **THEN** that rail read raises `land/crew`, whose raise posts `y`'s land on proof, and the next read raises none for `y`

#### Scenario: Proven while a card asks for a bolt marked to stay
- **WHEN** `land/crew` waits on the user with `z`, marked to stay, and `y`, not marked, reads proven
- **THEN** the rail read raises `land/crew`, which posts `y`'s land on proof and leaves the card's rows as they stand

#### Scenario: Under a hold
- **WHEN** a hold on crew stands and `y` reads proven
- **THEN** no rail read raises `land/crew` for `y`

### Requirement: A landings card asks only about the rows a send must land
A kit's landings card SHALL ask only about bolts marked to stay, bolts the user left, bolts whose land on proof at their head was stopped, and fixes of main, each with the rows taking main first beside them as this spec has it. Each requirement of this spec on a landings card's row SHALL hold of those rows alone, and a bolt that lands on proof SHALL be no row of it.

#### Scenario: A bolt not marked beside one marked
- **WHEN** bolts `y` and `z` of crew read proven, `z` marked to stay
- **THEN** `land/crew` is an approve naming `z` alone, and `y` is no row of it

#### Scenario: A land on proof stopped
- **WHEN** crew posted `y`'s land on proof at `abc1234` and the runner answered it refused, Flume naming no place on `bolt/y`
- **THEN** `land/crew` asks for `y` with its box, its row saying its land on proof at `abc1234` was stopped, in the runner's words, nothing of the bolt's, no raise posts another land of `y` at that head, and the user's send lands it, a stop of crew's land on proof spending no send of theirs

#### Scenario: A bolt the user left
- **WHEN** the user left `y`, not marked to stay, on their send of an earlier card, and `y` reads proven
- **THEN** `land/crew` shows `y` unticked, and no land on proof is posted for `y` while it is left

#### Scenario: Taking main first
- **WHEN** `y`, not marked to stay, is forecast to conflict with main, and `z`, marked, can land
- **THEN** `land/crew` asks for `z` alone, and `y` is no row of it

### Requirement: A bolt that landed on proof is told on its kit's landings card
Each bolt that landed on proof SHALL be told on its kit's landings card, naming it and the commit its kit's main holds after it, until the user answers or taps a card that told it. With no row to ask about, the card SHALL be a one-tap notice that asks nothing. With rows, the told bolts SHALL open the card's face. A told bolt SHALL hold the card open by itself.

#### Scenario: A notice
- **WHEN** `y` landed on proof, crew's main holding `9f1c2ab` after it, and no row of crew waits
- **THEN** `land/crew` is a notice in swancloud-ops's name that asks nothing, naming `y` and `9f1c2ab`

#### Scenario: Another lands while the notice is open
- **WHEN** the notice naming `y` is open and `w` lands on proof
- **THEN** the notice is changed in place, naming `y` and then `w`

#### Scenario: The user taps it
- **WHEN** the user taps the notice naming `y` and `w`
- **THEN** it is closed, and no later card tells `y` or `w`

#### Scenario: A bolt marked to stay reads proven while the notice is open
- **WHEN** the notice naming `y` is open and `z`, marked to stay, reads proven
- **THEN** a card following the notice asks for `z`, and its face opens naming `y` as landed on proof

#### Scenario: Followed before the user saw it
- **WHEN** a card telling `y` is followed or withdrawn before the user answered or tapped it
- **THEN** the next card of crew's landings still tells `y`

### Requirement: A hold on the drive or the kit posts no land
While a hold the user put on a drive or a kit stands (bolt-plan), crew SHALL post no land of its bolts or its fixes of main, on proof or on a send. A send made meanwhile SHALL stand. Its lands, and each land due on proof, SHALL be posted by the first raise after the hold is lifted.

#### Scenario: Proven under a hold
- **WHEN** the user put a hold on crew, saying "Cutover", and `y`, not marked to stay, reads proven
- **THEN** no land of `y` is posted, and `y`'s land line says the hold on crew holds it, "Cutover"

#### Scenario: A send under a hold
- **WHEN** a hold on crew stands and the user sends `land/crew` ticking `z`
- **THEN** no land of `z` is posted, and `crew card read land/crew` says the send stands and lands `z` once the hold on crew is lifted

#### Scenario: The hold lifted
- **WHEN** the user runs `crew plan go --repo crew --label swancloud`, `y` still proven and the send ticking `z` standing
- **THEN** the raise of `land/crew` that the lift hands posts `z`'s land on the send and then `y`'s on proof

#### Scenario: The drive's hold outlasts the kit's
- **WHEN** holds on the drive swancloud and on its kit crew stand, and the user lifts crew's
- **THEN** no land of crew's bolts is posted while the drive's hold stands

#### Scenario: A card followed under a hold
- **WHEN** a hold on crew stands, the user sent `land/crew` ticking `z`, and `w`, marked to stay, reads proven since
- **THEN** the card is closed saying the user's send stands for `z`, no land asked while the hold stands, and a card following it asks for `w`

#### Scenario: A hold put while a raise posts
- **WHEN** the user puts a hold on crew while a raise of `land/crew` is posting `y`'s land on proof
- **THEN** the raise's write, applied to a tip that holds the hold, posts no land

### Requirement: A stop closes the answered landings card with no read of ops's
The read that records a ticked bolt's landing stopped or refused SHALL raise its kit's landings card, and the rail's read SHALL raise an answered card a stop spent the send of, so the card closes as each bolt it ticked lands, is held or is stopped, with no act of main-level ops's. A stop of a land the send posted SHALL spend that send at that head or any, the bolt's head moved since among them.

#### Scenario: Two landed and one stopped
- **WHEN** the user sent `land/flume` ticking `x`, `y` and `z`, `x` and `y` land, and a read records `z`'s land on that send stopped, nothing of the bolt's
- **THEN** that read raises `land/flume`, which is closed saying `x` and `y` landed and `z` was stopped and in whose words, and a card following it asks for `z`, with no `crew card read` run

#### Scenario: A stopped land whose head moved
- **WHEN** `z`, marked to stay, was ticked on `land/crew`'s send at `abc1234`, the land that send posted was stopped there, Flume naming no place on `bolt/z`, and a take-main fix later merged into `bolt/z`, so `z` reads proven at `def5678` with its own work unchanged
- **THEN** no land of `z` is posted on that send, and the next raise closes `land/crew` naming `z`'s stop, its send spent, and posts a card following it that asks for `z` at `def5678`

### Requirement: A send stands for a bolt whose land waits on its branch, its card left
While a land of a bolt the user's send ticked waits on the places on its branch, or none is posted while Flume names one (bolt-teams), crew SHALL keep the send standing: the card SHALL be left, and SHALL NOT be closed counting the bolt stopped or held. `crew card read land/<kit>` SHALL say of a land that waits that the send stands and lands the bolt once no place on its branch is live.

#### Scenario: Ticked beside two that land
- **WHEN** the user sent `land/flume` ticking `x`, `y` and `z`, `x` and `y` land, and `z`'s land on that send waits on `fix--z-1`
- **THEN** `land/flume` is left as it is, not closed saying `z` was stopped, and the sweep says it waits on the runner to land `z`

#### Scenario: The card's read
- **WHEN** `z`'s land on the user's send of `land/flume`, request 332, waits on `fix--z-1`
- **THEN** `crew card read land/flume` says `z`'s land, request 332, waits on the places on `bolt/z`, nothing of the bolt's, in Flume's words, and that the user's send stands and lands `z` once none is live

#### Scenario: The send carried
- **WHEN** `fix--z-1` takes main in and lands on `bolt/z`, and `z` reads proven at `6c693a0` with its own work unchanged
- **THEN** the next raise posts `z`'s land at `6c693a0` on that send, and once `z` lands, `land/flume` closes saying `x`, `y` and `z` landed

### Requirement: No land is posted for work that has landed or been dropped
crew SHALL post no land, on a send or on proof, for a bolt whose base place the runner's report reads landed or dropped, for a bolt crew reads landed on its kit's main, or for a fix of main the runner's report reads landed or dropped, whether or not the plan still holds the bolt.

#### Scenario: Landed as the runner reports it, still in the plan
- **WHEN** the runner carries `y`'s base place over, landed at `9f1c2ab`, the plan still holds `y`, and the user's send on `land/crew` ticked `y`
- **THEN** no land of `y` is posted

#### Scenario: On main before the runner reports it
- **WHEN** GitHub's main holds `y`'s work, the runner reads `y`'s base place live with no land standing, and `y` reads proven and is not marked to stay
- **THEN** the raise posts no land of `y` on proof, nor on a send that ticked it

#### Scenario: A fix of main dropped
- **WHEN** the runner reads `main--red`'s place over, dropped, and the user's send ticked its row
- **THEN** no land of `fix/main/crew/red` is posted

### Requirement: A step of the user's is one card however many environments wait on it
The user's steps that wait under one key on several environments SHALL be one rail row and one card, keyed `op/<env>/<n>` for the environment that recorded the step first. The card SHALL name every environment it carries, and its post and each change SHALL record them. It SHALL be the open step card on each. An agent's step held for the user's word, and a gate's step, SHALL stay one environment's.

#### Scenario: One step for four hosts before a client's cutover
- **WHEN** afterthought's step `9c1f0e2a7b3d`, the user's, "Move the Archives disk from mac-studio to deneb.", is recorded waiting on mac-studio first, then on macbook-pro and deneb, and on chuck-herdr-alpha marked `before` under its open offer
- **THEN** one card is posted, keyed `op/mac-studio/7`, its post recording the four environments' steps, the rail shows one row for it, and no card is posted under `op/macbook-pro/8`, `op/deneb/42` or `deploy/chuck-herdr-alpha`

#### Scenario: A held step on two hosts
- **WHEN** main-ops's step "Restart crew's teams.", held for the user's word, is recorded under one key on mac-studio and on deneb
- **THEN** each has its own row and its own card, a choice of when, since when the host is quiet is each host's own

### Requirement: A shared step's card says what the user does and which hosts it releases, in the step's own words
A user's step's card SHALL be titled with a plain sentence: the step's words, cut at whole words, then the hosts. For a step a deploy waits on, it SHALL say "so <hosts> can deploy"; for another, "after <hosts>'s deploy" or "on <hosts>". Its summary SHALL be the step's why as the deployer wrote it, then which hosts it releases and that one answer settles it on each. No words of crew's on it SHALL name a record or a rule.

#### Scenario: The Archives disk's card
- **WHEN** crew raises `op/mac-studio/7` for that step, its why "The job points at deneb, which holds no repository until the disk is there."
- **THEN** its title is "Move the Archives disk from mac-studio to deneb, so mac-studio, macbook-pro, deneb and chuck-herdr-alpha can deploy", its summary opens with that why, then says the step releases those four hosts' deploys and one answer settles it on each, and no line crew adds names a record or a rule

#### Scenario: A step after one host's deploy
- **WHEN** srv's deploy of `c882cff` ends with the user's step "Rotate the kanidm admin password."
- **THEN** its card's title is "Rotate the kanidm admin password, after srv's deploy"

#### Scenario: More hosts than the title holds
- **WHEN** a step's words and the names of the nine hosts waiting on it are longer than a title holds
- **THEN** its title ends "so 9 hosts can deploy", the words before it cut at whole words, and its summary names the nine

### Requirement: A step's card changes as environments come to it or leave it
While a step's card waits on the user, crew SHALL change it in place when another environment records the step, or when one it names records the step done, declined or failed on its own, naming those it carries now. A card left naming none SHALL be closed. A card the user answered SHALL be left as it is. An environment that records the step after the answer SHALL be asked on a new card following the answered one.

#### Scenario: A fifth host records the step while the card waits
- **WHEN** `op/mac-studio/7` waits on the user naming four hosts, and swancloud-srv's deployer records step `9c1f0e2a7b3d` waiting
- **THEN** the card is changed in place, its note saying swancloud-srv waits on it too, and its change records the five environments' steps

#### Scenario: One host's deployer records the step done
- **WHEN** `op/mac-studio/7` waits on the user naming four hosts, and deneb's step `9c1f0e2a7b3d` is recorded done
- **THEN** the card is changed in place naming mac-studio, macbook-pro and chuck-herdr-alpha

#### Scenario: A host records the step after the user answered
- **WHEN** the user answered `op/mac-studio/7` done and main-level ops settled it, and swancloud-srv then records step `9c1f0e2a7b3d` waiting
- **THEN** a new card is posted for swancloud-srv's step following `op/mac-studio/7`, opening with the user's answer there and that swancloud-srv recorded the step since

### Requirement: The rail's read changes a step's card that does not name its environments as they stand
At each rail read on the main level's host, a step's card that waits on the user and does not name the environments its row carries SHALL be changed in place to name them. A step card whose row was folded into another's SHALL be closed, saying which card now asks it, and SHALL NOT be called gone.

#### Scenario: Three cards from before for one step
- **WHEN** `op/mac-studio/7`, `op/macbook-pro/8` and `op/deneb/42` are open from before this change, each for step `9c1f0e2a7b3d`, unanswered and recording no environments
- **THEN** the rail's next read changes `op/mac-studio/7` in place to name the three hosts, and closes `op/macbook-pro/8` and `op/deneb/42` saying the step is asked on `op/mac-studio/7` with the other hosts

### Requirement: A deploy that waits on a step of the user's has no card while the step is open
While a step of the user's that a deploy waits on is open, the deploy SHALL have no card, and its rail row SHALL name the step's card, or say its deployer has not recorded the step yet. The rail's sweep SHALL owe it no card. Once every such step is done, its card SHALL be the hold-to-approve, following the step's card. A card a deploy left unanswered SHALL be withdrawn when such a step opens, naming the step's card.

#### Scenario: chuck-herdr-alpha's deploy waits on the step
- **WHEN** chuck-herdr-alpha's offer of `bbbbbbb` waits on step `9c1f0e2a7b3d`, open on `op/mac-studio/7`
- **THEN** no card is posted under `deploy/chuck-herdr-alpha`, its row says it waits on the user's step on `op/mac-studio/7` and its card is raised once that is done, and the rail's sweep posts none for it

#### Scenario: The step done
- **WHEN** main-level ops settles `op/mac-studio/7` done
- **THEN** `deploy/chuck-herdr-alpha` is posted as the hold-to-approve of risk high, following `op/mac-studio/7`, its face listing the step done, with no box

#### Scenario: A newer offer brings a step while the deploy's card waits
- **WHEN** `deploy/srv`'s card waits unanswered on the offer of `abc1234`, and the deployer offers `def5678`, handing a step of the user's marked `before`, and records it waiting
- **THEN** the card is withdrawn, saying the deploy now waits on a step of the user's, no deploy card is open, and the step's card is raised as `op/srv/<n>`

#### Scenario: A deploy card of boxes from before this change
- **WHEN** `deploy/srv`'s card was posted as boxes with the form `boxes`, unanswered, and its step is open
- **THEN** it is withdrawn, naming the step's card; were the step done, it would be followed by the hold-to-approve

### Requirement: A fix of main's land that did not land comes back on its kit's card
A fix of main whose land crew posted SHALL stay on its kit's landings card until GitHub's main holds the commit Flume reports it landed at, or the runner reports it dropped. In flight, it SHALL hold the answered card open with no row. A land the runner or Flume stopped, a refusal at submit among them, SHALL give it its row back with its box in their words, at the head sent, spending only that land's send, but no box while a stage of its place runs. One Flume's verdict refused SHALL have none.

#### Scenario: Sluice refuses the fix's land at submit
- **WHEN** the user sent `land/crew` with `main--red` ticked at `bf67379`, crew posted its land, the runner answered it done, and Flume's status of the fix's place carries the merge queue's refusal at submit, `the merge queue refused the submission: sluice submit: GitHub's allowance of calls for app 5719968 is spent until 15:56`
- **THEN** the card is closed saying `main--red`'s landing at `bf67379` was stopped, nothing of the fix's, in those words, its send spent, never that it landed or left the plan, and the card that follows has `main--red` as a row with its box

#### Scenario: The rail's read raises the card after the stop
- **WHEN** the user's send on `land/crew` ticked `main--red`, its land was stopped, and no act of crew's has raised the card since
- **THEN** the rail's next read names `main--red` as a row the card does not offer as it stands, and raises the card, which closes naming the stop; while the land is in flight, the read raises nothing for it

#### Scenario: Its builder at work on it again
- **WHEN** `main--red`'s land was stopped at `bf67379`, or `land/crew` showed it with no land posted, and Flume's status has a stage of its place running
- **THEN** a sent card is closed naming the stop, a waiting one with no other box is withdrawn, and no card is posted for `main--red` alone; beside a row with a box it is held on the card, saying `its builder is at work on it again, and it comes back here once that delivers`
- **AND** the rail's read raises a card still offering it, and once no stage runs it has its box at the head Flume names, whether its submission waits held or sluice refused it at submit

#### Scenario: A new send before the runner answers it
- **WHEN** `main--red`'s land on `req_k1`'s send was stopped at `bf67379`, the user sent `req_k2` with it ticked at `def5678`, and the runner has not answered the land that send posted, or a hold stands and none is posted
- **THEN** `req_k2` is left as it is and no card is posted; once the runner stops that land, `req_k2` is closed naming the stop at `def5678`

#### Scenario: A stop whose land the record lacks
- **WHEN** the runner's report has `main--red`'s land stopped and the run record holds no post of that land
- **THEN** the answered card's send is spent, and the stop is said with no head

#### Scenario: Asked again on a new send
- **WHEN** `main--red`'s land on `req_k1`'s send was stopped at `bf67379`, and the user sends the card that follows with `main--red` ticked
- **THEN** one land of `main--red` is posted on that send, and none on `req_k1`'s

#### Scenario: In flight
- **WHEN** the user sent `land/crew` with `main--red` ticked, its land is posted, and Flume's status has its submission `#413` under test
- **THEN** `land/crew` is left as it is, with no row for `main--red` and no land posted

#### Scenario: Flume reports it landed and main does not hold it
- **WHEN** Flume's status has `main--red`'s place over, landed at `d185a87`, and GitHub's main, as crew last fetched it, does not hold `d185a87`
- **THEN** `land/crew` is left as it is

#### Scenario: Landed on main
- **WHEN** Flume's status has `main--red`'s place over, landed at `d185a87`, and GitHub's main holds `d185a87`
- **THEN** the card is closed saying `Landed on GitHub's main: main--red at d185a87`

#### Scenario: Landed long ago
- **WHEN** Flume's status has a fix of crew's main over, landed, and no card of crew's shows it or keeps a send of it
- **THEN** it is no row, and crew reads nothing of main for it

### Requirement: A stopped bolt proven again lands on proof or is asked on its card
A bolt whose land on the user's send was stopped, held by no send that still stands, SHALL land once it reads proven again. At a new head, a bolt not marked to stay and not left SHALL land on proof, the next raise posting its land. Otherwise it SHALL be a row of its kit's landings card, at its stop's own head among them. Its land line SHALL say how it lands, never that it lands on proof or that a send holds it while no raise would post its land.

#### Scenario: Proven again at a new head
- **WHEN** `land/crew`'s answered card closed keeping the user's send for `y` at `abc1234`, the runner stopped the land of `y` that send posted, Flume naming a fix live on `bolt/y`, and that fix merged, so `y`, not marked to stay, reads proven at `def5678` with its own work unchanged
- **THEN** `y`'s line says it lands on proof, the next rail read on the main level's host raises `land/crew`, whose raise posts one land of `y` on proof at `def5678`, and the read after it posts none

#### Scenario: Marked to stay
- **WHEN** the same holds of `z`, marked to stay
- **THEN** no land of `z` is posted, and the raise of `land/crew` posts a card asking for `z` at `def5678` with its box

#### Scenario: Proven again at the stop's own head
- **WHEN** `land/crew`'s answered card closed keeping the user's send for `z` at `abc1234`, the runner stopped the land of `z` that send posted, Flume naming no place on `bolt/z`, and `z` still reads proven at `abc1234`
- **THEN** no land of `z` is posted, and the raise of `land/crew` posts a card asking for `z` at `abc1234` with its box, saying what stopped its last landing

#### Scenario: Beside a card waiting on the user
- **WHEN** the same holds of `z` at `abc1234`, and the open card under `land/crew` waits on the user showing another row and not `z`
- **THEN** the rail's read raises `land/crew`, and the card asks for `z` beside that row

### Requirement: The runner's report raises a kit whose proven bolt is due a land on proof
`crew _reported <drive>`, which the runner's crew control plane runs after each report whose places changed, SHALL raise on the drive's main machine each kit holding a bolt the report reads proven, not marked to stay, not left, with no land of it posted at its head and no hold on its kit or drive, and nothing else. It SHALL read no rail and no kit to choose them, and SHALL be refused, naming each, when a raise fails or a bolt's stage can't be read.

#### Scenario: Proof recorded by the runner
- **WHEN** the runner reports `q`'s one chore landed on `q`, `q` not marked to stay, its base place live, and the runner then runs `crew _reported wrnl`
- **THEN** the run raises `land/switchboard-kit` on the main level's host, whose raise posts one land of `q`'s launch on proof, its entry marked `Form: proof` at `q`'s head, with no rail read

#### Scenario: Run again after the land is posted
- **WHEN** the runner runs `crew _reported wrnl` again after its next report, `q`'s land standing at its head
- **THEN** no kit is raised and no land is posted, and it says no bolt of wrnl is due a land on proof

#### Scenario: Marked to stay, left or held
- **WHEN** the runner reports `y`'s work merged, and `y` is marked to stay, or the user left it at its head, or a hold stands on its kit or drive
- **THEN** `crew _reported` raises no kit for `y`

#### Scenario: Still building
- **WHEN** the runner reports one of `y`'s chores still in code, or a fix of `y` in flight
- **THEN** `crew _reported` raises no kit for `y`

#### Scenario: A raise that fails
- **WHEN** `crew _reported` raises `land/crew` and the raise is refused
- **THEN** the run is refused naming the kit and the raise's words, and the runner runs it again after its next report

#### Scenario: A runner crew can't read
- **WHEN** the runner that took `y`'s work can't be read
- **THEN** `crew _reported` raises nothing for `y` and is refused naming `y` and why

### Requirement: A change Pending You refuses for a question in its card's thread ends in a card that follows it
Pending You may refuse crew's update of its own card, or the ack or withdrawal before the card's follow-on, in words asking that it go on a new card with follows. It does so for any change to a card whose thread holds a question its owner asked the person. crew SHALL then record the act refused in Pending You's words, naming the card, a close once sent again as it requires. It SHALL post the card it built, following the refused one, under its key's next revision.

#### Scenario: Pending You refuses the change of a card whose thread holds a question
- **WHEN** `land/b1`'s card `req_c1` waits on the user, its head moves, and Pending You refuses the change "You asked your person something in this thread; put it on a new card with follows instead of closing this one."
- **THEN** the run record has a `card.update` of `req_c1` refused in those words, and a `card.post` of a new card under `land/b1`, posted as `land/b1@wrnl:2` following `req_c1`, and the command names `req_c1` and those words

#### Scenario: A replaced proposal's card and an offer after an answered deploy card
- **WHEN** the user answered `land/b1`'s card `req_c1`, its head moved since, and Pending You refuses the ack of `req_c1` in those words, and again after crew's reply in its thread
- **THEN** the run record has a `card.close` of `req_c1` refused in those words, and the new card follows `req_c1` under `land/b1@wrnl:2`, opening with the user's answer

### Requirement: A card whose change was refused so stays as Pending You holds it
A card whose change Pending You refused asking for a card with follows SHALL stay open in the run record until Pending You ends it or crew closes it. crew SHALL read it once the card that follows it is posted. It SHALL record it closed when Pending You reports it ended, and leave it open while Pending You reports it waiting or answered, for the rail's sweep to close as a card a newer card took the place of.

#### Scenario: The refused card still waits
- **WHEN** Pending You refused the change of `req_c1`, crew posted `req_c2` following it, and Pending You still reports `req_c1` pending
- **THEN** the run record holds `req_c2` as the card under `land/b1`, and `req_c1` open beside it

#### Scenario: The card it follows, once Pending You ends it
- **WHEN** Pending You refused the ack of `req_c1`, the user having approved it, and reports `req_c1` resolved once `req_c2` is posted following it
- **THEN** the run record has `req_c1` closed, picked up in Pending You by the card that follows it, with the user's answer, approved

### Requirement: A landings card's close refused for a question is followed by its raise's next card
When Pending You refuses the close of a kit's landings card in words asking for a card with follows, the card the raise posts after that close SHALL follow the card left open, under its key's next revision, with no close sent again. Once Pending You reports the card left open ended, its close SHALL keep the user's send, as every close of a landings card does.

#### Scenario: A landings card's close refused for a question in its thread
- **WHEN** the user sent `land/crew` ticking b1 to b5 while b6, b7 and b8 had no box, and Pending You refuses the card's close "You asked your person something in this thread; put it on a new card with follows instead of closing this one."
- **THEN** the run record has the close refused in those words, and the card that follows is posted as `land/crew@swancloud:2`, following the card left open and asking for b6, b7 and b8
- **AND** once Pending You reports the card left open resolved, its close is recorded closed, picked up by the card that follows it, its Heads the five bolts the user ticked

### Requirement: A refusal in other words is an error naming the card
A change or close of crew's own card that Pending You refuses in any other words SHALL post nothing and be recorded refused. So SHALL a close refused for a question in its thread with no card to follow it. The command SHALL name the card and Pending You's words. The card SHALL stay open, and the event SHALL stand.

#### Scenario: A close refused while the card changed
- **WHEN** the user answered `land/b1`'s card `req_c1`, its head moved, and Pending You refuses the ack "This request changed since you last read it (it’s at version 4 now). Call get_request, then try again."
- **THEN** nothing is posted, the run record has a `card.update` of `req_c1` refused in those words, and the command says `card land/b1: req_c1 not changed:` with them

#### Scenario: A batch's close refused
- **WHEN** the planner reads batch 6 while Pending You refuses its card's close "Too many requests."
- **THEN** the command says `card batch/6: <its card> not closed: Pending You refused the close: Too many requests.`, the card stays open, and crew records the batch read

### Requirement: A close Pending You refuses for a question in its thread is sent again after a reply that asks nothing
When Pending You refuses crew's close of its own card in words asking for a card with follows, crew SHALL reply in the card's thread, in its owner's name, "Nothing on this card waits on you any more, so it closes now.", read the card again, and send the close once more. It SHALL not reply when that reply is already the owner's latest message there. A close refused again SHALL be recorded refused, as before.

#### Scenario: The close goes through after the reply
- **WHEN** the user answered `land/b1`'s card `req_c1`, its head moved, and Pending You refuses the ack of `req_c1` for a question in its thread until crew replies, then takes it at version 5
- **THEN** crew replies in `req_c1`'s thread with those words, acks it at version 5 with the change note, records it closed, and posts the new card following it

#### Scenario: No second reply
- **WHEN** the owner's latest message in `req_c1`'s thread is crew's reply already, and Pending You refuses the close again
- **THEN** crew sends the close once, replies nothing, and records the close refused in Pending You's words

### Requirement: A card a newer card of its owner's took the place of is closed by the rail's sweep
The rail's sweep SHALL close, by its own id, each card of crew's own posted on its host that the run record holds open while its owner's card under its key is another or none. A deploy's card SHALL close naming the head its environment has deployed since and the head it asked about; any other, that a newer card took its place. The sweep SHALL leave one whose close was refused in the last ten minutes, and a landings card whose send still waits to land.

#### Scenario: A deploy card left open behind its follow-on
- **WHEN** `deploy/chuck-herdr-alpha`'s card `req_f553` asked about 28fe95c, every close of it was refused for a question in its thread, `req_e75b` was posted following it and closed, chuck-herdr-alpha has deployed 0547ac6 since, and the rail's sweep runs on the host that posted it
- **THEN** the sweep replies in `req_f553`'s thread and acks it with "chuck-herdr-alpha has deployed 0547ac6 since this card asked about 28fe95c, so nothing waits on you here.", recording it closed, and closes no other card under the key

#### Scenario: Its close refused lately
- **WHEN** crew's last close of `req_f553` was refused two minutes ago
- **THEN** the sweep leaves it for a later read

### Requirement: The card hook lets a close of a card crew no longer holds pass
crew's card hook SHALL let a crew agent's close of a card under crew's own key pass when this host's run record no longer holds it as that key's card: a newer card of its owner's took its place, or its close is recorded. Its post or change there SHALL still be refused, and so SHALL a close of the key's card.

#### Scenario: An owner closes a deploy card crew lost
- **WHEN** afterthought-ops acks `req_f55311fa240a4bee810b`, whose post this host's record holds under `deploy/chuck-herdr-alpha` with a newer card of afterthought-ops's under that key since
- **THEN** the call goes through and is recorded as its `card.close` under that key, while its `update_request` is refused, saying a deploy's card is crew's

### Requirement: crew claims puts Boom's waiting batches on the design agent's one card
`crew claims` SHALL read every batch that waits on the person from `boom accept --waiting --json`, run on the drive's main-level host with the drive's `BOOM_DRIVE`, and SHALL raise one card in the design agent's name keyed `claims/waiting`, or change the one it holds in place. When no batch waits, it SHALL close that card, saying that nothing waits on the person in Boom.

#### Scenario: Batches wait
- **WHEN** boomdrive-design runs `crew claims` on deneb, boomdrive's main-level host, and Boom lists three batches that wait on the person
- **THEN** one card keyed `claims/waiting` is open in boomdrive-design's name, carrying the three batches, and the run record has a `card.post` entry on `claims/waiting`

#### Scenario: The card is run again
- **WHEN** boomdrive-design runs `crew claims` again once the person accepted one batch, and Boom lists the other two
- **THEN** the same card is changed in place to carry the two, and no second card is posted

#### Scenario: Nothing waits
- **WHEN** boomdrive-design runs `crew claims`, and Boom lists no batch
- **THEN** the open `claims/waiting` card is closed, saying that nothing waits on you in Boom, and no card is posted

#### Scenario: Run on another host
- **WHEN** `crew claims` runs for boomdrive on mac-studio
- **THEN** it is refused, saying it runs on deneb, where boomdrive's design agent holds its cards, and nothing is posted

#### Scenario: Boom cannot answer
- **WHEN** `boom accept --waiting --json` exits non-zero, or answers in a format other than `boom-waiting/1`
- **THEN** the command is refused with Boom's words or the format it gave, and no card is posted, changed or closed

### Requirement: The claims card gives each batch's accept command grouped by subject
The claims card SHALL give each waiting batch with its shape, its title, its counts and its accept command as Boom gives it, grouped by subject, the repositories the batch binds as Boom names them, a batch that names none under the whole system. Groups and batches SHALL keep Boom's order. A batch Boom refuses SHALL be given with Boom's words and no command.

#### Scenario: Batches of two subjects
- **WHEN** Boom lists a ruling binding `sluice`, a narrative binding `flume` and a revision binding `sluice`, in that order
- **THEN** the card gives the ruling and the revision under sluice, then the narrative under flume, each with the command Boom gives it

#### Scenario: A batch that binds the whole system
- **WHEN** a waiting batch names no repository
- **THEN** the card gives it under the whole system

#### Scenario: A batch Boom refuses
- **WHEN** Boom gives a batch no command, saying `weir-checks-and-publishes-each-schema-set@eb083fbcb6bb is superseded; its author proposes a new version that names the current one`
- **THEN** the card gives the batch under its subject with those words, and no command

### Requirement: The claims card asks nothing and accepts nothing
The claims card SHALL be a notice that asks nothing. It SHALL say that the person's key signs each accept, run in a terminal on a machine that holds the key, and that `boom page` shows each batch to read. An answer on it SHALL accept nothing in Boom and SHALL be recorded as the card's answer alone.

#### Scenario: The person answers the card
- **WHEN** the person taps the claims card
- **THEN** crew records the answer on `claims/waiting`, and nothing is accepted in Boom

### Requirement: The claims card is crew's
A card under a key whose first part is `claims` SHALL be crew's: crew SHALL refuse an agent's post, change or close under such a key, as under a record's key.

#### Scenario: The design agent posts under the claims key
- **WHEN** boomdrive-design calls `post_request` with the key `claims/waiting`
- **THEN** the call is refused before it reaches Pending You, saying the claims card is crew's, raised by `crew claims`

### Requirement: The rail lists the open claims card apart
After its groups, `crew rail` SHALL list the open claims card under a heading of its own, with its key, the design agent and when it was raised, and SHALL NOT list it among the cards whose row is gone, nor close it as one.

#### Scenario: The claims card is open
- **WHEN** the `claims/waiting` card is open and `crew rail` runs
- **THEN** it lists the card under the claims heading, in boomdrive-design's name, and leaves it open

### Requirement: A record card of a repository that keeps its decisions in Boom is closed
When `crew rail` reads an open record card whose kit's main, at `origin/main` as the host last fetched it, declares that the kit keeps its decisions in Boom, it SHALL close the card, saying that the kit keeps its decisions in Boom now and that the record's decision is a claim there.

#### Scenario: A record card left open by a move
- **WHEN** `record/sluice/0071`'s card is open, and sluice's `origin/main` now holds `.config/boom.toml` naming `sluice`
- **THEN** `crew rail` closes it, saying that sluice keeps its decisions in Boom now, and no record card of sluice is posted again

### Requirement: A proposal's drop of a place that stands has one cancel card, carried on the user's answer
Each work marked `Cancel` SHALL have one card, `cancel/<name>`, raised by the rail's sweep in the planner's name: a choice of cancelling its place or keeping it. On the drive's main machine the sweep SHALL carry the user's answer by one plan write in the planner's name, judged at the tip: cancel removes the work and drops its place, keep lifts the mark, a place merged since is kept. The card SHALL then close saying which.

#### Scenario: The card is raised
- **WHEN** the rail's sweep on wrnl's main machine reads unit `a` marked `Cancel: proposal/4` with no card
- **THEN** it posts `cancel/a`'s card in `wrnl-planner`'s name, titled "Cancel unit a's place?", offering cancel and keep

#### Scenario: The user cancels
- **WHEN** the user picks cancel on `cancel/a`'s card
- **THEN** one plan write in `wrnl-planner`'s name removes `a` and drops its launch, recording `unit.cancel`, and the card closes saying its place was dropped on their word

#### Scenario: The user keeps it
- **WHEN** the user picks keep on `cancel/a`'s card
- **THEN** one plan write lifts `a`'s mark, recording `unit.keep`, nothing is dropped, and the card closes saying it was kept

#### Scenario: Its place merged before the answer
- **WHEN** the user picks cancel after `a`'s place merged into its bolt
- **THEN** `a` is kept, its mark lifted, and nothing of it is dropped

### Requirement: A send lands a bolt the user left only at the head it named
The user's send SHALL land a bolt they left only at the head the send named, and only when that is the bolt's head when crew carries the land to the runner. A send for an earlier head SHALL approve no later one, whatever moved it and its own work unchanged or not: crew SHALL post no land of it on that send, and the card that follows SHALL ask for it again, saying what changed.

#### Scenario: A send naming its head now
- **WHEN** `y`, left at `abc1234`, reads proven at `def5678`, and the user sends `land/crew` showing `y` at `def5678` with `y` ticked
- **THEN** crew posts one land of `y` on that send at `def5678`

#### Scenario: A send naming an earlier head
- **WHEN** the user ticked `y`, left, on `land/crew` showing it at `abc1234`, and before crew carried the land Flume's landing fix took main into `y`, its own work unchanged, and `y` reads proven at `def5678`
- **THEN** no land of `y` is posted, the card closes saying `y`'s head is now `def5678`, its own work unchanged since the send at `abc1234`, but a send lands it only at the head it names, and the card that follows asks for `y` unticked at `def5678`

#### Scenario: A bolt not left
- **WHEN** the same holds of `z`, marked to stay and not left
- **THEN** crew posts `z`'s land on that send at `def5678`

### Requirement: The write that posts lands on proof re-checks each leave at the tip
The plan write that posts lands on proof SHALL read the bolts the user left from the run record at the tip it is applied to, and SHALL post no land on proof of any of them, at whatever head its leave was recorded.

#### Scenario: A leave recorded after the raise read
- **WHEN** the run record at the tip holds `crew bolt leave`'s stop of `y` at `abc1234`, and the raise asks the write to land `y` on proof at `def5678`
- **THEN** the write posts no land of `y`

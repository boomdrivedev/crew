## ADDED Requirements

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

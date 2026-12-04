## ADDED Requirements

### Requirement: An amendment's retry refused while its place's stage is live is asked again once it is not
Where the runner answered an amendment's newest retry of a unit's construct refused for the place's live agent alone, as Flume refuses one while a stage runs, crew SHALL ask the same retry again, with its stage and words, once Flume's status of the place, carried after the refusal, reads it live with no stage running. It SHALL ask once for each refusal and SHALL ask the user nothing.

#### Scenario: Refused while code runs
- **WHEN** the user approved amending `a` in code, and the runner answered its retry refused because code is live and has begun
- **THEN** crew asks nothing while Flume's status shows code running, and asks the same retry again once a later status shows every stage delivered

#### Scenario: The place waits
- **WHEN** `a`'s amendment's retry was refused while code ran, and a later status shows `a`'s place stopped short asking, held, its agent lost or waiting for room
- **THEN** crew asks the same retry again

#### Scenario: Asked again once
- **WHEN** crew asked `a`'s refused retry again and the runner has not answered it
- **THEN** no later read asks it again; and if the runner refuses it again while a stage runs, it is asked again only once no stage runs

#### Scenario: Refused for anything else
- **WHEN** the runner answered `a`'s amendment's retry refused because the place's work is over
- **THEN** crew does not ask it again

#### Scenario: An answer's retry
- **WHEN** a retry `crew answer` asked of `a`'s place was refused while its stage ran
- **THEN** crew does not ask it again

### Requirement: The rail's read asks a refused amendment's retry again by one plan write in the planner's name
On the main level's host, each rail read SHALL ask every amendment's retry due again by one plan write per drive in the planner's name, judged again at the tip it is applied to, after the holds it posts. The rail's text SHALL name each retry asked again and each drive whose write was refused. A read on any other host SHALL ask none.

#### Scenario: Asked in the planner's name
- **WHEN** a rail read on madswan's main level's host finds `a`'s amendment's retry due again
- **THEN** one plan write in `madswan-planner`'s name appends the retry, and the rail's text names it with its request

#### Scenario: Asked since the read
- **WHEN** another read's write asked `a`'s retry again after this read found it due
- **THEN** this read's write appends nothing

#### Scenario: Another host's read
- **WHEN** the rail is read on a host that is not the drive's main level's
- **THEN** it asks no retry again

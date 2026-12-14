## MODIFIED Requirements

### Requirement: Plan writes reach a started bolt's places
Each as the write's own act, in its own commit: a unit or chore added to or moved into a started bolt SHALL be launched as the start launches it; an approved amendment of a unit whose place is launched SHALL be a retry of the place's own stage with the amendment's words, and of one whose launch is held or unanswered a drop of that launch and a new launch carrying the amendment; a unit, chore or bolt dropped SHALL drop each of its launches still standing.

#### Scenario: An amendment of a unit in code
- **WHEN** the user approves an amendment of `a`, whose place on deneb's runner is in code
- **THEN** `requests.rec` gains a retry of `a`'s code, the stage its place runs, with the amendment's words, in the approval's commit

#### Scenario: A unit dropped
- **WHEN** the user approves dropping `c`, launched on started `x`
- **THEN** `requests.rec` gains a drop of `c`'s launch, in the approval's commit

### Requirement: An amendment's retry refused while its place's stage is live is asked again once it is not
Where the runner answered an amendment's newest retry of a unit's place's stage refused for the place's live agent alone, as Flume refuses one while a stage runs, crew SHALL ask the same retry again, with its stage and words, once Flume's status of the place, carried after the refusal, reads it live with no stage running. It SHALL ask once for each refusal and SHALL ask the user nothing.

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

## ADDED Requirements

### Requirement: An amendment's retry names the place's own stage
An amendment's retry SHALL name the stage of the unit's place that Flume runs, or, where none runs, the kind's first stage, by the name Flume's status of the place gives it as the runner carried it, and never a stage name of crew's own. While the runner has carried no status of the place crew can read, it SHALL name no stage, so Flume starts the place's current stage.

#### Scenario: An amendment of a unit of a change kind
- **WHEN** the user approves an amendment of `a`, whose place, a change whose stages are `main.propose#1/1`, `main.apply#1/1` and `main.verify#1/1`, runs `main.apply#1/1`
- **THEN** `requests.rec` gains a retry of `main.apply#1/1`, and no retry names `construct`

#### Scenario: A place that runs no stage
- **WHEN** the user approves an amendment of `a`, whose place's `main.propose#1/1` delivered and whose `main.apply#1/1` is on hold
- **THEN** the retry names `main.propose#1/1`, the kind's first stage

#### Scenario: A kind whose first stage is construct
- **WHEN** the user approves an amendment of `a`, whose place, a change of `construct`, `code` and `verify`, runs no stage, every stage delivered
- **THEN** the retry names `construct`

#### Scenario: No status yet
- **WHEN** the runner answered `a`'s launch launched and has carried no status of its place
- **THEN** the retry names no stage

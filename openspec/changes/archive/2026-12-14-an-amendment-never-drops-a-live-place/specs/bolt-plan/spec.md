## RENAMED Requirements

- FROM: `### Requirement: A unit's intent is amended through crew, its place's stage run again`
- TO: `### Requirement: A unit's intent is amended through crew, and its place is told`

## MODIFIED Requirements

### Requirement: A unit's intent is amended through crew, and its place is told
`crew unit amend <unit> "<new intent>"` SHALL replace the unit's intent, and words as they were SHALL change nothing. While a started bolt's unit's launch stands, held, unanswered or launched, the plan SHALL record its new words, the words replaced as `Was` and `Amended`, and a `message` request SHALL tell its place, dropping and launching nothing. A unit no place of which can stand SHALL be launched with the new words, unmarked. Merged or landed work SHALL be refused.

#### Scenario: A queued unit
- **WHEN** an amendment to a queued unit's intent is applied
- **THEN** the unit's intent is the new one, and nothing else changes

#### Scenario: A unit in code
- **WHEN** an amendment to a unit in code is applied
- **THEN** the unit's intent is the new one, the unit is marked amended, its place is told and none is dropped, and the command answers once its write is made, naming no team, host or conductor

#### Scenario: A unit whose place stands
- **WHEN** the user approves proposal 4 amending `a`, whose place runs `main.apply#1/1`
- **THEN** `a`'s intent is the new one, `Was` holds the old, it is marked `proposal/4`, and `requests.rec` gains one `message` of `a`'s launch carrying the new words, the old and the planner's case, and no drop, launch or retry

#### Scenario: A held answer while the place stands
- **WHEN** the runner launched `a`'s place and still answers its launch held as proposal 510 amends it
- **THEN** the approval appends one `message` and drops nothing

#### Scenario: Words as they were
- **WHEN** an amendment gives `a`, whose place runs, the intent it already has
- **THEN** nothing is appended, and `a` is neither marked nor given a `Was`

#### Scenario: A unit whose launch the runner refused
- **WHEN** an amendment is approved of `a`, whose newest launch the runner answered refused
- **THEN** `a`'s launch is dropped and made anew with the new words, unmarked, with no message

#### Scenario: A merged unit
- **WHEN** `crew unit amend` names a unit that has merged into its bolt
- **THEN** it is refused; what is needed is a fix or a new unit

## ADDED Requirements

### Requirement: A proposal's drop of work whose place stands drops nothing until the user answers its card
A proposal's `unit drop` or `chore drop` of a started bolt's work whose launch stands, or that crew can't read, SHALL keep it in the plan marked `Cancel: proposal/<n>`, its entry held, and drop nothing; its card SHALL ask the user to cancel its place or keep it. The user's own drop, run directly, SHALL drop at once. Work no place of which can stand SHALL be dropped as any drop is.

#### Scenario: A proposal drops a unit whose place stands
- **WHEN** the user approves proposal 4 dropping `a`, whose place runs `main.apply#1/1`
- **THEN** `a` stays in the plan marked `Cancel: proposal/4`, `requests.rec` gains nothing, its `unit.drop` entry is marked `State: held`, and `a`'s place stays live

#### Scenario: The user drops it at a shell
- **WHEN** the user runs `crew unit drop a "Not needed now."` while `a`'s place runs
- **THEN** `a` leaves the plan and its launch is dropped

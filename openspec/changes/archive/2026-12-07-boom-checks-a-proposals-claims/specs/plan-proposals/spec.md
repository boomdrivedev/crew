## ADDED Requirements

### Requirement: A proposal rests only on claims Boom holds accepted
Before a proposal is written, crew SHALL ask Boom, through `boom show <name>@<version> --json` in the kit's checkout on the drive's main-level host, of each claim named `<name>@<12 hex>` in the sources of the work whose records it reads. Unless Boom holds each accepted, the proposal SHALL be refused, naming each version and its status, or Boom's words where it cannot answer, and nothing SHALL be written. A claim named without a version SHALL ask Boom nothing.

#### Scenario: A unit names a version Boom holds proposed
- **WHEN** the planner proposes `unit add n … --bolt held --source a-bolt-meets-main-soon@a7ff7069f041`, and Boom holds that version proposed
- **THEN** the proposal is refused, naming unit n, `a-bolt-meets-main-soon@a7ff7069f041` and that Boom holds it proposed; no proposal is written and no card is raised

#### Scenario: A version Boom holds accepted
- **WHEN** every claim the proposal's new bolts and units name at a version is accepted in Boom
- **THEN** the proposal is written and its card raised, as without claims

#### Scenario: A version Boom holds superseded
- **WHEN** a new unit names a version that a later accepted version of its claim superseded
- **THEN** the proposal is refused, naming the version and that Boom holds it superseded

#### Scenario: Boom cannot answer
- **WHEN** `boom show` for a named version exits non-zero, saying `boom: refused: the claim a-bolt-meets-main-soon has no version a7ff7069f041`
- **THEN** the proposal is refused with those words, naming the unit and the version

#### Scenario: A claim named without a version
- **WHEN** a new unit's source reads `Boom's decision a-bolt-meets-main-soon`
- **THEN** crew asks Boom nothing for it, and the proposal is written

#### Scenario: Work of a kit the main-level host keeps no checkout of
- **WHEN** a new unit of a kit the drive's main-level host keeps no checkout of names a claim at a version
- **THEN** the proposal is refused, saying crew can't ask Boom of it there

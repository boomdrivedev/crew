## RENAMED Requirements

- FROM: `### Requirement: The rail lists what waits on the user in four groups`
- TO: `### Requirement: The rail lists what waits on the user in five groups`

## MODIFIED Requirements

### Requirement: The rail lists what waits on the user in five groups
`crew rail [--label L]` SHALL print, from any host, what waits on the user in a drive, or in every drive when no label is given or known. It SHALL group the rows in this order: proposals, cancels, batches, land, operations, where cancels holds each work a proposal dropped while its place stood. A verify report SHALL be no row (`teams.17`). Every group heading SHALL be printed, with `none` under a group that has no rows.

#### Scenario: Something waits in two groups
- **WHEN** a proposal is open and a deploy is offered, and nothing else waits
- **THEN** `crew rail --label swancloud` prints the five headings in order, one row under proposals, one under operations, and `none` under cancels, batches and land

#### Scenario: Work a proposal dropped while its place stood
- **WHEN** unit `a` is marked `Cancel: proposal/4`
- **THEN** the rail has a row under cancels keyed `cancel/a`, waiting from its held drop

#### Scenario: Run from another host
- **WHEN** `crew rail --label wldn` runs on a host that holds none of wldn's teams
- **THEN** it prints the same rows as it does on the teams' host

#### Scenario: A unit in verify with its report
- **WHEN** unit `x` is in verify and its report was written after the last commit on `unit/x`
- **THEN** `crew rail` has no row for `x`

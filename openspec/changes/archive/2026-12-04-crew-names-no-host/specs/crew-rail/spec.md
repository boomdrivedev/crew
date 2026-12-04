# Spec Delta

## MODIFIED Requirements

### Requirement: A unit in review is a row with the command that opens its whole change
Each unit whose stage is review SHALL be a row under review, naming its team and host. Where the unit's change is on the host the rail runs on, the row SHALL carry a command that opens the unit's whole change folder in crit; elsewhere it SHALL carry none. It SHALL carry the command that approves it (`crew unit approve <unit> --label <label>`), and SHALL have begun to wait at the time of the last commit on the unit's branch.

#### Scenario: Opened on the team's host
- **WHEN** `crew rail` runs on the host of the unit's team
- **THEN** the row carries `crit <kit>/places/<unit>/openspec/changes/<unit>/`

#### Scenario: Opened from another host
- **WHEN** `crew rail` runs on a host other than the unit's team's host
- **THEN** the row carries no open command, and carries the command that approves it

#### Scenario: Construct runs again
- **WHEN** the unit is sent back to construct
- **THEN** the next `crew rail` has no row for it until its change is in review again

### Requirement: An open proposal is a row until the user approves or drops it
Each open proposal on the drive's branch SHALL be a row under proposals. The row SHALL name the command that prints it (`crew plan proposed <n> --label <label>`), the command that opens it in crit for the user to read and comment on (`crew plan proposed <n> --label <label> --open`), and the command that approves it (`crew plan approve <n> --label <label>`). It SHALL have begun to wait at its `plan.propose` entry in the run record, or at its `Opened` date when no entry is found.

#### Scenario: An open proposal
- **WHEN** proposal 3 is open and touches a bolt in flight
- **THEN** its row names no agreement it needs and carries `crew plan proposed 3 --label wldn`, `crew plan proposed 3 --label wldn --open` and `crew plan approve 3 --label wldn`

#### Scenario: Approved
- **WHEN** proposal 3 is approved
- **THEN** the next `crew rail` has no row for it

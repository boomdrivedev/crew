# Spec Delta

## MODIFIED Requirements

### Requirement: The runner's report raises a kit whose proven bolt is due a land on proof
`crew _reported <drive>`, whose steps crew's carry pass runs after each push that changed a place, SHALL raise on the drive's main machine each kit holding a bolt the report reads proven, not marked to stay, not left, with no land of it posted at its head and no hold on its kit or drive, and nothing else. It SHALL read no rail and no kit to choose them, and SHALL be refused, naming each, when a raise fails or a bolt's stage can't be read.

#### Scenario: Proof recorded by the runner
- **WHEN** a carry pass pushes `q`'s one chore landed on `q`, `q` not marked to stay, its base place live, and then runs `crew _reported wldn`'s steps
- **THEN** the run raises `land/switchboard-kit` on the main level's host, whose raise posts one land of `q`'s launch on proof, its entry marked `Form: proof` at `q`'s head, with no rail read

#### Scenario: Run again after the land is posted
- **WHEN** the next pass that changes a place runs `crew _reported wldn`'s steps again, `q`'s land standing at its head
- **THEN** no kit is raised and no land is posted, and it says no bolt of wldn is due a land on proof

#### Scenario: Marked to stay, left or held
- **WHEN** the runner reports `y`'s work merged, and `y` is marked to stay, or the user left it at its head, or a hold stands on its kit or drive
- **THEN** `crew _reported` raises no kit for `y`

#### Scenario: Still building
- **WHEN** the runner reports one of `y`'s chores still in code, or a fix of `y` in flight
- **THEN** `crew _reported` raises no kit for `y`

#### Scenario: A raise that fails
- **WHEN** `crew _reported` raises `land/crew` and the raise is refused
- **THEN** the run is refused naming the kit and the raise's words, and the next carry pass runs it again

#### Scenario: A runner crew can't read
- **WHEN** the runner that took `y`'s work can't be read
- **THEN** `crew _reported` raises nothing for `y` and is refused naming `y` and why

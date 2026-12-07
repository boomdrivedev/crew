## ADDED Requirements

### Requirement: A main-level role starts with BOOM_DRIVE set to its drive as the runner reports it
`crew-role <label> <role>`, fresh or with `resume`, SHALL start a standing main-level role with `BOOM_DRIVE` in its environment. The value is the drive that the runner on the drive's machine reports for the drive on `<label>/runner/<machine>`, read at the tip that the start's own fetch brought. The value is `local` where that runner reports no drive, or where no runner on the machine carries the drive.

#### Scenario: The runner reports a cloud drive
- **WHEN** boomdrive's main level runs on deneb, `boomdrive/runner/deneb`'s `drive.rec` reports `Target: 32eaa027-ca86-8bc8-aaa8-f77481c0a7c1`, and `crew-role boomdrive design` runs on deneb
- **THEN** `boomdrive-design` starts with `BOOM_DRIVE=32eaa027-ca86-8bc8-aaa8-f77481c0a7c1` beside `CREW_AGENT=boomdrive-design`

#### Scenario: The runner reports local
- **WHEN** `madswan/runner/deneb`'s `drive.rec` reports `Target: local`, and `crew-role madswan planner` runs on deneb
- **THEN** `madswan-planner` starts with `BOOM_DRIVE=local`

#### Scenario: The runner reports no drive
- **WHEN** `boomdrive/runner/deneb` holds no `drive.rec`, and `crew-role boomdrive ops` runs on deneb
- **THEN** `boomdrive-ops` starts with `BOOM_DRIVE=local`

#### Scenario: No runner on the machine carries the drive
- **WHEN** wldn's main level runs on chuck-herdr-alpha, the state repository holds `wldn/runner/mac-studio` and no `wldn/runner/chuck-herdr-alpha`, and `crew-role wldn operator` runs on chuck-herdr-alpha
- **THEN** `wldn-operator` starts with `BOOM_DRIVE=local`, and mac-studio's runner is not read for it

#### Scenario: A resumed role
- **WHEN** `boomdrive/runner/deneb`'s `drive.rec` reports `Target: 32eaa027-ca86-8bc8-aaa8-f77481c0a7c1`, and `crew-role boomdrive planner resume` runs on deneb
- **THEN** the planner's conversation resumes with `BOOM_DRIVE=32eaa027-ca86-8bc8-aaa8-f77481c0a7c1`

### Requirement: A main-level role whose runner crew cannot read is not started
Where the drive's machine has a runner's branch whose `runner.rec` or `drive.rec` crew cannot read, including a branch with no `runner.rec`, `crew-role` SHALL refuse the start, name what it could not read, and start no Claude (`read.1`). It SHALL do the same where the runner reports a drive whose value is not lowercase letters, digits and dashes beginning with a letter or digit (`code.4`).

#### Scenario: A runner.rec that can't be read
- **WHEN** `boomdrive/runner/deneb`'s `runner.rec` holds two Runner records, and `crew-role boomdrive design` runs on deneb
- **THEN** it refuses, naming deneb's runner, `boomdrive/runner/deneb` at its tip and what is wrong with `runner.rec`, and no Claude starts

#### Scenario: A drive.rec that can't be read
- **WHEN** `boomdrive/runner/deneb`'s `drive.rec` holds two Drive records, and `crew-role boomdrive design` runs on deneb
- **THEN** it refuses, naming deneb's runner, `boomdrive/runner/deneb` at its tip and what is wrong with `drive.rec`, and no Claude starts

#### Scenario: A drive that is no name
- **WHEN** `boomdrive/runner/deneb`'s `drive.rec` reports `Target: Boom Drive`, and `crew-role boomdrive design` runs on deneb
- **THEN** it refuses, naming deneb's runner and the value `Boom Drive`, and no Claude starts

### Requirement: A main-level session herdr resumes gets its BOOM_DRIVE back
crew's SessionStart hook SHALL record a main-level agent's `BOOM_DRIVE` with its session at each start through `crew-role`. When herdr resumes that session on its main level's host without crew's environment, the hook SHALL give `BOOM_DRIVE` back, as recorded, beside `CREW_AGENT`, `CREW_LABEL` and `SLUICE_AGENT`. A record that holds no `BOOM_DRIVE` gives none back.

#### Scenario: herdr resumes the design agent
- **WHEN** `boomdrive-design` was started with `BOOM_DRIVE=32eaa027-ca86-8bc8-aaa8-f77481c0a7c1`, and herdr resumes its session on deneb with no `CREW_AGENT` in its environment
- **THEN** its commands see `BOOM_DRIVE=32eaa027-ca86-8bc8-aaa8-f77481c0a7c1` back, with `CREW_AGENT=boomdrive-design`, `CREW_LABEL=boomdrive` and `SLUICE_AGENT=boomdrive-design`

#### Scenario: A session recorded before crew gave a drive
- **WHEN** herdr resumes a planner session on its main level's host whose record holds no `BOOM_DRIVE`
- **THEN** its commands see `CREW_AGENT`, `CREW_LABEL` and `SLUICE_AGENT` back and no `BOOM_DRIVE`

#### Scenario: Resumed off its host
- **WHEN** herdr resumes `boomdrive-design`'s session on mac-studio while boomdrive's main level runs on deneb
- **THEN** its commands see no `BOOM_DRIVE`, as they see no `CREW_AGENT`

### Requirement: A change of the runner's reported drive reaches an agent at its next start
A change to the drive that the runner reports SHALL reach a standing main-level agent at the agent's next start through `crew-role`, and SHALL never change the environment of a running session. A change to the reported drive alone SHALL NOT make an agent due a restart (`teams.19`).

#### Scenario: The runner links the drive while the design agent runs
- **WHEN** `boomdrive-design` started with `BOOM_DRIVE=local`, and `boomdrive/runner/deneb`'s `drive.rec` then reports `Target: 32eaa027-ca86-8bc8-aaa8-f77481c0a7c1`
- **THEN** crew reads the design agent as not due a restart, and its next start through `crew-role` gives it `BOOM_DRIVE=32eaa027-ca86-8bc8-aaa8-f77481c0a7c1`

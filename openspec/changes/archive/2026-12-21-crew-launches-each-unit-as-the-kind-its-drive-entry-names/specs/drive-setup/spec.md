## MODIFIED Requirements

### Requirement: Every key is a flag, with no default
`crew drive set <label>` SHALL take every key crew's module writes for a drive, for the hosts it needs, and for this host's console and kept repositories of it, as a flag named as the file names the key, `cloud_id` as `--cloud-id`. A flag for a key crew requires, `--unit-kind` and `--hosts` SHALL be required, `--repos` only where no `--cloud-id` is given; `--roles`, `--console`, `--repositories`, `--cloud-id`, `--clones` and `--views` SHALL be optional. No flag SHALL have a default.

#### Scenario: A person's Mac
- **WHEN** `crew drive set pat` runs on `pats-mac` with `--state pat/crew-state`, `--blueprints pat/blueprints`, `--machine pats-mac`, `--session pat`, `--folder /Users/pat/.local/share/herdr/pat`, `--repos pat/blueprints`, the account `pat` for each role, `--runs` `standing` for each role, `--review 5 4`, `--unit-kind change`, `--hosts pats-mac pats-mac darwin`, `--console /Users/pat/.local/share/herdr/pat` and `--repositories pat/blueprints` with the runner's container and view
- **THEN** the teams file names the drive `pat` with those keys, its `runs` naming every role `standing` and its `review` giving `after_changes` 5 and `after_hours` 4, its `unit_kind` `change`, `hosts` names `pats-mac`, `consoles` names `pat`, `repositories` names `pat/blueprints`, and crew loads the file

#### Scenario: A person's attached Mac
- **WHEN** `crew drive set pat` runs on `pats-mac` with the same flags but `--repos` and `--repositories`, and with `--cloud-id drv-a`, `--clones /Users/pat/.local/share/boomdrive/repositories` and `--views /Users/pat/Code/pat`, and `pats-mac`'s `host.toml` registers `pat/blueprints` to `drv-a`
- **THEN** the teams file names the drive `pat` with `cloud_id`, `clones` and `views` and no `repos`, and crew loads the file

## ADDED Requirements

### Requirement: The unit kind is given once, as crew's load takes it
`--unit-kind` SHALL be given once, `change` or a kind's identity, `<source>/<name>@<version>`, the values crew's load takes for `unit_kind` (main-level, "A drive's entry may name the kind its units launch as"). Left out, given more than once, or given any other value, it SHALL be refused naming `--unit-kind`, before anything is read or written.

#### Scenario: boomdrive-alpha's change kind
- **WHEN** `crew drive set pat` gives every flag of a person's Mac with `--unit-kind boomdrive-alpha/change@1`
- **THEN** the teams file's drive `pat` names `unit_kind` `boomdrive-alpha/change@1`, and crew loads the file

#### Scenario: No unit kind
- **WHEN** `crew drive set pat` gives every flag of a person's Mac but `--unit-kind`
- **THEN** it is refused naming `--unit-kind`, and nothing is read or written

#### Scenario: A unit kind crew does not accept
- **WHEN** `crew drive set pat` gives `--unit-kind Change`, `--unit-kind change@11` or `--unit-kind boomdrive-alpha/change`
- **THEN** it is refused naming `--unit-kind` and the value, and nothing is read or written

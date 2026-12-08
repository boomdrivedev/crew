# Spec Delta

## MODIFIED Requirements

### Requirement: Every key is a flag, with no default
`crew drive set <label>` SHALL take every key crew's module writes for a drive, for the hosts it needs, and for this host's console and kept repositories of it, as a flag named as the file names the key, `cloud_id` as `--cloud-id`. A flag for a key crew requires, and `--hosts`, SHALL be required, `--repos` only where no `--cloud-id` is given; `--roles`, `--console`, `--repositories`, `--cloud-id`, `--clones` and `--views` SHALL be optional. No flag SHALL have a default.

#### Scenario: A person's Mac
- **WHEN** `crew drive set pat` runs on `pats-mac` with `--state pat/crew-state`, `--blueprints pat/blueprints`, `--machine pats-mac`, `--session pat`, `--folder /Users/pat/.local/share/herdr/pat`, `--repos pat/blueprints`, the account `pat` for each role, `--runs` `standing` for each role, `--review 5 4`, `--hosts pats-mac pats-mac darwin`, `--console /Users/pat/.local/share/herdr/pat` and `--repositories pat/blueprints` with the runner's container and view
- **THEN** the teams file names the drive `pat` with those keys, its `runs` naming every role `standing` and its `review` giving `after_changes` 5 and `after_hours` 4, `hosts` names `pats-mac`, `consoles` names `pat`, `repositories` names `pat/blueprints`, and crew loads the file

#### Scenario: A person's attached Mac
- **WHEN** `crew drive set pat` runs on `pats-mac` with the same flags but `--repos` and `--repositories`, and with `--cloud-id drv-a`, `--clones /Users/pat/.local/share/boomdrive/repositories` and `--views /Users/pat/Code/pat`, and `pats-mac`'s `host.toml` registers `pat/blueprints` to `drv-a`
- **THEN** the teams file names the drive `pat` with `cloud_id`, `clones` and `views` and no `repos`, and crew loads the file

### Requirement: The flags agree before anything is read
`crew drive set` SHALL refuse, naming the flags, before anything is read or written: a first `--blueprints` not among `--repos`; a `--machine` not among `--hosts`; a `--repositories` address not among `--repos`; `--repositories` where `--machine` is not the host the command runs on; `--cloud-id`, `--clones` and `--views` not all given or none; and `--repos` or `--repositories` given with `--cloud-id`.

#### Scenario: A blueprints repo it does not keep
- **WHEN** `crew drive set pat` gives `--blueprints pat/blueprints` and `--repos pat/app`
- **THEN** it is refused naming `pat/blueprints` and `--repos`, and nothing is written

#### Scenario: Kept repositories of another host
- **WHEN** `crew drive set pat` runs on `pats-mac` with `--machine box-1` and `--repositories`
- **THEN** it is refused, saying `--repositories` names the kept repositories of the host it runs on, and nothing is written

#### Scenario: A cloud drive's flags apart
- **WHEN** `crew drive set pat` gives `--cloud-id drv-a` and no `--views`
- **THEN** it is refused naming `--views`, and nothing is read or written

#### Scenario: A cloud drive with its repositories as well
- **WHEN** `crew drive set pat` gives `--cloud-id drv-a`, `--clones` and `--views`, and also `--repos pat/blueprints`
- **THEN** it is refused naming `--repos` and `--cloud-id`, and nothing is read or written

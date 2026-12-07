## ADDED Requirements

### Requirement: crew reads the drive a runner reports from its runner.rec
crew SHALL read the drive that a host's runner reports for a crew drive from the `Drive` field of the `Runner` record in `runner.rec` on `<label>/runner/<host>`. The value is either `local` or the id of a drive in the cloud. A `runner.rec` that holds no `Drive` reports no drive. crew SHALL take the value as the runner wrote it and SHALL never work it out from the runner's configuration, its links or a place's status.

#### Scenario: A runner that reports a cloud drive
- **WHEN** `boomdrive/runner/deneb` holds a `runner.rec` whose Runner record names `Drive: 32eaa027-ca86-8bc8-aaa8-f77481c0a7c1`
- **THEN** crew reads that deneb's runner reports the drive `32eaa027-ca86-8bc8-aaa8-f77481c0a7c1` for boomdrive

#### Scenario: A runner that reports local
- **WHEN** `madswan/runner/deneb` holds a `runner.rec` whose Runner record names `Drive: local`
- **THEN** crew reads that deneb's runner reports the drive `local` for madswan

#### Scenario: A runner that reports no drive
- **WHEN** `boomdrive/runner/deneb` holds a `runner.rec` whose Runner record names only `Host`, `Version` and `Since`, as a runner older than the report writes it
- **THEN** crew reads deneb's runner as it reads it today, and reads that it reports no drive

#### Scenario: Places that name other drives
- **WHEN** `boomdrive/runner/deneb` reports no drive, and its `places.rec` holds places whose statuses name the drive `32eaa027-ca86-8bc8-aaa8-f77481c0a7c1`
- **THEN** crew reads that deneb's runner reports no drive, and takes no drive from the places

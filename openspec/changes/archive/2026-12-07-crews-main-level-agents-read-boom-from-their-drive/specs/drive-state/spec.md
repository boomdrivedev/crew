## ADDED Requirements

### Requirement: crew reads the drive a runner reports from its drive.rec
crew SHALL read the drive that a host's runner reports for a crew drive from `drive.rec` on `<label>/runner/<host>`: the `Target` of its `Drive` record, which names the crew drive as `Drive`. The value is either `local` or the id of a drive in the cloud. A branch with no `drive.rec`, or a `drive.rec` with no `Drive` record, reports no drive. crew SHALL take the value as the runner wrote it and SHALL never work it out from the runner's configuration, its links or a place's status.

#### Scenario: A runner that reports a cloud drive
- **WHEN** `boomdrive/runner/deneb` holds a `drive.rec` whose Drive record names `Drive: boomdrive` and `Target: 32eaa027-ca86-8bc8-aaa8-f77481c0a7c1`
- **THEN** crew reads that deneb's runner reports the drive `32eaa027-ca86-8bc8-aaa8-f77481c0a7c1` for boomdrive

#### Scenario: A runner that reports local
- **WHEN** `madswan/runner/deneb` holds a `drive.rec` whose Drive record names `Drive: madswan` and `Target: local`
- **THEN** crew reads that deneb's runner reports the drive `local` for madswan

#### Scenario: A runner that reports no drive
- **WHEN** `boomdrive/runner/deneb` holds `runner.rec`, `answers.rec` and `places.rec` and no `drive.rec`, as a runner older than the report writes it
- **THEN** crew reads deneb's runner as it reads it today, and reads that it reports no drive

#### Scenario: A runner whose configuration names no such drive
- **WHEN** `boomdrive/runner/deneb` holds a `drive.rec` that is its descriptor alone
- **THEN** crew reads that deneb's runner reports no drive

#### Scenario: Places that name other drives
- **WHEN** `boomdrive/runner/deneb` reports no drive, and its `places.rec` holds places whose statuses name the drive `32eaa027-ca86-8bc8-aaa8-f77481c0a7c1`
- **THEN** crew reads that deneb's runner reports no drive, and takes no drive from the places

#### Scenario: A drive.rec crew cannot read
- **WHEN** `boomdrive/runner/deneb`'s `drive.rec` holds two Drive records, or one naming `Drive: madswan`
- **THEN** crew reads deneb's runner as one it cannot read, naming `drive.rec` and what is wrong with it

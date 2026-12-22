## ADDED Requirements

### Requirement: A drive's entry may name the kind its units launch as
A drive's entry SHALL be read with or without `unit_kind`, the kind each of its units that is not a chore launches as (bolt-teams, "A unit launches as the kind its drive's entry names"). Where it gives one, it SHALL be `change` or a kind's identity, `<source>/<name>@<version>`; any other value SHALL be an error naming the drive, `unit_kind` and the teams file's writer as the fix, never a default. The file's version SHALL stay 6.

#### Scenario: A drive whose units are boomdrive-alpha's change kind
- **WHEN** madswan's entry gives `unit_kind` `boomdrive-alpha/change@1`
- **THEN** crew loads the teams file, and madswan's units launch as `boomdrive-alpha/change@1`

#### Scenario: A drive that names no unit kind
- **WHEN** madswan's entry gives no `unit_kind`
- **THEN** crew loads the teams file, and launches no new unit of madswan's (bolt-teams, "A drive whose entry names no unit kind launches no new unit")

#### Scenario: A unit kind crew does not accept
- **WHEN** madswan's entry gives `unit_kind` `Change`, `change@11`, `boomdrive-alpha/change`, `chore`, an empty text or the number 5
- **THEN** crew refuses to load the teams file, naming madswan, `unit_kind` and the teams file's writer, and does nothing

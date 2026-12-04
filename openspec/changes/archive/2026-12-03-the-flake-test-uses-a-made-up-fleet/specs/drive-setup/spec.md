## ADDED Requirements

### Requirement: crew drive set writes the file as crew's module writes it
`crew drive set` SHALL write the teams file as JSON with every object's keys sorted, no space between tokens, no newline after it and no null in it, its drives a list in the order of their labels, so that for the same drives, hosts, consoles and kept repositories it holds the bytes crew's module writes. It SHALL write a new file and rename it over the old one.

#### Scenario: The module's file
- **WHEN** the data of `nix/tests/files/fleet.json` or `nix/tests/files/runner.json` is written as `crew drive set` writes the teams file
- **THEN** the text is the pinned file's, byte for byte

## REMOVED Requirements

### Requirement: The file is written as crew's module writes it
**Reason**: Its scenario named deneb's drives and file; the requirement stands, unchanged, as "crew drive set writes the file as crew's module writes it", whose scenario names the flake test's made-up fleet.
**Migration**: None: the module, crew's reading and `crew drive set` are unchanged.

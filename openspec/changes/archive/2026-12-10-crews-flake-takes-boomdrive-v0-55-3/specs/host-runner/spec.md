## MODIFIED Requirements

### Requirement: The runner's file is rendered as Boomdrive's module rendered it
The module SHALL render the runner's file, TOML under the header line Boomdrive v0.49.2's module wrote, from `services.boomdrive.settings` and every account with its drives and each drive's repositories as `<owner>/<name>`, byte for byte as that module did for the same settings. It SHALL write no `inboxes`, which the set's own job ticks.

#### Scenario: Only accounts
- **WHEN** a host gives one account with no drive and no settings
- **THEN** the file holds, byte for byte, `nix/tests/files/runner/empty.toml`

#### Scenario: A host under crew
- **WHEN** a host gives an account under crew with one drive keeping two repositories, its state repository, crew's module on for this host, `repository_root`, `fetch_interval`, `code_workspaces` and `forge`
- **THEN** the file holds, byte for byte, `nix/tests/files/runner/crew.toml`

#### Scenario: A host under a hosted control plane
- **WHEN** a host gives two accounts under the hosted control plane and its table
- **THEN** the file holds, byte for byte, `nix/tests/files/runner/hosted.toml`

#### Scenario: A drive with its cloud id
- **WHEN** a host gives a drive with its `cloud_id` beside a drive with none
- **THEN** the file holds, byte for byte, `nix/tests/files/runner/cloud.toml`

#### Scenario: No inboxes
- **WHEN** millpond's module is on and names two drives to tick
- **THEN** the runner's file holds no `inboxes`


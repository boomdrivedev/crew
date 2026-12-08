## MODIFIED Requirements

### Requirement: The host module declares the runner's options where Boomdrive's module did
`boomdrive-crew` SHALL declare the runner's options at the paths, types and defaults Boomdrive v0.49.2 declared: `services.boomdrive.package`, `accounts`, `settings`, `dataDir` and `cloneDirs`, and on nix-darwin `logFile`. A host's settings of them that Boomdrive v0.49.2's module took SHALL evaluate unchanged.

#### Scenario: A runner host's settings
- **WHEN** a nix-darwin system imports `darwinModules.boomdrive-crew`, turns on `services.boomdrive`, and gives `services.boomdrive.accounts` with two accounts, a drive's `machine`, `stream` and `cloud_id`, and `settings` with `repository_root`, `fetch_interval`, `code_workspaces` and `forge`, as a host gave them to Boomdrive v0.49.2's module
- **THEN** the system evaluates and no assertion fails

#### Scenario: Boomdrive's module alone
- **WHEN** a nix-darwin system imports the module of the Boomdrive release the flake locks and not `boomdrive-crew`
- **THEN** it declares no `services.boomdrive.accounts`

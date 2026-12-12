## MODIFIED Requirements

### Requirement: The flake takes Boomdrive's current set and installs one crew
The flake SHALL take Boomdrive's flake at the release tag `v0.55.11`, whose set holds no crew and no runner, with crew's `nixpkgs` and `nix-darwin` following Boomdrive's. A system that enables `services.boomdrive-crew` and gives no crew of its own SHALL hold this flake's crew in its system profile, and no other crew.

#### Scenario: Boomdrive's release
- **WHEN** the flake's lock is read
- **THEN** its `boomdrive` input is `github:boomdrivedev/boomdrive` at the tag `v0.55.11`, with no input `crew`, and the flake's `nixpkgs` and `nix-darwin` follow Boomdrive's

#### Scenario: One crew
- **WHEN** a system of either platform enables `services.boomdrive-crew` and gives no `services.crew.package`
- **THEN** `services.crew.package` is this flake's crew for the system, and the system profile holds no other package named crew

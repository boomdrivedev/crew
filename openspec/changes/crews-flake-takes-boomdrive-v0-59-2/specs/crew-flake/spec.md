## MODIFIED Requirements

### Requirement: The flake takes Boomdrive's current set and installs one crew
The flake SHALL take Boomdrive's flake at the release tag `v0.59.2`, whose set holds no crew and no runner, with crew's `nixpkgs` and `nix-darwin` following Boomdrive's. A system that enables `services.boomdrive-crew` and gives no crew of its own SHALL hold this flake's crew in its system profile, and no other crew.

#### Scenario: Boomdrive's release
- **WHEN** the flake's lock is read
- **THEN** its `boomdrive` input is `github:boomdrivedev/boomdrive` at the tag `v0.59.2`, with no input `crew`, and the flake's `nixpkgs` and `nix-darwin` follow Boomdrive's

#### Scenario: One crew
- **WHEN** a system of either platform enables `services.boomdrive-crew` and gives no `services.crew.package`
- **THEN** `services.crew.package` is this flake's crew for the system, and the system profile holds no other package named crew

## ADDED Requirements

### Requirement: The host module gives the set its release tag from crew's lock
A system that imports `boomdrive-crew` SHALL give Boomdrive's `services.boomdrive.version` the tag this flake's lock pins its `boomdrive` input at, read by Boomdrive's `lib.pinnedTag` from crew's own `flake.lock`, at `mkDefault`, whether or not `services.boomdrive-crew` is on, so Flume's `[set]` names the set's version where Flume is on. A host's own value SHALL win.

#### Scenario: The lock's tag
- **WHEN** a system of either platform imports `boomdrive-crew` with the set's switch on and gives no `services.boomdrive.version`
- **THEN** `services.boomdrive.version` is the tag the lock's `boomdrive` input is at, and Flume's `set.version` is that tag without its `v`

#### Scenario: The host module on
- **WHEN** a nix-darwin system enables `services.boomdrive-crew` with the developer's settings
- **THEN** `services.boomdrive.version` is the tag the lock's `boomdrive` input is at

#### Scenario: A host's own tag
- **WHEN** a system of either platform imports `boomdrive-crew` with the set's switch on and sets `services.boomdrive.version = "v0.1.0"`
- **THEN** `services.boomdrive.version` is `v0.1.0` and Flume's `set.version` is `0.1.0`

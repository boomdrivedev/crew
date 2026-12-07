# Spec Delta

## RENAMED Requirements

- FROM: `### Requirement: The set's crew is the flake's own crew`
- TO: `### Requirement: The flake takes Boomdrive's current set and installs one crew`

## MODIFIED Requirements

### Requirement: The flake gives a crew host's module for nix-darwin and NixOS
The flake SHALL give `darwinModules.boomdrive-crew` and `nixosModules.boomdrive-crew`, each keyed by its name so that a system importing it twice declares its options once, each importing Boomdrive's module of its platform, crew's own `services.crew` module, and the runner's and the companions' modules, and declaring `services.boomdrive-crew`. A system of each platform with `services.boomdrive-crew` enabled SHALL evaluate.

#### Scenario: A developer's Mac
- **WHEN** a nix-darwin system of `aarch64-darwin` whose primary user is alice, at `/Users/alice`, imports `darwinModules.boomdrive-crew`, gives `services.crew.host` `host-a`, and enables `services.boomdrive-crew` with the made-up developer's settings
- **THEN** the system's derivation evaluates and no assertion fails

#### Scenario: A developer's NixOS machine
- **WHEN** a NixOS system of `x86_64-linux` whose normal user is alice imports `nixosModules.boomdrive-crew`, gives `services.crew.host` `host-b` and Boomdrive's `services.boomdrive.user` `alice`, and enables `services.boomdrive-crew` with the made-up developer's settings
- **THEN** the system's toplevel evaluates and no assertion fails

#### Scenario: Imported twice
- **WHEN** the nix-darwin system imports `darwinModules.boomdrive-crew` again inside another module's `imports`
- **THEN** the system evaluates, `services.boomdrive-crew` declared once

### Requirement: The flake takes Boomdrive's current set and installs one crew
The flake SHALL take Boomdrive's flake at the release tag `v0.50.3`, whose set holds no crew and no runner, with crew's `nixpkgs` and `nix-darwin` following Boomdrive's. A system that enables `services.boomdrive-crew` and gives no crew of its own SHALL hold this flake's crew in its system profile, and no other crew.

#### Scenario: Boomdrive's release
- **WHEN** the flake's lock is read
- **THEN** its `boomdrive` input is `github:boomdrivedev/boomdrive` at the tag `v0.50.3`, with no input `crew`, and the flake's `nixpkgs` and `nix-darwin` follow Boomdrive's

#### Scenario: One crew
- **WHEN** a system of either platform enables `services.boomdrive-crew` and gives no `services.crew.package`
- **THEN** `services.crew.package` is this flake's crew for the system, and the system profile holds no other package named crew

### Requirement: The host module turns on the runner with one account for the drive
With `services.boomdrive-crew` enabled, the module SHALL turn on the runner, and SHALL give it one account named by `drive`, whose control plane is crew and whose state repository is `state`, holding one drive named by `drive` that keeps each of `repositories`, written by owner in the order given. It SHALL turn on Pending You, Plannotator, plannotator-tui and portless.

#### Scenario: The runner's account
- **WHEN** a system enables `services.boomdrive-crew` with `drive` `elm`, `repositories` `alice/notes` and `alice/app`, and `state` `alice/crew-state`
- **THEN** `services.boomdrive.enable` is true, and `services.boomdrive.accounts` names `elm` alone, with `control_plane` `crew`, `state_repository` `alice/crew-state`, and one drive `elm` whose repositories are `alice` with `notes` and `app`

#### Scenario: Crew's companions
- **WHEN** a system of either platform enables `services.boomdrive-crew`
- **THEN** `services.boomdrive.pendingyou.enable`, `services.boomdrive.plannotator.enable`, `services.boomdrive.plannotator-tui.enable` and `services.boomdrive.portless.enable` are true, and so are Flume's and sluice's modules

### Requirement: crew's follower runs as the user's service
With `services.boomdrive-crew` enabled, the module SHALL run `crew _follow` of `services.crew.package` as a service of the user who runs crew, with that user's home, started at login or boot and again whenever it ends: a launchd user agent on nix-darwin, and on NixOS a systemd user service that runs for `services.crew.user` alone.

#### Scenario: On nix-darwin
- **WHEN** the made-up developer's Mac enables `services.boomdrive-crew`
- **THEN** its launchd user agent `crew-follow` runs the crew package's `bin/crew` with `_follow`, at load and kept alive, with `HOME` `/Users/alice` and a PATH that holds the system profiles

#### Scenario: On NixOS
- **WHEN** the made-up developer's NixOS machine enables `services.boomdrive-crew`, its `services.crew.user` `alice` as the host module gives it from the set's user
- **THEN** its systemd user service `crew-follow` runs the crew package's `bin/crew` with `_follow`, restarted whenever it ends, wanted by the user's default target and conditioned on the user `alice`

## ADDED Requirements

### Requirement: On NixOS crew's user is the set's user
On NixOS, a system that imports `boomdrive-crew` SHALL give `services.crew.user` the set's user, `services.boomdrive.user`, where that is given, a host's own value winning.

#### Scenario: The set's user
- **WHEN** a NixOS system imports `nixosModules.boomdrive-crew`, gives `services.boomdrive.user` `alice` and gives no `services.crew.user`
- **THEN** `services.crew.user` is `alice`

#### Scenario: The host's own user
- **WHEN** the same system also gives `services.crew.user` `bob`
- **THEN** `services.crew.user` is `bob`

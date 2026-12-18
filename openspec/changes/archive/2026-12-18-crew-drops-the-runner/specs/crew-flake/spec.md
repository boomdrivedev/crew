# Spec Delta

## RENAMED Requirements

- FROM: `### Requirement: An attached Mac's host module names its cloud drive to the runner and to crew`
- TO: `### Requirement: An attached Mac's host module names its cloud drive to crew`

## MODIFIED Requirements

### Requirement: An attached Mac's host module names its cloud drive to crew
Where a drive of `services.boomdrive-crew` gives `cloud_id` and `blueprints`, the account's drive of its label SHALL keep no repository of its own. crew's teams file SHALL name the drive with that `cloud_id`, `blueprints` as its one blueprints repository, `clones` the folder of the host's clones, `views` the repository root, and no `repos`. Every other key SHALL be as the repositories form writes it.

#### Scenario: A made-up developer's attached Mac
- **WHEN** the made-up developer's Mac enables `services.boomdrive-crew` with `drive` `elm`, `cloud_id` `drv-a`, `blueprints` `alice/notes` and no `repositories`, and its other settings as before
- **THEN** `services.boomdrive.accounts.elm.drives.elm` keeps no repository and names no `cloud_id`, and crew's teams file holds, byte for byte, `nix/tests/files/developer-cloud.json`: the drive `elm` with `cloud_id` `drv-a`, `blueprints` `alice/notes`, `clones` `/Users/alice/.local/share/boomdrive/repositories`, `views` `/Users/alice/Boomdrive` and no `repos`, and no `repositories` key

#### Scenario: crew reads the file the attached Mac's module writes
- **WHEN** crew loads `nix/tests/files/developer-cloud.json` as its teams file on `host-a`, and `acct-1/host.toml` names `drv-a` and registers `alice/notes` and `alice/app` to it
- **THEN** it loads the drive `elm` with the repositories `alice/app` and `alice/notes`, its checkout `/Users/alice/Boomdrive/alice/notes`

## ADDED Requirements

### Requirement: The host module turns on the set with one account for each drive
With `services.boomdrive-crew` enabled, the module SHALL turn on the set, and SHALL give one account for each drive, named by its label, whose state repository is `state`, and no control plane. Each account SHALL hold one drive of that label that keeps each of its `repositories`, written by owner in the order given, or, in the cloud form, keeps none and names no `cloud_id`. It SHALL turn on Pending You and portless.

#### Scenario: The drive's account
- **WHEN** a system enables `services.boomdrive-crew` with `drive` `elm`, `repositories` `alice/notes` and `alice/app`, and `state` `alice/crew-state`
- **THEN** `services.boomdrive.enable` is true, and `services.boomdrive.accounts` names `elm` alone, with `state_repository` `alice/crew-state`, no `control_plane`, and one drive `elm` whose repositories are `alice` with `notes` and `app`

#### Scenario: The drive's account on an attached Mac
- **WHEN** a system enables `services.boomdrive-crew` with `drive` `elm`, `cloud_id` `drv-a`, `blueprints` `alice/notes` and `state` `alice/crew-state`
- **THEN** `services.boomdrive.accounts` names `elm` alone, with one drive `elm` that keeps no repository and names no `cloud_id`

#### Scenario: The accounts on a Mac of two drives
- **WHEN** the made-up developer's Mac of two drives enables `services.boomdrive-crew` with `state` `alice/crew-state`
- **THEN** `services.boomdrive.accounts` names `elm` and `oak`, each with `state_repository` `alice/crew-state` and no `control_plane`; `elm` holds one drive `elm` whose repositories are `alice` with `notes` and `app`, and `oak` one drive `oak` that keeps no repository

#### Scenario: Crew's companions
- **WHEN** a system of either platform enables `services.boomdrive-crew`
- **THEN** `services.boomdrive.pendingyou.enable` and `services.boomdrive.portless.enable` are true, and so are Flume's and sluice's modules

## REMOVED Requirements

### Requirement: The host module turns on the runner with one account for the drive
**Reason**: crew's flake runs no runner, and an account names no control plane and a drive no `cloud_id` for it.
**Migration**: "The host module turns on the set with one account for each drive" gives the same accounts with neither key.

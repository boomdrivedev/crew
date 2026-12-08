# Spec Delta

## ADDED Requirements

### Requirement: A drive may name its cloud drive and the runner's folders
`services.crew.settings.drives.<label>` SHALL take `cloud_id`, a non-empty string, and `clones` and `views`, each an absolute path, each left out of the file where unset. It SHALL fail evaluation for a `clones` or `views` that is not absolute.

#### Scenario: A cloud drive's keys
- **WHEN** a drive gives `cloud_id` `drv-a`, `clones` `/Users/alice/.local/share/boomdrive/repositories` and `views` `/Users/alice/Code/elm`, and no `repos`
- **THEN** the drive in the module's file has those three keys and no `repos`

#### Scenario: A relative folder of the runner's
- **WHEN** a drive gives `clones` `repositories`
- **THEN** evaluation fails

#### Scenario: A drive that names no cloud drive
- **WHEN** a drive gives `repos` and none of `cloud_id`, `clones` and `views`
- **THEN** the drive in the module's file has none of the three keys

### Requirement: An attached Mac's host module names its cloud drive to the runner and to crew
Where `services.boomdrive-crew` gives `cloud_id` and `blueprints`, the runner's drive SHALL take that `cloud_id` and keep no repository of its own. crew's teams file SHALL name the drive with that `cloud_id`, `blueprints` as its one blueprints repository, `clones` the runner's clone folder, `views` the runner's repository root, and no `repos`. Every other key SHALL be as the repositories form writes it.

#### Scenario: A made-up developer's attached Mac
- **WHEN** the made-up developer's Mac enables `services.boomdrive-crew` with `drive` `elm`, `cloud_id` `drv-a`, `blueprints` `alice/notes` and no `repositories`, and its other settings as before
- **THEN** `services.boomdrive.accounts.elm.drives.elm` gives `cloud_id` `drv-a` and no repository, and crew's teams file holds, byte for byte, `nix/tests/files/developer-cloud.json`: the drive `elm` with `cloud_id` `drv-a`, `blueprints` `alice/notes`, `clones` `/Users/alice/.local/share/boomdrive/repositories`, `views` `/Users/alice/Code/elm` and no `repos`, and no `repositories` key

#### Scenario: crew reads the file the attached Mac's module writes
- **WHEN** crew loads `nix/tests/files/developer-cloud.json` as its teams file on `host-a`, and `acct-1/host.toml` names `drv-a` and registers `alice/notes` and `alice/app` to it
- **THEN** it loads the drive `elm` with the repositories `alice/app` and `alice/notes`, its checkout `/Users/alice/Code/elm/alice/notes`

## MODIFIED Requirements

### Requirement: A drive that lacks a key crew requires fails evaluation, with no default for it
The module SHALL give no default for a key crew requires of a drive (`blueprints`, `state`, `machine`, `session`, `folder`, `accounts`, `review` and `runs`, and `repos` where the drive names no `cloud_id`), and SHALL declare no `partition` option for a drive. The module SHALL fail evaluation for a drive that lacks one of those keys, or that gives both `repos` and `cloud_id`.

#### Scenario: A drive with no state repository
- **WHEN** a drive under `services.crew.settings.drives` gives no `state`, and no other module gives it one
- **THEN** evaluation fails

#### Scenario: A drive with no machine
- **WHEN** a drive under `services.crew.settings.drives` gives no `machine`, and no other module gives it one
- **THEN** evaluation fails

#### Scenario: A drive with no folder, repos or accounts
- **WHEN** a drive under `services.crew.settings.drives` gives no `folder`, no `accounts`, or neither `repos` nor `cloud_id`
- **THEN** evaluation fails

#### Scenario: A drive that gives repos and a cloud drive
- **WHEN** a drive gives `repos` and `cloud_id`
- **THEN** evaluation fails, naming both keys of the drive

### Requirement: The host module's settings are the host's choices, with no default
`services.boomdrive-crew` SHALL declare, with no default for any, `drive`, a name crew accepts; `state`, an `<owner>/<name>`; `accounts`, the Claude account each of the five main-level roles runs under; and `link_host`, the host review links name. It SHALL take the drive's repositories in one of two forms: `repositories`, a list of at least one `<owner>/<name>`; or `cloud_id` with `blueprints`, an `<owner>/<name>`. A setting left out, a form given whole twice or not at all, or a value of another form SHALL fail evaluation.

#### Scenario: No state repository
- **WHEN** a system enables `services.boomdrive-crew` with the made-up developer's settings but `state`
- **THEN** evaluation fails, naming `services.boomdrive-crew.state`

#### Scenario: No repository
- **WHEN** `services.boomdrive-crew.repositories` is an empty list
- **THEN** evaluation fails

#### Scenario: A repository with no owner
- **WHEN** `services.boomdrive-crew.repositories` names `notes`
- **THEN** evaluation fails

#### Scenario: An account left out
- **WHEN** `services.boomdrive-crew.accounts` names `design`, `planner`, `ops` and `operator`, and no `reviewer`
- **THEN** evaluation fails

#### Scenario: No link host
- **WHEN** a system enables `services.boomdrive-crew` with the made-up developer's settings but `link_host`
- **THEN** evaluation fails, naming `services.boomdrive-crew.link_host`

#### Scenario: Both forms
- **WHEN** `services.boomdrive-crew` gives `repositories` and also `cloud_id` and `blueprints`
- **THEN** evaluation fails, naming `services.boomdrive-crew.repositories` and `services.boomdrive-crew.cloud_id`

#### Scenario: Neither form
- **WHEN** `services.boomdrive-crew` gives none of `repositories`, `cloud_id` and `blueprints`
- **THEN** evaluation fails, naming the two forms

#### Scenario: A cloud drive with no blueprints repository
- **WHEN** `services.boomdrive-crew` gives `cloud_id` and no `blueprints`, or `blueprints` and no `cloud_id`
- **THEN** evaluation fails, naming the one left out

### Requirement: The host module turns on the runner with one account for the drive
With `services.boomdrive-crew` enabled, the module SHALL turn on the runner, and SHALL give it one account named by `drive`, whose control plane is crew and whose state repository is `state`. The account SHALL hold one drive named by `drive` that keeps each of `repositories`, written by owner in the order given, or, in the cloud form, takes `cloud_id` and keeps none. It SHALL turn on Pending You, Plannotator, plannotator-tui and portless.

#### Scenario: The runner's account
- **WHEN** a system enables `services.boomdrive-crew` with `drive` `elm`, `repositories` `alice/notes` and `alice/app`, and `state` `alice/crew-state`
- **THEN** `services.boomdrive.enable` is true, and `services.boomdrive.accounts` names `elm` alone, with `control_plane` `crew`, `state_repository` `alice/crew-state`, and one drive `elm` whose repositories are `alice` with `notes` and `app`

#### Scenario: The runner's account on an attached Mac
- **WHEN** a system enables `services.boomdrive-crew` with `drive` `elm`, `cloud_id` `drv-a`, `blueprints` `alice/notes` and `state` `alice/crew-state`
- **THEN** `services.boomdrive.accounts` names `elm` alone, with one drive `elm` whose `cloud_id` is `drv-a` and which keeps no repository

#### Scenario: Crew's companions
- **WHEN** a system of either platform enables `services.boomdrive-crew`
- **THEN** `services.boomdrive.pendingyou.enable`, `services.boomdrive.plannotator.enable`, `services.boomdrive.plannotator-tui.enable` and `services.boomdrive.portless.enable` are true, and so are Flume's and sluice's modules

### Requirement: The host module writes the drive into crew's teams file
With `services.boomdrive-crew` enabled, the module SHALL enable crew's module and write `drive` into crew's teams file: its blueprints repository the first of `repositories`, its `repos` all of them, where it gives `repositories`; its `accounts`, its session named `drive`, its folder and console the runner's repository root, every role standing and a batch setting of 5 changes or 4 hours; this host with its kind; and `link_host`.

#### Scenario: A made-up developer's Mac
- **WHEN** a nix-darwin system whose primary user is alice, at `/Users/alice`, with `services.crew.host` `host-a`, enables `services.boomdrive-crew` with `drive` `elm`, `repositories` `alice/notes` and `alice/app`, `state` `alice/crew-state`, every role on account `alice-work`, and `link_host` `localhost`
- **THEN** crew's teams file holds, byte for byte, `nix/tests/files/developer.json`: one drive `elm` on `host-a` in session `elm`, its folder and console `/Users/alice/Code/elm`, the host `host-a` of kind `darwin`, each repository kept with its checkout under `/Users/alice/Code/elm`, and `link_host` `localhost`

#### Scenario: crew reads the file the host module writes
- **WHEN** crew loads `nix/tests/files/developer.json` as its teams file on `host-a`, with no other file
- **THEN** it loads the drive `elm` with its blueprints repository `alice/notes`, every role standing in session `elm` on account `alice-work`, its console on `host-a`, and the folder and checkout of `alice/notes` and `alice/app` that the file names

## MODIFIED Requirements

### Requirement: The host module writes the drive into crew's teams file
With `services.boomdrive-crew` enabled, the module SHALL enable crew's module and write each drive into crew's teams file: its blueprints repository the first of its `repositories`, its `repos` all of them, where it gives `repositories`; its `accounts`, its session named by its label, its folder and console the runner's repository root, every role standing, a batch setting of 5 changes or 4 hours and the unit kind `change`; this host with its kind; and `link_host`.

#### Scenario: A made-up developer's Mac
- **WHEN** a nix-darwin system whose primary user is alice, at `/Users/alice`, with `services.crew.host` `host-a`, enables `services.boomdrive-crew` with `drive` `elm`, `repositories` `alice/notes` and `alice/app`, `state` `alice/crew-state`, every role on account `alice-work`, and `link_host` `localhost`
- **THEN** crew's teams file holds, byte for byte, `nix/tests/files/developer.json`: one drive `elm` on `host-a` in session `elm`, its units' kind `change`, its folder and console `/Users/alice/Boomdrive`, the host `host-a` of kind `darwin`, each repository kept with its checkout under `/Users/alice/Boomdrive`, and `link_host` `localhost`

#### Scenario: crew reads the file the host module writes
- **WHEN** crew loads `nix/tests/files/developer.json` as its teams file on `host-a`, with no other file
- **THEN** it loads the drive `elm` with its blueprints repository `alice/notes`, its units' kind `change`, every role standing in session `elm` on account `alice-work`, its console on `host-a`, and the folder and checkout of `alice/notes` and `alice/app` that the file names

#### Scenario: A made-up developer's Mac of two drives
- **WHEN** the made-up developer's Mac enables `services.boomdrive-crew` with `drives` naming `elm`, keeping `alice/notes` and `alice/app`, and `oak`, with `cloud_id` `drv-b` and `blueprints` `acme/blueprints`, and its other settings as before
- **THEN** crew's teams file holds, byte for byte, `nix/tests/files/developer-drives.json`: the drives `elm` and `oak` on `host-a`, each in a session of its label with its units' kind `change`, each with its folder and console `/Users/alice/Boomdrive`; `alice/notes` and `alice/app` kept with their checkouts under `/Users/alice/Boomdrive`; and `oak` with `cloud_id` `drv-b`, `blueprints` `acme/blueprints`, `clones` `/Users/alice/.local/share/boomdrive/repositories`, `views` `/Users/alice/Boomdrive` and no `repos`

#### Scenario: crew reads the file of a Mac of two drives
- **WHEN** crew loads `nix/tests/files/developer-drives.json` as its teams file on `host-a`, and `acct-1/host.toml` names `drv-b` and registers `acme/blueprints` and `acme/api` to it
- **THEN** it loads the drive `elm` with the repositories `alice/notes` and `alice/app`, and the drive `oak` with the repositories `acme/api` and `acme/blueprints`, its checkout `/Users/alice/Boomdrive/acme/blueprints`, each in its own session, and opens the console of each on `host-a`

### Requirement: The host module turns on the runner with one account for the drive
With `services.boomdrive-crew` enabled, the module SHALL turn on the runner, and SHALL give it one account for each drive, named by its label, whose control plane is crew and whose state repository is `state`. Each account SHALL hold one drive of that label that keeps each of its `repositories`, written by owner in the order given, or, in the cloud form, takes its `cloud_id` and keeps none. It SHALL turn on Pending You and portless.

#### Scenario: The runner's account
- **WHEN** a system enables `services.boomdrive-crew` with `drive` `elm`, `repositories` `alice/notes` and `alice/app`, and `state` `alice/crew-state`
- **THEN** `services.boomdrive.enable` is true, and `services.boomdrive.accounts` names `elm` alone, with `control_plane` `crew`, `state_repository` `alice/crew-state`, and one drive `elm` whose repositories are `alice` with `notes` and `app` and which names no unit kind

#### Scenario: The runner's account on an attached Mac
- **WHEN** a system enables `services.boomdrive-crew` with `drive` `elm`, `cloud_id` `drv-a`, `blueprints` `alice/notes` and `state` `alice/crew-state`
- **THEN** `services.boomdrive.accounts` names `elm` alone, with one drive `elm` whose `cloud_id` is `drv-a` and which keeps no repository and names no unit kind

#### Scenario: The runner's accounts on a Mac of two drives
- **WHEN** the made-up developer's Mac of two drives enables `services.boomdrive-crew` with `state` `alice/crew-state`
- **THEN** `services.boomdrive.accounts` names `elm` and `oak`, each with `control_plane` `crew` and `state_repository` `alice/crew-state`; `elm` holds one drive `elm` whose repositories are `alice` with `notes` and `app`, and `oak` one drive `oak` whose `cloud_id` is `drv-b` and which keeps no repository

#### Scenario: Crew's companions
- **WHEN** a system of either platform enables `services.boomdrive-crew`
- **THEN** `services.boomdrive.pendingyou.enable` and `services.boomdrive.portless.enable` are true, and so are Flume's and sluice's modules

### Requirement: A host's own value for a drive's key wins over the host module's
A host that gives a key of the drive under `services.crew.settings.drives.<drive>`, or the runner's repository root, SHALL have its own value in crew's teams file, the module's value of that key left out.

#### Scenario: The host's batch setting
- **WHEN** the made-up developer's Mac also gives `services.crew.settings.drives.elm.review` with `after_changes` 3 and `after_hours` 2
- **THEN** evaluation succeeds and the teams file's drive `elm` has that batch setting

#### Scenario: The host's repository root
- **WHEN** the made-up developer's Mac also gives `services.boomdrive.settings.repository_root` `/Users/alice/views`
- **THEN** the teams file's drive `elm` has the folder and console `/Users/alice/views`, and each repository's checkout is under it

#### Scenario: The host's unit kind
- **WHEN** the made-up developer's Mac also gives `services.crew.settings.drives.elm.unit_kind` `boomdrive-alpha/change@1`
- **THEN** evaluation succeeds and the teams file's drive `elm` has the unit kind `boomdrive-alpha/change@1`

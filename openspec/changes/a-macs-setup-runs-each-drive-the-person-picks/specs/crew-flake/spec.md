## ADDED Requirements

### Requirement: The host module takes one or more drives
`services.boomdrive-crew.drives` SHALL name each drive the host runs by its label, a name crew accepts, each giving its repositories in one of the two forms the one drive takes: `repositories`, or `cloud_id` with `blueprints`. Each drive's form SHALL be checked as the one drive's is, a failure naming `services.boomdrive-crew.drives.<label>`, and a label crew does not accept SHALL fail evaluation, naming it.

#### Scenario: A Mac of two drives
- **WHEN** the made-up developer's Mac enables `services.boomdrive-crew` with `drives` naming `elm`, keeping `alice/notes` and `alice/app`, and `oak`, with `cloud_id` `drv-b` and `blueprints` `acme/blueprints`, and its other settings as before
- **THEN** the system evaluates and no assertion fails

#### Scenario: A drive of both forms
- **WHEN** the Mac of two drives gives `drives.oak` `repositories` beside its `cloud_id` and `blueprints`
- **THEN** evaluation fails, naming `services.boomdrive-crew.drives.oak.repositories` and `services.boomdrive-crew.drives.oak.cloud_id`

#### Scenario: A drive of neither form
- **WHEN** the Mac of two drives gives `drives.oak` none of `repositories`, `cloud_id` and `blueprints`
- **THEN** evaluation fails, naming `services.boomdrive-crew.drives.oak` and the two forms

#### Scenario: A drive half in the cloud form
- **WHEN** the Mac of two drives gives `drives.oak` `cloud_id` and no `blueprints`
- **THEN** evaluation fails, naming `services.boomdrive-crew.drives.oak.blueprints`

#### Scenario: A label crew does not accept
- **WHEN** `services.boomdrive-crew.drives` names a drive `Oak`
- **THEN** evaluation fails, naming `Oak` and `services.boomdrive-crew.drives`

### Requirement: The host module's one drive is read as its only drive
`services.boomdrive-crew.drive`, with its repositories beside it in either form, SHALL be read as `drives.<drive>` with those repositories, so a host's flake written for one drive keeps evaluating, its runner, teams file and services as for that drive under `drives`. A host that gives `drives` and also `drive`, `repositories`, `cloud_id` or `blueprints`, or gives no drive at all, SHALL fail evaluation, naming the options.

#### Scenario: One drive either way
- **WHEN** the made-up developer's Mac gives `drive` `elm` with `repositories` `alice/notes` and `alice/app`, and the same Mac instead gives `drives.elm` with those `repositories`
- **THEN** both systems write crew's teams file as `nix/tests/files/developer.json` byte for byte, and both give the runner the same accounts

#### Scenario: Both ways
- **WHEN** a system gives `drive` `elm` with its `repositories`, and also `drives.oak`
- **THEN** evaluation fails, naming `services.boomdrive-crew.drive` and `services.boomdrive-crew.drives`

#### Scenario: Repositories beside the drives
- **WHEN** a system gives `drives.elm` with its `repositories`, and also `repositories` beside `drives`
- **THEN** evaluation fails, naming `services.boomdrive-crew.repositories` and `services.boomdrive-crew.drives`

#### Scenario: No drive
- **WHEN** a system enables `services.boomdrive-crew` with the made-up developer's settings but `drive` and its `repositories`, and gives no `drives`
- **THEN** evaluation fails, naming `services.boomdrive-crew.drives` and `services.boomdrive-crew.drive`

## MODIFIED Requirements

### Requirement: The host module's settings are the host's choices, with no default
`services.boomdrive-crew` SHALL declare, with no default for any, `state`, an `<owner>/<name>`; `accounts`, the Claude account each of the five main-level roles runs under; `link_host`, the host review links name, each shared by every drive; and its drives, each in one of two forms: `repositories`, a list of at least one `<owner>/<name>`, or `cloud_id` with `blueprints`, an `<owner>/<name>`. A setting or form left out, both forms, or a value of another form SHALL fail evaluation.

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

#### Scenario: One state repository for two drives
- **WHEN** the made-up developer's Mac of two drives gives `state` `alice/crew-state`
- **THEN** the drives `elm` and `oak` in crew's teams file each name the state repository `alice/crew-state`

### Requirement: The host module turns on the runner with one account for the drive
With `services.boomdrive-crew` enabled, the module SHALL turn on the runner, and SHALL give it one account for each drive, named by its label, whose control plane is crew and whose state repository is `state`. Each account SHALL hold one drive of that label that keeps each of its `repositories`, written by owner in the order given, or, in the cloud form, takes its `cloud_id` and keeps none. It SHALL turn on Pending You, Plannotator, plannotator-tui and portless.

#### Scenario: The runner's account
- **WHEN** a system enables `services.boomdrive-crew` with `drive` `elm`, `repositories` `alice/notes` and `alice/app`, and `state` `alice/crew-state`
- **THEN** `services.boomdrive.enable` is true, and `services.boomdrive.accounts` names `elm` alone, with `control_plane` `crew`, `state_repository` `alice/crew-state`, and one drive `elm` whose repositories are `alice` with `notes` and `app`

#### Scenario: The runner's account on an attached Mac
- **WHEN** a system enables `services.boomdrive-crew` with `drive` `elm`, `cloud_id` `drv-a`, `blueprints` `alice/notes` and `state` `alice/crew-state`
- **THEN** `services.boomdrive.accounts` names `elm` alone, with one drive `elm` whose `cloud_id` is `drv-a` and which keeps no repository

#### Scenario: The runner's accounts on a Mac of two drives
- **WHEN** the made-up developer's Mac of two drives enables `services.boomdrive-crew` with `state` `alice/crew-state`
- **THEN** `services.boomdrive.accounts` names `elm` and `oak`, each with `control_plane` `crew` and `state_repository` `alice/crew-state`; `elm` holds one drive `elm` whose repositories are `alice` with `notes` and `app`, and `oak` one drive `oak` whose `cloud_id` is `drv-b` and which keeps no repository

#### Scenario: Crew's companions
- **WHEN** a system of either platform enables `services.boomdrive-crew`
- **THEN** `services.boomdrive.pendingyou.enable`, `services.boomdrive.plannotator.enable`, `services.boomdrive.plannotator-tui.enable` and `services.boomdrive.portless.enable` are true, and so are Flume's and sluice's modules

### Requirement: The host module writes the drive into crew's teams file
With `services.boomdrive-crew` enabled, the module SHALL enable crew's module and write each drive into crew's teams file: its blueprints repository the first of its `repositories`, its `repos` all of them, where it gives `repositories`; its `accounts`, its session named by its label, its folder and console the runner's repository root, every role standing and a batch setting of 5 changes or 4 hours; this host with its kind; and `link_host`.

#### Scenario: A made-up developer's Mac
- **WHEN** a nix-darwin system whose primary user is alice, at `/Users/alice`, with `services.crew.host` `host-a`, enables `services.boomdrive-crew` with `drive` `elm`, `repositories` `alice/notes` and `alice/app`, `state` `alice/crew-state`, every role on account `alice-work`, and `link_host` `localhost`
- **THEN** crew's teams file holds, byte for byte, `nix/tests/files/developer.json`: one drive `elm` on `host-a` in session `elm`, its folder and console `/Users/alice/Boomdrive`, the host `host-a` of kind `darwin`, each repository kept with its checkout under `/Users/alice/Boomdrive`, and `link_host` `localhost`

#### Scenario: crew reads the file the host module writes
- **WHEN** crew loads `nix/tests/files/developer.json` as its teams file on `host-a`, with no other file
- **THEN** it loads the drive `elm` with its blueprints repository `alice/notes`, every role standing in session `elm` on account `alice-work`, its console on `host-a`, and the folder and checkout of `alice/notes` and `alice/app` that the file names

#### Scenario: A made-up developer's Mac of two drives
- **WHEN** the made-up developer's Mac enables `services.boomdrive-crew` with `drives` naming `elm`, keeping `alice/notes` and `alice/app`, and `oak`, with `cloud_id` `drv-b` and `blueprints` `acme/blueprints`, and its other settings as before
- **THEN** crew's teams file holds, byte for byte, `nix/tests/files/developer-drives.json`: the drives `elm` and `oak` on `host-a`, each in a session of its label, each with its folder and console `/Users/alice/Boomdrive`; `alice/notes` and `alice/app` kept with their checkouts under `/Users/alice/Boomdrive`; and `oak` with `cloud_id` `drv-b`, `blueprints` `acme/blueprints`, `clones` `/Users/alice/.local/share/boomdrive/repositories`, `views` `/Users/alice/Boomdrive` and no `repos`

#### Scenario: crew reads the file of a Mac of two drives
- **WHEN** crew loads `nix/tests/files/developer-drives.json` as its teams file on `host-a`, and `acct-1/host.toml` names `drv-b` and registers `acme/blueprints` and `acme/api` to it
- **THEN** it loads the drive `elm` with the repositories `alice/notes` and `alice/app`, and the drive `oak` with the repositories `acme/api` and `acme/blueprints`, its checkout `/Users/alice/Boomdrive/acme/blueprints`, each in its own session, and opens the console of each on `host-a`

### Requirement: Roles in one herdr session run under one account
The module SHALL fail evaluation, naming the drive, the roles and their accounts and `services.crew.settings.drives.<drive>.roles.<role>.session`, where a drive's roles that run in one herdr session name more than one Claude account.

#### Scenario: Two accounts in one session
- **WHEN** `services.boomdrive-crew.accounts` gives the planner and the reviewer `alice-review` and the other roles `alice-work`, and no role is given a session of its own
- **THEN** evaluation fails, naming the planner and the reviewer with `alice-review` and `services.crew.settings.drives.elm.roles.<role>.session`

#### Scenario: Two accounts in two sessions
- **WHEN** the same accounts are given, and the host gives the planner and the reviewer the session `elm-review`
- **THEN** evaluation succeeds

#### Scenario: Two accounts in one session of the second drive
- **WHEN** the made-up developer's Mac of two drives also gives `services.crew.settings.drives.oak.accounts.planner` and `services.crew.settings.drives.oak.accounts.reviewer` `alice-review`
- **THEN** evaluation fails, naming the drive `oak`, its planner and its reviewer with `alice-review`, and `services.crew.settings.drives.oak.roles.<role>.session`, and naming nothing of `elm`

### Requirement: crew's agents are brought back once after a restart
With `services.boomdrive-crew` enabled, the module SHALL run crew's revive once at each login or boot as the user who runs crew, never on a timer, given each herdr session that each drive's roles run in on this host.

#### Scenario: On nix-darwin
- **WHEN** the made-up developer's Mac enables `services.boomdrive-crew`
- **THEN** its launchd user agent `crew-revive` runs the revive script with the session `elm`, at load and not kept alive

#### Scenario: On NixOS
- **WHEN** the made-up developer's NixOS machine enables `services.boomdrive-crew`
- **THEN** its systemd user service `crew-revive` is a oneshot that runs the revive script with the session `elm`, wanted by the user's default target and conditioned on the user `alice`

#### Scenario: On a Mac of two drives
- **WHEN** the made-up developer's Mac of two drives enables `services.boomdrive-crew`
- **THEN** its launchd user agent `crew-revive` runs the revive script with the sessions `elm` and `oak`, each once

### Requirement: An attached Mac's host module names its cloud drive to the runner and to crew
Where a drive of `services.boomdrive-crew` gives `cloud_id` and `blueprints`, the runner's drive of its label SHALL take that `cloud_id` and keep no repository of its own. crew's teams file SHALL name the drive with that `cloud_id`, `blueprints` as its one blueprints repository, `clones` the runner's clone folder, `views` the runner's repository root, and no `repos`. Every other key SHALL be as the repositories form writes it.

#### Scenario: A made-up developer's attached Mac
- **WHEN** the made-up developer's Mac enables `services.boomdrive-crew` with `drive` `elm`, `cloud_id` `drv-a`, `blueprints` `alice/notes` and no `repositories`, and its other settings as before
- **THEN** `services.boomdrive.accounts.elm.drives.elm` gives `cloud_id` `drv-a` and no repository, and crew's teams file holds, byte for byte, `nix/tests/files/developer-cloud.json`: the drive `elm` with `cloud_id` `drv-a`, `blueprints` `alice/notes`, `clones` `/Users/alice/.local/share/boomdrive/repositories`, `views` `/Users/alice/Boomdrive` and no `repos`, and no `repositories` key

#### Scenario: crew reads the file the attached Mac's module writes
- **WHEN** crew loads `nix/tests/files/developer-cloud.json` as its teams file on `host-a`, and `acct-1/host.toml` names `drv-a` and registers `alice/notes` and `alice/app` to it
- **THEN** it loads the drive `elm` with the repositories `alice/app` and `alice/notes`, its checkout `/Users/alice/Boomdrive/alice/notes`

### Requirement: The host module keeps the drive's checkouts in the Boomdrive folder
With `services.boomdrive-crew` enabled and no repository root of the host's own, the runner's repository root SHALL be `Boomdrive` under the home of the user who runs crew, one folder for every drive of the host, since the runner keeps one root. So each drive's repositories have their checkouts at `~/Boomdrive/<owner>/<name>`, apart from the person's own clones, and each drive's folder and console are that root.

#### Scenario: On a Mac
- **WHEN** the made-up developer's Mac, alice at `/Users/alice`, enables `services.boomdrive-crew` with `drive` `elm` and gives no `services.boomdrive.settings.repository_root`
- **THEN** `services.boomdrive.settings.repository_root` is `/Users/alice/Boomdrive`, crew's teams file gives the drive `elm` the folder and console `/Users/alice/Boomdrive`, and `alice/notes` is kept with its checkout `/Users/alice/Boomdrive/alice/notes`

#### Scenario: On NixOS
- **WHEN** the made-up developer's NixOS machine, alice at `/home/alice`, enables `services.boomdrive-crew` with `drive` `elm` and gives no `services.boomdrive.settings.repository_root`
- **THEN** `services.boomdrive.settings.repository_root` is `/home/alice/Boomdrive`, the drive `elm`'s folder and console are `/home/alice/Boomdrive`, and each kept repository's checkout is under `/home/alice/Boomdrive/`

#### Scenario: On a Mac of two drives
- **WHEN** the made-up developer's Mac of two drives gives no `services.boomdrive.settings.repository_root`
- **THEN** `services.boomdrive.settings.repository_root` is `/Users/alice/Boomdrive`, and crew's teams file gives `elm` and `oak` each the folder and console `/Users/alice/Boomdrive`

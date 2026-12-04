## ADDED Requirements

### Requirement: The flake gives a crew host's module for nix-darwin and NixOS
The flake SHALL give `darwinModules.boomdrive-crew` and `nixosModules.boomdrive-crew`, each keyed by its name so that a system importing it twice declares its options once, each importing Boomdrive's module of its platform and crew's own `services.crew` module, and declaring `services.boomdrive-crew`. A system of each platform with `services.boomdrive-crew` enabled SHALL evaluate.

#### Scenario: A developer's Mac
- **WHEN** a nix-darwin system of `aarch64-darwin` whose primary user is alice, at `/Users/alice`, imports `darwinModules.boomdrive-crew`, gives `services.crew.host` `host-a`, and enables `services.boomdrive-crew` with the made-up developer's settings
- **THEN** the system's derivation evaluates and no assertion fails

#### Scenario: A developer's NixOS machine
- **WHEN** a NixOS system of `x86_64-linux` whose normal user is alice imports `nixosModules.boomdrive-crew`, gives `services.crew.host` `host-b` and Boomdrive's `services.boomdrive.user` `alice`, and enables `services.boomdrive-crew` with the made-up developer's settings
- **THEN** the system's toplevel evaluates and no assertion fails

#### Scenario: Imported twice
- **WHEN** the nix-darwin system imports `darwinModules.boomdrive-crew` again inside another module's `imports`
- **THEN** the system evaluates, `services.boomdrive-crew` declared once

### Requirement: The set's crew is the flake's own crew
The flake SHALL take Boomdrive's flake at a release tag as an input whose own `crew` input is this flake, so that Boomdrive's set and crew's module install one crew. A system that enables `services.boomdrive-crew` and gives no crew of its own SHALL hold this flake's crew in its system profile, and no other crew.

#### Scenario: One crew
- **WHEN** a system of either platform enables `services.boomdrive-crew` and gives no `services.crew.package`
- **THEN** `services.crew.package` is this flake's crew for the system, Boomdrive's set gives that same derivation as its crew, and the system profile holds no other package named crew

### Requirement: The host module's settings are the host's choices, with no default
`services.boomdrive-crew` SHALL declare, with no default for any, `drive`, a name crew accepts; `repositories`, a list of at least one `<owner>/<name>`; `state`, an `<owner>/<name>`; `accounts`, the Claude account each of the five main-level roles runs under; and `link_host`, the host review links name. Where the module is enabled, a setting left out or of another form SHALL fail evaluation.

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

### Requirement: The host module turns nothing on while it is off
A system that imports the host module and does not enable `services.boomdrive-crew` SHALL have neither the runner nor crew's module turned on by it, and SHALL get no service of crew's.

#### Scenario: Imported and off
- **WHEN** a nix-darwin system imports `darwinModules.boomdrive-crew` and gives no `services.boomdrive-crew` setting
- **THEN** `services.boomdrive.enable` and `services.crew.enable` are false, and the system declares no launchd agent `crew-follow` or `crew-revive`

### Requirement: The host module turns on the runner with one account for the drive
With `services.boomdrive-crew` enabled, the module SHALL turn on the runner, and SHALL give it one account named by `drive`, whose control plane is crew and whose state repository is `state`, holding one drive named by `drive` that keeps each of `repositories`, written by owner in the order given. It SHALL turn on Boomdrive's Pending You and portless.

#### Scenario: The runner's account
- **WHEN** a system enables `services.boomdrive-crew` with `drive` `elm`, `repositories` `alice/notes` and `alice/app`, and `state` `alice/crew-state`
- **THEN** `services.boomdrive.enable` is true, and `services.boomdrive.accounts` names `elm` alone, with `control_plane` `crew`, `state_repository` `alice/crew-state`, and one drive `elm` whose repositories are `alice` with `notes` and `app`

#### Scenario: Crew's companions
- **WHEN** a system of either platform enables `services.boomdrive-crew`
- **THEN** `services.boomdrive.pendingyou.enable` and `services.boomdrive.portless.enable` are true, and so are Flume's and sluice's modules

### Requirement: The host module installs recutils and crit
With `services.boomdrive-crew` enabled, the system profile SHALL hold recutils and crit, beside crew.

#### Scenario: The profile
- **WHEN** a system of either platform enables `services.boomdrive-crew`
- **THEN** its system profile holds recutils's `recsel` and crit's `crit`

### Requirement: The host module writes the drive into crew's teams file
With `services.boomdrive-crew` enabled, the module SHALL enable crew's module and write `drive` into crew's teams file: its blueprints repository the first of `repositories`, its `repos` all of them, its `accounts`, its session named `drive`, its folder and console the runner's repository root, every role standing and a batch setting of 5 changes or 4 hours; this host with its kind; and `link_host`.

#### Scenario: A made-up developer's Mac
- **WHEN** a nix-darwin system whose primary user is alice, at `/Users/alice`, with `services.crew.host` `host-a`, enables `services.boomdrive-crew` with `drive` `elm`, `repositories` `alice/notes` and `alice/app`, `state` `alice/crew-state`, every role on account `alice-work`, and `link_host` `localhost`
- **THEN** crew's teams file holds, byte for byte, `nix/tests/files/developer.json`: one drive `elm` on `host-a` in session `elm`, its folder and console `/Users/alice/Code/elm`, the host `host-a` of kind `darwin`, each repository kept with its checkout under `/Users/alice/Code/elm`, and `link_host` `localhost`

#### Scenario: crew reads the file the host module writes
- **WHEN** crew loads `nix/tests/files/developer.json` as its teams file on `host-a`, with no other file
- **THEN** it loads the drive `elm` with its blueprints repository `alice/notes`, every role standing in session `elm` on account `alice-work`, its console on `host-a`, and the folder and checkout of `alice/notes` and `alice/app` that the file names

### Requirement: A host's own value for a drive's key wins over the host module's
A host that gives a key of the drive under `services.crew.settings.drives.<drive>`, or the runner's repository root, SHALL have its own value in crew's teams file, the module's value of that key left out.

#### Scenario: The host's batch setting
- **WHEN** the made-up developer's Mac also gives `services.crew.settings.drives.elm.review` with `after_changes` 3 and `after_hours` 2
- **THEN** evaluation succeeds and the teams file's drive `elm` has that batch setting

#### Scenario: The host's repository root
- **WHEN** the made-up developer's Mac also gives `services.boomdrive.settings.repository_root` `/Users/alice/views`
- **THEN** the teams file's drive `elm` has the folder and console `/Users/alice/views`, and each repository's checkout is under it

### Requirement: Roles in one herdr session run under one account
The module SHALL fail evaluation, naming the roles and their accounts and `services.crew.settings.drives.<drive>.roles.<role>.session`, where the drive's roles that run in one herdr session name more than one Claude account.

#### Scenario: Two accounts in one session
- **WHEN** `services.boomdrive-crew.accounts` gives the planner and the reviewer `alice-review` and the other roles `alice-work`, and no role is given a session of its own
- **THEN** evaluation fails, naming the planner and the reviewer with `alice-review` and `services.crew.settings.drives.elm.roles.<role>.session`

#### Scenario: Two accounts in two sessions
- **WHEN** the same accounts are given, and the host gives the planner and the reviewer the session `elm-review`
- **THEN** evaluation succeeds

### Requirement: crew's follower runs as the user's service
With `services.boomdrive-crew` enabled, the module SHALL run `crew _follow` of `services.crew.package` as a service of the user who runs crew, with that user's home, started at login or boot and again whenever it ends: a launchd user agent on nix-darwin, and on NixOS a systemd user service that runs for `services.crew.user` alone.

#### Scenario: On nix-darwin
- **WHEN** the made-up developer's Mac enables `services.boomdrive-crew`
- **THEN** its launchd user agent `crew-follow` runs the crew package's `bin/crew` with `_follow`, at load and kept alive, with `HOME` `/Users/alice` and a PATH that holds the system profiles

#### Scenario: On NixOS
- **WHEN** the made-up developer's NixOS machine enables `services.boomdrive-crew`, its `services.crew.user` `alice` as Boomdrive gives it
- **THEN** its systemd user service `crew-follow` runs the crew package's `bin/crew` with `_follow`, restarted whenever it ends, wanted by the user's default target and conditioned on the user `alice`

### Requirement: crew's agents are brought back once after a restart
With `services.boomdrive-crew` enabled, the module SHALL run crew's revive once at each login or boot as the user who runs crew, never on a timer, given each herdr session the drive's roles run in on this host.

#### Scenario: On nix-darwin
- **WHEN** the made-up developer's Mac enables `services.boomdrive-crew`
- **THEN** its launchd user agent `crew-revive` runs the revive script with the session `elm`, at load and not kept alive

#### Scenario: On NixOS
- **WHEN** the made-up developer's NixOS machine enables `services.boomdrive-crew`
- **THEN** its systemd user service `crew-revive` is a oneshot that runs the revive script with the session `elm`, wanted by the user's default target and conditioned on the user `alice`

### Requirement: Revive waits for each session's layout, within a bound
The revive script SHALL wait until each session it is given has restored its layout, its herdr server answering with as many workspaces as its saved session file held, or until its bound, 300 seconds unless given another, naming each session not restored; then run `crew revive` once. A crew that answers the command with status 2 SHALL be named and the script SHALL exit 0.

#### Scenario: Every session restored
- **WHEN** the script runs for `elm` with a stub herdr whose session `elm` answers with as many workspaces as its saved file holds
- **THEN** it runs `crew revive` once and exits with its status

#### Scenario: A session never restored
- **WHEN** the script runs for `elm` with a bound of 1 second and a stub herdr whose session `elm` does not answer
- **THEN** it names `elm` as not restored, then runs `crew revive` once

#### Scenario: A crew without revive
- **WHEN** the stub crew answers `revive` with status 2
- **THEN** the script says this crew has no revive and exits 0

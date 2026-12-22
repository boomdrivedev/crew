# crew-flake Specification

## Purpose
crew's own flake (agentplot/boomdrive record 0023): crew's package and its `services.crew` module for nix-darwin and NixOS, which writes crew's teams file from options named as the file names them and no other tool's file, so a host configures crew through the module alone and the Boomdrive flake re-exports it (record 0058, `flake.1` to `flake.3`).

## Requirements

### Requirement: The module is given for nix-darwin and NixOS
The flake SHALL give `darwinModules.crew` and `nixosModules.crew`, each also as `default`, declaring `services.crew`. A system of each platform with `services.crew` enabled SHALL evaluate.

#### Scenario: A nix-darwin system
- **WHEN** a nix-darwin system of `aarch64-darwin` imports `darwinModules.default` and enables `services.crew` for its primary user
- **THEN** the system's derivation evaluates

#### Scenario: A NixOS system
- **WHEN** a NixOS system of `x86_64-linux` imports `nixosModules.default` and enables `services.crew` for a normal user
- **THEN** the system's toplevel evaluates

### Requirement: services.crew.host names the host
`services.crew.host` SHALL name this host as `hostname -s` names it, the name the drives' `machine` gives a host. It SHALL NOT be written into the teams file. The module's activation SHALL be given it, and SHALL say, naming both, when the host's own name is not it, linking the file all the same.

#### Scenario: The activation is given the host
- **WHEN** a system enables `services.crew` with `host = "host-a"`
- **THEN** its activation runs crew's link with the module's file and `host-a`, and the teams file holds no `host`

#### Scenario: A host whose name is not services.crew.host
- **WHEN** crew's link runs with `host-a` on a host whose name, read as `hostname -s` gives it, is `host-b`
- **THEN** it links the file and says a line naming `host-a` and `host-b`

### Requirement: The file is linked for the user who runs crew
The module's activation SHALL link crew's teams file as nix-darwin's primary user under their home, or, on NixOS, as `services.crew.user` alone. A primary user with no home, and a `services.crew.user` the system does not declare, SHALL fail evaluation, naming the option to set.

#### Scenario: On nix-darwin
- **WHEN** a nix-darwin system whose primary user is alice, at `/Users/alice`, enables `services.crew`
- **THEN** its activation runs crew's link as alice with `HOME=/Users/alice`, given the module's file and the host

#### Scenario: A primary user with no home
- **WHEN** alice's `users.users.alice.home` is not set
- **THEN** evaluation fails, naming `alice` and `users.users.alice.home`

#### Scenario: On NixOS
- **WHEN** a NixOS system whose normal users are alice and bob enables `services.crew` with `user = "alice"`
- **THEN** its user activation runs crew's link only when the user running it is alice, given the module's file and the host

#### Scenario: A user the system does not declare
- **WHEN** `services.crew.user` is `carol`, whom `users.users` does not declare
- **THEN** evaluation fails, naming `services.crew.user` and `users.users.carol`

### Requirement: crew's link replaces only a link
crew's link SHALL make `~/.config/crew/teams.json` a link to the module's file, replacing a link there. A file there that is no link SHALL be moved aside once, to `teams.json.before-nix`, both paths named; where that path is taken already, the link SHALL change neither, name both and fail, stopping nothing else of the system's activation.

#### Scenario: Nothing there
- **WHEN** crew's link runs in a home with no `~/.config/crew`
- **THEN** it makes the folder and links `teams.json` to the file

#### Scenario: A link there
- **WHEN** `~/.config/crew/teams.json` is a link to another file
- **THEN** it is linked to the module's file, and nothing is moved aside

#### Scenario: A file there
- **WHEN** `~/.config/crew/teams.json` is a file that is no link
- **THEN** it is moved to `teams.json.before-nix`, the link is made, and both paths are named

#### Scenario: A file there and one aside already
- **WHEN** `~/.config/crew/teams.json` is a file that is no link and `teams.json.before-nix` is there
- **THEN** neither changes, both are named, and the link exits non-zero

### Requirement: The package is the flake's unless the host gives its own
The module SHALL install `services.crew.package` in the system profile, the flake's crew for the host's system unless the host gives its own, and SHALL install no other package of crew's.

#### Scenario: The flake's crew
- **WHEN** a system of either platform enables `services.crew` and gives no package
- **THEN** the system profile holds the flake's crew for that system

#### Scenario: A host's own crew
- **WHEN** a system gives `services.crew.package` a crew of its own
- **THEN** the system profile holds that crew and not the flake's, and the module's file is unchanged

### Requirement: The module writes no other tool's file
The module SHALL write crew's teams file alone, and run no service: it SHALL add no file under `/etc`, no launchd agent or daemon, and no systemd unit, and its activation SHALL link only `~/.config/crew/teams.json` and run only `crew _source`, which writes crew's own roles file and kinds folder (record 0057).

#### Scenario: Nothing else on the host
- **WHEN** a system of either platform enables `services.crew`, beside the same system with it not enabled
- **THEN** both have the same files under `environment.etc`, the same launchd agents and daemons or the same systemd units, and the same users, and the enabled system's activation adds only crew's link and its `crew _source`

### Requirement: A kept repository is named by its address with its folder and checkout
The module SHALL declare `services.crew.settings.repositories` as an attribute set keyed by each repository's address, `<owner>/<name>`, each giving exactly `dir` and `checkout`, each an absolute path, with no default for either. It SHALL fail evaluation for a key that is no `<owner>/<name>`, an entry that lacks `dir` or `checkout` or gives another key, and a path that is not absolute. Where a host gives no `repositories`, the file SHALL have no such key.

#### Scenario: An entry with no checkout
- **WHEN** `services.crew.settings.repositories."birch/tool"` gives `dir` alone
- **THEN** evaluation fails

#### Scenario: A relative folder
- **WHEN** an entry's `dir` is `repositories/birch/tool`
- **THEN** evaluation fails

#### Scenario: A repository named with no owner
- **WHEN** `services.crew.settings.repositories` names `tool`
- **THEN** evaluation fails

#### Scenario: A key crew has no place for
- **WHEN** an entry gives `view` beside its `dir` and `checkout`
- **THEN** evaluation fails

### Requirement: A drive another module gives is configured in the host's settings
A drive that another module gives its `machine` and `state`, for which the host's settings give none of crew's own keys, SHALL fail evaluation, as a drive that lacks a key crew requires.

#### Scenario: A drive given and not configured
- **WHEN** another module gives a drive `extra` its `machine` and its `state`, and the host's settings name no drive `extra`
- **THEN** evaluation fails

### Requirement: Every drive is named once, by its label
The module SHALL take the drives under `services.crew.settings.drives` alone, as an attribute set keyed by each drive's label, and SHALL take a drive's `label` from its name, which no host SHALL set. It SHALL fail evaluation for a drive's name that is not a name crew accepts, a `label` the host sets, drives given as a list, and drives under `partitions` with no `drives`, and SHALL fail evaluation, naming `services.crew.settings.drives`, where it names no drive.

#### Scenario: A label the host sets
- **WHEN** the host's settings give the drive `cedar` the `label` `cedar`
- **THEN** evaluation fails

#### Scenario: A name crew does not accept
- **WHEN** `services.crew.settings.drives` names a drive `Cedar`
- **THEN** evaluation fails

#### Scenario: Drives as a list
- **WHEN** `services.crew.settings.drives` is a list of the made-up fleet's drives, each with its `label`
- **THEN** evaluation fails

#### Scenario: Drives under `partitions`
- **WHEN** `services.crew.settings` lists the drives under `partitions` and gives no `drives`
- **THEN** evaluation fails

#### Scenario: No drive
- **WHEN** `services.crew.settings.drives` names no drive
- **THEN** evaluation fails, naming `services.crew.settings.drives`

### Requirement: The module names the hosts crew reaches, each by its ssh name and kind
The module SHALL declare `services.crew.settings.hosts` as an attribute set keyed by each host's name, a name crew accepts, each giving exactly `ssh`, a name that is not empty, and `kind`, `darwin` or `nixos`, with no default for `hosts` or for either key. It SHALL fail evaluation for settings that give no `hosts`, a host's name crew does not accept, an entry that lacks `ssh` or `kind` or gives another key, and a `kind` that is neither.

#### Scenario: No hosts
- **WHEN** `services.crew.settings` gives the made-up fleet's drives and no `hosts`
- **THEN** evaluation fails

#### Scenario: A kind crew does not read
- **WHEN** `services.crew.settings.hosts.host-a.kind` is `macos`
- **THEN** evaluation fails

#### Scenario: A key crew has no place for
- **WHEN** `services.crew.settings.hosts.host-a` gives `home` beside its `ssh` and `kind`
- **THEN** evaluation fails

### Requirement: The module names the consoles of the host
The module SHALL declare `services.crew.settings.consoles` as an attribute set keyed by a drive's label, each an absolute path, with no default for an entry. It SHALL fail evaluation for a path that is not absolute. Where a host gives no `consoles`, the file SHALL have no such key.

#### Scenario: A relative console folder
- **WHEN** `services.crew.settings.consoles.dogwood` is `Code/clients/dogwood`
- **THEN** evaluation fails

#### Scenario: No consoles
- **WHEN** a host gives no `services.crew.settings.consoles`
- **THEN** the module's file has no `consoles` key

### Requirement: The flake gives one crew package holding crew's plugin for each of three systems
crew's flake SHALL give `packages.<system>.crew` and `packages.<system>.default`, one derivation whose main program is `crew`, for `aarch64-darwin`, `aarch64-linux` and `x86_64-linux`, and no other system. The package SHALL hold crew's plugin folder from the flake's tree under `plugin/`, and `bin/crew`, which runs the plugin's own `bin/crew`.

#### Scenario: Every system's package
- **WHEN** the flake's outputs are evaluated
- **THEN** `packages` gives `aarch64-darwin`, `aarch64-linux` and `x86_64-linux`, each giving `crew` and `default` and nothing else, each a derivation that evaluates, `default` the same derivation as `crew`, its `meta.mainProgram` `crew`

### Requirement: A package built from a commit holds a release file naming it
Where the flake knows the commit it is built from, the package's `plugin/release.json` SHALL name that commit as `commit` and nothing else, and its plugin manifest SHALL name that commit as `version`. Built from a tree with no commit of its own, as one with uncommitted changes, the package SHALL hold no release file and a manifest with no `version`. The package's `release` SHALL give what its install writes, or null where it writes nothing.

#### Scenario: A build from a commit
- **WHEN** the flake's outputs are evaluated with `self.rev` `fcedc22e6df6380f1f640efac5f796416b1fb4c9`
- **THEN** each system's `crew.release` is that commit alone, its install writes it to `plugin/release.json`, and its install writes it as the `version` of `plugin/.claude-plugin/plugin.json`

#### Scenario: A build from a tree with no commit
- **WHEN** the flake's outputs are evaluated with no `self.rev`
- **THEN** each system's `crew.release` is null, and its install writes no `plugin/release.json` and no manifest `version`

### Requirement: The module's file is the settings as JSON at the version crew reads
The module SHALL set `version`, which no host SHALL set, to the version `plugin/lib/crew.py` reads. The file SHALL be the settings as JSON with every unset key left out, so that for the same drives, listed in the order of their labels, and the same hosts, consoles and repositories it holds the same bytes the fleet's writer gives.

#### Scenario: crew reads the file the module writes
- **WHEN** crew loads `nix/tests/files/fleet.json` as its teams file on host-a, with no hosts file
- **THEN** it loads four drives, alder, birch, cedar and dogwood, dogwood's planner and reviewer in `dogwood-1` on account alice-review and its other roles on alice-work, every role of every drive standing, and the consoles of the four drives on host-a

#### Scenario: crew reads the kept repositories the module writes
- **WHEN** crew loads `nix/tests/files/runner.json` as its teams file on host-a, with no hosts file
- **THEN** it loads the four drives, and names birch/tool's and alder/site's folder and checkout on host-a as the file's `dir` and `checkout`

#### Scenario: The version is crew's
- **WHEN** a host's settings set `version`
- **THEN** evaluation fails, and the version the module writes is the one `plugin/lib/crew.py` reads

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

### Requirement: A drive's key crew cannot read, or a teams key, fails evaluation
The module SHALL fail evaluation for a `folder` that is not an absolute path, a `repos` entry that is no `<owner>/<name>`, an `accounts` that leaves out one of the five main-level roles, names another, or gives an account that is no name crew accepts, and SHALL fail evaluation, saying so, for a `teams` key, which the version crew reads has no place for.

#### Scenario: A relative folder
- **WHEN** a drive's `folder` is `work/cedar`
- **THEN** evaluation fails

#### Scenario: An account left out
- **WHEN** a drive's `accounts` gives `design`, `planner`, `ops` and `operator`, and no `reviewer`
- **THEN** evaluation fails

#### Scenario: Teams
- **WHEN** `services.crew.settings` gives `teams`
- **THEN** evaluation fails, saying the teams file crew reads has no place for teams

### Requirement: A drive's runs or review crew cannot read fails evaluation
The module SHALL fail evaluation for a `runs` that leaves out one of the five main-level roles, names another, or gives a role neither `standing` nor `on-demand`, and for a `review` that lacks `after_changes` or `after_hours`, gives another key, `every` and `hours` among them, or gives an `after_changes` that is no whole number of at least 1 or an `after_hours` that is no number above 0.

#### Scenario: A role crew has no kind for
- **WHEN** a drive's `runs` names `dispatcher`, leaves out `operator`, or gives `planner` the value `false` or `true`
- **THEN** evaluation fails

#### Scenario: A batch setting by its former names
- **WHEN** a drive's `review` gives `every = 5` and `hours = 4`
- **THEN** evaluation fails

#### Scenario: A batch setting out of range
- **WHEN** a drive's `review` gives `after_changes = 0`, or `after_hours = 0`
- **THEN** evaluation fails

### Requirement: The module's options say what they hold, in their units
The module's description of a drive's `runs`, and of each role under it, SHALL say what `"standing"` and `"on-demand"` each do. The descriptions of `review.after_changes` and `review.after_hours` SHALL each say what it counts, its unit and its range. No description SHALL name `flume`, `every` or `hours` as a key.

#### Scenario: How a role runs
- **WHEN** the module's options for a drive are read
- **THEN** the descriptions of `runs` and `runs.planner` say that `"standing"` keeps the role's agent running in its pane on the drive's machine, and that `"on-demand"` has the host's runner have Flume run the role in the drive's own stream while something is pending for it, each run ending when its work is done

#### Scenario: The batch setting
- **WHEN** the module's options for a drive are read
- **THEN** the description of `review.after_changes` says it counts the drive's constructed changes waiting for the user's read, a whole number of at least 1, and that of `review.after_hours` says it counts the hours since the last batch with at least one change waiting, a number above 0

### Requirement: A drive's machine and state repository are written once, by the host or another module
A drive's `machine` and `state` SHALL each be written once: by the host's own settings, or by another module that gives them under the drive's label in `services.crew.settings.drives`, the drive's other keys staying in the host's settings under that label. Where either is written more than once at the same priority, the values equal or not, evaluation SHALL fail.

#### Scenario: A made-up fleet's drives from two modules
- **WHEN** one module gives each of the made-up fleet's four drives its `machine` and its `state`, and the host's settings give each drive its `blueprints`, `session`, `folder`, `repos`, `accounts`, `review` and `runs`, and dogwood its `roles`, and give `hosts` and `consoles`, and neither gives a key the other gives
- **THEN** the module's file holds, byte for byte, `nix/tests/files/fleet.json`, and no assertion fails

#### Scenario: A machine written twice
- **WHEN** another module gives birch its `machine` `host-a`, and the host's settings also give birch the `machine` `host-a`
- **THEN** evaluation fails

#### Scenario: A state repository written twice
- **WHEN** another module gives birch its `state` `alder/crew-state`, and the host's settings also give birch the `state` `alder/crew-state`
- **THEN** evaluation fails

### Requirement: The module writes each key of crew's teams file from its setting
With `services.crew.enable`, the module SHALL write crew's teams file from `services.crew.settings`, each key named as the file names it: `drives`, given as an attribute set keyed by each drive's label and written as the file's list of drives in the order of their labels, each with its `label`; `hosts`; `consoles`, where the host gives the consoles it opens; `repositories`, where the host gives its kept repositories; and `version`.

#### Scenario: A made-up fleet's drives
- **WHEN** `services.crew.settings.drives` names alder, birch and cedar on host-a and dogwood on host-b, with its planner in `dogwood-1`, each with a folder under the made-up user alice's home, its repositories and its accounts, `runs` naming every role `standing` and `review` giving `after_changes` 5 and `after_hours` 4; `hosts` names host-a, a Mac, and host-b, a NixOS box, with their ssh names and kinds; and `consoles` names the four drives with host-a's folder for each
- **THEN** the module's file holds, byte for byte, `nix/tests/files/fleet.json`, its drives listed under `drives` in the order of their labels, each with its `label`, `folder`, `repos`, `accounts`, `runs` and `review` and none naming a `partition`, a `flume`, an `every` or an `hours`, a drive that gives no `roles` having no `roles` key, and the file has `hosts` and `consoles` and no `repositories` key

#### Scenario: A runner host's kept repositories
- **WHEN** `services.crew.settings` gives the made-up fleet's drives, hosts and consoles, and `repositories` naming `birch/tool` and `alder/site`, each with its runner's container as `dir` and its runner's view as `checkout`
- **THEN** the module's file holds, byte for byte, `nix/tests/files/runner.json`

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
The flake SHALL take Boomdrive's flake at the release tag `v0.65.5`, whose set holds no crew and no runner, with crew's `nixpkgs` and `nix-darwin` following Boomdrive's. A system that enables `services.boomdrive-crew` and gives no crew of its own SHALL hold this flake's crew in its system profile, and no other crew.

#### Scenario: Boomdrive's release
- **WHEN** the flake's lock is read
- **THEN** its `boomdrive` input is `github:boomdrivedev/boomdrive` at the tag `v0.65.5`, with no input `crew`, and the flake's `nixpkgs` and `nix-darwin` follow Boomdrive's

#### Scenario: One crew
- **WHEN** a system of either platform enables `services.boomdrive-crew` and gives no `services.crew.package`
- **THEN** `services.crew.package` is this flake's crew for the system, and the system profile holds no other package named crew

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

### Requirement: The host module turns nothing on while it is off
A system that imports the host module and does not enable `services.boomdrive-crew` SHALL have neither the runner nor crew's module turned on by it, and SHALL get no service of crew's.

#### Scenario: Imported and off
- **WHEN** a nix-darwin system imports `darwinModules.boomdrive-crew` and gives no `services.boomdrive-crew` setting
- **THEN** `services.boomdrive.enable` and `services.crew.enable` are false, and the system declares no launchd agent `crew-follow` or `crew-revive`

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

### Requirement: The host module installs recutils and crit
With `services.boomdrive-crew` enabled, the system profile SHALL hold recutils and crit, beside crew. Its crit SHALL be the version crew's reviews are built and tested against, the one `tests/stubs/crit` says it behaves as, from crit's own flake at that release tag.

#### Scenario: The profile
- **WHEN** a system of either platform enables `services.boomdrive-crew`
- **THEN** its system profile holds recutils's `recsel` and crit's `crit`, and its one crit is at the version `tests/stubs/crit` says it behaves as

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

### Requirement: crew's follower runs as the user's service
With `services.boomdrive-crew` enabled, the module SHALL run `crew _follow` of `services.crew.package` as a service of the user who runs crew, with that user's home, started at login or boot and again whenever it ends: a launchd user agent on nix-darwin, and on NixOS a systemd user service that runs for `services.crew.user` alone.

#### Scenario: On nix-darwin
- **WHEN** the made-up developer's Mac enables `services.boomdrive-crew`
- **THEN** its launchd user agent `crew-follow` runs the crew package's `bin/crew` with `_follow`, at load and kept alive, with `HOME` `/Users/alice` and a PATH that holds the system profiles

#### Scenario: On NixOS
- **WHEN** the made-up developer's NixOS machine enables `services.boomdrive-crew`, its `services.crew.user` `alice` as the host module gives it from the set's user
- **THEN** its systemd user service `crew-follow` runs the crew package's `bin/crew` with `_follow`, restarted whenever it ends, wanted by the user's default target and conditioned on the user `alice`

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

### Requirement: The module names the host's link host
The module SHALL declare `services.crew.settings.link_host`, `localhost` or a host name, with no default. It SHALL fail evaluation for a value that is no host name, such as a URL. Where a host gives no `link_host`, the file SHALL have no such key.

#### Scenario: A Tailscale name
- **WHEN** `services.crew.settings.link_host` is `host-a.tail1234.ts.net`
- **THEN** the module's file gives `link_host` `host-a.tail1234.ts.net`, and crew loads it

#### Scenario: A URL
- **WHEN** `services.crew.settings.link_host` is `https://host-a.tail1234.ts.net`
- **THEN** evaluation fails

#### Scenario: No link host
- **WHEN** a host gives no `services.crew.settings.link_host`
- **THEN** the module's file has no `link_host` key

### Requirement: The module names the kits whose deployer offers deploys on the host
The module SHALL declare `services.crew.settings.deployers` as a list of repositories, each `owner/name`, with no default. It SHALL fail evaluation for an entry that is no `owner/name`. Where a host gives no `deployers`, the file SHALL have no such key.

#### Scenario: One kit
- **WHEN** `services.crew.settings.deployers` is `[ "alder/site" ]`
- **THEN** the module's file gives `deployers` `["alder/site"]`, and crew loads it

#### Scenario: A name with no owner
- **WHEN** `services.crew.settings.deployers` is `[ "site" ]`
- **THEN** evaluation fails

#### Scenario: No deployers
- **WHEN** a host gives no `services.crew.settings.deployers`
- **THEN** the module's file has no `deployers` key

### Requirement: On NixOS crew's user is the set's user
On NixOS, a system that imports `boomdrive-crew` SHALL give `services.crew.user` the set's user, `services.boomdrive.user`, where that is given, a host's own value winning.

#### Scenario: The set's user
- **WHEN** a NixOS system imports `nixosModules.boomdrive-crew`, gives `services.boomdrive.user` `alice` and gives no `services.crew.user`
- **THEN** `services.crew.user` is `alice`

#### Scenario: The host's own user
- **WHEN** the same system also gives `services.crew.user` `bob`
- **THEN** `services.crew.user` is `bob`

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

### Requirement: The activation keeps crew's Flume source
After its link, the module's activation SHALL run `crew _source` of `services.crew.package` as the user who runs crew, with that user's home and a PATH giving it bash and `hostname`, so every host the module runs on keeps crew's roles file and kinds folder at each activation, with or without a follower or a main level (`teams.25`). Whatever it exits, the activation SHALL go on.

#### Scenario: On nix-darwin
- **WHEN** a nix-darwin system whose primary user is alice, at `/Users/alice`, enables `services.crew`
- **THEN** its activation runs the crew package's `bin/crew _source` as alice with `HOME=/Users/alice`, after crew's link, and goes on whatever it exits

#### Scenario: On NixOS
- **WHEN** a NixOS system whose normal users are alice and bob enables `services.crew` with `user = "alice"`
- **THEN** its user activation runs the crew package's `bin/crew _source` only when the user running it is alice, after crew's link, with bash and `hostname` on its PATH, and goes on whatever it exits

#### Scenario: A host's own crew
- **WHEN** a system gives `services.crew.package` a crew of its own
- **THEN** its activation runs that crew's `bin/crew _source`, and no other crew's

### Requirement: The flake gives no tool crew does not run
crew's flake SHALL give no package of Plannotator, plannotator-tui or Annotate, and its lock SHALL take no input for them. The host module SHALL declare no option for them and SHALL install none of them, nor Plannotator's Claude Code plugin. A host that wants one of them takes it from its own configuration.

#### Scenario: The flake's packages
- **WHEN** the flake's packages for each system are read
- **THEN** they are `crew`, `default`, `pendingyou`, `pendingyou-herdr-plugin`, `portless` and `boomdrive-crew-claude-plugins`, and no other

#### Scenario: The lock
- **WHEN** `flake.lock` is read
- **THEN** its root takes no `llm-agents` or `herdr-annotate` input, and each of its nodes is reached from its root

#### Scenario: No option of theirs
- **WHEN** a system of either platform imports `boomdrive-crew` and enables `services.boomdrive-crew`
- **THEN** `services.boomdrive` declares no `plannotator` or `plannotator-tui` option

#### Scenario: A host's own Plannotator
- **WHEN** a system of either platform enables `services.boomdrive-crew`, and its own configuration adds a package named `plannotator` to `environment.systemPackages`
- **THEN** the system evaluates with no assertion failing, and its system profile holds that package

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

### Requirement: The package names no version
crew's flake SHALL give its package named `crew` with no version, and nothing SHALL hand the package a version: not the tree, an argument, a variable of the environment or the date of the tree's last change (`a-build-names-its-revision-and-takes-nothing-from-outside-its-tree`).

#### Scenario: The flake's own package
- **WHEN** the flake's outputs are evaluated on crew's tree
- **THEN** each system's `crew.name` is `crew`, and `crew` gives no `version`

### Requirement: withVersion gives the same plugin at a version
`packages.<system>.crew.withVersion "<x.y.z>"` SHALL give a package named `crew` at that version that holds the package's plugin, its release file naming the package's commit and the version, and a `bin/crew` that runs its own plugin's `bin/crew`. It SHALL build nothing again, and SHALL fail evaluation, naming the version, for one that is not `x.y.z`.

#### Scenario: A version
- **WHEN** `crew.withVersion "0.78.0"` is evaluated where the flake's `self.rev` is `fcedc22e6df6380f1f640efac5f796416b1fb4c9`
- **THEN** its version is `0.78.0`, its `release` is that commit with the version `0.78.0`, its install writes them to `plugin/release.json`, and its `bin/crew` names its own `plugin/bin/crew`

#### Scenario: Not a version
- **WHEN** `crew.withVersion "0.78"` is evaluated
- **THEN** evaluation fails, naming `0.78`

### Requirement: crew's marketplace lists crew's plugin at the package's commit
crew's marketplace, `boomdrive-crew-claude-plugins`, SHALL list crew's plugin at the commit the package names as its `version`, and with no `version` where the package names no commit. Its build SHALL fail where the copied plugin's manifest names another, so Claude Code's own commands install each build of crew's plugin anew.

#### Scenario: A build from a commit
- **WHEN** the flake's outputs are evaluated with `self.rev` `fcedc22e6df6380f1f640efac5f796416b1fb4c9`
- **THEN** each system's marketplace lists `crew` at the version `fcedc22e6df6380f1f640efac5f796416b1fb4c9`

#### Scenario: A build from a tree with no commit
- **WHEN** the flake's outputs are evaluated with no `self.rev`
- **THEN** each system's marketplace lists `crew` with no `version`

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

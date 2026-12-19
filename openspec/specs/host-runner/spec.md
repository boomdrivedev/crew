# host-runner Specification

## Purpose
The runner's module that crew's host module, `boomdrive-crew`, carries since Boomdrive's set holds no runner (Boom: `a-host-that-runs-crew-takes-the-boomdrive-crew-flake`): its options at the paths Boomdrive v0.49.2 declared, its file, its service on each platform, its folders, and what it gives Flume, crew and the launcher, so a host keeps the settings it set.

## Requirements

### Requirement: The host module declares the runner's options where Boomdrive's module did
`boomdrive-crew` SHALL declare `services.boomdrive.accounts`, `settings`, `dataDir` and `cloneDirs` at the paths and types Boomdrive v0.49.2 declared, and SHALL declare no `package` and no `logFile`. A host that sets `services.boomdrive.package` or `logFile` SHALL fail evaluation, naming the option and saying that crew carries its requests itself.

#### Scenario: A runner host's settings
- **WHEN** a nix-darwin system imports `darwinModules.boomdrive-crew`, turns on `services.boomdrive`, and gives `services.boomdrive.accounts` with two accounts, a drive's `machine` and `stream`, and `settings` with `repository_root`, as a host gave them to Boomdrive v0.49.2's module
- **THEN** the system evaluates and no assertion fails

#### Scenario: The runner's package set by a host
- **WHEN** the same system gives `services.boomdrive.package`
- **THEN** evaluation fails, naming `services.boomdrive.package` and that crew carries its requests itself

#### Scenario: Boomdrive's module alone
- **WHEN** a nix-darwin system imports the module of the Boomdrive release the flake locks and not `boomdrive-crew`
- **THEN** it declares no `services.boomdrive.accounts`

### Requirement: Each drive of the host gives Flume its stream
With the set's switch on, each drive whose `machine` is this host or unset SHALL give Flume its stream, named for the drive unless given, with `agents`, `priority` and each label's `owed`, `operation` 1 and `planning` 2 unless given, and each of its repositories that stream. A drive of another machine SHALL give Flume nothing.

#### Scenario: A drive's stream by default
- **WHEN** a drive `home` of this host keeps `birch/tool` and gives no stream
- **THEN** Flume's settings hold the stream `home` with 4 agents, `operation` owed 1 and `planning` owed 2, and `birch/tool` runs in it

#### Scenario: A drive of another machine
- **WHEN** a drive names `host-b` as its machine on `host-a`
- **THEN** Flume's settings hold no stream and no repository of that drive

#### Scenario: One stream for two drives
- **WHEN** two drives of this host name the stream `shared`
- **THEN** evaluation fails, naming both drives

### Requirement: crew's drives get their machine and state from the accounts
Where `services.crew` is on, each drive of the accounts that crew's settings set up, under an account naming its `state_repository`, SHALL give crew's drive of that name its `machine`, the drive's or else `services.crew.host`, and its `state`, the account's state repository, with the set's switch on or off.

#### Scenario: Each drive's machine and state
- **WHEN** an account with state repository `alder/crew-state` holds the drive `birch`, with no machine, on `host-a`, and crew's settings set `birch` up
- **THEN** crew's teams file gives `birch` the `machine` `host-a` and the `state` `alder/crew-state`

#### Scenario: Given without the runner
- **WHEN** the same system turns `services.boomdrive` off
- **THEN** crew's teams file still gives `birch` that machine and state

#### Scenario: An account naming no state repository
- **WHEN** the account names no `state_repository`
- **THEN** crew's drive `birch` is given no machine or state by the accounts

### Requirement: crew's kept repositories are the runner's clones and views
With the set's switch and `services.crew` on, `services.crew.settings.repositories` SHALL name each repository the runner keeps with its clone as `dir` and its view as `checkout`, `<root>/<owner>/<name>` under `settings.repository_root`: `~/Code` unless given, `~/` under the user's home, an absolute root as written, and any other root SHALL fail evaluation.

#### Scenario: crew's kept repositories
- **WHEN** a nix-darwin system whose primary user is alice keeps `birch/tool` and gives no repository root
- **THEN** crew's teams file names `birch/tool` with `dir` `/Users/alice/.local/share/boomdrive/repositories/birch/tool` and `checkout` `/Users/alice/Code/birch/tool`

#### Scenario: The runner's own view rule
- **WHEN** a view is reckoned for each root of `nix/tests/files/runner/view-dirs.json`
- **THEN** each is the view that table gives

#### Scenario: A root the runner refuses
- **WHEN** `settings.repository_root` is `Code`
- **THEN** evaluation fails

### Requirement: The host module gives Flume crew's source
Where `services.crew` is on, `boomdrive-crew` SHALL give Flume crew's source, `services.flume.sources.crew`, with its kinds folder `~/.local/share/flume/kinds/crew` and its roles file `~/.local/state/crew/flume/roles.toml`, each a host's own value winning, and with crew off SHALL give none.

#### Scenario: crew's source with crew on
- **WHEN** a system turns `services.crew` on
- **THEN** `services.flume.sources.crew` names those two paths

#### Scenario: No source with crew off
- **WHEN** a system leaves `services.crew` off
- **THEN** `services.flume.sources` holds no `crew`

### Requirement: The launcher holds an entry for each drive of the host
With the set's switch on and a drive of this host, the launcher SHALL be the set's launcher with an entry for each such drive, by the drives' names in order, each opening its stream's session in Flume, the stream's own `session` where Flume's settings give one; a launcher the host gives SHALL win.

#### Scenario: Two drives
- **WHEN** a host's drives `alder` and `birch` are on this host
- **THEN** `services.boomdrive.launcher.package` has the entries `alder` and `birch`, in that order, each opening its stream's session

### Requirement: No module of crew's runs a runner
A system that imports `boomdrive-crew`, with the set's switch on or off, SHALL run no runner: no launchd agent or systemd unit `boomdrive`, no runner's file written or linked, no signing of a runner's copy, and no package of Boomdrive's runner in the profile. With the switch off, Flume SHALL be given no stream of the accounts' drives.

#### Scenario: Imported with the switch on
- **WHEN** a nix-darwin system and a NixOS system each import `boomdrive-crew` and turn on `services.boomdrive`
- **THEN** neither declares an agent or unit `boomdrive`, neither activation signs or links a runner's file, and no `environment.systemPackages` entry is Boomdrive's `packages.<system>.boomdrive`

#### Scenario: Imported with the switch off
- **WHEN** a nix-darwin system imports `boomdrive-crew` and gives `services.boomdrive.accounts` with the switch off
- **THEN** it declares no launchd agent `boomdrive`, and Flume's settings hold no stream of the accounts' drives

### Requirement: The accounts refuse what crew's modules cannot read
Where the set's switch is on, evaluation SHALL fail, naming the setting, for a repository that is no `<owner>/<name>`, one drive's name under two accounts, one repository in two drives, and, where an account names `crew` as its control plane, a drive crew's settings set up that no account names. A key of `settings` but `repository_root`, and a drive's `cloud_id`, SHALL each be named in a warning as read by nothing.

#### Scenario: A repository in two drives
- **WHEN** two drives keep `birch/tool`
- **THEN** evaluation fails, naming `birch/tool` and both drives

#### Scenario: A drive no account names
- **WHEN** `services.crew.settings.drives` names `cedar`, which no account of `services.boomdrive.accounts` names, under an account that names crew
- **THEN** evaluation fails, naming `cedar`

#### Scenario: A drive no account names, with no account naming crew
- **WHEN** `services.crew.settings.drives` names `cedar`, which no account names, and no account names a control plane
- **THEN** the system evaluates

#### Scenario: A key only the runner read
- **WHEN** a host gives `services.boomdrive.settings.forge`, a drive's `cloud_id` and an account's `control_plane`
- **THEN** the system evaluates, and its warnings name `services.boomdrive.settings.forge` and the drive's `cloud_id` as read by nothing, and none names `control_plane`

### Requirement: The clones' folders are where the runner left them
`services.boomdrive.dataDir` SHALL be read-only, the folder Boomdrive's runner kept its clones in, `.local/share/boomdrive` under the user's home; and `cloneDirs` read-only, each kept repository's clone, `<dataDir>/repositories/<owner>/<name>`, with the set's switch on or off.

#### Scenario: The data folder
- **WHEN** a nix-darwin system whose primary user is alice imports `boomdrive-crew`
- **THEN** `services.boomdrive.dataDir` is `/Users/alice/.local/share/boomdrive`

#### Scenario: The clone folders
- **WHEN** a nix-darwin system whose primary user is alice keeps `birch/tool` in a drive of this host
- **THEN** `services.boomdrive.cloneDirs."birch/tool"` is `/Users/alice/.local/share/boomdrive/repositories/birch/tool`

### Requirement: The activation removes crew's link of the runner's file
On both platforms, the activation SHALL remove `~/.config/boomdrive/config.toml` where it is a link into `/nix/store`, saying so, as the user who runs crew. It SHALL leave a file there, a link elsewhere and `config.toml.before-nix` as they are.

#### Scenario: crew's old link
- **WHEN** the step runs where `config.toml` links into `/nix/store`
- **THEN** the link is gone, and the step says it removed it

#### Scenario: A person's own file
- **WHEN** `config.toml` is a file, or links outside `/nix/store`
- **THEN** the step leaves it and says nothing

### Requirement: On NixOS the activation stops a runner unit still running
The NixOS activation SHALL, as the set's user alone, stop the user unit `boomdrive` where its main process runs, saying so, since NixOS stops no user unit a configuration no longer declares. Run as another user, or where no `boomdrive` runs, it SHALL do nothing.

#### Scenario: A runner still running
- **WHEN** the step runs as alice while `boomdrive.service` has a main process
- **THEN** it stops the unit and says so

#### Scenario: Another user's activation
- **WHEN** the step runs as another user than the one it names
- **THEN** it does nothing

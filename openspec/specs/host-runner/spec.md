# host-runner Specification

## Purpose
The runner's module that crew's host module, `boomdrive-crew`, carries since Boomdrive's set holds no runner (Boom: `a-host-that-runs-crew-takes-the-boomdrive-crew-flake`): its options at the paths Boomdrive v0.49.2 declared, its file, its service on each platform, its folders, and what it gives Flume, crew and the launcher, so a host keeps the settings it set.

## Requirements

### Requirement: The host module declares the runner's options where Boomdrive's module did
`boomdrive-crew` SHALL declare the runner's options at the paths, types and defaults Boomdrive v0.49.2 declared: `services.boomdrive.package`, `accounts`, `settings`, `dataDir` and `cloneDirs`, and on nix-darwin `logFile`. A host's settings of them that Boomdrive v0.49.2's module took SHALL evaluate unchanged.

#### Scenario: A runner host's settings
- **WHEN** a nix-darwin system imports `darwinModules.boomdrive-crew`, turns on `services.boomdrive`, and gives `services.boomdrive.accounts` with two accounts, a drive's `machine`, `stream` and `cloud_id`, and `settings` with `repository_root`, `fetch_interval`, `code_workspaces` and `forge`, as a host gave them to Boomdrive v0.49.2's module
- **THEN** the system evaluates and no assertion fails

#### Scenario: Boomdrive's module alone
- **WHEN** a nix-darwin system imports the module of the Boomdrive release the flake locks and not `boomdrive-crew`
- **THEN** it declares no `services.boomdrive.accounts`

### Requirement: The runner is Boomdrive's release's
`services.boomdrive.package` SHALL default to the runner that Boomdrive's flake input builds, `packages.<system>.boomdrive` of the Boomdrive release crew's flake takes, and a host's own package SHALL replace it.

#### Scenario: The runner's package
- **WHEN** a system of either platform imports `boomdrive-crew` and gives no `services.boomdrive.package`
- **THEN** `services.boomdrive.package` is Boomdrive's `packages.<system>.boomdrive` at the release the flake locks, and it is in the system profile where the set's switch is on

### Requirement: On nix-darwin the runner runs as the primary user's agent
With `services.boomdrive.enable` on, the nix-darwin module SHALL run the runner, `run --config <file>`, as the primary user's launchd agent `boomdrive`, at load and kept alive, with that user's `HOME` and the profiles' `PATH`, its output to `logFile`. Its line SHALL wait for the Nix store and run the signed copy where the copy's source is the package's runner, else the package's runner.

#### Scenario: The agent
- **WHEN** a nix-darwin system whose primary user is alice imports `boomdrive-crew` and turns on `services.boomdrive`
- **THEN** its launchd user agent `boomdrive` runs `/bin/sh -c` with a line that waits for `/nix/store`, runs `/Library/Application Support/Boomdrive/boomdrive` where `boomdrive.source` names the package's `bin/boomdrive` and that runner otherwise, each with `run --config` and the module's file, at load, kept alive, logging to `/Users/alice/Library/Logs/boomdrive.log`

### Requirement: On nix-darwin the activation signs the runner's copy
With the set's switch on, the nix-darwin activation SHALL sign the runner's program into `/Library/Application Support/Boomdrive` under the host's identity by Boomdrive's own signing step, the one that signs Flume's copy, so the runner's copy keeps its name, its source file and its grants.

#### Scenario: The signing step
- **WHEN** a nix-darwin system imports `boomdrive-crew` and turns on `services.boomdrive`
- **THEN** its activation runs Boomdrive's signing step with the System keychain, `/Library/Application Support/Boomdrive` and the package's `bin/boomdrive`, beside the step that signs Flume's

#### Scenario: No signing with the switch off
- **WHEN** the same system turns `services.boomdrive` off
- **THEN** its activation signs no runner

### Requirement: On NixOS the runner runs as the set's user's unit
With the set's switch on, the NixOS module SHALL run the runner, `run --config <file>`, as the systemd user unit `boomdrive`, wanted by the user's default target, conditioned on `services.boomdrive.user`, restarted whenever it ends, with the profiles' `PATH`.

#### Scenario: The unit
- **WHEN** a NixOS system whose set's user is alice imports `boomdrive-crew` and turns on `services.boomdrive`
- **THEN** its systemd user unit `boomdrive` runs the package's `bin/boomdrive` with `run --config` and the module's file, restarted always after 30 seconds, wanted by `default.target` and conditioned on the user `alice`

### Requirement: On NixOS the activation keeps the unit on its file and package
The NixOS activation SHALL, as the set's user alone, start the unit `boomdrive` where it is not running, restart it where it runs another command line than the module's, and leave it where it runs that line.

#### Scenario: Not running
- **WHEN** the keep step runs as alice for the unit's line while no `boomdrive` runs
- **THEN** it starts the unit

#### Scenario: A new file
- **WHEN** the unit runs with another file than the one the step is given
- **THEN** it restarts the unit

#### Scenario: Nothing changed
- **WHEN** the unit runs the line the step is given
- **THEN** it neither starts nor restarts the unit

#### Scenario: Another user's activation
- **WHEN** the keep step runs as another user than the one it names
- **THEN** it does nothing

### Requirement: The runner's file is rendered as Boomdrive's module rendered it
The module SHALL render the runner's file, TOML under the header line Boomdrive v0.49.2's module wrote, from `services.boomdrive.settings` and every account with its drives and each drive's repositories as `<owner>/<name>`, byte for byte as that module did for the same settings. It SHALL write no `inboxes`, which the set's own job ticks.

#### Scenario: Only accounts
- **WHEN** a host gives one account with no drive and no settings
- **THEN** the file holds, byte for byte, `nix/tests/files/runner/empty.toml`

#### Scenario: A host under crew
- **WHEN** a host gives an account under crew with one drive keeping two repositories, its state repository, crew's module on for this host, `repository_root`, `fetch_interval`, `code_workspaces` and `forge`
- **THEN** the file holds, byte for byte, `nix/tests/files/runner/crew.toml`

#### Scenario: A host under a hosted control plane
- **WHEN** a host gives two accounts under the hosted control plane and its table
- **THEN** the file holds, byte for byte, `nix/tests/files/runner/hosted.toml`

#### Scenario: A drive with its cloud id
- **WHEN** a host gives a drive with its `cloud_id` beside a drive with none
- **THEN** the file holds, byte for byte, `nix/tests/files/runner/cloud.toml`

#### Scenario: No inboxes
- **WHEN** millpond's module is on and names two drives to tick
- **THEN** the runner's file holds no `inboxes`

### Requirement: The activation links the runner's file
The activation SHALL link `~/.config/boomdrive/config.toml` to the module's file as the user who runs the runner: a link there is replaced, a file there that is no link is moved once to `config.toml.before-nix`, and the link is refused while that path is taken.

#### Scenario: An empty home
- **WHEN** the link step runs in a home with no `~/.config/boomdrive`
- **THEN** `config.toml` is a link to the file

#### Scenario: A person's own file
- **WHEN** `config.toml` is a file of the person's
- **THEN** it is moved to `config.toml.before-nix` and `config.toml` is a link to the file

#### Scenario: A file moved aside before
- **WHEN** `config.toml` is a file and `config.toml.before-nix` already stands
- **THEN** the step refuses, naming both, and moves nothing

#### Scenario: A link to another file
- **WHEN** `config.toml` links to another file
- **THEN** it links to the module's file

### Requirement: The runner's settings refuse what its file must not hold
Where the set's switch is on, evaluation SHALL fail, naming the setting, for a key in `settings` that names a token, key, secret or password; a forge key file in the Nix store; a repository that is no `<owner>/<name>`; one drive's name under two accounts; one repository in two drives; and a drive crew's settings set up that no account names.

#### Scenario: A token in the hosted table
- **WHEN** `services.boomdrive.settings.control_plane.hosted.token` is given
- **THEN** evaluation fails, naming `control_plane.hosted.token`

#### Scenario: A key file in the store
- **WHEN** `services.boomdrive.settings.forge.key_file` is a path under `/nix/store`
- **THEN** evaluation fails

#### Scenario: A repository in two drives
- **WHEN** two drives keep `birch/tool`
- **THEN** evaluation fails, naming `birch/tool` and both drives

#### Scenario: A drive no account names
- **WHEN** `services.crew.settings.drives` names `cedar`, which no account of `services.boomdrive.accounts` names, under an account that names crew
- **THEN** evaluation fails, naming `cedar`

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

### Requirement: The runner's crew table names this host's crew drives
Where an account names crew as its control plane and `services.crew` is on, the file SHALL hold `[control_plane.crew]` with `services.crew.host` and each drive of this host that crew's settings set up, under an account naming its state repository, with that repository; a table the host writes wins whole, and a table that would name no drive SHALL fail evaluation.

#### Scenario: A table written out wins
- **WHEN** the host writes `services.boomdrive.settings.control_plane.crew` itself
- **THEN** the file holds that table as written

#### Scenario: No crew drive on this host
- **WHEN** an account names crew and no drive of this host is set up in crew's settings
- **THEN** evaluation fails, naming the machines the drives name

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

### Requirement: The runner's folders are read as the runner reads them
`services.boomdrive.dataDir` SHALL be read-only, the runner's data folder from its job's `XDG_DATA_HOME`, absolute, joined with `boomdrive`, else the user's `~/.local/share/boomdrive`; and `cloneDirs` read-only, each kept repository's clone, `<dataDir>/repositories/<owner>/<name>`, with the set's switch on or off.

#### Scenario: The runner's own rule
- **WHEN** the data folder is reckoned for each home and `XDG_DATA_HOME` of `nix/tests/files/runner/data-dirs.json`
- **THEN** each is the folder that table gives

#### Scenario: The clone folders
- **WHEN** a nix-darwin system whose primary user is alice keeps `birch/tool` in a drive of this host
- **THEN** `services.boomdrive.cloneDirs."birch/tool"` is `/Users/alice/.local/share/boomdrive/repositories/birch/tool`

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

### Requirement: Nothing of the runner's runs while the set's switch is off
A system that imports `boomdrive-crew` with `services.boomdrive.enable` off SHALL run no runner: no launchd agent or systemd unit `boomdrive`, no runner's file written or linked, no runner in the profile and no stream of the runner's given to Flume.

#### Scenario: Imported with the switch off
- **WHEN** a nix-darwin system imports `boomdrive-crew` and gives `services.boomdrive.accounts` with the switch off
- **THEN** it declares no launchd agent `boomdrive`, its activation links no runner's file, and Flume's settings hold no stream of the accounts' drives

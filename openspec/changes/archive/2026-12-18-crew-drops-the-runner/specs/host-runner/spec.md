# Spec Delta

## RENAMED Requirements

- FROM: `### Requirement: Nothing of the runner's runs while the set's switch is off`
- TO: `### Requirement: No module of crew's runs a runner`

## MODIFIED Requirements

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

### Requirement: No module of crew's runs a runner
A system that imports `boomdrive-crew`, with the set's switch on or off, SHALL run no runner: no launchd agent or systemd unit `boomdrive`, no runner's file written or linked, no signing of a runner's copy, and no package of Boomdrive's runner in the profile. With the switch off, Flume SHALL be given no stream of the accounts' drives.

#### Scenario: Imported with the switch on
- **WHEN** a nix-darwin system and a NixOS system each import `boomdrive-crew` and turn on `services.boomdrive`
- **THEN** neither declares an agent or unit `boomdrive`, neither activation signs or links a runner's file, and no `environment.systemPackages` entry is Boomdrive's `packages.<system>.boomdrive`

#### Scenario: Imported with the switch off
- **WHEN** a nix-darwin system imports `boomdrive-crew` and gives `services.boomdrive.accounts` with the switch off
- **THEN** it declares no launchd agent `boomdrive`, and Flume's settings hold no stream of the accounts' drives

## ADDED Requirements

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

## REMOVED Requirements

### Requirement: The runner's settings refuse what its file must not hold
**Reason**: No runner's file is written to the Nix store, so no key of it needs keeping out; the checks crew's modules still need are "The accounts refuse what crew's modules cannot read".
**Migration**: A host drops each key a warning names as read by nothing.

### Requirement: The runner's folders are read as the runner reads them
**Reason**: No job of the runner's has an environment to read its data folder from.
**Migration**: None: the folders are where the runner left them ("The clones' folders are where the runner left them").

### Requirement: The runner is Boomdrive's release's
**Reason**: crew's flake installs no runner, so it declares no runner's package.
**Migration**: A host drops `services.boomdrive.package`; crew carries its requests itself (request-carry).

### Requirement: On nix-darwin the runner runs as the primary user's agent
**Reason**: crew's flake runs no runner.
**Migration**: None on a host: nix-darwin unloads the agent the system no longer declares, and crew's follower carries the drive's requests.

### Requirement: On nix-darwin the activation signs the runner's copy
**Reason**: crew's flake runs no runner, so it has no copy to sign.
**Migration**: None. The signed copy Boomdrive's step made stays on disk and is run by nothing.

### Requirement: On NixOS the runner runs as the set's user's unit
**Reason**: crew's flake runs no runner.
**Migration**: The activation stops a runner unit still running ("On NixOS the activation stops a runner unit still running").

### Requirement: On NixOS the activation keeps the unit on its file and package
**Reason**: No runner unit is declared to keep.
**Migration**: The `stop` step takes its place.

### Requirement: The runner's file is rendered as Boomdrive's module rendered it
**Reason**: No runner reads a file.
**Migration**: A host drops each key read by nothing, which a warning names.

### Requirement: The activation links the runner's file
**Reason**: No runner reads a file.
**Migration**: The activation removes crew's old link ("The activation removes crew's link of the runner's file").

### Requirement: The runner's crew table names this host's crew drives
**Reason**: The crew table was a key of the runner's file, which no runner reads.
**Migration**: None: crew's teams file names this host's drives, and crew's carry reads it.

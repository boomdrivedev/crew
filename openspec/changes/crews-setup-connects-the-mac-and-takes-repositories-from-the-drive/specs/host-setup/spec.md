# Spec Delta

## ADDED Requirements

### Requirement: Setup attaches the Mac as soon as flume is installed
Where the line it is set up from carries `flume host attach --cloud <address> <code>`, crew's setup skill SHALL run that attach, with `--json`, as soon as flume is installed and before the flake's first switch (`the-first-runs-machine-step-gives-the-agents-line-with-an-attach-code`). Where the cloud refuses the code, the setup SHALL ask the person for a new code, which the page's button takes, and SHALL attach again with it.

#### Scenario: The first run's line on a new Mac
- **WHEN** a person gives their coding agent the machine step's line on a Mac with no Nix
- **THEN** the agent installs the set, then runs `flume host attach --cloud <address> <code> --json` with the install's flume, before it starts the Mac's flake

#### Scenario: A code that lapsed
- **WHEN** the attach answers `refused` with the cloud's words that the code lapsed or was spent
- **THEN** the agent asks the person for a new code from the page's `New code` and attaches again with it, asking nothing else

#### Scenario: A host the attach refuses
- **WHEN** the attach refuses the host itself, or says the call did not reach the cloud
- **THEN** the agent stops and tells the person flume's words, and asks for no new code

#### Scenario: The quick start's line alone
- **WHEN** the line the person gives carries no attach command
- **THEN** the agent attaches nothing, and asks for the drive's repositories and name as the quick start does

### Requirement: An attached Mac's drive and blueprints repository come from its account
On a Mac it attached, the setup SHALL ask the person for no repository and no drive's name. It SHALL take the drive that the attach names, as its `cloud_id`, labelled by its name as the runner reads it, and its blueprints repository, the one repository the cloud registers to that drive. It SHALL write into the flake those two and no list of repositories (`crews-setup-takes-an-attached-macs-repositories-from-its-drive`).

#### Scenario: A new account's first run
- **WHEN** the attach names one drive, `Elm`, with the id `drv-a`, and the account's `host.toml` registers `alice/notes` to `drv-a`
- **THEN** the flake's `let` gives `drive` `elm`, `cloud_id` `drv-a`, `blueprints` `alice/notes` and `repositories` `null`, and the person was asked for none of them

#### Scenario: Repositories the cloud has not sent yet
- **WHEN** the account's `host.toml` gives `drv-a` no key in `registered_repositories`
- **THEN** the agent runs the install's `flume host` in the background until that file gives `drv-a` its repositories, for at most five minutes, and stops it before the switch

#### Scenario: A drive whose repository cannot be told
- **WHEN** `host.toml` registers no repository to `drv-a`, or registers more than one, or gives `drv-a` none within the five minutes
- **THEN** the agent stops, names the drive and what it read, and writes no blueprints repository it guessed

#### Scenario: An account of several drives
- **WHEN** the attach names the drives `Elm` and `Oak`
- **THEN** the agent asks the person which of the two this Mac runs, by their names, and takes that drive's id and repository

#### Scenario: A drive's name crew does not accept
- **WHEN** the attach names the drive `Elm Garden` with the id `7c9e6679-7425-40de-944b-e07fc1f90ae7`
- **THEN** the drive's label is `elm-garden`; and where the name reads as no name crew accepts, its label is `drive-7c9e6679`

### Requirement: The template names the drive's repositories or its cloud drive
The template's `let` SHALL give `repositories`, `cloud_id` and `blueprints`, and SHALL pass all three to `services.boomdrive-crew`, so that one edit of the `let` moves a Mac from one form to the other. As written, it SHALL give the example's repositories, with `cloud_id` and `blueprints` set to `null`.

#### Scenario: The template as written
- **WHEN** the template's `flake.nix` is evaluated with crew's flake as its `crew`
- **THEN** its system's `services.boomdrive-crew` gives `repositories` `alice/notes` and `alice/app`, `cloud_id` `null` and `blueprints` `null`, and its teams file is `nix/tests/files/developer.json` byte for byte

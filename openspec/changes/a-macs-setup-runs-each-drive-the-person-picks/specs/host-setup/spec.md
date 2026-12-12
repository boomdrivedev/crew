## ADDED Requirements

### Requirement: The setup asks which repository a drive's agents work in
For each drive picked whose cloud registers several repositories, the setup SHALL ask which one the drive's agents work in, as one choice among them in its message of choices. It SHALL propose the one named `blueprints` where one stands, else the first the cloud lists, and SHALL name no blueprints repository as a term the person must know. It SHALL write the one picked as the drive's `blueprints`.

#### Scenario: A drive whose repositories include one named blueprints
- **WHEN** the account's `host.toml` registers `acme/api`, `acme/blueprints` and `acme/site` to `drv-b`, the drive `Oak` the person picked
- **THEN** the message of choices asks which of the three Oak's agents work in, proposing `acme/blueprints`, in words that name no blueprints repository, and the flake's `drives.oak.blueprints` is the one the person picks

#### Scenario: A drive with no repository named blueprints
- **WHEN** the account's `host.toml` registers `acme/api` and `acme/site` to `drv-b`, in that order
- **THEN** the message of choices asks which of the two Oak's agents work in, proposing `acme/api`

#### Scenario: A drive of one repository
- **WHEN** the account's `host.toml` registers `alice/notes` alone to `drv-a`
- **THEN** the message of choices asks nothing of Elm's repositories, and the flake's `drives.elm.blueprints` is `alice/notes`

### Requirement: Setup starts each drive's agents
At its end, crew's setup skill SHALL make each drive's state, start its main level and open its console, drive by drive, and SHALL tell the person where each drive's console is: the herdr session named by the drive's label.

#### Scenario: A Mac of two drives
- **WHEN** the setup reaches its end on a Mac whose flake gives the drives `elm` and `oak`
- **THEN** the agent runs `crew state init`, `crew main up` and `crew console up` for `elm` and for `oak`, and tells the person that each drive's console is in the herdr session named `elm` and `oak`

### Requirement: The person adds or removes a drive through their agent
On a Mac the setup set up, crew's setup skill SHALL add or remove a drive the person asks for by an edit of the flake's `drives`, a commit and a switch it runs. It SHALL take a drive it adds as the setup takes one, asking its repository where the cloud registers several, and start its agents; and it SHALL take a drive's main level and console down before the switch that removes it.

#### Scenario: Adding a drive of the account
- **WHEN** the person asks their agent to add a drive on a Mac that runs `elm`, and the account's `host.toml` names `Elm` and `Oak`
- **THEN** the agent takes `Oak`, the one drive the Mac does not run, adds `oak` to the flake's `drives` with its `cloud_id` and its repository, commits, switches, and starts `oak`'s agents, leaving `elm` as it stands

#### Scenario: Removing a drive
- **WHEN** the person asks their agent to remove `oak` from a Mac that runs `elm` and `oak`
- **THEN** the agent runs `crew main down oak` and `crew console down oak`, removes `oak` from the flake's `drives`, commits and switches, leaving `elm` as it stands

#### Scenario: A flake of one drive
- **WHEN** the person asks their agent to add `oak` on a Mac whose flake gives the one drive `elm` as `drive` with its repositories beside it
- **THEN** the agent's commit moves `elm` into `drives` as it stands and adds `oak` beside it

## MODIFIED Requirements

### Requirement: An attached Mac's drive and blueprints repository come from its account
On a Mac it attached, the setup SHALL ask for no drive's name. Where the attach names one drive it SHALL take it; where several, it SHALL ask which this Mac runs, as one choice of one or more among their names. It SHALL take each drive picked as its `cloud_id`, labelled by its name as the runner reads it, and write into the flake each drive with its `cloud_id` and the repository its agents work in, and no list of repositories (`crews-setup-takes-an-attached-macs-repositories-from-its-drive`).

#### Scenario: A new account's first run
- **WHEN** the attach names one drive, `Elm`, with the id `drv-a`, and the account's `host.toml` registers `alice/notes` to `drv-a`
- **THEN** the flake's `let` gives `drives` with the one drive `elm`, its `cloud_id` `drv-a` and its `blueprints` `alice/notes`, and no `repositories`, and the person was asked for none of them

#### Scenario: Repositories the cloud has not sent yet
- **WHEN** the account's `host.toml` gives `drv-a` no key in `registered_repositories`
- **THEN** the agent runs the install's `flume host` in the background until that file gives `drv-a` its repositories, for at most five minutes, and stops it before the switch

#### Scenario: A drive whose repository cannot be told
- **WHEN** `host.toml` registers no repository to `drv-a`, or gives `drv-a` none within the five minutes
- **THEN** the agent stops, names the drive and what it read, and writes no repository it guessed

#### Scenario: An account of several drives
- **WHEN** the attach names the drives `Elm` and `Oak`
- **THEN** the agent asks the person which of the two this Mac runs, by their names, as one choice in which the person may pick both

#### Scenario: Both drives picked
- **WHEN** the person picks `Elm` and `Oak`, with the ids `drv-a` and `drv-b`
- **THEN** the flake's `drives` gives `elm` with the `cloud_id` `drv-a` and `oak` with the `cloud_id` `drv-b`, each with the repository its agents work in

#### Scenario: A drive's name crew does not accept
- **WHEN** the attach names the drive `Elm Garden` with the id `7c9e6679-7425-40de-944b-e07fc1f90ae7`
- **THEN** the drive's label is `elm-garden`; and where the name reads as no name crew accepts, its label is `drive-7c9e6679`

### Requirement: The template names the drive's repositories or its cloud drive
The template's `let` SHALL give `drives`, each drive by its label with its repositories in either form, and SHALL pass it to `services.boomdrive-crew`, so that one edit of the `let` adds, removes or changes a drive. As written, it SHALL give the one drive `elm` with the example's repositories.

#### Scenario: The template as written
- **WHEN** the template's `flake.nix` is evaluated with crew's flake as its `crew`
- **THEN** its system's `services.boomdrive-crew` gives `drives` with the one drive `elm`, whose `repositories` are `alice/notes` and `alice/app`, and no `drive`, and its teams file is `nix/tests/files/developer.json` byte for byte

### Requirement: The setup's choices are the person's own
crew's setup skill SHALL ask its choices in one message, each with its proposal, and SHALL ask there only for: on a Mac it did not attach, the drive's repositories and its name; on a Mac it attached, the repository each drive picked works in, where its cloud registers several; the state repository; and the host its review links open on. It SHALL ask for no name that only crew's own form needs.

#### Scenario: A Mac with no attach
- **WHEN** the setup reaches its choices on a Mac it did not attach
- **THEN** its one message asks for the drive's repositories, the drive's name, the state repository and the review links' host, each with a proposal, and for nothing else

#### Scenario: An attached Mac
- **WHEN** the setup reaches its choices on a Mac it attached
- **THEN** its one message asks for the state repository and the review links' host, and, for each drive picked whose cloud registers several repositories, which one its agents work in, each with a proposal, and for nothing else

### Requirement: Setup tells the person where the drive's code is
At its end, crew's setup skill SHALL tell the person, in one line, where the drives' code is: the runner's repository root as the Mac's flake evaluates it, each repository at `<owner>/<name>` under it. The line SHALL say that this code is the drives', which the runner keeps current, and that the person's own work stays in their own clones.

#### Scenario: A Mac set up from the template
- **WHEN** the setup ends on a Mac whose flake gives the drive `elm` and no repository root of its own
- **THEN** the agent tells the person, in one line, that the drive's code is in `~/Boomdrive`, each repository at `~/Boomdrive/<owner>/<name>`, kept current by the runner, and that their own work stays in their own clones

#### Scenario: A flake that gives its own repository root
- **WHEN** the setup ends on a Mac whose own flake gives `services.boomdrive.settings.repository_root` `/Users/alice/src/elm`
- **THEN** the line names the folder the flake's evaluation gives, `/Users/alice/src/elm`, written `~/src/elm` with the person's home as `~`, and not `~/Boomdrive`

# host-setup Specification

## Purpose
How a person's coding agent sets an Apple silicon Mac up to run a drive of crew's from one line, and keeps it (Boom: `the-quick-start-is-one-line-a-person-gives-their-agent`): crew's setup skill, which crew's plugin carries, and the host flake template the skill starts from, with what that template's system holds.

## Requirements

### Requirement: crew's plugin carries its setup skill
crew's plugin SHALL carry crew's setup skill once, at `skills/setting-up-crew/SKILL.md` under the plugin's folder, so crew's package, the plugin installed in each Claude Code home and the copy Boomdrive's site publishes from crew's tree are one file. No check SHALL read the skill's words or form.

#### Scenario: The package holds the skill
- **WHEN** each system's crew package is evaluated
- **THEN** the plugin folder its source holds has `skills/setting-up-crew/SKILL.md`, found by its path with no file read

### Requirement: The flake gives a Mac's host flake as a template
crew's flake SHALL give `templates.darwin`, an Apple silicon Mac's own flake for `nix flake init`, whose path is the folder of crew's tree that holds its one `flake.nix`, and whose description says it is a Mac's nix-darwin flake with crew's host module. The flake SHALL give no other template.

#### Scenario: The flake's templates
- **WHEN** crew's flake's outputs are evaluated
- **THEN** `templates` gives `darwin` and nothing else, its `path` the folder `nix/templates/darwin`, which holds `flake.nix`, and its `description` names nix-darwin and `boomdrive-crew`

### Requirement: The template's nix-darwin and nixpkgs are crew's
The template's flake SHALL take three inputs: `crew`, crew's flake on GitHub; `nix-darwin`, following crew's; and `nixpkgs`, following crew's, so the host's system is built from the nixpkgs whose paths the family's cache holds and its tools are run from the same lock.

#### Scenario: The template's inputs
- **WHEN** the template's `flake.nix` is imported as Nix
- **THEN** its inputs are `crew`, whose `url` is on `github:boomdrivedev/crew`, `nix-darwin`, which follows `crew/nix-darwin`, and `nixpkgs`, which follows `crew/nixpkgs`, and no other

### Requirement: The template's system runs the drive its choices name
The template SHALL give one nix-darwin system of `aarch64-darwin`, keyed by the host's name, that imports `darwinModules.boomdrive-crew`, names the primary user and their home, gives `services.crew.host`, and enables `services.boomdrive-crew` with every setting given. As written, its example choices SHALL be the made-up developer's, and its system SHALL evaluate.

#### Scenario: The template as written
- **WHEN** the template's outputs are evaluated with crew's flake as its `crew`
- **THEN** `darwinConfigurations` gives `host-a` alone, whose system evaluates with no assertion failing, its primary user `alice` at `/Users/alice`, its `services.crew.host` `host-a`, and crew's teams file is `nix/tests/files/developer.json` byte for byte

### Requirement: The template's host trusts the family's cache and reads flakes
The template's system SHALL set `nix.settings` so the host's Nix configuration, once nix-darwin writes it, keeps what Boomdrive's install wrote: `experimental-features` holding `nix-command` and `flakes`, and Boomdrive's flake's `nixConfig` substituters and keys as `extra-substituters` and `extra-trusted-public-keys`.

#### Scenario: The cache and flakes
- **WHEN** the template's system is evaluated
- **THEN** its `nix.settings.experimental-features` holds `nix-command` and `flakes`, and its `extra-substituters` and `extra-trusted-public-keys` are those of the `nixConfig` of the Boomdrive flake crew's lock holds

### Requirement: The template's host has git and GitHub's command line
The template's system SHALL install git and GitHub's command line, `gh`, from its nixpkgs, so the host keeps both once the install's profile copy of the set is taken out.

#### Scenario: The host's own tools
- **WHEN** the template's system is evaluated
- **THEN** its `environment.systemPackages` holds a package named `git` and one named `gh`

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
On a Mac it attached, the setup SHALL ask no drive's name, nor a repository where the cloud registers one to a drive. It SHALL take the one drive the attach names, or ask which of several this Mac runs, as one choice of one or more. It SHALL write each drive picked into the flake by its `cloud_id`, labelled by its name as the runner reads it, with its blueprints repository, one the cloud registers to it, and no repository list (`crews-setup-takes-an-attached-macs-repositories-from-its-drive`).

#### Scenario: A new account's first run
- **WHEN** the attach names one drive, `Elm`, with the id `drv-a`, and the account's `host.toml` registers `alice/notes` to `drv-a`
- **THEN** the flake's `let` gives `drives` with the one drive `elm`, its `cloud_id` `drv-a` and its `blueprints` `alice/notes`, and no `repositories`, and the person was asked for none of them

#### Scenario: Repositories the cloud has not sent yet
- **WHEN** the account's `host.toml` gives `drv-a` no key in `registered_repositories`
- **THEN** the agent runs the install's `flume host` in the background until that file gives `drv-a` its repositories, for at most five minutes, and stops it before the switch

#### Scenario: A drive whose repository cannot be told
- **WHEN** the account's `host.toml` still gives `drv-a` no key in `registered_repositories` after the five minutes
- **THEN** the agent stops, names the drive and what it read, and writes no blueprints repository it guessed

#### Scenario: An account of several drives
- **WHEN** the attach names the drives `Elm` and `Oak`
- **THEN** the agent asks the person which of the two this Mac runs, by their names, as one choice in which the person may pick both

#### Scenario: Both drives picked
- **WHEN** the person picks `Elm` and `Oak`, with the ids `drv-a` and `drv-b`
- **THEN** the flake's `drives` gives `elm` with the `cloud_id` `drv-a` and `oak` with the `cloud_id` `drv-b`, each with the repository its agents work in

#### Scenario: A picked drive with no repository
- **WHEN** the person picks `Elm` and `Oak`, and the account's `host.toml` registers `alice/notes` to `drv-a` and `[]` to `drv-b`
- **THEN** the agent offers the repositories the Boomdrive App reaches for `Oak` alone, and the flake's `drives.oak.blueprints` is the first of them the person picked and the cloud registered

#### Scenario: A drive's name crew does not accept
- **WHEN** the attach names the drive `Elm Garden` with the id `7c9e6679-7425-40de-944b-e07fc1f90ae7`
- **THEN** the drive's label is `elm-garden`; and where the name reads as no name crew accepts, its label is `drive-7c9e6679`

### Requirement: The template names the drive's repositories or its cloud drive
The template's `let` SHALL give `drives`, each drive by its label with its repositories in either form, and SHALL pass it to `services.boomdrive-crew`, so that one edit of the `let` adds, removes or changes a drive. As written, it SHALL give the one drive `elm` with the example's repositories.

#### Scenario: The template as written
- **WHEN** the template's `flake.nix` is evaluated with crew's flake as its `crew`
- **THEN** its system's `services.boomdrive-crew` gives `drives` with the one drive `elm`, whose `repositories` are `alice/notes` and `alice/app`, and no `drive`, and its teams file is `nix/tests/files/developer.json` byte for byte

### Requirement: Setup names darwin-rebuild by its full path
Every `darwin-rebuild` command that crew's setup skill runs or gives the person, and the switch that the template's opening comment gives, SHALL name `darwin-rebuild` by its full path, so that it runs as written in a shell opened before the Mac's first switch: `/run/current-system/sw/bin/darwin-rebuild` on a Mac that runs nix-darwin, and on a Mac that does not yet, nix-darwin's own from the flake's lock, run by `/nix/var/nix/profiles/default/bin/nix`.

#### Scenario: A later switch in a shell opened before the first
- **WHEN** the Mac has switched to its flake once, and the agent's shell or the person's terminal was opened before that switch, with no `/run/current-system/sw/bin` on its path
- **THEN** each later switch that the skill runs or gives the person names `/run/current-system/sw/bin/darwin-rebuild`, and runs as written with no change to that shell's path

#### Scenario: The first switch of a Mac with no nix-darwin
- **WHEN** the skill switches a Mac that runs no nix-darwin yet to the flake at `~/.config/nix-darwin`
- **THEN** it runs `nix-darwin#darwin-rebuild` from that flake's lock with `/nix/var/nix/profiles/default/bin/nix`, and names no `darwin-rebuild` that the path must find

#### Scenario: A Mac with its own nix-darwin flake
- **WHEN** the skill switches a Mac that runs nix-darwin from the person's own flake, its first switch with the family's cache among them
- **THEN** each switch names `/run/current-system/sw/bin/darwin-rebuild`

#### Scenario: Undoing a change by a rollback
- **WHEN** the person asks the skill to undo a change by rolling the Mac's system back
- **THEN** the skill runs `/run/current-system/sw/bin/darwin-rebuild --rollback` as root, with the password helper

#### Scenario: A line the person runs in their own terminal
- **WHEN** no dialog can show the password helper, and the skill gives the person a switch or a rollback to run in their own terminal with plain `sudo`
- **THEN** the line names `darwin-rebuild` by the same full path as the command the skill would run

#### Scenario: The template's comment
- **WHEN** a person reads the opening comment of the template's `flake.nix`
- **THEN** the switch it gives is `sudo /run/current-system/sw/bin/darwin-rebuild switch --flake ~/.config/nix-darwin#<host>`

### Requirement: The setup's choices are the person's own
crew's setup skill SHALL ask its choices in one message, each with its proposal, and SHALL ask there only for: on a Mac it did not attach, the drive's repositories and its name; on a Mac it attached, the repository each drive picked works in, where its cloud registers several and the person picked none of them in this setup; the state repository; and the host its review links open on. It SHALL ask for no name that only crew's own form needs.

#### Scenario: A Mac with no attach
- **WHEN** the setup reaches its choices on a Mac it did not attach
- **THEN** its one message asks for the drive's repositories, the drive's name, the state repository and the review links' host, each with a proposal, and for nothing else

#### Scenario: An attached Mac
- **WHEN** the setup reaches its choices on a Mac it attached
- **THEN** its one message asks for the state repository and the review links' host, and, for each drive picked whose cloud registers several repositories and of which the person picked none in this setup, which one its agents work in, each with a proposal, and for nothing else

### Requirement: The setup names the Claude sign-in itself
The setup SHALL ask the person for no name of the Claude sign-in the drive's roles run under. It SHALL name that sign-in the person's GitHub login in lower case, write that name for every role in the flake's `accounts`, and tell the person the name in its message of choices.

#### Scenario: A GitHub login with capitals
- **WHEN** the person's GitHub login is `Alice-W`
- **THEN** every role in the flake's `accounts` is `alice-w`, and the message of choices tells the person that crew names their Claude sign-in `alice-w`, asking them for no account's name

### Requirement: The setup gives the Mac a name crew accepts and says why
Where `hostname -s` gives a name crew does not accept, the setup SHALL ask for no Mac's name. It SHALL read the name as a drive's label is read, in lower case with each space and `_` read as `-`, set that as the flake's host and the Mac's host names, and tell the person in its message of choices that crew finds the Mac by that name and takes only lower-case letters, digits and hyphens, with the old name and the new.

#### Scenario: A Mac named with capitals
- **WHEN** `hostname -s` gives `Alices-MacBook-Pro`
- **THEN** the flake's `host` is `alices-macbook-pro`, the flake sets `networking.hostName` and `networking.localHostName` to it, and the message of choices names `Alices-MacBook-Pro` and `alices-macbook-pro` and says why, asking the person for no name

#### Scenario: A Mac whose name crew accepts
- **WHEN** `hostname -s` gives `alices-mbp`
- **THEN** the flake's `host` is `alices-mbp`, the flake sets no host name of the Mac's, and the message of choices says nothing of the Mac's name

#### Scenario: A Mac with its own flake
- **WHEN** the Mac runs its own nix-darwin flake and `hostname -s` gives `Alices-MacBook-Pro`
- **THEN** that flake's `services.crew.host`, `networking.hostName` and `networking.localHostName` are `alices-macbook-pro`, a host name it already set changed in place, and the person is told why with both names

#### Scenario: A name that reads as none
- **WHEN** `hostname -s` gives `Mac+1`, which read so is still no name crew accepts
- **THEN** the setup stops before it edits the flake, names `Mac+1` and says it reads as no name crew accepts, and writes no name it guessed

### Requirement: Setup runs each switch of the Mac's flake itself
crew's setup skill SHALL run each switch of the Mac's flake itself, the person typing their password only in macOS's own dialog. It SHALL hand a switch to the person only where they alone can run it: where no dialog can reach them, or where macOS refuses to let the app the agent runs in update the Mac's apps.

#### Scenario: A switch on the Mac at hand
- **WHEN** the agent switches the Mac's flake in a session on the Mac itself, and its password helper shows macOS's dialog
- **THEN** the agent runs the switch, asks the person only to type their password in the dialog, and asks them to run nothing

### Requirement: Setup gives sluice the Mac's signing key through the flake
On a Mac it set up, crew's setup skill SHALL give sluice the Mac's signing key through the Mac's flake: the key made as sluice's peers guide makes it, `services.sluice.settings.signing` set in the flake, a commit, and a switch the agent runs itself. It SHALL write no sluice file by hand.

#### Scenario: A repository's policy is to count this Mac's runs
- **WHEN** a drive's repository's sluice policy is to count this Mac's runs as the signer `sessions`, and the Mac has no sluice signing key
- **THEN** the agent makes `~/.config/sluice/signing` as sluice's peers guide says, sets `services.sluice.settings.signing` to the signer `sessions` and the key `~/.config/sluice/signing` in the flake, commits, runs the switch itself, and gives the key's allowed-signers line for the repository's policy

#### Scenario: The Mac already has its key
- **WHEN** `~/.config/sluice/signing` stands and the flake already sets `services.sluice.settings.signing` to it
- **THEN** the agent makes no key, changes nothing in the flake and runs no switch

### Requirement: A switch only the person can run is handed over plainly
Where only the person can run a switch, crew's setup skill SHALL say plainly that the step is theirs and why, and give the one command whole, with the host filled in, ready to paste into a terminal on the Mac. Once the person says it ended, it SHALL read the switch's outcome as it would after its own run.

#### Scenario: Over ssh
- **WHEN** the agent would switch the flake of the Mac `host-a`, which has switched before, and `SSH_CONNECTION` is set
- **THEN** the agent says the step is the person's, since macOS's password dialog cannot reach them over ssh, and gives `sudo /run/current-system/sw/bin/darwin-rebuild switch --flake ~/.config/nix-darwin#host-a` whole, to run in a terminal on the Mac

#### Scenario: The password helper fails at once
- **WHEN** the password helper fails at once, before any dialog shows
- **THEN** the agent says the step is the person's, since no password dialog can show from its session, and gives the switch's one command whole, as over ssh

#### Scenario: macOS will not let the agent's app update apps
- **WHEN** a switch the agent runs ends with nix-darwin's words `permission denied when trying to update apps`
- **THEN** the agent says the step is the person's, since macOS will not let the app it runs in update the Mac's apps, gives the switch's one command whole to run in Terminal, and says to allow Terminal to manage apps where macOS asks, then run the line again

#### Scenario: The person says the switch ended
- **WHEN** the person says the switch they ran has ended
- **THEN** the agent reads whether the system's generation moved and whether what the switch was to change now holds, such as sluice's host file holding the Mac's `[signing]`, and says what it read

### Requirement: The template's system takes sluice's signing key
The template's system SHALL take sluice's signing settings, `services.sluice.settings.signing` with a signer and a key under `~/`, beside crew's own settings, and render them into sluice's host file, so the setup's one edit of the flake gives sluice the Mac's key.

#### Scenario: The template with sluice's signing key
- **WHEN** the template's system is evaluated with crew's flake as its `crew`, its system module also setting `services.sluice.settings.signing` to the signer `sessions` and the key `~/.config/sluice/signing`
- **THEN** it evaluates with no assertion failing, sluice's host file holds a `[signing]` table with that signer and key, and crew's teams file is `nix/tests/files/developer.json` byte for byte

### Requirement: Setup tells the person where the drive's code is
At its end, crew's setup skill SHALL tell the person, in one line, where the drives' code is: the runner's repository root as the Mac's flake evaluates it, each repository at `<owner>/<name>` under it. The line SHALL say that this code is the drives', which the runner keeps current, and that the person's own work stays in their own clones.

#### Scenario: A Mac set up from the template
- **WHEN** the setup ends on a Mac whose flake gives the drive `elm` and no repository root of its own
- **THEN** the agent tells the person, in one line, that the drive's code is in `~/Boomdrive`, each repository at `~/Boomdrive/<owner>/<name>`, kept current by the runner, and that their own work stays in their own clones

#### Scenario: A flake that gives its own repository root
- **WHEN** the setup ends on a Mac whose own flake gives `services.boomdrive.settings.repository_root` `/Users/alice/src/elm`
- **THEN** the line names the folder the flake's evaluation gives, `/Users/alice/src/elm`, written `~/src/elm` with the person's home as `~`, and not `~/Boomdrive`

### Requirement: The setup offers what the Boomdrive App reaches for a drive with no repository
Where the account's `host.toml` registers no repository to an attached Mac's drive, the setup SHALL read, through the cloud's MCP server as the person, every repository that the Boomdrive App reaches for that drive, by the server's `pick`, and SHALL offer them to the person by name in one message, saying that the first they pick is where the drive's main level works. It SHALL read them with none of the person's own GitHub tools.

#### Scenario: A drive with no repository
- **WHEN** the account's `host.toml` registers `[]` to `drv-a`, and `pick` for `drv-a` gives the installation of `alice` with `alice/notes` and `alice/app`
- **THEN** the agent offers `alice/notes` and `alice/app` by name in one message, saying that the first the person picks is where the drive's main level works, and it has run no `gh` and sent GitHub no request of its own

#### Scenario: An installation of several pages
- **WHEN** `pick` for `drv-a` gives the installation `gh-inst-101` with the total 120
- **THEN** the agent calls `pick` for `drv-a` with `gh-inst-101` and the pages 2 and 3, and offers all 120 repositories by name

#### Scenario: No repository the App reaches
- **WHEN** `pick` answers that the Account holds no installation of the GitHub app, or gives installations that reach no repository
- **THEN** the agent gives the person the account's Repositories page, `<address>/a/<account>/repositories`, to install the Boomdrive App where their repositories are, and calls `pick` again once they say it is done

### Requirement: The setup reaches the cloud's MCP server through the person's own agent
The setup SHALL reach the cloud's MCP server, at the cloud's address with `/mcp`, through the coding agent that runs it, as the person's MCP client: it SHALL add the server where the agent names none at that address, and have the person sign in to it, choosing the account the Mac is attached to. Where the session cannot call the server it added, the setup SHALL ask the person to restart the session, keeping its conversation.

#### Scenario: Claude Code with no server of the cloud's
- **WHEN** the agent is Claude Code, the account's `cloud_origin` is `https://app.boomdrive.dev`, and `claude mcp list` names no server at `https://app.boomdrive.dev/mcp`
- **THEN** the agent runs `claude mcp add --transport http --scope user boomdrive-cloud https://app.boomdrive.dev/mcp`, then `claude mcp login boomdrive-cloud`, and asks the person only to sign in in their browser, choosing the account the Mac is attached to

#### Scenario: A server the agent names already
- **WHEN** `claude mcp list` names a server at `https://app.boomdrive.dev/mcp`, signed in
- **THEN** the agent adds no server, asks for no sign-in, and calls that server's `pick`

#### Scenario: A session that has not loaded the server
- **WHEN** the agent has added the server and the person has signed in, and the session has no tool of that server
- **THEN** the agent asks the person to quit Claude Code and run `claude --continue` in the same folder, and in the session that continues it calls `pick`, with `flume host` running again in the background

#### Scenario: A sign-in to another account
- **WHEN** `pick` for `drv-a` answers that no such drive is found
- **THEN** the agent asks the person to sign in to the server again, choosing the account the Mac is attached to, and calls `pick` again

### Requirement: The setup adds the repositories the person picks through the cloud's add
The setup SHALL add each repository the person picks to the drive by the cloud's `add`, by the repository's and its installation's ids as `pick` gave them, in the order picked, the person confirming each in their agent's own form. Where `add` answers the page's link instead, the setup SHALL give the person that link to add them there. It SHALL then read `host.toml` until it registers each added repository, for at most five minutes.

#### Scenario: The person picks two
- **WHEN** the person picks `alice/app`, then `alice/notes`, which `pick` gave as `gh-repo-8` and `gh-repo-7` under `gh-inst-101`
- **THEN** the agent calls `add` for `drv-a` with `gh-repo-8`, then with `gh-repo-7`, each under `gh-inst-101`, the person confirms each in their agent's form, and once `host.toml` registers both to `drv-a`, the flake's `blueprints` is `alice/app`

#### Scenario: A form the person declines
- **WHEN** the person picks `alice/app`, then `alice/notes`, declines `add`'s form for `alice/app` and confirms the one for `alice/notes`
- **THEN** `alice/app` is not added, and the flake's `blueprints` is `alice/notes`

#### Scenario: Nothing added
- **WHEN** the person declines `add`'s form for every repository they picked
- **THEN** the agent stops, names the drive and says that no repository was added to it, and writes no blueprints repository

#### Scenario: An agent that shows no form
- **WHEN** `add` answers the link to the account's Repositories page, saying that nothing is added from the agent
- **THEN** the agent gives the person that link with the repositories they picked, in their order, and once the person says they are added, reads `host.toml` for them

#### Scenario: A repository the drive has already
- **WHEN** `add` answers that the drive has `alice/app` already
- **THEN** the agent counts `alice/app` as added and goes on

#### Scenario: A repository the cloud does not send in time
- **WHEN** `host.toml` does not register an added repository to `drv-a` within five minutes of its add
- **THEN** the agent stops, names the drive and that repository, and writes no blueprints repository

### Requirement: The person names the blueprints repository among several
Where the account's `host.toml` registers several repositories to a drive an attached Mac runs, the setup SHALL take as its blueprints repository the first of them the person picked in this setup. Otherwise it SHALL ask, in its message of choices, which one the drive's agents work in, as one choice among their names, proposing the one named `blueprints` where one stands, else the first the cloud lists, in words that name no blueprints repository, and SHALL take no repository it guessed.

#### Scenario: A Mac set up again
- **WHEN** `host.toml` registers `alice/app` and `alice/notes` to `drv-a`, and the person picked neither in this setup
- **THEN** the message of choices asks which of `alice/app` and `alice/notes` Elm's agents work in, by those names, proposing `alice/app`, and the flake's `drives.elm.blueprints` is the one they name

#### Scenario: A drive whose repositories include one named blueprints
- **WHEN** the account's `host.toml` registers `acme/api`, `acme/blueprints` and `acme/site` to `drv-b`, the drive `Oak` the person picked, and the person picked none of them in this setup
- **THEN** the message of choices asks which of the three Oak's agents work in, proposing `acme/blueprints`, in words that name no blueprints repository, and the flake's `drives.oak.blueprints` is the one the person picks

#### Scenario: A drive with no repository named blueprints
- **WHEN** the account's `host.toml` registers `acme/api` and `acme/site` to `drv-b`, in that order, and the person picked neither in this setup
- **THEN** the message of choices asks which of the two Oak's agents work in, proposing `acme/api`

#### Scenario: Repositories the person picked in this setup
- **WHEN** `drv-b` had no repository, and the person picked `acme/site`, then `acme/api`, which the cloud added and `host.toml` now registers to `drv-b`
- **THEN** the message of choices asks nothing of Oak's repositories, and the flake's `drives.oak.blueprints` is `acme/site`

#### Scenario: A drive of one repository
- **WHEN** the account's `host.toml` registers `alice/notes` alone to `drv-a`
- **THEN** the message of choices asks nothing of Elm's repositories, and the flake's `drives.elm.blueprints` is `alice/notes`

### Requirement: Setup starts each drive's agents
At its end, crew's setup skill SHALL make each drive's state, start its main level and open its console, drive by drive, and SHALL tell the person where each drive's console is: the herdr session named by the drive's label.

#### Scenario: A Mac of two drives
- **WHEN** the setup reaches its end on a Mac whose flake gives the drives `elm` and `oak`
- **THEN** the agent runs `crew state init`, `crew main up` and `crew console up` for `elm` and for `oak`, and tells the person that each drive's console is in the herdr session named `elm` and `oak`

### Requirement: The person adds or removes a drive through their agent
On a Mac the setup set up, crew's setup skill SHALL add or remove a drive the person asks for by an edit of the flake's `drives`, a commit and a switch it runs. It SHALL take a drive it adds as the setup takes one, giving it its repository as the setup gives a picked drive's, and start its agents; and it SHALL take a drive's main level and console down before the switch that removes it.

#### Scenario: Adding a drive of the account
- **WHEN** the person asks their agent to add a drive on a Mac that runs `elm`, and the account's `host.toml` names `Elm` and `Oak`
- **THEN** the agent takes `Oak`, the one drive the Mac does not run, adds `oak` to the flake's `drives` with its `cloud_id` and its repository, commits, switches, and starts `oak`'s agents, leaving `elm` as it stands

#### Scenario: Removing a drive
- **WHEN** the person asks their agent to remove `oak` from a Mac that runs `elm` and `oak`
- **THEN** the agent runs `crew main down oak` and `crew console down oak`, removes `oak` from the flake's `drives`, commits and switches, leaving `elm` as it stands

#### Scenario: A flake of one drive
- **WHEN** the person asks their agent to add `oak` on a Mac whose flake gives the one drive `elm` as `drive` with its repositories beside it
- **THEN** the agent's commit moves `elm` into `drives` as it stands and adds `oak` beside it

### Requirement: Setup pins crew at crew's stable
crew's setup skill SHALL start a Mac's flake from crew's template at the tag of GitHub's latest release of crew, which follows crew's stable. It SHALL take a later release of crew only at the tag of GitHub's latest release, and never at main, a branch, or a tag that GitHub's latest release is not.

#### Scenario: A new Mac
- **WHEN** GitHub's latest release of crew is `v0.71.0`, and crew's tags also hold `v0.72.0`, a version that only crew's beta has held
- **THEN** the skill starts the Mac's flake from `github:boomdrivedev/crew/v0.71.0#darwin`, and the flake's crew input names `v0.71.0`

#### Scenario: Taking a new release
- **WHEN** the person asks the skill to take a new release of crew, the Mac runs `v0.71.0`, GitHub's latest release is `v0.73.0`, and crew's tags hold `v0.74.0` too
- **THEN** the skill sets the crew input's tag to `v0.73.0`, updates the input, commits and switches

#### Scenario: Already on crew's stable
- **WHEN** the person asks the skill to take a new release of crew, and GitHub's latest release is the release the Mac runs
- **THEN** the skill says the Mac runs crew's stable, and changes nothing

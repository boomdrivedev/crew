## MODIFIED Requirements

### Requirement: An attached Mac's drive and blueprints repository come from its account
On a Mac it attached, the setup SHALL ask the person for no drive's name, and for no repository where the cloud registers one to the drive. It SHALL take the drive that the attach names, as its `cloud_id`, labelled by its name as the runner reads it, and its blueprints repository from the repositories the cloud registers to that drive. It SHALL write into the flake those two and no list of repositories (`crews-setup-takes-an-attached-macs-repositories-from-its-drive`).

#### Scenario: A new account's first run
- **WHEN** the attach names one drive, `Elm`, with the id `drv-a`, and the account's `host.toml` registers `alice/notes` to `drv-a`
- **THEN** the flake's `let` gives `drive` `elm`, `cloud_id` `drv-a`, `blueprints` `alice/notes` and `repositories` `null`, and the person was asked for none of them

#### Scenario: Repositories the cloud has not sent yet
- **WHEN** the account's `host.toml` gives `drv-a` no key in `registered_repositories`
- **THEN** the agent runs the install's `flume host` in the background until that file gives `drv-a` its repositories, for at most five minutes, and stops it before the switch

#### Scenario: A drive whose repository cannot be told
- **WHEN** the account's `host.toml` still gives `drv-a` no key in `registered_repositories` after the five minutes
- **THEN** the agent stops, names the drive and what it read, and writes no blueprints repository it guessed

#### Scenario: An account of several drives
- **WHEN** the attach names the drives `Elm` and `Oak`
- **THEN** the agent asks the person which of the two this Mac runs, by their names, and takes that drive's id and repository

#### Scenario: A drive's name crew does not accept
- **WHEN** the attach names the drive `Elm Garden` with the id `7c9e6679-7425-40de-944b-e07fc1f90ae7`
- **THEN** the drive's label is `elm-garden`; and where the name reads as no name crew accepts, its label is `drive-7c9e6679`

## ADDED Requirements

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
Where the account's `host.toml` registers several repositories to an attached Mac's drive, the setup SHALL take as its blueprints repository the first of them that the person picked in this setup, and otherwise SHALL ask the person which one the drive's main level works in, as a choice among their names, taking no repository it guessed.

#### Scenario: A Mac set up again
- **WHEN** `host.toml` registers `alice/app` and `alice/notes` to `drv-a`, and the person picked neither in this setup
- **THEN** the agent asks the person which of `alice/app` and `alice/notes` the drive's main level works in, by those names, and the flake's `blueprints` is the one they name

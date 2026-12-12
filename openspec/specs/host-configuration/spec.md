# host-configuration Specification

## Purpose
What crew takes from the host it runs on: its values, the link host and the deployers, from its teams file, and its own steps from Flume's host instructions, so crew's code and briefs say the same on every host and name no fleet.

## Requirements

### Requirement: The teams file may name this host's link host
The teams file MAY give `link_host`, the name review links open on: `localhost` or a host name, such as the host's Tailscale name. crew SHALL read it before anything is used and refuse any other value, naming the file and its writer. A file with no `link_host` names none, and crew SHALL read it as before.

#### Scenario: A Tailscale name
- **WHEN** the teams file gives `link_host` `pats-mac.tail1234.ts.net`
- **THEN** crew loads it with that link host

#### Scenario: A URL
- **WHEN** the teams file gives `link_host` `https://pats-mac.tail1234.ts.net`
- **THEN** every crew command refuses, naming the teams file, `link_host` and the file's writer

#### Scenario: None named
- **WHEN** the teams file gives no `link_host`
- **THEN** crew loads it with no link host

### Requirement: The teams file may name the kits whose deployer offers deploys here
The teams file MAY give `deployers`, a list of repositories, each `owner/name`, whose deployer offers their deploys on this host. crew SHALL refuse a value that is no list or an entry that is no `owner/name`, naming the file and its writer. A file with no `deployers` names none.

#### Scenario: One kit's deployer
- **WHEN** the teams file gives `deployers` `["pat/site"]`
- **THEN** crew loads it with `pat/site` the one kit whose deploys are offered

#### Scenario: A kit not named by its address
- **WHEN** the teams file gives `deployers` `["site"]`
- **THEN** every crew command refuses, naming the teams file, `deployers` and the file's writer

### Requirement: A standing role's agent gets the host's Flume instructions for its kind
crew SHALL give a standing role's agent, after its brief, the instructions the host's Flume configuration gives the role's kind, `crew-<role>`: its kind's, else its drive's stream's, else every agent's, as `flume status --json` gives them. Where none is given, the agent SHALL get its brief alone. A session's return SHALL give the same again.

#### Scenario: The kind's instructions
- **WHEN** the host's Flume configuration gives `kinds.crew-planner.agents.instructions` and `agents.instructions`, and crew starts the planner of drive `pat`
- **THEN** the planner's claude is given its brief and, after it, the kind's instructions alone

#### Scenario: Every agent's instructions
- **WHEN** the host's Flume configuration gives `agents.instructions` alone, and crew starts the operator of drive `pat`
- **THEN** the operator's claude is given its brief and, after it, those instructions

#### Scenario: None given
- **WHEN** the host's Flume configuration gives no instructions, and crew starts the design agent
- **THEN** its claude is given its brief alone

### Requirement: A standing role is not started where Flume's configuration cannot be read
Where `flume status --json` does not answer within 60 seconds, or refuses, as while flume host restarts, crew SHALL start no standing role's agent until it answers. The start SHALL ask again on a bounded backoff, saying Flume's words, and SHALL start the agent once Flume answers; its starter SHALL give it its name then. Where the answer gives no configuration values, crew SHALL refuse the start. A change of the host's instructions SHALL not by itself make a standing agent due a restart.

#### Scenario: Flume does not answer
- **WHEN** `flume status --json` refuses twice, flume host answering on no socket, and then answers, and `crew-role` starts the planner of drive `pat`
- **THEN** no claude is started while Flume refuses, each refusal is said with Flume's words and when crew asks again, and the planner's claude is started once Flume answers, with the host's instructions after its brief

#### Scenario: A restart for an update while flume host restarts
- **WHEN** an update made `pat`'s operator due, and at its restart `flume status --json` refuses twice and then answers
- **THEN** the operator comes up resumed, with its name, and is told of its restart, with no hand

#### Scenario: The backoff
- **WHEN** Flume has given no answer to a role's start n times
- **THEN** the start waits before it asks again between half and all of a step that is two seconds at the first try, doubles at each try and is never more than thirty seconds, and never asks with no pause

#### Scenario: The start still runs after a minute
- **WHEN** a role's agent is not up a minute after its start typed `crew-role` into its pane, and `crew-role` still runs there
- **THEN** the start looks for the agent for another minute, again while `crew-role` runs, and for one minute after it no longer runs, and gives the agent its name once it is up

#### Scenario: An answer with no values
- **WHEN** `flume status --json` answers with no `status.host.configuration.values`, and crew starts the planner of drive `pat`
- **THEN** the start is refused, naming what is missing, and no claude is started

#### Scenario: Instructions changed
- **WHEN** the host's instructions for `crew-planner` change while its standing planner runs on the same crew
- **THEN** the planner is not read as due a restart; it gets them at its next start

### Requirement: No brief carries a fleet's checkout
crew SHALL build every brief with no token naming a fleet's checkout, folder or fetch, and no token naming the drives that keep one. Every brief SHALL still print with every token filled.

#### Scenario: The operator's brief on a box
- **WHEN** the operator's brief is built for a drive whose main level runs on a box that keeps no fleet repository
- **THEN** it prints with every token filled, and the builder's tokens hold none naming a fleet's checkout, folder or fetch

### Requirement: crew's code names no fleet and no tool it does not run
crew's command, plugin code, flake and module SHALL hold neither `swancloud` nor `devurl` nor `plannotator`, in any case. The check SHALL read crew's flake and module, `flake.nix`, `nix/modules/` and `nix/packages/`, as one case, and crew's command and plugin as another, skipping no file of either and allowing no use of the words. Markdown files and crew's tests are outside this.

#### Scenario: The check finds the words
- **WHEN** a scratch file holds `Swancloud's timer` on one line and `devurl` on another, beside a Markdown file holding `plannotator`
- **THEN** the check names both lines of the scratch file and not the Markdown file

#### Scenario: crew's own code
- **WHEN** the check reads crew's flake and module, `flake.nix`, `nix/modules/` and `nix/packages/`, and then crew's command and plugin, `plugin/` but crew's mod's own cases under `plugin/tests/`
- **THEN** each of the two cases reads at least one file and names no line

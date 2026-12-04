# Spec Delta

## MODIFIED Requirements

### Requirement: The operator's brief says who changes the drives on its host
The operator's brief SHALL say that where its host's `~/.config/crew/teams.json` is a file and not a link into the Nix store, as Boomdrive's setup leaves a person's Mac, a drive is added or changed through Boomdrive's setup on the user's word, which gives crew the drive's entry with `crew drive set`, and that the operator edits no teams file by hand; it SHALL name no drive's removal there. For a teams file that is such a link, the steps SHALL be the host's own instructions.

#### Scenario: The operator's brief
- **WHEN** a drive's operator brief is built on a host whose Flume configuration gives `kinds.crew-operator.agents.instructions` saying how the host's flake is changed
- **THEN** its *Changing the drives* says a drive on a host whose teams file is no link into the Nix store is added or changed through Boomdrive's setup, which writes crew's entry with `crew drive set`, never by a hand edit, and the operator's agent is given those instructions after its brief, with no token naming a fleet's checkout

#### Scenario: No removal through setup
- **WHEN** a drive's operator brief is built
- **THEN** its *Changing the drives* names no drive removed through Boomdrive's setup

### Requirement: The operator agent opens what is running
On request, the operator agent SHALL list the running dev servers with `crew sites` and open the one the user picks in terminal-browser beside its pane. On a host that is no Mac, it SHALL say it cannot open the page there and give the user the URL `crew sites` shows.

#### Scenario: On a Mac
- **WHEN** the user asks the operator agent on a Mac to show a place running there
- **THEN** its brief tells it to open the URL `crew sites` shows in terminal-browser beside the agent's pane

#### Scenario: On the box
- **WHEN** the user asks the operator agent on a box to show the same place
- **THEN** its brief tells it to say the box opens no page and give the user the URL `crew sites` shows, naming no fleet's domain

## REMOVED Requirements

### Requirement: An operator on a box sends a teams change to a drive on a Mac
**Reason**: crew names no fleet's checkout or the drives that keep one (record 0071, `code.12`).
**Migration**: A host whose teams file is changed from another host says so in its Flume instructions for `crew-operator`, which the operator gets after its brief.

## ADDED Requirements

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

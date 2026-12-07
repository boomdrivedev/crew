# Spec Delta

## ADDED Requirements

### Requirement: The notes name each step a host takes by hand
After git-cliff's groups, `release.sh notes` SHALL print `### Moving a host`: one line for each `Host-move` footer of a commit of the release, whatever the case of the footer's name, in the commits' order, each giving the footer's words and a link to its commit. Where no commit of the release has the footer, the section SHALL hold one line saying a host takes no step by hand.

#### Scenario: Two steps
- **WHEN** main's newest release is followed by `fix(nix): a fix` with the footer `Host-move: Take boomdrive-crew.` and by `feat: a feature` with the footer `host-move: Remove the old file.`, and `release.sh notes main` runs for the next release
- **THEN** the notes hold `### Moving a host` with `Take boomdrive-crew.` and then `Remove the old file.`, each linked to its commit

#### Scenario: No step
- **WHEN** main's newest release is followed only by `fix: a fix` with no `Host-move` footer
- **THEN** the notes' `### Moving a host` holds the one line saying a host takes no step by hand

### Requirement: A commit naming a host's step is released whatever its type
A commit with a `Host-move` footer SHALL be in the release `release.sh version` finds, whatever its type, so that its step is in the notes; a commit of a type the notes skip SHALL stay in no group of the notes when it has the footer.

#### Scenario: A chore with a step
- **WHEN** main's newest release `v0.68.3` is followed only by `chore(nix): a chore` with the footer `Host-move: Switch the host again.`
- **THEN** `release.sh version main` gives `tag=v0.68.4`, and the notes hold the step under `### Moving a host` and no group naming the chore

### Requirement: The notes name the Boomdrive release crew's flake takes
`release.sh notes` SHALL end the notes with `### Boomdrive`, naming the release tag the tree's `flake.lock` locks for the `boomdrive` input as the Boomdrive release at which a crew host's runner and set tools run. Where `flake.lock` names no such tag, `release.sh notes` SHALL refuse, naming `flake.lock`, and print no notes.

#### Scenario: The flake's Boomdrive
- **WHEN** the tree's `flake.lock` locks `boomdrive` at the tag `v0.50.3` and `release.sh notes main` runs
- **THEN** the notes end with `### Boomdrive` naming Boomdrive `v0.50.3` as the release of a crew host's runner and set tools

#### Scenario: No Boomdrive in the lock
- **WHEN** the tree's `flake.lock` locks no `boomdrive` input at a tag
- **THEN** `release.sh notes main` exits non-zero, naming `flake.lock`, and prints no notes

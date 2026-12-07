# crew-release Specification

## Purpose
How crew is released, so a copy of a release tag's tree knows its own version, as Flume's releases do (agentplot/blueprints `design/principles.md` 14, `code.10`): main's tree names `0.0.0`; `set-version.sh` writes a release's version into every file that carries crew's version; a release's tag names a release commit cut from the pushed commit, and nothing reaches main; and CI reckons the next release from the newest tag by version.

## Requirements

### Requirement: Main's tree names no release
On main, crew's release file, `plugin/release.json`, SHALL give `version` `0.0.0` and no other key, crew's manifest, `plugin/.claude-plugin/plugin.json`, SHALL give `version` `0.0.0`, and the host template, `nix/templates/darwin/flake.nix`, SHALL name crew's flake as `github:boomdrivedev/crew` with no tag, so a tree that is no release's says so in crew's own source.

#### Scenario: Main's files
- **WHEN** `plugin/release.json`, `plugin/.claude-plugin/plugin.json` and `nix/templates/darwin/flake.nix` are read on main's tree
- **THEN** the release file is a JSON object whose one key is `version`, `0.0.0`, the manifest's `version` is `0.0.0`, and the template's crew input is `github:boomdrivedev/crew` with no tag

### Requirement: set-version.sh writes a release's version into every file that carries crew's version
`sh set-version.sh <x.y.z> [<root>]` SHALL write the version as `version` in the release file and crew's manifest, and as the tag `v<x.y.z>` of the host template's crew input, under the root, the folder it is in by default, changing no other line. It SHALL refuse a version that is not `x.y.z`, and a file in which it finds no version to write, naming it and exiting non-zero.

#### Scenario: A release's version
- **WHEN** `sh set-version.sh 98.76.54 <copy>` runs on a copy of main's three files
- **THEN** the release file and the manifest give `98.76.54`, the template's crew input is `github:boomdrivedev/crew/v98.76.54`, and each file's diff from main's changes exactly the lines that give the version

#### Scenario: Not a version
- **WHEN** `sh set-version.sh 0.56 <copy>` runs
- **THEN** it exits non-zero, saying `0.56` is not a version `major.minor.patch`, and no file changes

#### Scenario: A file with no version
- **WHEN** `sh set-version.sh 98.76.54 <copy>` runs where the copy's manifest gives no `version`
- **THEN** it exits non-zero, naming `plugin/.claude-plugin/plugin.json`

#### Scenario: A template with no crew input
- **WHEN** `sh set-version.sh 98.76.54 <copy>` runs where the copy's template names no `github:boomdrivedev/crew` input
- **THEN** it exits non-zero, naming `nix/templates/darwin/flake.nix`

### Requirement: A release's tag names a release commit cut from the pushed commit
CI's release job SHALL run `set-version.sh` for the release's version on the pushed commit and commit the three files it writes by path as `chore(release): v<x.y.z>`, so the pushed commit is its one parent. The tag SHALL name that commit and be pushed alone, and the GitHub release SHALL be published at the tag. Nothing SHALL be committed to main, no branch pushed and no tag moved.

#### Scenario: The release job
- **WHEN** `.github/workflows/release.yml` is read
- **THEN** its release job runs `sh set-version.sh "${TAG#v}"`, commits `plugin/release.json`, `plugin/.claude-plugin/plugin.json` and `nix/templates/darwin/flake.nix` by path as `chore(release): $TAG`, tags that commit, pushes `refs/tags/$TAG` and no other ref, and publishes the release with `--verify-tag`

### Requirement: CI reckons the next release from the newest tag by version
CI SHALL take the next version from the newest release of the branch's line, the `v<x.y.z>` tag highest by version: crew's newest on main, the line's own on `maint/crew-<x.y>`. It SHALL be that release bumped by git-cliff from the conventional commits since its commit, on a maint line its next patch, whatever tag a later commit carries, and no version at or below it SHALL be cut. The notes SHALL be those commits, and the conventional check SHALL start at the same tag.

#### Scenario: main's newest release
- **WHEN** `sh release.sh newest main` runs where v0.9.0, v0.41.11 and v0.56.1 name main's own commits, v0.68.3 a release commit off main, v0.41.12 a later commit of `maint/crew-0.41`, and `v9.9` main's tip
- **THEN** it prints `v0.68.3`

#### Scenario: A maint line's newest release
- **WHEN** `sh release.sh newest maint/crew-0.41` runs on that history
- **THEN** it prints `v0.41.12`

#### Scenario: A fix on main
- **WHEN** `sh release.sh version main` runs on that history with a fix on main since v0.68.3's release commit was cut
- **THEN** it prints `tag=v0.68.4`, though v0.41.12 names a later commit

#### Scenario: A feature on main
- **WHEN** `sh release.sh version main` runs with a fix and a feature on main since
- **THEN** it prints `tag=v0.69.0`

#### Scenario: Nothing to release on main
- **WHEN** `sh release.sh version main` runs with only a chore on main since
- **THEN** it prints no tag, says `v0.68.3` is not above main's newest release, and exits 0

#### Scenario: main's notes
- **WHEN** `sh release.sh notes main v0.68.4` runs with a fix on main since
- **THEN** the notes are headed `v0.68.4` and hold the fix, and nothing of the commit v0.68.3 was cut from, the commits before it or `maint/crew-0.41`

#### Scenario: A fix on a maint line
- **WHEN** `sh release.sh version maint/crew-0.41` runs on `maint/crew-0.41` with a fix since v0.41.12
- **THEN** it prints `tag=v0.41.13`, never a version of main's line

#### Scenario: A feature on a maint line
- **WHEN** `sh release.sh version maint/crew-0.41` runs on `maint/crew-0.41` with a feature since v0.41.12
- **THEN** it prints `tag=v0.41.13`, the line's next patch, where git-cliff's own bump is v0.42.0

#### Scenario: Nothing to release on a maint line
- **WHEN** `sh release.sh version maint/crew-0.41` runs on `maint/crew-0.41` with only a chore since v0.41.12
- **THEN** it prints no tag and exits 0

#### Scenario: A maint line's notes
- **WHEN** `sh release.sh notes maint/crew-0.41 v0.41.13` runs on `maint/crew-0.41` with a fix since v0.41.12
- **THEN** the notes are headed `v0.41.13` and hold the fix, and nothing of v0.41.12's commit, the commits before it or main's

#### Scenario: A maint line with no release
- **WHEN** `sh release.sh version maint/crew-0.42` runs where no tag is `v0.42.<patch>`
- **THEN** it prints no tag, says the line has no release to follow, and exits 1

#### Scenario: A branch off the lines
- **WHEN** `sh release.sh version fix/a-fix` runs, or `sh release.sh notes maint/crew-0.41 v0.68.4`
- **THEN** it prints nothing on its output, says why on its error, and exits 2

#### Scenario: The first release
- **WHEN** `sh release.sh version main` runs where no tag is a release's
- **THEN** it prints `tag=v0.1.0`, cliff.toml's `initial_tag`

#### Scenario: The version and conventional jobs
- **WHEN** `.github/workflows/release.yml` is read
- **THEN** its version job runs `sh release.sh version "$GITHUB_REF_NAME"`, its release job's notes are `sh release.sh notes "$GITHUB_REF_NAME" "$TAG"`, its conventional job's range starts at `sh release.sh newest "$GITHUB_REF_NAME"`, and no job runs `--unreleased` or `git describe`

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

## MODIFIED Requirements

### Requirement: crew knows the release it runs from
crew SHALL read the crew it runs as from where it runs: in a checkout, HEAD's commit and the version git gives it; with no git, the commit `plugin/release.json` names, and its version where named; and nothing where it finds neither, or a release file naming neither a full commit nor a release's version, saying what it could not read wherever a decision rests on it. A session's start SHALL record the commit and version of the crew whose plugin it loaded.

#### Scenario: A build's release
- **WHEN** crew runs from a folder with no git whose `plugin/release.json` names the commit `fcedc22e6df6380f1f640efac5f796416b1fb4c9` and no version, and a crew agent's session that loaded that folder's plugin starts
- **THEN** the start records that commit and the version `fcedc22`

#### Scenario: A build given a version
- **WHEN** crew runs from a folder with no git whose `plugin/release.json` names the commit `fcedc22e6df6380f1f640efac5f796416b1fb4c9` and the version `0.78.0`
- **THEN** crew reads that commit and the version `v0.78.0`, from the release

#### Scenario: A release tag's plugin copied whole
- **WHEN** crew runs from a folder with no git whose `plugin/release.json` names the version `0.56.0` and no commit
- **THEN** crew reads the version `v0.56.0` and no commit, from the release, and says nothing is unread

#### Scenario: A copy of main's plugin
- **WHEN** crew runs from a folder with no git whose `plugin/release.json` names the version `0.0.0` and no commit
- **THEN** crew reads no release there and says the file names no commit

#### Scenario: A build with no release
- **WHEN** crew runs from a folder with no git and no release file
- **THEN** a start that loads its plugin records no commit and no version

#### Scenario: A release file crew can't read
- **WHEN** a build's release file names a commit that is not forty hexadecimal characters
- **THEN** crew reads no release there and says the file names no commit

#### Scenario: A start records the crew it loaded
- **WHEN** a crew agent's session starts on a crew checkout
- **THEN** its start records the commit and version `crew _release` prints for that checkout

### Requirement: A checkout reads each release tag at the commit it was cut from
In a checkout, crew's version SHALL be the newest release tag, `v<x.y.z>` by version, whose source is HEAD or an ancestor of it, with `+<n>` for the n commits from the source to HEAD, and the tag alone where HEAD is the tag's own commit. A tag's source SHALL be the parent of the commit it names where that commit is a release commit, its subject `chore(release): <tag>`, and otherwise that commit. A prerelease's tag SHALL be no release tag.

#### Scenario: Main past a release
- **WHEN** a checkout's HEAD on main is two commits past P, and `v0.56.0` names a commit off main, `chore(release): v0.56.0`, whose parent is P
- **THEN** crew's version there is `v0.56.0+2` and its commit HEAD's

#### Scenario: Main at the commit a release was cut from
- **WHEN** a checkout's HEAD is P, from which `v0.56.0`'s release commit was cut
- **THEN** crew's version there is `v0.56.0`

#### Scenario: A checkout of the tag
- **WHEN** a checkout's HEAD is the release commit `v0.56.0` names
- **THEN** crew's version there is `v0.56.0`

#### Scenario: A release tagged on main's own commit
- **WHEN** a checkout's HEAD on main is three commits past the commit `v0.55.0` names, a commit of main that is no release commit, and no newer tag's source is HEAD or before it
- **THEN** crew's version there is `v0.55.0+3`

#### Scenario: A prerelease's tag
- **WHEN** a checkout's HEAD on main is the commit `v0.78.1-pre.2` names, two commits past the commit `v0.78.0` names on main
- **THEN** crew's version there is `v0.78.0+2`

#### Scenario: No release tag before HEAD
- **WHEN** no release tag's source is HEAD or an ancestor of it
- **THEN** crew reads HEAD's commit and no version

## REMOVED Requirements

### Requirement: A build's version is shown as a checkout's is
**Reason**: A build's release file names no version unless an installer gave it one through `withVersion`, so a build of no version is shown by its revision (`a-build-names-its-revision-and-takes-nothing-from-outside-its-tree@07614aabced1`), not by a version followed by its commit.
**Migration**: "A build's version is its release's or its revision", below.

## ADDED Requirements

### Requirement: A build's version is its release's or its revision
crew SHALL show a build's version as `v<x.y.z>` where its release file names a release's version, `x.y.z` other than an older main's `0.0.0`, and otherwise, where the file names no version or another, as its commit's first seven characters, the build's revision.

#### Scenario: A release version
- **WHEN** a build's release file names the version `0.44.1`
- **THEN** crew's version there is `v0.44.1`

#### Scenario: No version
- **WHEN** a build's release file names the commit `fcedc22e6df6380f1f640efac5f796416b1fb4c9` and no version
- **THEN** crew's version there is `fcedc22`

#### Scenario: An older build's untagged version
- **WHEN** a build's release file names the version `0-unstable-2026-11-08` and the commit `fcedc22e6df6380f1f640efac5f796416b1fb4c9`
- **THEN** crew's version there is `fcedc22`

#### Scenario: An older main's version
- **WHEN** a build's release file names the version `0.0.0` and the commit `fcedc22e6df6380f1f640efac5f796416b1fb4c9`
- **THEN** crew's version there is `fcedc22`

## MODIFIED Requirements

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

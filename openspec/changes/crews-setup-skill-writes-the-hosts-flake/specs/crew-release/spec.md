# Spec Delta

## MODIFIED Requirements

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

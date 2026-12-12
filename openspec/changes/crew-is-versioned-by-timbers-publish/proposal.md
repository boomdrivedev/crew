# Proposal

## Why

crew still writes its own version. `main`'s tree names `0.0.0` in
`plugin/release.json` and in crew's plugin manifest. CI's release job
reckons the next version with `release.sh`, writes it with
`set-version.sh` into a commit cut off `main`, tags that commit, and
publishes a GitHub release. The flake versions its package from the
release file. The family's accepted rules forbid each of those steps:

- No file of a tree carries a version
  (`no-file-of-a-tree-carries-a-version@05cb6ae7f0ac`).
- A version's tag names a commit that `main` landed
  (`a-versions-tag-names-the-commit-that-main-landed@ade12a012b73`).
- A build names its revision and its build, never a version, and takes
  nothing from outside its tree
  (`a-build-names-its-revision-and-takes-nothing-from-outside-its-tree@07614aabced1`).
- Each landing that changes a component is a version that git-cliff
  names in timber's publish, and timber tags it
  (`a-version-is-timbers-name-for-a-landing-and-beta-and-stable-share-it@d130dd4a3ec3`).
- A release commit, where a repository takes one, holds only
  git-cliff's outputs
  (`a-release-commit-is-an-option-that-writes-only-git-cliffs-outputs@f9ee780abce3`).

## What Changes

- **No file of crew's tree carries a version.** `plugin/release.json`
  leaves the tree. crew's plugin manifest names no `version`. The host
  template's crew input names crew with no tag, and no release writes
  one into it. `set-version.sh` goes.
- **The flake's package names no version.** It is `crew`, with no
  version, and its release file names the commit it was built from and
  nothing else. Its plugin manifest names that commit as its `version`,
  so Claude Code installs each build anew. `withVersion "<x.y.z>"` gives
  the same plugin with the version beside the commit, for an installer
  that takes a version's tag.
- **A build of no version is shown by its revision.** crew reads a
  build's release file that names a commit and no version, and shows
  that crew as the commit's first seven characters, in `crew _release`,
  each start's record and each band. A checkout reads its version from
  the release tags as it does now, and passes over a prerelease's tag.
- **BREAKING** crew's CI makes no version, tag or release of its own.
  The `version` and `release` jobs go, with `release.sh`. The
  `conventional` job checks the commits each push brings.
- **timber's publish versions crew.** `.config/timber.toml` declares the
  one component `crew`: what a host takes of the tree, the tag prefix
  `v`, crew's bump rule, and `main`'s workflow as the signer of its
  provenance. A new job, `publish`, runs `timber publish` and then
  `timber follow` on each landing of `main`.
- **The notes are git-cliff's alone.** `cliff.toml` keeps its groups and
  `### Moving a host`, names no output, so crew takes no release commit,
  and holds no bump, which moves to timber's policy. The notes no longer
  end with `### Boomdrive`, which only a shell could append.
- `release-preview` shows the notes of what `main` took since its newest
  release, and says that timber's publish names the version.

## Capabilities

### New Capabilities

- `crew-versioning`: what crew's tree and CI say of crew's version, and
  how timber's publish names and tags each version: the tree carries
  none, CI makes none, timber's policy declares crew, `main`'s publish
  job publishes and follows each landing, and git-cliff's notes name
  each step a host takes by hand.

### Modified Capabilities

- `crew-release`: retired. Each requirement describes the release that
  crew's own CI made; `crew-versioning` replaces them.
- `crew-flake`: the package names no version, its release file names
  its commit alone, `withVersion` gives a version, and crew's
  marketplace lists crew's plugin at the package's revision.
- `host-holds-and-updates`: crew reads a build whose release file names
  a commit and no version, and shows a build of no version by its
  revision; a checkout passes over a prerelease's tag.

## Impact

- Code: `plugin/lib/crew.py` (`release_read`, `release_version`),
  `plugin/.claude-plugin/plugin.json`, `plugin/release.json` (removed),
  `flake.nix`, `nix/packages/crew.nix`, `nix/packages/claude-plugins.nix`,
  `nix/version.nix` (removed), `nix/moon.yml`, `nix/tests/package.nix`,
  `nix/tests/version.nix` (removed), `nix/tests/companions.nix`,
  `nix/templates/darwin/flake.nix`; `set-version.sh` and `release.sh`
  (removed); `.github/workflows/release.yml`; `.config/timber.toml`
  (new); `cliff.toml`; `devenv.nix`'s `release-preview`;
  `tests/t-release.sh`, `tests/contract/test_release.py`,
  `tests/py/test_release.py`, `tests/moon.yml`; README, CLAUDE.md and
  the setup skill.
- Hosts: a host that takes crew's package as it is runs a crew of no
  version, shown by its revision, until its installer takes
  `withVersion`. How a host follows `beta` or `stable` is the bolt's
  other unit, `crew-follows-beta-on-the-persons-machines-and-stable-on-others`.
- Before the first publish (design, Migration Plan): ops registers
  `boomdrivedev/crew` with the drive and sets the repository's
  variables, and `main` takes the newest release's commit by a merge
  that keeps `main`'s tree, since every release tag since v0.56.1 names
  a commit off `main`'s history that timber does not read.
- `docs/architecture/core.md`'s `code.10` describes the release this
  change removes. The design agent amends it after the landing
  (`docs.7`).

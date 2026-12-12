# Tasks

One agent works these in order, after reading this change: its
proposal, its design and its specs. Each task's brief is under its
number in design.md's *Task notes*. Each check runs as written from the
worktree's root; `tests/run <name>` runs one end-to-end test, and
`tests:test-files` runs pytest on what follows `--`.

## 1. crew reads a build of no version

- [x] 1.1 A build's release file that names a full commit and no version reads as that commit, and a build's version is `v<x.y.z>` for a release's version and otherwise its commit's first seven characters (design, Decision 4; Task notes 1.1); verify `devenv shell -- moon run tests:test-files -- tests/py/test_release.py` passes.
- [x] 1.2 A checkout passes over a prerelease's tag and reads a tag timber made on `main` past an older release commit as that tag with the commits past it (design, Decision 5; Task notes 1.2); verify `devenv shell -- moon run tests:test-files -- tests/contract/test_release.py -k "prerelease or timber_made"` passes.
- [x] 1.3 `crew _release` and a session's start read a build whose release file names its commit alone as the version `fcedc22` (design, Decision 4; Task notes 1.3); verify `tests/run session-hook` ends with "0 failed".

## 2. The flake's package names no version

- [x] 2.1 The package is `crew` with no version, its release file and manifest name its commit where the flake knows it, `withVersion` gives the same plugin at a version and refuses one that is not `x.y.z`, and `nix/version.nix` is gone (design, Decisions 2 and 3; Task notes 2.1); verify `devenv shell -- moon run nix:test` passes.
- [x] 2.2 crew's marketplace lists crew's plugin at the package's commit, or with no version where the package names none (design, Decision 2; Task notes 2.2); verify `devenv shell -- moon run nix:test` passes.
- [x] 2.3 The nix project's tasks no longer take `plugin/release.json` among their inputs (design, Decision 1; Task notes 2.3); verify `devenv shell -- moon run nix:typecheck` passes.

## 3. timber's publish versions crew

- [x] 3.1 crew's tree holds no release file and no `set-version.sh`, its plugin manifest names no version, and the host template's crew input names no tag (design, Decision 1; Task notes 3.1); verify `tests/run release` ends with "0 failed".
- [x] 3.2 `.config/timber.toml` declares crew as one component with crew's bump, `main`'s workflow as its signer and a provenance as its acceptance, and `cliff.toml` holds no `[bump]` and names no output (design, Decision 6; Task notes 3.2); verify `tests/run release` ends with "0 failed".
- [x] 3.3 git-cliff's notes under `cliff.toml` name each step a host takes by hand and end with no `### Boomdrive` (design, Decision 8; Task notes 3.3); verify `devenv shell -- moon run tests:test-files -- tests/contract/test_release.py` passes.
- [x] 3.4 `release.yml` holds only the `conventional` job, over the commits each push brings, and the `publish` job, which runs `timber publish` and then `timber follow` on each landing, `release.sh` is gone, and `release-preview` shows git-cliff's notes (design, Decisions 7 and 9; Task notes 3.4); verify `tests/run release` ends with "0 failed".
- [x] 3.5 `.config/timber.toml` holds the tables of both of the bolt's units, crew's component, bump, signer and acceptance and below them the other unit's `installations.crew.github`, the contract tier takes the policy among its inputs, and the setup skill takes crew's stable alone with the notes timber's publish renders (design, Decision 6; Task notes 3.5); verify `devenv shell -- moon run tests:test-files -- tests/contract/test_release_policy.py` passes and `tests/run release` ends with "0 failed".

## 4. The pages say what holds

- [x] 4.1 README, CLAUDE.md and the setup skill say that no file carries crew's version, that timber's publish names and tags each version, that a build names its commit and takes a version only through `withVersion`, and that a Mac's flake names its crew's tag itself (design, Decision 10; Task notes 4.1); verify `git grep -n -E 'set-version|release\.sh|0-unstable|"version": "0\.0\.0"' -- README.md CLAUDE.md plugin/skills/setting-up-crew/SKILL.md` prints nothing.

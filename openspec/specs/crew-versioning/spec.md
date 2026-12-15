# crew-versioning Specification

## Purpose
What crew's tree and its CI say of crew's version, and how timber's publish names and tags each version of crew: the tree carries none, crew's CI makes none, timber's policy declares crew as one component, `main`'s publish job publishes and follows each landing, and git-cliff's notes under `cliff.toml` name each step a host takes by hand.

## Requirements

### Requirement: No file of crew's tree carries a version
crew's tree SHALL hold no release file, `plugin/release.json`, and no script that writes a version, `set-version.sh`. crew's plugin manifest, `plugin/.claude-plugin/plugin.json`, SHALL name no `version`. The host template, `nix/templates/darwin/flake.nix`, SHALL name crew's flake as `github:boomdrivedev/crew` with no tag (`no-file-of-a-tree-carries-a-version`).

#### Scenario: The tree as it lands
- **WHEN** `tests/t-release.sh` reads crew's tree
- **THEN** it finds no `plugin/release.json` and no `set-version.sh`, a manifest with no `version` key, and the template's crew input `github:boomdrivedev/crew` with no tag

### Requirement: crew's CI makes no version, tag or release of its own
`.github/workflows/release.yml` SHALL run no `git tag`, push no ref, run no `gh release`, `set-version.sh` or `release.sh`, and commit nothing. crew's tree SHALL hold no `release.sh`. Only timber's publish SHALL name, tag and record a version of crew (`a-versions-tag-names-the-commit-that-main-landed`).

#### Scenario: The workflow as it lands
- **WHEN** `tests/t-release.sh` reads `.github/workflows/release.yml`
- **THEN** it holds the jobs `conventional` and `publish` and no other, and no line runs `git tag`, `git push`, `git commit`, `gh release`, `set-version.sh` or `release.sh`

### Requirement: The conventional check covers the commits each push brings
CI's `conventional` job SHALL check with convco, under `.versionrc`, the commits each push to `main` brings, from the commit `main` stood at before the push to the pushed commit, merge commits passed over, so that git-cliff in timber's publish reads Conventional Commits alone. It SHALL read no tag.

#### Scenario: The conventional job
- **WHEN** `tests/t-release.sh` reads the `conventional` job
- **THEN** it runs `convco check -c .versionrc "$BEFORE..HEAD"`, with `BEFORE` the push's `github.event.before`, and names no tag and no `release.sh`

### Requirement: crew is one component of timber's policy
`.config/timber.toml` SHALL declare one component, `crew`, with no outputs, the tag prefix `v`, and as its paths what a host takes of crew's tree: `plugin/**`, `flake.nix`, `flake.lock` and `nix/**`. So a landing that changes none of them makes no version of crew (`a-version-is-timbers-name-for-a-landing-and-beta-and-stable-share-it`).

#### Scenario: The component
- **WHEN** `tests/t-release.sh` reads `.config/timber.toml` as TOML
- **THEN** it holds one `[[component]]`, named `crew`, whose `outputs` is empty, whose `prefix` is `v`, and whose `paths` are `plugin/**`, `flake.nix`, `flake.lock` and `nix/**`

### Requirement: timber's policy keeps crew's bump
`.config/timber.toml`'s `[version]` SHALL set `features_always_bump_minor` true and `breaking_always_bump_major` false, the bump crew's `cliff.toml` gave, so that a feature bumps crew's minor version and, while crew's major version is 0, a breaking change does too. `cliff.toml` SHALL hold no `[bump]`.

#### Scenario: The bump
- **WHEN** `tests/t-release.sh` reads `.config/timber.toml` and `cliff.toml` as TOML
- **THEN** the policy's `[version]` gives `features_always_bump_minor` true and `breaking_always_bump_major` false, and `cliff.toml` has no `bump` table

### Requirement: A version of crew counts on main's provenance
`.config/timber.toml` SHALL name the signer `main`, the workflow identity of `.github/workflows/release.yml` on `refs/heads/main`, claiming provenance and promotions alone, and its `[acceptance]` SHALL require a provenance that `main` signed.

#### Scenario: The signer and the acceptance
- **WHEN** `tests/t-release.sh` reads `.config/timber.toml` as TOML
- **THEN** `[signers.main]` names the workflow `https://github.com/boomdrivedev/crew/.github/workflows/release.yml@refs/heads/main` with the kinds `provenance` and `promotion`, and `[acceptance]` requires the kind `provenance` signed by `main` alone

### Requirement: Main's publish job publishes and follows each landing
On each push to `main`, `release.yml`'s job `publish` SHALL run `timber publish` on the pushed commit, timber judging whether sluice landed it (`publish-refuses-a-revision-that-has-not-landed`), and then `timber follow` with the version it named. No step SHALL read a `Sluice-Tested` trailer, and neither the job nor a step SHALL hold a condition. It SHALL be the only job granted `id-token: write`, build and test nothing of crew's, and run one at a time, none cancelled.

#### Scenario: The publish job
- **WHEN** `tests/t-release.sh` reads the `publish` job
- **THEN** it runs `timber publish "$GITHUB_SHA"` and after it `timber follow`, is granted `id-token: write` and `contents: write`, and belongs to a concurrency group with `cancel-in-progress: false`
- **AND** no other job of the workflow is granted `id-token: write`

#### Scenario: Each push to main is published
- **WHEN** `tests/t-release.sh` reads the workflow's trigger and its `publish` job
- **THEN** the workflow runs on each push to `main` with no other filter, no step of the job reads a `Sluice-Tested` trailer, and neither the job nor a step of it holds an `if:`

#### Scenario: A job that keeps its publish from a push
- **WHEN** `tests/t-release.sh` reads a copy of the workflow with a step that reads the head's `Sluice-Tested` trailer, with an `if:` on a step or on the job, or with a `paths` filter on its push
- **THEN** the case names each break

### Requirement: crew takes no release commit
`cliff.toml` SHALL name no output, so crew takes no release commit and keeps no changelog file (`a-release-commit-is-an-option-that-writes-only-git-cliffs-outputs`). A version's notes SHALL be what git-cliff renders under `cliff.toml` from the version's commits, with nothing added after.

#### Scenario: A release's notes
- **WHEN** git-cliff renders the notes of `v0.78.0` under crew's `cliff.toml` over a fix landed since `v0.77.2`
- **THEN** the notes are headed `v0.78.0`, hold the fix under its group and end with `### Moving a host`, and hold no `### Boomdrive`

#### Scenario: No output
- **WHEN** `tests/t-release.sh` reads `cliff.toml` as TOML
- **THEN** its `[changelog]` names no `output`

### Requirement: The notes name each step a host takes by hand
After git-cliff's groups, the notes SHALL hold `### Moving a host`: one line for each `Host-move` footer of a commit of the version, whatever the case of the footer's name, in the commits' order, each with the footer's words and a link to its commit; or, where no commit has the footer, one line saying a host takes no step by hand.

#### Scenario: Two steps
- **WHEN** `v0.77.2` is followed by `fix(nix): a fix` with the footer `Host-move: Take boomdrive-crew.` and by `feat: a feature` with the footer `host-move: Remove the old file.`, and git-cliff renders the next version's notes
- **THEN** `### Moving a host` holds `Take boomdrive-crew.` and then `Remove the old file.`, each linked to its commit

#### Scenario: No step
- **WHEN** `v0.77.2` is followed only by `fix: a fix` with no `Host-move` footer
- **THEN** `### Moving a host` holds the one line saying a host takes no step by hand

#### Scenario: A chore with a step
- **WHEN** `v0.77.2` is followed by `chore(nix): a chore` with the footer `Host-move: Switch the host again.` and by `fix: a fix`
- **THEN** `### Moving a host` holds `Switch the host again.`, and no group of the notes names the chore

### Requirement: Main's publish job prints timber's answer when its publish fails
Where `timber publish` exits non-zero, `release.yml`'s job `publish` SHALL print `published.json`, the JSON answer timber wrote, its refusal among them, as timber wrote it and with nothing of its own, and SHALL end its step with timber's exit code before it reads a version (`absent-refused-and-unreadable-are-three-answers`).

#### Scenario: A publish that fails
- **WHEN** `tests/t-release.sh` reads the `publish` job
- **THEN** the line before `timber publish` sets `published=0`, the publish line keeps timber's exit code in `published`, and the four lines after it print `published.json` and exit with that code where it is not 0, and do nothing else

### Requirement: Main's publish job reaches the registry by its own token
`release.yml`'s job `publish` SHALL be the only job granted `packages: write`. Before `timber publish` it SHALL write the job's `GITHUB_TOKEN`, as `docker login` writes a credential, for `ghcr.io` alone, into a Docker configuration of the job's own that `DOCKER_CONFIG` names, where timber reads it at use (`timber-keeps-no-credential`). The drive's store SHALL stay reached by the job's forge identity (`a-ci-job-reaches-its-drives-timber-store-by-its-forge-identity`).

#### Scenario: The registry's login
- **WHEN** `tests/t-release.sh` reads the workflow and its `publish` job
- **THEN** the job is granted `packages: write`, and no other job and not the workflow itself is
- **AND** a step before `timber publish` writes `$GITHUB_ACTOR:$GITHUB_TOKEN`, the token `github.token`, base64-encoded as the `auths` entry of `ghcr.io` in `$RUNNER_TEMP/docker/config.json`, and sets `DOCKER_CONFIG` to that folder
- **AND** the job still takes `TIMBER_DRIVE` from the repository's variable

### Requirement: Main's publish job runs moon at the tree's pin
`release.yml`'s job `publish` SHALL install proto, by `moonrepo/setup-toolchain` pinned by commit, and then moon at the version `.prototools` pins, by `proto install moon`, before the step that runs `timber publish`, since timber's build seam reads crew's build through moon (`tools-at-their-pinned-versions`). No line of the workflow SHALL name a version of moon.

#### Scenario: The publish job's moon
- **WHEN** `tests/t-release.sh` reads `.prototools` and the workflow's `publish` job
- **THEN** `.prototools` pins moon, the job runs `moonrepo/setup-toolchain` at a 40-digit commit and after it `proto install moon`, both before `timber publish`, and no line of the workflow names a version of moon

#### Scenario: A publish job without moon
- **WHEN** `tests/t-release.sh` reads a copy of the workflow without the two steps, with `proto install moon` after `timber publish`, with a version of moon named, or with the action taken by tag
- **THEN** the case names each break

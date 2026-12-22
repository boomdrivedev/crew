# crew-versioning Specification

## Purpose
What crew's tree and its CI say of crew's version, and how timber's publish names and tags each version of crew: the tree carries none, crew's CI makes none, timber's policy declares crew as one component, timber's one workflow publishes and follows each landing, and git-cliff's notes under `cliff.toml` name each step a host takes by hand.

## Requirements

### Requirement: No file of crew's tree carries a version
crew's tree SHALL hold no release file, `plugin/release.json`, and no script that writes a version, `set-version.sh`. crew's plugin manifest, `plugin/.claude-plugin/plugin.json`, SHALL name no `version`. The host template, `nix/templates/darwin/flake.nix`, SHALL name crew's flake as `github:boomdrivedev/crew` with no tag (`no-file-of-a-tree-carries-a-version`).

#### Scenario: The tree as it lands
- **WHEN** `tests/t-release.sh` reads crew's tree
- **THEN** it finds no `plugin/release.json` and no `set-version.sh`, a manifest with no `version` key, and the template's crew input `github:boomdrivedev/crew` with no tag

### Requirement: crew's CI makes no version, tag or release of its own
`.github/workflows/` SHALL hold `sluice.yml` and `sluice-pr.yml`, sluice's pool, and `timber.yml`, timber's one workflow, and no other file (`sluice-runs-in-a-workflow-by-its-own-action`, `every-merge-and-each-deploy-runs-one-timber-workflow`). `timber.yml` SHALL run no `git tag`, push no ref, run no `gh release`, `set-version.sh` or `release.sh`, and commit nothing. crew's tree SHALL hold no `release.sh`. Only timber's publish SHALL name, tag and record a version of crew.

#### Scenario: The workflows as they land
- **WHEN** `tests/t-release.sh` reads `.github/workflows/`
- **THEN** it holds `sluice-pr.yml`, `sluice.yml` and `timber.yml` and no other file
- **AND** `timber.yml` holds the job `timber` and no other, and no line runs `git tag`, `git push`, `git commit`, `gh release`, `set-version.sh` or `release.sh`

#### Scenario: A fourth workflow
- **WHEN** `tests/t-release.sh` reads a copy of the folder with a `release.yml` beside the three, or with `sluice.yml` left out
- **THEN** the case names the file the folder holds or lacks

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
`.config/timber.toml` SHALL name the signer `main`, the workflow identity of `.github/workflows/timber.yml` on `refs/heads/main`, claiming provenance and promotions alone, and its `[acceptance]` SHALL require a provenance that `main` signed.

#### Scenario: The signer and the acceptance
- **WHEN** `tests/t-release.sh` reads `.config/timber.toml` as TOML
- **THEN** `[signers.main]` names the workflow `https://github.com/boomdrivedev/crew/.github/workflows/timber.yml@refs/heads/main` with the kinds `provenance` and `promotion`, and `[acceptance]` requires the kind `provenance` signed by `main` alone

### Requirement: timber's one workflow publishes and follows each landing
On each push to `main`, `timber.yml`'s job `timber` SHALL publish the pushed commit and follow each version it named, by timber's action, which refuses a head sluice did not land (`publish-refuses-a-revision-that-has-not-landed`), and at the cloud's dispatch apply what it names. No step SHALL read a `Sluice-Tested` trailer, and neither the job nor a step SHALL hold a condition. It SHALL build and test nothing, and run one at a time in its group, none cancelled.

#### Scenario: The timber job
- **WHEN** `tests/t-release.sh` reads the `timber` job
- **THEN** its step uses `boomdrivedev/timber-action@80a7b3ab2dbf9746b7fea6bd0ac36c1e24b8348b`, it is granted `id-token: write` and `contents: write`, and it belongs to a concurrency group with `cancel-in-progress: false`
- **AND** the workflow itself is granted no `id-token`

#### Scenario: Each push to main is published
- **WHEN** `tests/t-release.sh` reads the workflow's trigger and its `timber` job
- **THEN** the workflow runs on each push to `main` with no other filter and on the cloud's `workflow_dispatch`, no step of the job reads a `Sluice-Tested` trailer, and neither the job nor a step of it holds an `if:`

#### Scenario: A job that keeps its publish from a push
- **WHEN** `tests/t-release.sh` reads a copy of the workflow with a step that reads the head's `Sluice-Tested` trailer, with an `if:` on a step or on the job, with a `paths` filter on its push, or with no `workflow_dispatch`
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

### Requirement: timber's job reaches the registry by its own token
`timber.yml`'s job `timber` SHALL be granted `packages: write`. Its step SHALL give timber's action `registry` from the variable `TIMBER_REGISTRY`, the one line `timber init actions` does not write, `drive` from `TIMBER_DRIVE` and `credentials`, and no other input, so the action logs in to the registry with the job's own `github.token` (`timber-keeps-no-credential`). The drive's store SHALL stay reached by the job's forge identity.

#### Scenario: The registry's login
- **WHEN** `tests/t-release.sh` reads the workflow and its `timber` job
- **THEN** the job is granted `packages: write`, and the workflow itself is not
- **AND** the job's step gives the action `registry: ${{ vars.TIMBER_REGISTRY }}`, `drive: ${{ vars.TIMBER_DRIVE }}` and `credentials` and no other input
- **AND** no line of the workflow writes a Docker configuration or names `DOCKER_CONFIG`

### Requirement: timber's job is one step of timber's action
`timber.yml`'s job `timber` SHALL hold one step, `uses: boomdrivedev/timber-action@80a7b3ab2dbf9746b7fea6bd0ac36c1e24b8348b`, its v1.1.0, which installs timber, writes timber's settings and runs timber's publish and follows. The job SHALL hold no `run:` step and no other step, and no line of the workflow SHALL run a `timber` command (`a-tool-runs-in-a-workflow-only-as-one-step-of-its-own-action`). `timber init actions` SHALL write the file from the policy.

#### Scenario: The job's one step
- **WHEN** `tests/t-release.sh` reads the `timber` job, its comments left out
- **THEN** it holds one step, and that step uses `boomdrivedev/timber-action@80a7b3ab2dbf9746b7fea6bd0ac36c1e24b8348b`
- **AND** no line of the workflow runs `timber`

#### Scenario: A job with a step of its own
- **WHEN** `tests/t-release.sh` reads a copy of the workflow with a `run:` step added to the `timber` job, with a second `uses:` step, or with the action at another ref, `v1` among them
- **THEN** the case names each break

### Requirement: crew's workflows install no Nix and no setup
No job of crew's workflows SHALL install Nix or enter a shell that Nix builds, since none builds a Nix package (`nix-is-installed-on-a-github-hosted-runner-only-to-build-nix-packages`). No job SHALL install proto, moon or another tool by a setup step of its own (`a-tool-runs-in-a-workflow-only-as-one-step-of-its-own-action`). crew's component declares no outputs, so its publish runs no build tool (`a-publish-runs-no-build-tool`).

#### Scenario: The workflows as they land
- **WHEN** `tests/t-release.sh` reads `sluice.yml`, `sluice-pr.yml` and `timber.yml`, their comments left out
- **THEN** no line names `install-nix-action`, `cachix`, `nix`, `devenv`, `setup-toolchain`, `proto` or `moon`

#### Scenario: A workflow with Nix or a setup
- **WHEN** `tests/t-release.sh` reads a copy of the workflow with a step that uses `cachix/install-nix-action`, a step that uses `moonrepo/setup-toolchain`, or a step that runs `proto install moon`
- **THEN** the case names each break

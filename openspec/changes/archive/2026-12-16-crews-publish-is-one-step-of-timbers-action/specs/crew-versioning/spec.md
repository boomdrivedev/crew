## MODIFIED Requirements

### Requirement: crew's CI makes no version, tag or release of its own
`.github/workflows/release.yml` SHALL run no `git tag`, push no ref, run no `gh release`, `set-version.sh` or `release.sh`, and commit nothing. crew's tree SHALL hold no `release.sh`. Only timber's publish SHALL name, tag and record a version of crew (`a-versions-tag-names-the-commit-that-main-landed`).

#### Scenario: The workflow as it lands
- **WHEN** `tests/t-release.sh` reads `.github/workflows/release.yml`
- **THEN** it holds the job `publish` and no other, and no line runs `git tag`, `git push`, `git commit`, `gh release`, `set-version.sh` or `release.sh`

### Requirement: Main's publish job publishes and follows each landing
On each push to `main`, `release.yml`'s job `publish` SHALL publish the pushed commit and then follow each version that the publish named, by timber's action, timber judging whether sluice landed it (`publish-refuses-a-revision-that-has-not-landed`). No step SHALL read a `Sluice-Tested` trailer, and neither the job nor a step SHALL hold a condition. It SHALL be the only job granted `id-token: write`, build and test nothing of crew's, and run one at a time, none cancelled.

#### Scenario: The publish job
- **WHEN** `tests/t-release.sh` reads the `publish` job
- **THEN** its step uses `boomdrivedev/timber-action@v1`, it is granted `id-token: write` and `contents: write`, and it belongs to a concurrency group with `cancel-in-progress: false`
- **AND** no other job of the workflow is granted `id-token: write`

#### Scenario: Each push to main is published
- **WHEN** `tests/t-release.sh` reads the workflow's trigger and its `publish` job
- **THEN** the workflow runs on each push to `main` with no other filter, no step of the job reads a `Sluice-Tested` trailer, and neither the job nor a step of it holds an `if:`

#### Scenario: A job that keeps its publish from a push
- **WHEN** `tests/t-release.sh` reads a copy of the workflow with a step that reads the head's `Sluice-Tested` trailer, with an `if:` on a step or on the job, or with a `paths` filter on its push
- **THEN** the case names each break

### Requirement: Main's publish job reaches the registry by its own token
`release.yml`'s job `publish` SHALL be the only job granted `packages: write`. Its step SHALL give timber's action `registry` from the variable `TIMBER_REGISTRY` and `drive` from `TIMBER_DRIVE`, and no other input, so the action logs in to the registry with the job's own `github.token` (`timber-keeps-no-credential`). The drive's store SHALL stay reached by the job's forge identity (`a-ci-job-reaches-its-drives-timber-store-by-its-forge-identity`).

#### Scenario: The registry's login
- **WHEN** `tests/t-release.sh` reads the workflow and its `publish` job
- **THEN** the job is granted `packages: write`, and no other job and not the workflow itself is
- **AND** the job's step gives the action `registry: ${{ vars.TIMBER_REGISTRY }}` and `drive: ${{ vars.TIMBER_DRIVE }}` and no other input
- **AND** no line of the workflow writes a Docker configuration or names `DOCKER_CONFIG`

## ADDED Requirements

### Requirement: Main's publish job is one step of timber's action
`release.yml`'s job `publish` SHALL hold one step, `uses: boomdrivedev/timber-action@v1`, which installs timber, writes timber's settings and runs timber's publish and follows. The job SHALL hold no `run:` step and no other step, and no line of the workflow SHALL run a `timber` command (`a-tool-runs-in-a-workflow-only-as-one-step-of-its-own-action`, `mains-ci-job-runs-timber-follow-after-its-publish`).

#### Scenario: The job's one step
- **WHEN** `tests/t-release.sh` reads the `publish` job, its comments left out
- **THEN** it holds one step, and that step uses `boomdrivedev/timber-action@v1`
- **AND** no line of the workflow runs `timber`

#### Scenario: A job with a step of its own
- **WHEN** `tests/t-release.sh` reads a copy of the workflow with a `run:` step added to the `publish` job, with a second `uses:` step, or with the action at a ref other than `v1`
- **THEN** the case names each break

### Requirement: crew's workflow installs no Nix and no setup
No job of `release.yml` SHALL install Nix or enter a shell that Nix builds, since none builds a Nix package (`nix-is-installed-on-a-github-hosted-runner-only-to-build-nix-packages`). No job SHALL install proto, moon or another tool by a setup step of its own (`a-tool-runs-in-a-workflow-only-as-one-step-of-its-own-action`). crew's component declares no outputs, so its publish runs no build tool (`a-publish-runs-no-build-tool`).

#### Scenario: The workflow as it lands
- **WHEN** `tests/t-release.sh` reads `release.yml`, its comments left out
- **THEN** no line names `install-nix-action`, `cachix`, `nix`, `devenv`, `setup-toolchain`, `proto` or `moon`

#### Scenario: A workflow with Nix or a setup
- **WHEN** `tests/t-release.sh` reads a copy of the workflow with a step that uses `cachix/install-nix-action`, a step that uses `moonrepo/setup-toolchain`, or a step that runs `proto install moon`
- **THEN** the case names each break

## REMOVED Requirements

### Requirement: The conventional check covers the commits each push brings
**Reason**: The `conventional` job installed Nix to run convco, and builds no Nix package (`nix-is-installed-on-a-github-hosted-runner-only-to-build-nix-packages`). The commit-msg hook that crew's shell installs refuses a message that is not a Conventional Commit where the commit is made (`code.6`), and `cliff.toml`'s `filter_unconventional` leaves any other commit out of a version's notes, as weir's and boom's workflows have it.
**Migration**: None. A commit is checked by the commit-msg hook in crew's shell, `devenv shell`.

### Requirement: Main's publish job prints timber's answer when its publish fails
**Reason**: timber's action runs the publish. Where the publish fails, the action fails its step with timber's words, and gives timber's answer in its outputs `answer` and `result` (`timber-action-publishes-and-follows-a-push-of-the-default-branch`).
**Migration**: Read the action step's log, or its outputs `answer` and `result`.

### Requirement: Main's publish job runs moon at the tree's pin
**Reason**: A publish of components that declare no outputs runs no build tool, so timber's action publishes crew on a runner with no moon (`a-publish-runs-no-build-tool`). A setup step in a job of a family tool breaks `a-tool-runs-in-a-workflow-only-as-one-step-of-its-own-action`.
**Migration**: None. crew's component declares no outputs.

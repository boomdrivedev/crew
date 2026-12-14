## ADDED Requirements

### Requirement: Main's publish job reaches the registry by its own token
`release.yml`'s job `publish` SHALL be the only job granted `packages: write`. Before `timber publish` it SHALL write the job's `GITHUB_TOKEN`, as `docker login` writes a credential, for `ghcr.io` alone, into a Docker configuration of the job's own that `DOCKER_CONFIG` names, where timber reads it at use (`timber-keeps-no-credential`). The drive's store SHALL stay reached by the job's forge identity (`a-ci-job-reaches-its-drives-timber-store-by-its-forge-identity`).

#### Scenario: The registry's login
- **WHEN** `tests/t-release.sh` reads the workflow and its `publish` job
- **THEN** the job is granted `packages: write`, and no other job and not the workflow itself is
- **AND** a step before `timber publish` writes `$GITHUB_ACTOR:$GITHUB_TOKEN`, the token `github.token`, base64-encoded as the `auths` entry of `ghcr.io` in `$RUNNER_TEMP/docker/config.json`, and sets `DOCKER_CONFIG` to that folder
- **AND** the job still takes `TIMBER_DRIVE` from the repository's variable

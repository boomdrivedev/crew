# The publish job logs in to the registry

## Why

Boomdrive's publish job, now that it prints timber's refusal (Boomdrive run 49381713907, main 99b0a835), shows why it fails: timber publish (v0.16.0) answered refused, source store, profile "OCI registry ghcr.io/boomdrivedev/timber", in GitHub's words `{"errors":[{"code":"DENIED","message":"requested access to the resource is denied"}]}`. The job has `contents: write` and `id-token: write` and logs in to no registry. crew's job `publish` in `.github/workflows/release.yml` is the same, so its first publish would be refused the same way.

boomdrive-design ruled that the forge-identity trade (`a-ci-job-reaches-its-drives-timber-store-by-its-forge-identity`) gives a sync token for the drive's timber store in the cloud, where the records go, and no credential for GitHub's registry, where the bytes go. So the job reaches the registry by its own `GITHUB_TOKEN`.

## What Changes

- The job `publish` is granted `packages: write`, beside `contents: write` and `id-token: write`.
- A step before the publish writes the job's `GITHUB_TOKEN` as its Docker credential for `ghcr.io` alone, in a Docker configuration of the job's own under `$RUNNER_TEMP`, and names it in `DOCKER_CONFIG`, where timber's registry profile reads it at the moment of use.
- The forge-identity trade for the drive's store is unchanged. The two sit side by side.
- The job's comment cites, for each store, the claim by which the job reaches it.
- `tests/t-release.sh` holds the permission and the login.
- Unchanged: the job's signer, concurrency, the `Sluice-Tested` check, timber's bindings, the publish and follow lines and their failure's handling.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-versioning`: main's publish job reaches the registry by its own `GITHUB_TOKEN`.

## Impact

- `.github/workflows/release.yml`: the job `publish`'s permissions, a login step, and its comment.
- `tests/t-release.sh`: the login's case and the opening comment. Its `# Reads:` lines are unchanged, so `tests/moon.yml` is too (`tests.10`).
- GitHub: the first publish after this lands creates the org's container packages `timber/boomdrivedev/crew` and `timber/boomdrivedev/crew/crew` (design, *What the first push creates*).
- Unchanged: `.config/timber.toml`, `flake.lock`, `docs/architecture/` (`docs.7`), `board.agent_views` and crew's mod (`code.8`), since nothing crew models changes.

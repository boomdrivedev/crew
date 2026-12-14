# Tasks

Each check is a moon task run through `tests/suite`: `t-release` and `t-specs` are the `tests` project's end-to-end tests. Submit nothing: Flume submits the place once its last stage delivers.

## 1. The publish job logs in to the registry

- [x] 1.1 The job `publish` is granted `packages: write` and logs in to `ghcr.io` with its own `GITHUB_TOKEN` before `timber publish`, and its comment cites each store's claim (design Decisions 1 to 3; Task notes 1.1). Verify `tests/suite t-release` ends with "0 failed".
- [x] 1.2 `tests/t-release.sh` holds the permission, the login's lines and the drive's variable, and fails on the job as it stood (design Decision 1; Task notes 1.2). Verify `tests/suite t-release` ends with "0 failed".
- [x] 1.3 The crew-versioning spec, with this change's delta applied by its archive, holds to `openspec validate --specs --strict` (Task notes 1.3). Verify `tests/suite t-specs` ends with "0 failed".

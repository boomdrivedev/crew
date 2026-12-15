# Tasks

Each check is a moon task run through `tests/suite`: `t-release` and `t-specs` are the `tests` project's end-to-end tests. Submit nothing: Flume submits the place once its last stage delivers.

## 1. The publish job runs moon at the tree's pin

- [x] 1.1 The job `publish` installs proto by `moonrepo/setup-toolchain` pinned by commit and then runs `proto install moon`, both before `timber publish`, and its comment says why (design Decisions 1 to 3; Task notes 1.1). Verify `tests/suite t-release` ends with "0 failed".
- [x] 1.2 `tests/t-release.sh` holds the two steps, their order and the pin by commit, holds the workflow to naming no version of moon, and fails on the four broken copies and on the job as it stood (design Decisions 1 to 3; Task notes 1.2). Verify `tests/suite t-release` ends with "0 failed".
- [x] 1.3 The crew-versioning spec, with this change's delta applied by its archive, holds to `openspec validate --specs --strict` (Task notes 1.3). Verify `tests/suite t-specs` ends with "0 failed".

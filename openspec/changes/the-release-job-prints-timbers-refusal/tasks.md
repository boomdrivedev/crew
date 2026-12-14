# Tasks

Each check is a moon task run through `tests/suite`: `t-release` and `t-specs` are the `tests` project's end-to-end tests. Submit nothing: Flume submits the place once its last stage delivers.

## 1. A failed publish shows timber's answer

- [x] 1.1 Where `timber publish` exits non-zero, the job `publish` prints `published.json` as timber wrote it and exits with timber's code (design Decision 1; Task notes 1.1). Verify `tests/suite t-release` ends with "0 failed".
- [x] 1.2 `tests/t-release.sh` holds the failing publish's lines, and fails on the job as it stood (design Decision 1; Task notes 1.2). Verify `tests/suite t-release` ends with "0 failed".
- [x] 1.3 The crew-versioning spec, with this change's delta applied by its archive, holds to `openspec validate --specs --strict` (Task notes 1.3). Verify `tests/suite t-specs` ends with "0 failed".

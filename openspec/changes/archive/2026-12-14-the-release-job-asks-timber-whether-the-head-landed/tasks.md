# Tasks

Each check is a moon task run through `tests/suite`: `t-release` and `t-specs` are the `tests` project's end-to-end tests. Submit nothing: Flume submits the place once its last stage delivers.

## 1. The release job asks timber whether the head landed

- [x] 1.1 The job `publish` reads no `Sluice-Tested` trailer and holds no condition, so it runs `timber publish` on each push to main, and its comments say that timber judges the landing (design Decisions 1 and 2; Task notes 1.1). Verify `tests/suite t-release` ends with "0 failed".
- [x] 1.2 `tests/t-release.sh` holds the workflow to each push to main, no step that reads `Sluice-Tested` and no condition, and fails on the four broken copies and on the job as it stood (design Decision 1; Task notes 1.2). Verify `tests/suite t-release` ends with "0 failed".
- [x] 1.3 README says the same, and the crew-versioning spec, with this change's delta applied by its archive, holds to `openspec validate --specs --strict` (Task notes 1.3). Verify `tests/suite t-specs` ends with "0 failed".

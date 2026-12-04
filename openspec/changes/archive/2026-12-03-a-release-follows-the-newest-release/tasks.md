# Tasks

Submit nothing: Flume submits this place.

## 1. A release follows the newest release of its line

- [x] 1.1 `release.sh` names the newest release of the branch's line by version, and reckons the next version and its notes from the commits since that release's commit, a maint line's as its next patch, cutting none at or below it (design Decisions 1 to 5; Task notes 1.1). Verify `tests/suite contract` ends with "0 failed".
- [x] 1.2 The release workflow's version, release and conventional jobs run `release.sh` with the branch they run on, and `release-preview` with main (design Decisions 1 and 2; Task notes 1.2). Verify `tests/suite t-release` ends with "0 failed".
- [x] 1.3 README and `cliff.toml` say how the next version is reckoned on each line (Task notes 1.3). Verify `tests/suite t-docs` ends with "0 failed".
- [x] 1.4 The tests the change affects pass. Verify `tests/suite --affected` ends with "0 failed".

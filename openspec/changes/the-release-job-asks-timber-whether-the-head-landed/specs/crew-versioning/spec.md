## MODIFIED Requirements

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

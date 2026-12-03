## ADDED Requirements

### Requirement: A landing is landed only once GitHub's main holds it
crew SHALL record a bolt landed, close it or take it off its kit's landings card only once its kit's main, as GitHub holds it in crew's own cache, holds the commit the runner's report names it landed at, or holds its work ("A bolt whose work is on its kit's main reads landed"). Where main does not hold that commit, or crew can't tell, its landing SHALL read unknown, naming the commit and why, and nothing SHALL be recorded or closed (`read.1`).

#### Scenario: Main holds Flume's commit
- **WHEN** the runner's report has `z`'s base place over, landed at `a7c3e9f`, and GitHub's main holds `a7c3e9f`
- **THEN** the next read of `z` records its `bolt.submit` landed and its `bolt.land` at `a7c3e9f`, and `z` leaves the plan

#### Scenario: Main does not hold it
- **WHEN** the runner's report has `z`'s base place over, landed at `a7c3e9f`, and GitHub's main, as crew last fetched it, does not hold `a7c3e9f` or `z`'s work
- **THEN** `z`'s landing reads `can't tell its landing: Flume reports it landed at a7c3e9f, which GitHub's main, as crew last fetched it, does not hold`, nothing is recorded, `z` stays in the plan, and `crew bolt land z` is refused in those words

#### Scenario: Main can't be read
- **WHEN** the runner's report has `z`'s base place landed at `a7c3e9f`, and crew can't fetch `z`'s kit's main from GitHub
- **THEN** `z`'s landing reads unknown, naming `a7c3e9f` and why, and nothing is recorded or closed

#### Scenario: A land the merge queue refused at submit
- **WHEN** the runner answered `z`'s land done, and Flume's status of `z`'s base place carries the verdict refused at submit, `the merge queue refused the submission: sluice submit: GitHub's allowance of calls for app 5719968 is spent until 15:56`, waiting on its caller
- **THEN** `z`'s landing reads stopped in those words and is recorded stopped, `z` stays in the plan, ops is asked, and `z`'s row comes back on its kit's landings card with its box, saying what stopped it in those words

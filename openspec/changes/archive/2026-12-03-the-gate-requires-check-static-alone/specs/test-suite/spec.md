## MODIFIED Requirements

### Requirement: The suite runs as one task per test file, in parallel

crew's suite SHALL run as one moon task per `tests/t-*.sh`, each running that one test through `tests/run`, with the tasks run side by side. One command SHALL run every task, the tasks named, or only the tasks a change affects, and sluice SHALL run none of them on a submission to any branch. The live test SHALL NOT be a task.

#### Scenario: Every test runs, side by side
- **WHEN** the whole suite is run on a tree no run has passed
- **THEN** every test but the live one runs as its own task, several at once, and the run ends with `<n> passed (0 replayed), 0 failed`

#### Scenario: The live test stays out
- **WHEN** the whole suite is run with `CREW_TEST_LIVE=1` set
- **THEN** the live test is not run

### Requirement: An agent runs only the tests its change affects

A coder building or fixing a change, and a verify checking one, SHALL run only the tests its change affects, or tests it names, and never the whole suite by hand; sluice SHALL run no test on a submission. CLAUDE.md and the coder's, verify's and construct's briefs SHALL say so, and a change's tasks SHALL end with the tests it affects green, not the whole suite.

#### Scenario: A coder checks its work
- **WHEN** a coder in a unit's place wants to know its change is green
- **THEN** CLAUDE.md tells it to run the suite for the tests its change affects, with uncommitted edits counted, once before its merge, and that sluice runs no test

#### Scenario: A change touching only one test
- **WHEN** a coder's change edits only `tests/t-merge.sh`, on a bolt that holds nothing main doesn't, and it runs the affected tests
- **THEN** only `t-merge` runs

#### Scenario: A bolt that already holds other work
- **WHEN** the bolt already holds a merged change to `plugin/` whose tests passed in a worktree on the host, and a coder's change edits only `tests/t-merge.sh`
- **THEN** the affected tests are every test, `t-merge` runs, and every other test is replayed from that run

### Requirement: A test whose inputs already passed on the host is replayed

A task SHALL be replayed from moon's cache, without running the test, when its inputs are identical to those of a run of the same task that passed on the same host, in any worktree of crew or the main checkout. A run that failed SHALL never be replayed. The command SHALL run every selected task without the cache when asked to, and sluice's run of a submission's required checks SHALL replay nothing.

#### Scenario: A worktree replays another's run
- **WHEN** a coder's run passed every test on a unit's tree, and another worktree of crew on the host runs the suite on the same inputs
- **THEN** every test is replayed

#### Scenario: A submission replays nothing
- **WHEN** a unit is submitted to its bolt, or a bolt to main
- **THEN** sluice runs each `check-static` task the change affects afresh, since crew's policy accepts no replay, and runs no test

#### Scenario: A test-only edit reruns one test
- **WHEN** only `tests/t-merge.sh` changed since a run that passed
- **THEN** only `t-merge` runs, and every other test is replayed

#### Scenario: A change to plugin/ reruns everything
- **WHEN** a file under `plugin/` changed since a run that passed
- **THEN** every test runs

#### Scenario: A failure is not replayed
- **WHEN** a test failed on a tree, and the suite runs again on the same tree
- **THEN** that test runs again

### Requirement: The suite runs every project's checks
`tests/suite` SHALL select every moon project's `check-full` tasks when given no name, take a task of another project than `tests` by `<project>:<task>`, and name such a task `<project>:<task>` in its lines and its failure output.

#### Scenario: Every project's checks in one run
- **WHEN** `tests/suite` runs with no name in a workspace whose project `nix` has a `check-full` task `test` beside the tests' tasks
- **THEN** `nix:test` runs beside them, and the run reports it on a line `ok    nix:test`

#### Scenario: A project's task by name
- **WHEN** `tests/suite nix:test` runs
- **THEN** only `nix:test` runs

#### Scenario: Another project's task fails
- **WHEN** `nix:test` fails
- **THEN** the run names it on a line `FAIL  nix:test` with its output, the other tasks still run, and the command exits non-zero

#### Scenario: Only the flake's files changed
- **WHEN** `tests/suite --affected` runs on a branch whose only edit is under `nix/`
- **THEN** only the project `nix`'s tasks whose inputs hold that file run

### Requirement: The flake's checks are the moon project nix
crew's flake SHALL be the moon project `nix`, whose tasks `format`, `lint`, `typecheck` and `test` are each tagged `check-full`, `format`, `lint` and `typecheck` tagged `check-static` too, and whose checks evaluate the flake offline and read-only, building nothing, with the inputs crew's shell fetched.

#### Scenario: The flake's four checks
- **WHEN** moon lists crew's projects and their tasks in crew's checkout
- **THEN** the project `nix` gives `format`, `lint`, `typecheck` and `test`, each tagged `check-full`, and `format`, `lint` and `typecheck` each tagged `check-static`, which `test` is not

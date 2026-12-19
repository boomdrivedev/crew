# test-suite Specification

## Purpose

How crew's own tests are run: one task per test file, side by side, a test whose inputs already passed replayed instead of run again, the tasks kept in step with the test files, and which tests an agent runs while it works, leaving the whole suite to sluice's run of each submission.

## Requirements

### Requirement: The suite runs as one task per test file, in parallel

crew's suite SHALL run as one moon task per `tests/t-*.sh`, each running that one test through `tests/run`, with the tasks run side by side. One command SHALL run every task, the tasks named, or only the tasks a change affects, and sluice SHALL run none of them on a submission to any branch. The live test SHALL NOT be a task.

#### Scenario: Every test runs, side by side
- **WHEN** the whole suite is run on a tree no run has passed
- **THEN** every test but the live one runs as its own task, several at once, and the run ends with `<n> passed (0 replayed), 0 failed`

#### Scenario: The live test stays out
- **WHEN** the whole suite is run with `CREW_TEST_LIVE=1` set
- **THEN** the live test is not run

### Requirement: A run reports every test and every failure

The command SHALL run every selected task even when one fails. It SHALL print one line per test saying whether it passed, was replayed or failed, then each failing test's output, then how many passed, how many of those were replayed and how many failed, and SHALL exit non-zero when any failed.

#### Scenario: One failure does not stop the others
- **WHEN** one test fails
- **THEN** every other selected test still runs, the failing test is named on a `FAIL  <name>` line with its output, and the command exits non-zero

### Requirement: A task's inputs are everything its test reads

A task's inputs SHALL be everything its test reads from crew's tree: `plugin/`, `tests/run`, `tests/lib.sh`, `tests/stubs/`, crew's devenv files, the test file itself, and every other file of crew's the test reads. Files Python writes while a test runs SHALL NOT be inputs.

#### Scenario: Python's own files change nothing
- **WHEN** a run leaves `__pycache__` files under `plugin/`
- **THEN** the next run on the same tree replays every test that passed

### Requirement: Every test has a task, and the suite refuses when they are out of step

The tasks SHALL be generated from the test files by a script. The suite SHALL refuse to run, naming the test, when a test has no task, when a task has no test, when a task's inputs differ from what the script generates, or when a test reads a file of crew's outside the inputs its task names.

#### Scenario: A new test with no task
- **WHEN** a coder adds `tests/t-new.sh` and runs the suite without generating the tasks again
- **THEN** the suite refuses before running anything, naming `t-new`, and says how to generate the tasks

#### Scenario: A test reads a file its task does not name
- **WHEN** a test reads `$CREW/README.md` and its task's inputs do not include `README.md`
- **THEN** the suite refuses, naming the test and the file

### Requirement: The tests do not collide when run at once

Every test SHALL pass when the whole suite runs in parallel exactly as when it runs serially: no test SHALL share a file, a directory, a port or a process with another test, or depend on finishing within a time that contention can exceed.

#### Scenario: Parallel matches serial
- **WHEN** the whole suite runs once serially through `tests/run` and once as parallel tasks without the cache
- **THEN** both runs pass every test

### Requirement: An agent runs only the tests its change affects

A coder building or fixing a change, and a verify checking one, SHALL run only the tests its change affects, or tests it names, and never the whole suite by hand; sluice SHALL run the fast tier, the logic tier and the mod's cases, and no slow tier on a submission. CLAUDE.md and the coder's, verify's and construct's briefs SHALL say so, and a change's tasks SHALL end with the tests it affects green, not the whole suite.

#### Scenario: A coder checks its work
- **WHEN** a coder in a unit's place wants to know its change is green
- **THEN** CLAUDE.md tells it to run the suite for the tests its change affects, with uncommitted edits counted, once before its merge, and that sluice runs the fast tier and no slow tier

#### Scenario: A change touching only one test
- **WHEN** a coder's change edits only `tests/t-merge.sh`, on a bolt that holds nothing main doesn't, and it runs the affected tests
- **THEN** only `t-merge` runs

#### Scenario: A bolt that already holds other work
- **WHEN** the bolt already holds a merged change to `plugin/` whose tests passed in a worktree on the host, and a coder's change edits only `tests/t-merge.sh`
- **THEN** the affected tests are every test, `t-merge` runs, and every other test is replayed from that run

### Requirement: Every suite on a host shares the host's test slots
Every crew test on a host, whichever worktree, team or suite runs it, SHALL take one of the host's test slots before it runs and hold it until it ends, killed or not, and a test that finds none free SHALL wait its turn. A host SHALL have `CREW_TEST_SLOTS` slots, else its cores less two and at least two; a count that is not a number SHALL be refused. A test started inside another's slot SHALL run in that slot.

#### Scenario: Two tests and one slot
- **WHEN** a host has one slot and a second test starts while the first holds it
- **THEN** the second waits, and runs once the first lets its slot go

#### Scenario: A killed test
- **WHEN** a test holding a slot is killed
- **THEN** its slot is free again for the next test

#### Scenario: No count given
- **WHEN** `CREW_TEST_SLOTS` is not set on a host with ten cores
- **THEN** the host has eight slots

### Requirement: A test waits on a condition, never on the clock
No fixed sleep SHALL decide a test's outcome: a test SHALL wait on the condition it proves, ending as soon as it holds, with a limit that holds on a host loaded far past its cores, ten minutes for a wait on a condition and thirty for a background wait; a test that needs time to have passed SHALL move the time rather than wait for it.

#### Scenario: A follower's tails on a loaded host
- **WHEN** the test of `crew events --follow` runs on a host loaded past its cores and the follower's tails take longer than usual to start
- **THEN** the test waits until they start, up to ten minutes, and passes

#### Scenario: A commit in an earlier second
- **WHEN** a test needs a commit made before a stage began
- **THEN** it backdates the commit rather than sleeping into the next second

### Requirement: The test runners enter crew's shell themselves
`tests/run` and `tests/suite` SHALL run inside crew's devenv shell. Started outside it, with no `DEVENV_ROOT`, each SHALL run itself again under `devenv shell --` from its own checkout, whichever folder it was started from, and go on there. A shell that sets no `DEVENV_ROOT` SHALL stop it, saying so, rather than have it enter again; a host with no devenv SHALL stop it, saying so, before any test runs.

#### Scenario: Started outside the shell
- **WHEN** `tests/run no-such` is started from another folder with no devenv shell in its environment
- **THEN** devenv is run once, from the checkout, as `devenv shell -- <checkout>/tests/run no-such`, and inside it the run says there is no test `t-no-such`

#### Scenario: The suite started outside the shell
- **WHEN** `tests/suite --no-such` is started the same way
- **THEN** devenv is run once as `devenv shell -- <checkout>/tests/suite --no-such`, and inside it the suite prints its usage and exits 2

#### Scenario: A shell that sets no DEVENV_ROOT
- **WHEN** the shell a runner enters sets no `DEVENV_ROOT`
- **THEN** the runner exits 2, saying devenv shell set no `DEVENV_ROOT`, and devenv was run once

#### Scenario: No devenv on the host
- **WHEN** a runner is started outside the shell on a path with no devenv
- **THEN** it exits 2, saying devenv is not on the host's path, and runs nothing

### Requirement: An agent runs crew's tools through the shell per command
CLAUDE.md SHALL name how an agent runs crew's application tools, through crew's shell per command, `devenv shell -- <command>`; no role brief and no crew skill SHALL name it, since how a kit's tools are run is the kit's CLAUDE.md's to say (`tests.7`).

#### Scenario: The docs are checked
- **WHEN** crew's suite runs
- **THEN** it fails if CLAUDE.md does not hold `devenv shell -- `, or if any role brief or crew skill does

### Requirement: A worktree stays clean of the shell's working files
A crew checkout SHALL carry an `.envrc` that enters crew's devenv shell, for a person whose shell runs direnv, and SHALL ignore devenv's and direnv's working files and the tests' `.venv`, so entering the shell per command never leaves a worktree with untracked files.

#### Scenario: The checkout is checked
- **WHEN** crew's suite runs
- **THEN** it fails unless `.envrc` holds `use devenv` and `.gitignore` holds `.devenv/`, `.direnv/`, `tests/.venv/` and `!.envrc`

### Requirement: A test whose inputs already passed on the host is replayed

A task SHALL be replayed from moon's cache, without running the test, when its inputs are identical to those of a run of the same task that passed on the same host, in any worktree of crew or the main checkout. A run that failed SHALL never be replayed. The command SHALL run every selected task without the cache when asked to, and sluice's run of a submission's required checks SHALL replay nothing.

#### Scenario: A worktree replays another's run
- **WHEN** a coder's run passed every test on a unit's tree, and another worktree of crew on the host runs the suite on the same inputs
- **THEN** every test is replayed

#### Scenario: A submission replays nothing
- **WHEN** a unit is submitted to its bolt, or a bolt to main
- **THEN** sluice runs each `check-static` and `check-fast` task the change affects afresh, since crew's policy accepts no replay, and no slow tier

#### Scenario: A test-only edit reruns one test
- **WHEN** only `tests/t-merge.sh` changed since a run that passed
- **THEN** only `t-merge` runs, and every other test is replayed

#### Scenario: A change to plugin/ reruns everything
- **WHEN** a file under `plugin/` changed since a run that passed
- **THEN** every test runs

#### Scenario: A failure is not replayed
- **WHEN** a test failed on a tree, and the suite runs again on the same tree
- **THEN** that test runs again

### Requirement: A test's slot is free once the test has ended
A test's slot SHALL be held by its runner alone, in no process the test starts, so that the slot is free once the test has ended, whatever the test left running.

#### Scenario: A test that leaves a process running
- **WHEN** a test starts a process in the background, as `t-journey-board` starts crew's board follower, and ends without ending it
- **THEN** no file the process holds open is the slot's, and the slot is free once the test has ended

### Requirement: What a test leaves running ends with it
What a test leaves running in its process group SHALL be ended once the test ends, passed or failed: sent SIGTERM, and SIGKILL when it is still there five seconds later. The runner SHALL exit as the test did. A signal that stops the runner SHALL end the test and what it left, and a runner killed outright SHALL take them with it. A card's crit reading, which crew starts in a session of its own, SHALL end once the test's shell has.

#### Scenario: A process left running
- **WHEN** a test starts a process in the background and exits 3 without ending it
- **THEN** the process is ended and the runner exits 3

#### Scenario: A process that ignores SIGTERM
- **WHEN** a process a test left running ignores SIGTERM
- **THEN** it is sent SIGKILL and ends

#### Scenario: A stopped runner
- **WHEN** the runner of a test that is still running is sent SIGTERM
- **THEN** the test and what it started end, the runner exits 143, and the slot is free

#### Scenario: A killed runner
- **WHEN** the runner of a test that is still running is killed with SIGKILL
- **THEN** the slot is free for the next test, and the test and what it started end

#### Scenario: A card's session
- **WHEN** a test that started a card's crit reading, in a session of its own, ends while the reading waits on no decision
- **THEN** the reading ends, writing no decision

### Requirement: A follower's round is counted from its own first read
A test that counts what crew's follower read in one round SHALL count from that round's own first read, and SHALL wait for that round's own frames, so that a read an earlier round made late is never counted as the round's.

#### Scenario: A quiet tick on a loaded host
- **WHEN** `t-journey-board` signals the board follower's clock with nothing moved, and a read of an earlier round reaches the reads log after the log was emptied but before the tick's fetch of wldn's state branch
- **THEN** the tick's count starts at its fetch and holds one fetch, no git, no gather and one stamp of the box, and the check fails only when the tick itself reads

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

### Requirement: crew's shell carries the flake's tools and inputs
crew's devenv shell SHALL carry nix, nixfmt, statix and deadnix, from its own nixpkgs, and SHALL give `CREW_FLAKE_INPUTS`, the store path of each input `flake.lock` locks, fetched by the shell, so the flake's checks read them with no network.

#### Scenario: The flake's tools
- **WHEN** a contract case runs inside crew's shell
- **THEN** `nix`, `nixfmt`, `statix` and `deadnix` are on its path from the Nix store, and `CREW_FLAKE_INPUTS` names, for each input of `flake.lock`, a store path that exists

### Requirement: crew's shell carries its system tools and activates proto's pins, and its tests run on its Python
crew's devenv shell SHALL carry proto, jq and recutils as its system tools. Entering it SHALL install the tools crew's `.prototools` pins, by a devenv task run before the entry and only when one is missing from crew's proto home, and SHALL activate them: moon at the version crew pins, Python at the minor the hosts run crew on, and uv.
crew's tests SHALL run on that Python, with pytest from `tests/pyproject.toml`, locked in `tests/uv.lock` and synced by moon.

#### Scenario: The tests' Python
- **WHEN** crew's logic tier runs as a moon task inside crew's shell
- **THEN** its `python3` is Python 3.13 with pytest importable

#### Scenario: moon's version
- **WHEN** `moon --version` runs inside crew's shell, as a task of crew's contract tier does
- **THEN** it prints the version `.prototools` pins, installed by proto under crew's own proto home

#### Scenario: A moon of the user's
- **WHEN** the user's own proto or moon home holds an older moon
- **THEN** no moon task of crew's runs it

### Requirement: The toolchain crew's policy names only activates, and crew declares it like any kit
The toolchain crew's policy names, `devenv print-dev-env`, SHALL only activate: the script it prints SHALL install nothing. In a working copy sluice equips, sluice's equip installs crew's `.prototools` pins (sluice 147; kit standard toolchain.8).
crew SHALL declare its own toolchain and runner in `.config/sluice.toml` like any kit.

#### Scenario: The toolchain crew's policy names only activates
- **WHEN** the command `.config/sluice.toml` names as its `[tests]` toolchain is run in crew's checkout
- **THEN** the script it prints activates proto's pins and runs no `proto install`

### Requirement: crew's specs pass openspec's strict validation
crew's suite SHALL hold every spec under `openspec/specs/` to `openspec validate --specs --strict`, run in crew's checkout by the OpenSpec crew's devenv shell pins, as the end-to-end test `t-specs`, so a requirement past openspec's 500 characters, or one with no SHALL, MUST or scenario, fails the merge whose change brought it. `t-specs` SHALL first find, in scratch specs of its own, a requirement of 501 characters refused and one of 500 taken. Open changes SHALL be outside it.

#### Scenario: crew's specs as they stand
- **WHEN** `tests/suite t-specs` runs in crew's checkout
- **THEN** `openspec validate --specs --strict` passes every spec under `openspec/specs/`, and the test passes

#### Scenario: A requirement one character past the limit
- **WHEN** `t-specs` validates its scratch spec whose one requirement is 501 characters, and the one whose requirement is 500
- **THEN** openspec's strict validation refuses the first and takes the second

### Requirement: crew's shell pins OpenSpec at the family's release
crew's devenv shell SHALL carry OpenSpec at the family's release, the one the family's kits pin, built from its tag, and crew's tests SHALL run on it and on no host's own: `t-specs` validates crew's specs with it, and `t-stage-facts` holds gather.py's reading of a change's tasks, planning and open tasks to it, first checking that the openspec it compares with is the release `devenv.nix` pins.

#### Scenario: A host whose own openspec is another release
- **WHEN** `tests/suite t-stage-facts` runs on a host whose own openspec is not the release crew's `devenv.nix` pins
- **THEN** the openspec the test compares with answers `--version` with the pinned release, and crew's reading agrees with it in every case, a ten-digit ordered marker among them

#### Scenario: A shell that has lost the pin
- **WHEN** the openspec on the shell's path answers `--version` with a release other than `devenv.nix`'s `openspecVersion`
- **THEN** `t-stage-facts` fails before its cases, naming the release it found

### Requirement: The plugin's checks are the moon project plugin
crew's plugin SHALL be the moon project `plugin`, whose tasks `format`, `lint` and `typecheck` are each tagged `check-full` and `check-static`, and whose inputs are the plugin's Python, the modules under `plugin/lib/` and the hooks written in Python, with the settings of the tool each runs, so every change to that Python affects the checks sluice requires.

#### Scenario: The plugin's three checks
- **WHEN** moon lists crew's projects and their tasks in crew's checkout
- **THEN** the project `plugin` gives `format`, `lint` and `typecheck`, and each is tagged `check-full` and `check-static`

### Requirement: crew's shell carries the plugin's ruff and mypy
crew's devenv shell SHALL carry ruff and mypy, from its own nixpkgs, which the project `plugin`'s format and lint, and its type check, run.

#### Scenario: The plugin's tools
- **WHEN** a contract case runs inside crew's shell
- **THEN** `ruff` and `mypy` are on its path from the Nix store

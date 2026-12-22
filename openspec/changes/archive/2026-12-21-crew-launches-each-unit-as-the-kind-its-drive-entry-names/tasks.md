# Tasks

## 1. The requests file takes a kind's identity

- [x] 1.1 `requests.rec`'s descriptor takes `<source>/<name>@<version>` in `Kind` beside `change`, `chore`, `fix` and `crew/bolt`, and an older descriptor brought in step takes it too (design Decision 3; Task notes 1.1): verify `devenv shell -- moon run tests:test-files -- tests/contract/test_recfix.py` passes.
- [x] 1.2 crew's rules refuse crew's bolt kind at any version on work that is not a bolt's base place (design Decision 3; Task notes 1.2): verify `devenv shell -- moon run tests:test-files -- tests/py/test_runner.py` passes.

## 2. A unit launches as its drive's `unit_kind`

- [x] 2.1 `runner.reach` launches each unit as the drive's `unit_kind` and each chore as `chore`, `reach_places` passing the drive entry's `unit_kind`, and the test fleet's madswan names `change` (design Decision 4; Task notes 2.1): verify `devenv shell -- moon run tests:test-files -- tests/py/test_cross.py` passes.
- [x] 2.2 A write that would launch a unit with no launch standing, for a drive that names no `unit_kind`, is refused naming the drive and the key with nothing appended, while a drop and a chore's launch go on (design Decision 4; Task notes 2.2): verify `devenv shell -- moon run tests:test-files -- tests/py/test_cross.py tests/py/test_runner.py` passes.
- [x] 2.3 Every drive of the end-to-end tests' teams files names `unit_kind` `change` (Task notes 2.3): verify `tests/run t-journey-cross` ends with "0 failed".
- [x] 2.4 Every fleet a logic case launches units under names `unit_kind` `change`, so each case that starts a bolt or adds a unit to a started one reads as before (Task notes 2.4): verify `devenv shell -- moon run tests:test-files -- tests/py/test_bolt_commands.py tests/py/test_bolt_submissions.py tests/py/test_chores.py tests/py/test_landing.py tests/py/test_proposal_card.py tests/py/test_proposals.py tests/py/test_rail.py tests/py/test_unit_commands.py` passes.
- [x] 2.5 `runner.unkinded`'s return in `plugin/lib/runner.py` stands as ruff formats it: verify `devenv shell -- moon run plugin:format` passes.

## 3. The teams file's `unit_kind`

- [x] 3.1 `crew.fleet_of` loads an entry with no `unit_kind` or with `change` or a kind's identity, and refuses any other value naming the drive, `unit_kind` and the fix, and README and the crew skill say what the key is (design Decision 2; Task notes 3.1): verify `devenv shell -- moon run tests:test-files -- tests/py/test_teams.py` passes.

## 4. The host module writes `unit_kind` `change`

- [x] 4.1 The host module writes `unit_kind = "change"` into each drive's entry, a host's own value winning, the runner's account taking none, and the three pinned files hold it (design Decision 5; Task notes 4.1): verify `devenv shell -- moon run nix:test` passes.
- [x] 4.2 crew loads each pinned file of the host module with each drive's `unit_kind` `change` (Task notes 4.2): verify `devenv shell -- moon run tests:test-files -- tests/py/test_module_file.py` passes.

## 5. The planner's brief

- [x] 5.1 The planner's brief sends the planner to plugin-openspec's `change-or-fix` skill for whether work is a unit, a fix or a chore, and keeps no copy of that rule (design Decision 7; Task notes 5.1): verify `tests/run t-briefs` ends with "0 failed".

## 6. `crew drive set` requires `--unit-kind`

- [x] 6.1 `crew drive set` takes `--unit-kind`, given once, required, with no default and checked as the load checks `unit_kind`, writes it into the drive's entry, and its usage, README and the crew skill name it (design Decision 8; Task notes 6.1): verify `devenv shell -- moon run tests:test-files -- tests/py/test_drive_set.py` passes and `tests/run t-drive-set` ends with "0 failed".

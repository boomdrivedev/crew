# Tasks

Run each check as written from the worktree's root. Submit nothing: Flume submits the place once its last stage delivers.

The code waits on Boomdrive. The runner's report of a drive's cloud drive comes from boomdrive's unit `the-runner-reports-the-cloud-drive-each-configured-drive-goes-to`. Task 1.1 checks that boomdrive's main carries it. Until it does, the code stage stops short at 1.1 with nothing changed, and the planner retries the code stage once the unit has landed.

## 1. Boomdrive's report

- [x] 1.1 Boomdrive's main writes the runner's drive in `drive.rec`, and every later task uses the file, record and fields it names (design, Context and Risks; Task notes 1.1): verify `gh api repos/boomdrivedev/boomdrive/contents/crates/boomdrive-crew/src/write.rs -H 'Accept: application/vnd.github.raw' | grep -A6 '%rec: Drive'` shows `%allowed: Drive Target`, and otherwise stop short with `flume needs "boomdrive's main does not carry the runner's drive report yet"`.

## 2. Reading the runner's drive

- [x] 2.1 `runner.DRIVE` is the descriptor boomdrive's main writes for `drive.rec`, and `runner.host_read` reads its Drive record's `Target` as `drive`, `None` where the branch reports none and never from a place's status (design, Decision 3; Task notes 2.1): verify `devenv shell -- moon run tests:test-files -- tests/py/test_runner.py` passes.
- [x] 2.2 `runner.boom_drive` gives a start's Boom drive from one runner's facts: `local` with no branch or no reported drive, the reported value otherwise, and a refusal for a `runner.rec` or `drive.rec` it cannot read or a value that is no name (design, Decision 3; Task notes 2.2): verify `devenv shell -- moon run tests:test-files -- tests/py/test_boom_drive.py` passes.
- [x] 2.3 `plan.start_drive` reads `runner.rec` and `drive.rec` alone at the tip of the runner of the drive's machine that the start's fetch brought, checked by recfix, with no fetch of its own, and hands them to `runner.boom_drive` (design, Decision 2; Task notes 2.3): verify `devenv shell -- moon run tests:test-files -- tests/contract/test_recfix.py -k start_drive` passes.

## 3. The start and the resume

- [x] 3.1 `crew.launch_shell` gives `BOOM_DRIVE` from `plan.start_drive` before Flume is asked, `crew-role` exports it, and a change of the drive leaves the launch digest as it was (design, Decisions 4 and 5; Task notes 3.1): verify `devenv shell -- moon run tests:test-files -- tests/py/test_teams.py -k TestHostInstructionsAtStart` passes.
- [x] 3.2 A main-level role started by `crew-role` runs with `BOOM_DRIVE` set to the drive the box's runner reports, `local` where it reports none or only another host's runner carries the drive, and no start where its `runner.rec` or `drive.rec` can't be read (design, Decisions 2 to 4; Task notes 3.2): verify `tests/suite roles` ends with "0 failed".
- [x] 3.3 crew's SessionStart hook records `BOOM_DRIVE` and gives it back with `CREW_AGENT`, `CREW_LABEL` and `SLUICE_AGENT` to a session herdr resumes on its main level's host, and gives none from a record that holds none (design, Decision 6; Task notes 3.3): verify `tests/suite session-hook` ends with "0 failed".

## 4. The how-to

- [ ] 4.1 README's paragraphs on `crew-role` and on herdr's resume say that a standing role starts with `BOOM_DRIVE`, the drive the runner on its machine reports, else `local`, refused where its `runner.rec` or `drive.rec` can't be read, and that herdr's resume gives it back (design, Decision 4; Task notes 4.1): verify `tests/suite docs` ends with "0 failed".

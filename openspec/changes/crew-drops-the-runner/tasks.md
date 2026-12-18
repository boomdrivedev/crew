# Tasks

## 1. The carry's decisions

- [x] 1.1 `plugin/lib/carry.py` gives each request's command line, reads Flume's or sluice's exit as its answer, holds a launch whose `After` launches have not landed, finds a launch's place by its mark, and finds a `Repo`'s kept folder, with the standard library alone (design Decisions 1 and 4; Task notes 1.1); passes `devenv shell -- moon run tests:test-files -- tests/py/test_carry.py`.
- [x] 1.2 `carry.drive_of` gives the cloud drive a launch names and `drive.rec`'s target, from the drive's `cloud_id` and the host's `host.toml` files (design Decision 5; Task notes 1.2); passes `devenv shell -- moon run tests:test-files -- tests/py/test_carry.py -k drive`.
- [x] 1.3 `carry.report` gives the new text of each file of `<label>/runner/<host>` that a pass changed, each under `runner.py`'s descriptor byte for byte, keeping a tidied place's last status (design Decisions 1 and 6; Task notes 1.3); passes `devenv shell -- moon run tests:test-files -- tests/py/test_carry.py -k report`.
- [x] 1.4 `carry.confirms` gives the keys owed to `crew` and to `boomdrive` of each place whose status a pushed commit holds, in Flume's order (design Decision 6; Task notes 1.4); passes `devenv shell -- moon run tests:test-files -- tests/py/test_carry.py -k confirm`.
- [x] 1.5 `carry.role_runs` launches a role that runs on demand while it is wanted and no run stands, and declares its run done once its turn delivered (design Decision 7; Task notes 1.5); passes `devenv shell -- moon run tests:test-files -- tests/py/test_carry.py -k role`.
- [x] 1.6 `runner.carry_due` says whether a drive holds work to carry: an unanswered request, a launch answered `held`, a place not over, a standing preview, a role run wanted or standing, or an owed raise (design Decision 2; Task notes 1.6); passes `devenv shell -- moon run tests:test-files -- tests/py/test_carry.py -k due`.
- [x] 1.7 `carry.confirms` gives each end owed to `crew` or `boomdrive` in every status the host's branch holds, less those a pass confirmed, `carry.still_confirmed` and `carry.confirmed_of` keep and read back what was confirmed, and `runner.carry_due` counts an end not confirmed (design Decisions 2 and 6; Task notes 1.7); passes `devenv shell -- moon run tests:test-files -- tests/py/test_carry.py -k "confirm or due"`.
- [x] 1.8 `carry.report` writes `drive.rec` at every write of the host's branch, `local` where the drive has no cloud drive (design Decision 5; Task notes 1.8); passes `devenv shell -- moon run tests:test-files -- tests/py/test_carry.py -k report`.

## 2. The pass and its command

- [x] 2.1 `crew _carry <label>` runs one pass on the drive's machine, forwarded there from another host, under crew's lock and the runner's, carrying each unanswered request in order and reading each place not over, then writing the host's branch in one commit, then confirming (design Decisions 2, 3, 4, 6 and 8; Task notes 2.1); passes `devenv shell -- moon run tests:test-files -- tests/py/test_carry.py -k pass`.
- [x] 2.2 The pass's write makes `<label>/runner/<host>` on a bare remote, is applied again on the new tip after a refused push, and carries nothing while another process holds either lock (design Decisions 3 and 8; Task notes 2.2); passes `devenv shell -- moon run tests:test-files -- tests/contract/test_carry.py`.
- [x] 2.3 Stub flume answers each act the carry runs and stub sluice each preview command, from scripted answers, each call logged (design Decision 4; Task notes 2.3); passes `devenv shell -- moon run tests:test-files -- tests/py/test_carry.py` and `tests/suite t-flume-source`.
- [x] 2.4 `tests/t-carry.sh` proves `crew _carry`'s wiring: a start's launches carried in order and answered on the host's branch, a second run carrying nothing, nothing carried while the runner's lock is held, and no plan write pushing the host's branch, with `tests/moon.yml` remade by `tests/moon-tasks` (design Decisions 2 and 3; Task notes 2.4); Verify `tests/suite t-carry` ends with "0 failed".
- [x] 2.5 README, `plugin/skills/crew/SKILL.md`, `plugin/skills/setting-up-crew/SKILL.md`, the usage header of `plugin/bin/crew` and the briefs say crew carries its requests itself and list `crew _carry` (design Decision 1; Task notes 2.5); Verify `tests/suite t-docs t-help` ends with "0 failed".
- [x] 2.6 The pass confirms after its write, pushed or not, each end `carry.confirms` gives, says a confirm refused or unrun and leaves its keys for a later pass, confirms nothing while a place's status could not be read, and keeps what it confirmed in `carry-<label>.confirmed`, which the follower's `carry_key` reads (design Decision 6; Task notes 2.6); passes `devenv shell -- moon run tests:test-files -- tests/py/test_carry.py -k pass`.
- [x] 2.7 `runner.py`'s docstring and `REQUESTS` comment and `plan.beside`'s docstring say crew's carry writes the host's branch (Task notes 2.7); passes `devenv shell -- moon run plugin:format plugin:lint plugin:typecheck`.

## 3. The follower and the landings

- [x] 3.1 The host's follower starts `crew _carry <label>` for each drive of its host that holds work to carry, after the drive's branch moves and at each tick, never two of one drive and never waiting for it (design Decision 2; Task notes 3.1); passes `devenv shell -- moon run tests:test-files -- tests/py/test_board.py -k carry`.
- [x] 3.2 A pass whose push changed a place raises the landings due by `crew _reported`'s steps, and a refused raise stays owed until a later pass raises it (design Decision 8; Task notes 3.2); passes `devenv shell -- moon run tests:test-files -- tests/py/test_reported.py`.

## 4. crew's flake runs no runner

- [x] 4.1 The runner's modules declare no agent, unit, package, file, link, signing or keep step of the runner's, `package` and `logFile` fail evaluation where set, `dataDir` is under the home alone, and each key only the runner read gives a warning (design Decision 9; Task notes 4.1); Verify `devenv shell -- moon run nix:test` ends with no `nix:` failure line.
- [x] 4.2 The host module gives no `control_plane` and no account `cloud_id`, and the activation runs `unlink` on both platforms and `stop` on NixOS in place of `link` and `keep` (design Decision 9; Task notes 4.2); Verify `devenv shell -- moon run nix:test` ends with no `nix:` failure line.
- [x] 4.3 `flake.nix` and the modules' header comments say crew's flake runs no runner and cite `a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa` (design Decision 9; Task notes 4.3); passes `devenv shell -- moon run nix:format nix:lint`.

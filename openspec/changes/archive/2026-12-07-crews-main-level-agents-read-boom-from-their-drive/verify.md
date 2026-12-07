# Verify: crews-main-level-agents-read-boom-from-their-drive

Verified on `change/crews-main-level-agents-read-boom-from-their-drive` at `2f2b1836`, 2026-12-07.

**Verdict: archived.** Crew's checks pass, OpenSpec's checks pass, and the work meets every requirement and scenario of the two deltas.

## Crew's checks

Run once, as `tests/suite nix:format nix:lint nix:typecheck nix:test logic contract roles session-hook docs`, from the worktree's root:

| Task | Outcome |
|---|---|
| `nix:format` | ok (replayed) |
| `nix:lint` | ok (replayed) |
| `nix:typecheck` | ok |
| `nix:test` | ok |
| `tests:logic` | ok |
| `tests:contract` | ok |
| `tests:t-roles` | ok |
| `tests:t-session-hook` | ok (replayed) |
| `tests:t-docs` | ok (replayed) |

Summary line: `9 passed (4 replayed), 0 failed`. A replayed task is one whose inputs are identical to a run that passed on this host (`tests.9`).

What I ran:

- the gate's `check-static` tasks: `nix:format`, `nix:lint` and `nix:typecheck`
- the flake's `nix:test`
- the logic tier, which holds `tests/py/test_runner.py`, `test_boom_drive.py` and `test_teams.py`
- the contract tier, which holds `tests/contract/test_recfix.py`'s `start_drive` cases
- `t-roles`, `t-session-hook` and `t-docs`, the end-to-end tests the tasks name

I left out `tests/suite --affected` and the whole suite. CLAUDE.md forbids running them by hand (the user's word of 2026-12-03).

## OpenSpec

- `openspec instructions apply --change crews-main-level-agents-read-boom-from-their-drive --json`: state `all_done`, 8 of 8 tasks ticked.
- `openspec validate crews-main-level-agents-read-boom-from-their-drive --strict`: "Change 'crews-main-level-agents-read-boom-from-their-drive' is valid".

Every tick holds:

- **1.1:** `crates/boomdrive-crew/src/write.rs` on boomdrive's main has `DRIVE` with `%allowed: Drive Target`, read with `gh api` today.
- **2.1:** `runner.DRIVE` is that descriptor byte for byte.
- **2.2 to 4.1:** each check the task names is in the run above. These are 2.1 and 2.2 in the logic tier, 2.3 in the contract tier, 3.1 in the logic tier, 3.2 in `t-roles`, 3.3 in `t-session-hook` and 4.1 in `t-docs`.

## Requirements and scenarios

Each scenario of the two deltas has a case, and every case passed in the run above.

- **drive-state**, "crew reads the drive a runner reports from its drive.rec":
  - Its six scenarios are cases of `TestHostReadDrive` in `tests/py/test_runner.py`: a cloud drive, local, no `drive.rec`, the descriptor alone, places that name other drives, and two Drive records or one naming another drive.
  - `host_read` takes `Target` as written and reads no place's status for it.
  - The follower reads `drive.rec` with the other runner files, because it is in `runner.FILES`.
- **main-level**, "A main-level role starts with BOOM_DRIVE set to its drive as the runner reports it":
  - "The runner reports a cloud drive" is in `t-roles` (`wldn-design`, `boom <cloud>`), `test_boom_drive.py` and `test_teams.py`.
  - "The runner reports local" is in `test_boom_drive.py`.
  - "The runner reports no drive" is in `t-roles` (`wldn-ops` after the box's `drive.rec` is removed) and `test_boom_drive.py`.
  - "No runner on the machine carries the drive" is in `t-roles`: `wldn-operator` starts with `local` while only mac-studio's runner reports a drive. It is also in `test_boom_drive.py`, and `test_recfix.py` proves that another host's runner is not read.
  - "A resumed role" is in `t-roles` (`wldn-design resume`, `boom <cloud>`).
  - `test_recfix.py` proves the read happens at the tip that the start's own fetch brought, with no fetch of its own (`plan.12`).
- **main-level**, "A main-level role whose runner crew cannot read is not started":
  - "A runner.rec that can't be read" is in `t-roles`: two Runner records refuse the start, naming `wldn/runner/chuck-herdr-alpha` at its tip, and no claude starts. It is also in `test_recfix.py` and `test_boom_drive.py`.
  - "A drive.rec that can't be read" is in `test_boom_drive.py`, for two Drive records, another drive, and recfix's refusal. It is also in `test_recfix.py`, for a missing `Target`.
  - "A drive that is no name" is in `test_boom_drive.py`, for `Boom Drive` and the rule `code.4`.
  - `test_teams.py` proves the refusal comes before Flume is asked.
- **main-level**, "A main-level session herdr resumes gets its BOOM_DRIVE back":
  - "herdr resumes the design agent" is in `t-session-hook`: the record holds `BOOM_DRIVE`, and the resume's env file exports it beside `CREW_AGENT`, `CREW_LABEL` and `SLUICE_AGENT`.
  - "A session recorded before crew gave a drive" is in `t-session-hook`: sid-1's record holds none, and its env file is exactly the three variables.
  - "Resumed off its host" is in `t-roles`'s replay on mac-studio, run with `-u BOOM_DRIVE`, whose env file stays empty.
- **main-level**, "A change of the runner's reported drive reaches an agent at its next start":
  - `test_teams.py`'s `test_a_change_of_the_drive_leaves_the_launch_digest_as_it_was` proves it. The digest is the same for starts with `local` and with the cloud drive, and each start gives its own `BOOM_DRIVE`.
  - `BOOM_DRIVE` is no part of `launch_digest`, so the change makes no agent due a restart (`teams.19`).

## Rules

- The change touches nothing under `docs/architecture/` or `docs/adr/` (`docs.7`).
- It changes nothing the agents' views draw (`code.8`): the runner reading's new `drive` key reaches no view, and the logic tier's board cases pass.
- `runner.boom_drive` is a decision of facts alone. `plan.start_drive` is the thin read around it (`code.7`). Its case is in the logic tier and the read's is in the contract tier (`tests.4`, `tests.11`).
- Every commit since the proposal is a Conventional Commit (`code.6`).

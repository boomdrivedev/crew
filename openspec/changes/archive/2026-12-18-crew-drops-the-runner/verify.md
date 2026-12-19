# Verify: crew-drops-the-runner

Verified at 6f0e9ea0 on `change/crew-drops-the-runner`, against `bolt/crew-launches-its-places-through-flume` at 914d870, on 2026-12-18.

**Outcome: archived.** The repository's checks pass, OpenSpec's validation passes, every task is done, and the work meets each requirement and scenario of the change's specs.

## The repository's checks

`sluice exec bolt/crew-launches-its-places-through-flume`, run once, with no command after it: "passed: 6 tasks", its results recorded under their keys for 6f0e9ea.

| Task | Outcome |
|---|---|
| `plugin:format` | passed: "23 files already formatted" |
| `plugin:lint` | passed: "All checks passed!" |
| `plugin:typecheck` | passed: "Success: no issues found" in each of its five runs |
| `nix:format` | passed |
| `nix:lint` | passed |
| `nix:typecheck` | passed: "nix: typecheck: every case holds" |

No other suite or tier was run. The tasks' own checks (`tests:test-files`, `tests/suite t-carry`, `nix:test`) are not gates, so their cases were read against the scenarios rather than run.

## OpenSpec

- `openspec instructions apply --change crew-drops-the-runner --json` gives `state` `all_done`: 24 of 24 tasks done.
- `openspec validate crew-drops-the-runner --strict` gives "Change 'crew-drops-the-runner' is valid".
- No requirement of the deltas, added or modified, holds more than 500 characters above its first scenario, so the specs the archive makes hold to `openspec validate --specs --strict`.

## Requirements against the work

Each requirement was read against the diff from the bolt, and against Boomdrive v0.64.1 where the design names it as the source.

### request-carry

- **crew carries a drive's requests on the drive's machine.** Met. `carry_cmd` calls `forwarded` to the drive's machine, and `plugin/bin/crew` runs `_carry` through `one`. In `t-carry`, the pass runs on the box and not on mac-studio.
- **The runner the specs name is crew's carry.** Met. The pass reads the six files the runner wrote and keeps each answer and place as its own. `marked` accepts `boomdrive:<label>/<n>`.
- **Each request is answered once, in order.** Met. `runner.carry_pending` sorts by number, skips each request that has an answer, and carries a `held` launch again.
- **A launch is Flume's launch in the repository's kept folder.** Met. `carry.argv` gives `--repository <folder>`, each field's flag, each `Recipient` and then `crew`, `--brief-file`, and `--mark crew:<label>/<n>`. `carry_run` removes the brief once Flume answers.
- **A launch whose repository is not kept is refused.** Met. `carry.folder` refuses a repository no kept folder names, and a name two kept repositories share, naming both. Nothing is cloned.
- **A launch waits on the launches it names to land first.** Met. `carry.held` gives "waits on" each launch with where it stands, and the launch is carried again at each pass.
- **A launch Flume already holds is not launched again.** Met. Before each launch, the pass runs `flume --json status <kind>--<name> --repository <folder>`, and `carry.marked` reads crew's mark or the runner's.
- **An act is Flume's command on its launch's place.** Met. A land is `retry <place> --submission`, a hold `hold <place> --waiting --for=<bound>s -- <words>`, and an act on a launch with no place is refused, naming the launch.
- **A drop of a place whose agent is not quiet is asked again with force.** Met. `carry.answer` gives no answer, the drop goes into `carry-<label>.force`, and the next pass adds `--force`.
- **Flume's exit decides the answer.** Met. Exit 0 is `launched` or `done`, exit 1 `refused` with Flume's reason, and any other exit, or none, no answer, said in one line.
- **A launch goes to the drive's cloud drive where the host knows it.** Met. `carry.drive_of` takes the `cloud_id` where a `host.toml` names it, else the drive that registers the most repositories, and none on a tie. `carry.report` writes `drive.rec` at every write, `local` where no drive is known (`test_a_first_pass_on_a_host_with_no_branch_writes_runner_rec_and_drive_rec_alone`, `test_a_branch_with_no_drive_rec_takes_one_at_its_next_write`; the contract case's first write holds `drive.rec` giving `local`).
- **A pass reads each place that is not over, one at a time.** Met. The pass runs `flume --json status <place>` for each place not over, and for each place a confirm is owed for; a refusal keeps the place's last status. A tidied place over is not read.
- **A pass confirms each end it has recorded.** Met in each scenario. `carry.confirms(fresh, held)` gives each end Flume's status read this pass owes `crew` or `boomdrive` that the branch's status of the place owes too, in the fresh feed's order. The branch's recorded ends that Flume's answer does not give are no work, so a branch holding the runner's stale owed ends gives no read, no confirm and no due (`test_a_branch_holding_the_runners_stale_owed_ends_gives_the_carry_no_work`, `..._is_not_due`). A refused or unrun confirm keeps its places in `carry-<label>.confirms` (`carry.pending`), and the next pass reads each again, over or not, and confirms what Flume then owes (`test_a_confirm_flume_refuses_is_made_again_once_its_place_is_read_again`). While a status read exits other than 0 or 1, no end is confirmed, the places stay pending, and a place Flume holds no more stops nothing (`test_no_end_is_confirmed_while_a_places_status_could_not_be_read`).
- **A role that runs as its kind is launched while it is wanted.** Met. `carry.role_runs` launches the role's kind in its stream while `asks.wanted` holds and no run stands, records the run under its address, and runs `flume --json done` once its turn delivered.
- **A preview is sluice's in the repository's kept folder.** Met. `sluice preview <branch> <revision> --json` and `sluice release <name> --json` run in the kept folder, and `sluice previews --json` once for each folder.
- **A pass writes the host's branch in one commit.** Met. One `land()` on `<label>/runner/<host>`; `runner.rec` names the host and `crew <version>`; a refused push is replayed (contract `test_carry.py`); a pass that changes nothing writes nothing.
- **A pass raises the landings due after a report whose places changed.** Met. `carry.raise_due` and `reported_steps`, a refused raise kept in `carry-<label>.owed` and raised again.
- **A pass carries nothing while a runner or another pass holds its lock.** Met. `carry_locks` takes both locks with `flock` and no wait, and says which is held; `t-carry` holds the runner's lock.
- **The follower starts a pass while the drive holds work to carry.** Met. `runner.carry_due` counts a confirm owed beside its other conditions; `carry_key` holds the confirms file's text, so the follower reads again once it moves; `Follower.carry` starts each pass with `Popen`, without waiting, and never two of one drive.

### host-runner

- **The host module declares the runner's options where Boomdrive's module did.** Met. `package` and `logFile` are removed with `mkRemovedOptionModule`, whose message says crew carries its requests.
- **No module of crew's runs a runner.** Met. `darwin.nix` and `nixos.nix` declare no agent, unit, file, link, signing or package of the runner's.
- **The accounts refuse what crew's modules cannot read.** Met. The two checks of crew's drives run under an account naming `crew`, as the requirement now states; the warnings name a key of `settings` but `repository_root` and a drive's `cloud_id`, and none names `control_plane` (`nix/tests/runner-values.nix`).
- **The clones' folders are where the runner left them.** Met. `dataDir` is read-only under the home, and `cloneDirs` is `<dataDir>/repositories/<owner>/<name>`.
- **The activation removes crew's link of the runner's file.** Met. `host-activate.sh unlink` removes only a link into `/nix/store`, on both platforms.
- **On NixOS the activation stops a runner unit still running.** Met. `stop` runs as the set's user alone, where systemd gives the unit a `MainPID`.
- The removed requirements have nothing left in the code.

### crew-flake

- **An attached Mac's host module names its cloud drive to crew.** Met. `host.nix` gives the account no `cloud_id`; crew's teams file keeps it.
- **The host module turns on the set with one account for each drive.** Met. `host.nix` gives no `control_plane`; the companions are as they were.

### drive-state, bolt-plan, bolt-teams

- These requirements name crew's carry on the drive's machine, and are met by request-carry's above. `t-carry` proves a plan write that appends a request pushes nothing to `<label>/runner/<host>`.

### rail-cards

- **The runner's report raises a kit whose proven bolt is due a land on proof.** Met. `reported_steps` is what the pass runs, `crew _reported` stays a command, and a refused raise is owed to the next pass.

### crew-board

- **With nothing moved, the follower starts nothing and writes its frames again from its last read.** Met. `carry_key` reads the cache's and carry files and starts no process, and a pass is started only for a drive that is due.

### host-setup

- **Setup tells the person where the drive's code is.** Met. The last line of `setting-up-crew/SKILL.md` no longer says the runner keeps the code current.

## The words

- README's flake bullets say crew's flake runs and installs no runner, the accounts naming no control plane, the options, checks and warnings as they stand, and the `unlink` and `stop` steps. Its State section says what a pass confirms, that a confirm owed is work to carry, and that `drive.rec` is written at every write.
- `nix/modules/runner/drives.nix`'s header no longer says the switch runs the runner.
- `runner.py`'s docstring and `REQUESTS` comment and `plan.beside`'s docstring say crew's carry writes the host's branch; `runner.py` keeps no `CARRY_NAMES`, `ends_owed` or import of `asks`.
- One slip of wording, for the words chore the design names: `README.md:154` reads "whose kits crew reads in the folder its places name. and `drive.rec`, …", a full stop before "and". It changes no statement.

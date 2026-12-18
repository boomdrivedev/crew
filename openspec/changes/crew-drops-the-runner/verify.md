# Verify: crew-drops-the-runner

Verified at 405ce70a on `change/crew-drops-the-runner`, against `bolt/crew-launches-its-places-through-flume` at 914d870, on 2026-12-18.

**Outcome: not archived.** The repository's checks pass and OpenSpec's validation passes. The work falls short in three places: the README still says that crew's flake runs the runner; a confirm that fails is never made again; and a first pass with a local target writes no `drive.rec`. The change goes back to its apply stage.

## The repository's checks

`sluice exec bolt/crew-launches-its-places-through-flume`, run once, with no command after it: "passed: 6 tasks".

| Task | Outcome |
|---|---|
| `plugin:format` | passed: "23 files already formatted" |
| `plugin:lint` | passed: "All checks passed!" |
| `plugin:typecheck` | passed: "Success: no issues found" in each of its five runs |
| `nix:format` | passed |
| `nix:lint` | passed |
| `nix:typecheck` | passed: "nix: typecheck: every case holds" |

No other test was run. The tasks' own checks (`tests:test-files`, `tests/suite t-carry`, `nix:test`) are not gates, so they were read rather than run.

## OpenSpec

- `openspec instructions apply --change crew-drops-the-runner --json` gives `state` `all_done`, with 16 of 16 tasks done and none left.
- `openspec validate crew-drops-the-runner --strict` gives "Change 'crew-drops-the-runner' is valid".

## What falls short

### 1. The README still says that crew's flake runs the runner

The proposal says "The words follow", and task 2.5 says the README says that crew carries its requests itself. The README's State section now says this. But the flake section still describes the runner that this change removes:

- `README.md:322` says that the set's switch "runs the runner, with one account for each drive, named by its label, its control plane crew". After the change, `host.nix` gives no `control_plane` (crew-flake: "The host module turns on the set with one account for each drive").
- `README.md:324` says that the runner's module declares `services.boomdrive.package` and `logFile`. These options now fail evaluation. The same line says that the module runs `run --config` with a rendered file, that the runner runs as a launchd agent and a systemd unit `boomdrive`, that the runner's copy is signed, that a keep step runs, and that the activation links `~/.config/boomdrive/config.toml`. The host-runner delta removes every one of these. It also lists assertions that the change removes, such as a key named for a credential, a forge key file in the store, and a crew table that names no drive. It does not mention the warnings for keys that nothing reads, the `unlink` step or the `stop` step.

A person who sets up a host from this README gets an option that fails evaluation. The bullets need to say what host-runner and crew-flake now say.

A smaller case of the same problem: the header of `nix/modules/runner/drives.nix:6` still says "with the set's switch on, which runs the runner where boomdrive-crew is imported", directly above the paragraph that this change added, which says that crew's flake runs no runner.

### 2. A confirm that fails is never made again

request-carry, "A pass confirms each end it has recorded", requires the confirms "so Flume keeps no record for either name forever". Design Decision 6 also says that the pass confirms "each end of a place the branch holds that is owed to `boomdrive`".

`carry_pass` confirms only the places in `read_now` (`plugin/lib/plan.py:6893`). `read_now` holds only the places whose status changed in this pass (`:6772` to `:6776`). So:

- If Flume refuses a confirm, or the confirm cannot run, the next pass reads the same status. `same_places` holds, so the place is not in `read_now`, and the end is not confirmed again.
- If the place is over, no later pass reads it, so its end is never confirmed. The record that the pass was meant to release stays in Flume forever.
- An end that Boomdrive's runner pushed but had not confirmed when it stopped, on a place that is already over, is also never confirmed. The design promises that these ends are confirmed.

Boomdrive's runner at v0.64.1 (`crates/boomdrive/src/carry.rs`, `confirm`) read the listing on every pass. It confirmed in the order of the host's feed and stopped at the first end it could not confirm. On a failure, it said so and "a later pass makes it again". Its doc comment also says that Flume takes a confirm as delivering every earlier end owed to that recipient. So a confirm of a later key from a place in `read_now` can deliver an earlier end of a place whose status this pass could not read. "In Flume's order" needs to cover the ends of every place the branch holds, not only those the pass read. Each end that a pass did not confirm needs to be due again, and `carry_due` needs to count it.

### 3. A first pass with a local target writes no `drive.rec`

request-carry, "A launch goes to the drive's cloud drive where the host knows it", says that `drive.rec` SHALL give the cloud drive, else `local`. Its tie scenario says that `drive.rec` gives the target `local`. `carry.report` writes `drive.rec` only where the tip already holds the file or the target is a cloud drive (`plugin/lib/carry.py:561`). On a host whose branch crew makes, with a local target, no `drive.rec` is written.

Boomdrive's runner wrote `drive.rec` on every write (`crates/boomdrive-crew/src/write.rs`, `Texts`: "every write holding `repositories.rec` and `drive.rec`"). Today's readers take a missing file as `local` (`runner.boom_drive`), so no outcome changes yet. But the requirement and the runner's format both say the file is written. Either the report writes it on every write, or the delta says that the file is absent where the target is local. Task note 1.3 ("a first pass ... writes runner.rec alone") goes with whichever is chosen.

### Smaller points, for the same pass

- The flake's account checks contradict its warning. `nix/modules/runner/options.nix` warns that an account's `control_plane` "is read by nothing". But the module still reads it: the checks for "a drive crew's settings set up that no account names" and for an account with no state repository both run only where an account names `control_plane = "crew"` (`:189` to `:203`, `:287`). `host.nix` no longer sets that value, so through `boomdrive-crew` neither check ever runs. The requirement's text says that evaluation fails for an unnamed drive, with no condition; only its scenario adds "under an account that names crew". Either the condition goes from the checks, or the requirement states it and the warning no longer calls the key read by nothing.
- Some words still say that crew never writes the host's branch: the docstring of `plan.beside` (`plugin/lib/plan.py:1336`), and `plugin/lib/runner.py:11` and `:67`. The proposal's Impact lists "`runner.py`'s words on who writes the branch".

## Requirements against the work

Each requirement was read against the diff from the bolt, and against Boomdrive v0.64.1 where the design names it as the source.

### request-carry

- **crew carries a drive's requests on the drive's machine.** Met. `carry_cmd` calls `forwarded` to the drive's machine. `plugin/bin/crew` runs `_carry` through `one`. In `t-carry`, the pass runs on the box and not on mac-studio.
- **The runner the specs name is crew's carry.** Met. The pass reads the six files that the runner wrote and keeps each answer and place as its own. `marks` accepts `boomdrive:<label>/<n>`.
- **Each request is answered once, in order.** Met. `runner.carry_pending` sorts by number, skips each request that has an answer, and carries a `held` launch again.
- **A launch is Flume's launch in the repository's kept folder.** Met. `carry.argv` gives `--repository <folder>`, each field's flag, each `Recipient` and then `crew`, `--brief-file`, and `--mark crew:<label>/<n>`. `carry_run` writes the brief to a file and removes it once Flume answers.
- **A launch whose repository is not kept is refused.** Met. `carry.folder` refuses a repository that the host does not keep, naming it, and refuses a name that two kept repositories share, naming both. Nothing is cloned.
- **A launch waits on the launches it names to land first.** Met. `carry.held` gives "waits on" each launch with where it stands, and the launch is carried again at each pass.
- **A launch Flume already holds is not launched again.** Met. Before each launch, the pass runs `flume --json status <kind>--<name> --repository <folder>`, and `carry.marked` reads crew's mark or the runner's.
- **An act is Flume's command on its launch's place.** Met. A land is `retry <place> --submission`. A hold is `hold <place> --waiting --for=<bound>s -- <words>`. An act on a launch that has no place is refused, naming the launch.
- **A drop of a place whose agent is not quiet is asked again with force.** Met. `carry.answer` gives no answer, the drop goes into `carry-<label>.force`, and the next pass adds `--force`.
- **Flume's exit decides the answer.** Met. Exit 0 is `launched` or `done`, exit 1 is `refused` with Flume's reason, and any other exit, or none, gives no answer and is said in one line.
- **A launch goes to the drive's cloud drive where the host knows it.** Met for `--drive`. `carry.drive_of` takes the `cloud_id` where a file names it, else the drive that registers the most repositories, and none on a tie. Not met for `drive.rec` on a new branch: see point 3.
- **A pass reads each place that is not over, one at a time.** Met. The pass runs `flume --json status <place>` for each place that is not over. A refusal keeps the place's last status.
- **A pass confirms each end it has recorded.** Met in its scenario. Short of its purpose and the design: see point 2.
- **A role that runs as its kind is launched while it is wanted.** Met. `carry.role_runs` launches the role's kind in its stream while `asks.wanted` holds and no run stands, records the run under its address, and runs `flume --json done` once the turn has delivered.
- **A preview is sluice's in the repository's kept folder.** Met. `sluice preview <branch> <revision> --json` and `sluice release <name> --json` run in the kept folder, and `sluice previews --json` runs once for each folder.
- **A pass writes the host's branch in one commit.** Met. The pass makes one `land()` on `<label>/runner/<host>`, and `runner.rec` names the host and `crew <version>`. A refused push is replayed (contract `test_carry.py`). A pass that changes nothing writes nothing.
- **A pass raises the landings due after a report whose places changed.** Met. `carry.raise_due` and `reported_steps` do this, and a refused raise is kept in `carry-<label>.owed` and raised again.
- **A pass carries nothing while a runner or another pass holds its lock.** Met. `carry_locks` takes both locks with `flock` and no wait, and says which lock is held. `t-carry` holds the runner's lock.
- **The follower starts a pass while the drive holds work to carry.** Met. `Follower.carry` runs at each refresh. It reads `carry_due_here` again only once `carry_key` moves, starts each pass with `Popen` and does not wait for it, and starts no second pass of a drive while one runs.

### host-runner

- **The host module declares the runner's options where Boomdrive's module did.** Met. `package` and `logFile` are removed with `mkRemovedOptionModule`, whose message says that crew carries its requests.
- **No module of crew's runs a runner.** Met. `darwin.nix` and `nixos.nix` declare no agent, unit, file, link, signing or package of the runner's.
- **The accounts refuse what crew's modules cannot read.** Met in its scenarios. The warnings name each key that only the runner read. See the smaller point on `control_plane`.
- **The clones' folders are where the runner left them.** Met. `dataDir` is read-only and under the home, and `cloneDirs` is `<dataDir>/repositories/<owner>/<name>`.
- **The activation removes crew's link of the runner's file.** Met. `host-activate.sh unlink` removes only a link into `/nix/store`, and runs on both platforms.
- **On NixOS the activation stops a runner unit still running.** Met. `stop` runs as the set's user alone, and only where systemd gives the unit a `MainPID`.
- The removed requirements have nothing left in the code.

### crew-flake

- **An attached Mac's host module names its cloud drive to crew.** Met. `host.nix` gives the account no `cloud_id`, and crew's teams file keeps it.
- **The host module turns on the set with one account for each drive.** Met. `host.nix` gives no `control_plane`. The companions are as they were.

### drive-state, bolt-plan, bolt-teams

- These requirements now name crew's carry on the drive's machine. They are met by the requirements of request-carry above. `t-carry` proves that a plan write that appends a request pushes nothing to `<label>/runner/<host>`.

### rail-cards

- **The runner's report raises a kit whose proven bolt is due a land on proof.** Met. `reported_steps` is what the pass runs, `crew _reported` stays as a command, and a refused raise is owed to the next pass.

### crew-board

- **With nothing moved, the follower starts nothing and writes its frames again from its last read.** Met. `carry_key` reads the cache's files and starts no process, and a pass is started only for a drive that is due.

### host-setup

- **Setup tells the person where the drive's code is.** Met. The last line of `setting-up-crew/SKILL.md` no longer says that the runner keeps the code current.

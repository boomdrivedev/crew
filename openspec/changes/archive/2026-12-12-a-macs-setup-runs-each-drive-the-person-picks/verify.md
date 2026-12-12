# Verify: a-macs-setup-runs-each-drive-the-person-picks

Verified on 2026-12-12 at `2bebf146`, on `change/a-macs-setup-runs-each-drive-the-person-picks`, which was cut from `bolt/a-mac-runs-the-drives-its-person-picks` and has since taken the bolt at `0fc005f5`. That bolt holds main at `f88fc2ee`, which is `origin/main`.

**Outcome: archived.** The whole checks pass. Every task is done. Strict validation passes. The work meets every requirement and scenario.

## The whole checks

These are the checks that the repository's instructions name. Each was run once through crew's devenv shell:

- the static gate: the `check-static` tasks, which are `nix:format`, `nix:lint` and `nix:typecheck`;
- the change's proof: `nix:test`, which the change's tasks name, and the logic tier, `tests:logic`;
- the end-to-end tests whose inputs this change touches: `t-release`, which reads `nix/templates/darwin/flake.nix`, and `t-word`, which reads `nix/modules/`. No other `tests/t-*.sh` reads a path this change edits.

| Check | Outcome |
|---|---|
| `nix:format` | ✅ passed |
| `nix:lint` | ✅ passed |
| `nix:typecheck` | ✅ passed: "nix: typecheck: every case holds" |
| `nix:test` | ✅ passed: "nix: test: every case holds" (2m 35s) |
| `tests:logic` | ✅ passed: 4214 passed in 204.81s |
| `tests/suite t-release t-word` | ✅ passed: "2 passed (1 replayed), 0 failed" |

`t-word` was replayed. Its inputs are the same as a run that passed on this host, which was the apply stage's run for task 4.2. `tests/suite` replays a test only in this case.

## OpenSpec

- `openspec instructions apply --change a-macs-setup-runs-each-drive-the-person-picks --json`: state `all_done`, progress 9 of 9. Tasks 1.1 to 4.2 are all done.
- `openspec validate a-macs-setup-runs-each-drive-the-person-picks --strict`: "Change 'a-macs-setup-runs-each-drive-the-person-picks' is valid".
- The MODIFIED requirements were compared with `openspec/specs/` as main holds it. Each one names a requirement that main has, and none drops a scenario that main has. The text above the first scenario is at most 498 characters in every requirement, ADDED or MODIFIED. So `t-specs`' `openspec validate --specs --strict` accepts the specs that the archive writes.
- The crew-flake delta follows main for crew's companions. "The host module turns on the runner with one account for the drive" says "It SHALL turn on Pending You and portless", and its scenario "Crew's companions" names `services.boomdrive.pendingyou.enable` and `services.boomdrive.portless.enable`. So the archive does not write Plannotator back into the spec.

## Requirements and scenarios

### crew-flake

Each scenario is a case in the flake's tests (`nix/tests/host-darwin.nix`, `nix/tests/host-nixos.nix`, `nix/tests/darwin.nix`, `nix/tests/nixos.nix`, `nix/tests/template.nix`) or in the logic tier (`tests/py/test_module_file.py`, `tests/py/test_cloud_drives.py`). `nix:test` and `tests:logic` pass, and every case holds.

- **The host module takes one or more drives**: "A Mac of two drives", "A drive of both forms", "A drive of neither form", "A drive half in the cloud form", "A label crew does not accept".
- **The host module's one drive is read as its only drive**: "One drive either way", "Both ways", "Repositories beside the drives", "No drive".
- **The host module's settings are the host's choices, with no default**: "Each setting left out" (it covers "No state repository" and "No link host"), "A setting of another form" (it covers "No repository", "A repository with no owner" and "An account left out"), "Both forms", "Neither form", "A cloud drive with no blueprints repository", "One state repository for two drives".
- **The host module turns on the runner with one account for the drive**: "The runner's account", "A made-up developer's attached Mac" (the runner's account on an attached Mac), "The runner's accounts on a Mac of two drives", and "Crew's companions on nix-darwin" and "on NixOS" (Pending You, portless, Flume and sluice).
- **The host module writes the drive into crew's teams file**: "A made-up developer's Mac" (`developer.json` byte for byte) and "A made-up developer's Mac of two drives" (`developer-drives.json` byte for byte). The logic tier loads both files.
- **Roles in one herdr session run under one account**: "Two accounts in one session", "Two accounts in two sessions", "Two accounts in one session of the second drive".
- **crew's agents are brought back once after a restart**: "crew's revive on nix-darwin", "crew's revive on NixOS", "crew's revive on a Mac of two drives" (`exec … elm oak`).
- **An attached Mac's host module names its cloud drive to the runner and to crew**: "A made-up developer's attached Mac" (`developer-cloud.json`). The logic tier loads that file.
- **The host module keeps the drive's checkouts in the Boomdrive folder**: "The host module keeps the drive's checkouts in the Boomdrive folder", "The teams file on NixOS", "The Boomdrive folder on a Mac of two drives".

### host-setup

No check reads the skill's words (design, Decision 9). In `nix:test`, the case "The package holds the skill" finds the skill by its path. Each scenario was read against `plugin/skills/setting-up-crew/SKILL.md`:

- **Setup starts each drive's agents**: step 12 runs `crew state init`, `crew main up` and `crew console up` for each drive in `drives`, one drive after another. It tells the person where each drive's console is: the herdr session named by the drive's label.
- **The person adds or removes a drive through their agent**: "Add a drive" takes the drives of the account's `host.toml` whose id no drive in the flake gives. It gives each drive its label and repository as steps 3 and 6 do. It moves a one-drive `drive` into `drives` in the same commit, then switches and starts the drive. "Remove a drive" runs `crew main down` and `crew console down` before the edit, the commit and the switch.
- **An attached Mac's drive and blueprints repository come from its account**: step 3 takes the one drive, asks which of several drives as one choice of one or more, and labels each drive by its name as the runner reads it (`elm-garden`, `drive-7c9e6679`). It waits at most five minutes for `registered_repositories`, and stops without guessing. It offers the repositories that the Boomdrive App reaches, but only for a drive whose list is `[]`. Step 8 writes each drive with its `cloud_id` and `blueprints` and without `repositories`.
- **The template names the drive's repositories or its cloud drive**: "The template as written" in `nix/tests/template.nix`.
- **The setup's choices are the person's own**: step 6 asks in one message. For a Mac with no attach, it asks for the repositories and the drive's name. For an attached Mac, it asks which repository a drive's agents work in, but only where the cloud registers several and the person picked none at step 3. Both messages also ask for the state repository and the review links' host.
- **Setup tells the person where the drive's code is**: step 12 reads `repository_root` from the evaluation of the flake. It writes the person's home as `~` and names no folder when the evaluation fails. It says that the person's own work stays in their own clones.
- **The person names the blueprints repository among several**: step 3 takes the first repository that the person picked in this run. Otherwise, step 6 asks the question in the person's words. It proposes `<owner>/blueprints` where one stands, else the first repository that the cloud lists, and never uses "blueprints repository" as a term. A drive with one repository takes that repository.

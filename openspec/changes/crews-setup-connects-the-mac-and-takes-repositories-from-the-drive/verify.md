# Verify: crews-setup-connects-the-mac-and-takes-repositories-from-the-drive

Verified on `change/crews-setup-connects-the-mac-and-takes-repositories-from-the-drive` at `594b1920`, 2026-12-08.

**Verdict: not archived. The change goes back to its code stage.** Crew's checks pass, the change validates, and the work meets every requirement and scenario of the four deltas. But the spec the archive makes of `crew-flake` fails `openspec validate --specs --strict`, which `t-specs` holds every spec to (see Archive, below).

## Archive

`openspec archive crews-setup-connects-the-mac-and-takes-repositories-from-the-drive --yes` applied the four deltas (`+ 10, ~ 6, - 0`) and archived the change, with only the proposal's warning "Consider splitting changes with more than 10 deltas". I committed that archive as `c2fd48b2`.

Then `openspec validate --specs --strict` answered "Totals: 33 passed, 1 failed (34 items)". `openspec validate crew-flake --type spec --strict` said:

> ⚠ [WARNING] requirements[23]: Requirement text is very long (>500 characters). Move examples and edge cases into scenarios, or split it into separate requirements that each state one behavior.

Requirement 23 is the delta's MODIFIED requirement "The host module's settings are the host's choices, with no default". Its text above its first scenario is 528 characters. CLAUDE.md allows at most 500 (*Specs*). The change's own `validate --strict` does not count a modified requirement's length, so the change validates. But `t-specs` holds every spec under `openspec/specs/` to `openspec validate --specs --strict`, so the merge that archives it fails. Before the archive, every spec passed: the requirement's text on the branch was under 500.

So I reverted the archive in `ba4ffa3f`, by commit, since `code.6` rules out `git reset`. The branch's tree is now as the report's first commit, `3cf85892`, left it, with this report amended.

What the code stage must do: bring that requirement's text in the delta `specs/crew-flake/spec.md` to 500 characters or fewer. It can move the forms' detail into its scenarios or split the requirement. Then the archived `crew-flake` must pass `openspec validate --specs --strict`. The other five requirements of the delta are 243 to 442 characters.

## Crew's checks

Run once, as `tests/suite nix:format nix:lint nix:typecheck nix:test logic contract docs drive-set teams help`, from the worktree's root:

| Task | Outcome |
|---|---|
| `nix:format` | ok |
| `nix:lint` | ok |
| `nix:typecheck` | ok |
| `nix:test` | ok |
| `tests:logic` | ok |
| `tests:contract` | ok |
| `tests:t-docs` | ok (replayed) |
| `tests:t-drive-set` | ok |
| `tests:t-help` | ok |
| `tests:t-teams` | ok |

Summary line: `10 passed (1 replayed), 0 failed`. A replayed task is one whose inputs are identical to a run that passed on this host (`tests.9`).

What I ran:

- the gate's `check-static` tasks: `nix:format`, `nix:lint` and `nix:typecheck`
- the flake's `nix:test`, which holds the module, host, template and package cases
- the logic tier, which holds `tests/py/test_cloud_drives.py`, `test_drive_set.py`, `test_module_file.py` and `test_teams.py`
- the contract tier
- `t-docs`, which the tasks name, and `t-drive-set`, `t-help` and `t-teams`, the end-to-end tests of the commands and the usage this change touches

I left out `tests/suite --affected` and the whole suite. CLAUDE.md forbids running them by hand (the user's word of 2026-12-03).

## OpenSpec

- `openspec instructions apply --change crews-setup-connects-the-mac-and-takes-repositories-from-the-drive --json`: state `all_done`, 13 of 13 tasks ticked.
- `openspec validate crews-setup-connects-the-mac-and-takes-repositories-from-the-drive --strict`: "Change 'crews-setup-connects-the-mac-and-takes-repositories-from-the-drive' is valid".

Every tick holds:

- **1.1 to 1.4:** `nix/modules/options.nix`, `host-options.nix`, `host.nix` and `nix/templates/darwin/flake.nix` hold the change, and `nix:test` passed with their cases.
- **2.1 to 2.4:** `crew.py`'s `flume_accounts`, `host_tomls`, `registered`, `fleet_of` and `kept_at` hold the change, and `test_cloud_drives.py` passed in the logic tier.
- **2.5:** `test_module_file.py`'s `test_crew_reads_the_file_the_attached_macs_module_writes` passed.
- **3.1:** `drive_given` and the parser's three flags hold the change, and `test_drive_set.py` and `t-drive-set` passed.
- **3.2 and 3.3:** `plugin/bin/crew`'s header, README and `plugin/skills/crew/SKILL.md` name the flags and the cloud drive, and `t-docs` passed.
- **4.1:** `plugin/skills/setting-up-crew/SKILL.md` has the attach step (step 3) and the cloud form in steps 6 and 8, and `nix:test`'s "The package holds the skill" passed.

## Requirements and scenarios

### cloud-drives

- **"A cloud drive's repositories are the ones its host.toml files register to it":**
  - Its five scenarios are `test_one_account_registers_the_drives_repositories`, `test_a_repository_picked_later_on_the_page`, `test_two_accounts_name_the_drive`, `test_a_key_of_a_drive_the_file_does_not_name` and `test_an_entry_that_is_no_address`.
  - They are proved again through `fleet_of` by `test_a_cloud_drive_loads_with_its_registered_repositories` and `test_a_repository_picked_later_reaches_the_next_load`.
  - `host_tomls` reads the files again at each call. `board.Follower.fleet` clears `crew.load`'s cache at each read, so crew keeps no copy of the list between loads.
- **"A cloud drive names the runner's folders and no repos, on the host that reads it":** `test_a_drive_that_gives_both`, `test_no_folder_of_the_runners`, `test_a_cloud_drive_of_another_host` and `test_a_drive_that_gives_neither`.
- **"A cloud drive's repositories that crew cannot read refuse the load":**
  - `registered`'s cases cover no file naming the id, no key, a file that does not read, a value that is not a list, and a file whose `drives` or table is not of the form.
  - `fleet_of`'s cases cover the same refusals: `test_a_mac_not_attached_refuses_the_load`, `test_repositories_the_cloud_has_not_sent_refuse_the_load`, `test_a_host_toml_that_does_not_read_refuses_the_load` and `test_a_value_that_is_not_a_list_refuses_the_load`.
  - `test_a_drive_with_no_cloud_id_reads_no_host_toml` proves a file with no cloud drive reads no `host.toml`.
  - `test_two_cloud_drives_read_the_files_once` proves the files are read once per load.
- **"A cloud drive's blueprints repository is one of its registered repositories":** `test_the_blueprints_repository_removed_on_the_page`.
- **"A cloud drive's repository is kept in the runner's folders":** `test_the_main_levels_checkout`, `test_a_kit_of_the_cloud_drive` and `test_an_entry_of_repositories_wins`.

### crew-flake

- **"A drive may name its cloud drive and the runner's folders":** `nix/tests/file.nix`'s "A cloud drive's keys", "A relative folder of the runner's" and "A drive that names no cloud drive".
- **"An attached Mac's host module names its cloud drive to the runner and to crew":**
  - "A made-up developer's attached Mac" is the case of that name in `nix/tests/host-darwin.nix`. It checks the runner's drive `elm` with `cloud_id` `drv-a` and no repository, and the teams file against `nix/tests/files/developer-cloud.json` byte for byte.
  - "crew reads the file the attached Mac's module writes" is `test_module_file.py`'s case of that name.
- **"A drive that lacks a key crew requires fails evaluation, with no default for it":**
  - The existing cases still pass.
  - "A drive that gives repos and a cloud drive" is `file.nix`'s case of that name.
  - A drive with neither key is refused by `options.nix`'s `neither` assertion.
- **"The host module's settings are the host's choices, with no default":** the existing cases still pass, with `host-darwin.nix`'s "Both forms", "Neither form" and "A cloud drive with no blueprints repository" added.
- **"The host module turns on the runner with one account for the drive":**
  - "The runner's account" is unchanged.
  - "The runner's account on an attached Mac" is in "A made-up developer's attached Mac": the account `elm` alone, one drive `elm`, `cloud_id` `drv-a`, and `repositories` `{}`.
- **"The host module writes the drive into crew's teams file":** `developer.json` and `test_crew_reads_the_file_the_host_module_writes` are unchanged and pass.

### drive-setup

- **"Every key is a flag, with no default":**
  - "A person's Mac" is unchanged.
  - "A person's attached Mac" is `test_a_persons_attached_mac` and `test_a_persons_attached_mac_is_written_and_loads`. The second writes the file and loads it with a `host.toml` that registers `pat/blueprints` to `drv-a`.
- **"The flags agree before anything is read":** `test_a_cloud_drives_flags_apart`, run for each flag left out, and `test_a_cloud_drive_with_its_repositories_as_well`. `test_a_cloud_drives_folder_given_relative_or_twice` checks the folders' form.

### host-setup

These scenarios are the setup skill's instructions to an agent. I checked each against `plugin/skills/setting-up-crew/SKILL.md`:

- **"Setup attaches the Mac as soon as flume is installed":**
  - Step 3 runs `flume host attach --cloud <address> <code> --json` after step 2's install and before step 4's flake.
  - On a refused code, the skill asks for a new code from `New code` and attaches again, asking nothing else.
  - On any other refusal, it stops with flume's words and asks for no code.
  - A line with no attach skips the step, and step 6 asks for the repositories and the drive's name.
- **"An attached Mac's drive and blueprints repository come from its account":**
  - Step 3 takes the drive the attach names, and asks for a choice by name among several.
  - It labels the drive as the runner does: `elm-garden`, or `drive-7c9e6679`.
  - It takes the one repository that `registered_repositories` gives the id.
  - Where no repositories are given yet, it runs `flume host` in the background for at most five minutes and ends it before the switch.
  - It stops, naming the drive and what it read, on none, several or nothing.
  - Step 8 writes `repositories = null;`, `cloud_id` and `blueprints`. Steps 6 and 8 ask for neither the repositories nor the name.
- **"The template names the drive's repositories or its cloud drive":**
  - The template's `let` gives `repositories`, `cloud_id = null;` and `blueprints = null;`, and inherits all three into `services.boomdrive-crew`.
  - `nix/tests/template.nix`'s "The template as written" checks those values and `developer.json` byte for byte.

## Rules

- `registered` is a decision of facts alone, and `host_tomls` is the thin read around it (`code.7`). Their cases are in the logic tier (`tests.4`, `tests.11`).
- `host_tomls` reads TOML with the standard library's `tomllib` (`code.1`).
- A refusal names the drive, the id and the file, with no default (`read.1`), raised through `fail` (`code.2`).
- The change touches nothing under `docs/architecture/` or `docs/adr/` (`docs.7`).
  - The design (Decision 11) says that `code.5`'s list of a drive's keys, "the `repos` that folder keeps", now has a cloud drive beside it.
  - That rule's amendment is the design agent's, and it is not part of this change.
- It changes nothing the agents' views draw (`code.8`). A cloud drive's `repos` in the fleet is the registered list, so `kept`, `kit_kept` and the views read a drive as before. The logic tier's board cases pass.
- Every commit since the proposal is a Conventional Commit (`code.6`).

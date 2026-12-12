# Verify: a-macs-setup-runs-each-drive-the-person-picks

Verified on 2026-12-12 at `ee3c91c2`, on `change/a-macs-setup-runs-each-drive-the-person-picks`, which was cut from `bolt/a-mac-runs-the-drives-its-person-picks` at `7396d701`.

**Outcome: not archived.** The change's own work holds: every task is done, strict validation passes, and every requirement and scenario is met. The end-to-end test `t-word` fails on lines in `flake.nix` and `nix/packages/`. This change does not touch those files. The failure is already on the bolt's base, and main has since fixed it.

## The whole checks

These are the checks that the repository's instructions name. Each was run once through crew's devenv shell:

- the static gate: the `check-static` tasks, which are `nix:format`, `nix:lint` and `nix:typecheck` (moon refuses `#check-static` as a target, so the three tasks were named one by one);
- the change's proof: `nix:test`, which the change's tasks name, and the logic tier, `tests:logic`;
- the end-to-end tests whose inputs this change touches: `t-release`, which reads `nix/templates/darwin/flake.nix`, and `t-word`, which reads `nix/modules/**`.

| Check | Outcome |
|---|---|
| `nix:format` | passed |
| `nix:lint` | passed |
| `nix:typecheck` | passed: "nix: typecheck: every case holds" |
| `nix:test` | passed: "nix: test: every case holds" |
| `tests:logic` | passed: 4208 passed in 74.85s |
| `tests/suite t-release` | passed |
| `tests/suite t-word` | **failed** |

`tests/suite t-release t-word` printed "1 passed (0 replayed), 1 failed". `t-word` failed on its last check, "crew's command, plugin and module name no swancloud, devurl or plannotator" (record 0071, `code.12`), with these hits:

```
nix/packages/claude-plugins.nix:168: description = "crew's Claude Code plugins: crew's, and its companions', Pending You's and Plannotator's";
nix/packages/plannotator-herdr-plugin.nix:1,2,7,13,21,32,40,51,52,58,61,62
flake.nix:10,80,83,91,97,148,153,165,169,171,174,178
```

### Why t-word fails

- This change does not touch `flake.nix`, `nix/packages/` or `tests/t-word.sh`: `git diff 7396d701..HEAD` over those paths is empty. So `t-word` fails the same way at the bolt's base.
- None of the hits is in `plugin/` or `nix/modules/`, the paths this change edits.
- Main has fixed it since `7396d701`: `da39cdf7` "feat(flake)!: crew's flake builds and locks no Plannotator", `1866c4c3` "feat(flake)!: crew's host module installs Pending You alone, with portless" and `cc0a5732` "test(word): crew's flake and module are a case of their own". `origin/main` (`f88fc2ee`) has no `plannotator` in `flake.nix` or `nix/packages/`.

To pass, the change needs main's work: main taken into the bolt, or into this change, before the checks run again.

## OpenSpec

- `openspec instructions apply --change a-macs-setup-runs-each-drive-the-person-picks --json`: state `all_done`, progress 8 of 8, tasks 1.1 to 4.1 all done.
- `openspec validate a-macs-setup-runs-each-drive-the-person-picks --strict`: "Change 'a-macs-setup-runs-each-drive-the-person-picks' is valid".

## Requirements and scenarios

### crew-flake

Each scenario is a case of the flake's tests, in `nix/tests/host-darwin.nix`, `nix/tests/host-nixos.nix` and `nix/tests/template.nix`, or of the logic tier, in `tests/py/test_module_file.py` and `tests/py/test_cloud_drives.py`. `nix:test` and `tests:logic` pass with every case holding.

- **The host module takes one or more drives**: "A Mac of two drives", "A drive of both forms", "A drive of neither form", "A drive half in the cloud form", "A label crew does not accept".
- **The host module's one drive is read as its only drive**: "One drive either way", "Both ways", "Repositories beside the drives", "No drive".
- **The host module's settings are the host's choices, with no default**: "Each setting left out", "Both forms", "Neither form", "A cloud drive with no blueprints repository", "A setting of another form", "One state repository for two drives".
- **The host module turns on the runner with one account for the drive**: "The runner's account", "The runner's accounts on a Mac of two drives", "Crew's companions on nix-darwin" and "on NixOS".
- **The host module writes the drive into crew's teams file**: "A made-up developer's Mac", "A made-up developer's Mac of two drives" (`developer-drives.json` byte for byte), and crew's load of both files in the logic tier.
- **Roles in one herdr session run under one account**: "Two accounts in one session", "Two accounts in two sessions", "Two accounts in one session of the second drive".
- **crew's agents are brought back once after a restart**: "crew's revive on nix-darwin", "crew's revive on NixOS", "crew's revive on a Mac of two drives".
- **An attached Mac's host module names its cloud drive to the runner and to crew**: "A made-up developer's attached Mac" (`developer-cloud.json`), and crew's load of it in the logic tier.
- **The host module keeps the drive's checkouts in the Boomdrive folder**: "The host module keeps the drive's checkouts in the Boomdrive folder", "The teams file on NixOS", "The Boomdrive folder on a Mac of two drives".

### host-setup

No check reads the skill's words (design, Decision 9). `nix:test`'s "The package holds the skill" finds the skill by its path. Each scenario was read against `plugin/skills/setting-up-crew/SKILL.md`:

- **The setup asks which repository a drive's agents work in**: step 6 asks one question for each drive picked whose cloud registers several repositories. It proposes `<owner>/blueprints` where one stands, else the first the cloud lists, and names no blueprints repository as a term. A drive of one repository takes that repository as its `blueprints` (step 3).
- **Setup starts each drive's agents**: step 12 runs `crew state init`, `crew main up` and `crew console up` for each drive in `drives`, and names each drive's console by its label.
- **The person adds or removes a drive through their agent**: "Add a drive" takes the account's drives that the flake does not run, asks a drive's repository where the cloud registers several, and moves a one-drive `drive` into `drives` in the same commit. "Remove a drive" runs `crew main down` and `crew console down` before the edit, commit and switch.
- **An attached Mac's drive and blueprints repository come from its account**: step 3 takes one drive, or asks which of several drives as a choice of one or more, labels each drive, and writes each into `drives` with its `cloud_id` and `blueprints` and no `repositories` (step 8).
- **The template names the drive's repositories or its cloud drive**: "The template as written" in `nix/tests/template.nix`.
- **The setup's choices are the person's own**: step 6's one message, with its two lists for a Mac with no attach and an attached Mac.
- **Setup tells the person where the drive's code is**: step 12 reads the repository root from the flake's evaluation, writes the person's home as `~`, and says that the person's own work stays in their own clones.

## For the landing

This change's MODIFIED requirement "The host module turns on the runner with one account for the drive" and its scenario "Crew's companions" still say that the module turns on Plannotator and plannotator-tui. The bolt's base says so too. Main's `openspec/specs/crew-flake/spec.md` now says "It SHALL turn on Pending You and portless". Main also changed `openspec/specs/host-setup/spec.md`, `plugin/skills/setting-up-crew/SKILL.md` and `nix/tests/host-darwin.nix` since `7396d701`. When main is taken in, the delta's companions sentence and scenario must follow main's, or archiving the delta writes Plannotator back into the spec.

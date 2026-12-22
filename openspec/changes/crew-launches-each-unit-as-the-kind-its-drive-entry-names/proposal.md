# Proposal

## Why

crew launches every unit that is not a chore as flume's kind `change`, a name fixed in `runner.reach`. Boom's accepted invariant `crew-launches-each-unit-as-the-kind-its-drive-entry-names@abcadea5f87c` has a drive name that kind, since a unit's kind now decides its task system (`a-kind-names-its-change-reader-by-the-plugin-that-gives-it`), and boomdrive-alpha gives the change kind as `boomdrive-alpha/change@1` (`boomdrive-alphas-change-kind-is-change-11s-statechart-with-plugin-openspecs-change-reader`).

## What Changes

- A drive's entry in `~/.config/crew/teams.json` may name `unit_kind`: `change`, or a kind's identity, `<source>/<name>@<version>`. crew checks it at load and refuses any other value, naming the drive and the key. The teams file stays at version 6.
- crew launches each unit of a started bolt that is not a chore as the kind its drive's `unit_kind` names, and each chore as `chore`, as today.
- A plan write that would launch a unit that is not a chore, with no launch of it standing, for a drive whose entry names no `unit_kind`, is refused, naming the key, with nothing written. A drop, the carry of a cancel's answer, a chore's launch and a fix's go on as before.
- `requests.rec`'s descriptor takes a kind's identity in `Kind`, beside `change`, `chore`, `fix` and `crew/bolt`. crew's own rules refuse crew's bolt kind, at any version, on any work but a bolt's base place.
- The host module, `services.boomdrive-crew`, writes `unit_kind = "change"` into each drive's entry, which a host's own value overrides. The runner's account and the cloud get nothing of it.
- `crew drive set` takes `--unit-kind`, required and with no default, as it takes every other key crew's module writes for a drive.
- The other writers of a teams file come first, each a unit of its own repository: swancloud writes `unit_kind = "change"` in every drive's entry and deploys it to every host, and `boomdrive setup` passes `--unit-kind change` for each drive it sets up. With both out before this crew's release reaches a host, nothing changes on a drive until its entry names another kind.
- The planner's brief keeps no copy of the rule for whether work is a unit, a fix or a chore. It points to plugin-openspec's `change-or-fix` skill, which holds the rule (`plugin-openspec-gives-openspecs-skills-and-the-change-or-fix-skill`).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `bolt-teams`: a start launches each unit as its drive's `unit_kind`, and a write that would launch a new unit of a drive that names none is refused; crew's bolt kind is refused at any version on other work.
- `drive-state`: a launch's `Kind` may be a kind's identity.
- `main-level`: a drive's entry may name `unit_kind`, checked at load.
- `crew-flake`: the host module writes `unit_kind` `change` into each drive's entry.
- `drive-setup`: `crew drive set` requires `--unit-kind`.

## Impact

- `plugin/lib/runner.py`: `REQUESTS`'s `Kind` type, `reach`, `request_refusal`, and a decision that refuses a launch with no unit kind.
- `plugin/lib/plan.py`: `reach_places` reads the drive's `unit_kind` and refuses as that decision says.
- `plugin/lib/crew.py`: `fleet_of` checks `unit_kind`, and `drive_given` takes `--unit-kind`; `plan.py`'s parser takes the flag.
- `nix/modules/host.nix`, and the pinned files `nix/tests/files/developer.json`, `developer-cloud.json` and `developer-drives.json`.
- `plugin/roles/planner.md`; `README.md`, `plugin/skills/crew/SKILL.md` and `plugin/bin/crew`'s usage, which describe the teams file's keys and `crew drive set`'s flags.
- Tests: `tests/py/test_cross.py`, `tests/py/test_teams.py`, `tests/py/test_module_file.py`, `tests/py/facts.py`, `tests/py/test_bolt_submissions.py`, `tests/py/test_landing.py`, `tests/py/test_rail.py`, `tests/py/test_drive_set.py`, `tests/contract/test_recfix.py`, `tests/lib.sh`, `tests/t-drive-set.sh`, `tests/t-briefs.sh`, `nix/tests/host-darwin.nix`.

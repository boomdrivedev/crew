# Proposal

## Why

crew launches every unit that is not a chore as flume's kind `change`, a name fixed in `runner.reach`. Boom's accepted invariant `crew-launches-each-unit-as-the-kind-its-drive-entry-names@abcadea5f87c` has a drive name that kind, since a unit's kind now decides its task system (`a-kind-names-its-change-reader-by-the-plugin-that-gives-it`), and boomdrive-alpha gives the change kind as `boomdrive-alpha/change@1` (`boomdrive-alphas-change-kind-is-change-11s-statechart-with-plugin-openspecs-change-reader`).

## What Changes

- A drive's entry in `~/.config/crew/teams.json` may name `unit_kind`: `change`, or a kind's identity, `<source>/<name>@<version>`. crew checks it at load and refuses any other value, naming the drive and the key. The teams file stays at version 6.
- crew launches each unit of a started bolt that is not a chore as the kind its drive's `unit_kind` names, and each chore as `chore`, as today.
- A plan write that would launch a unit or a chore of a drive whose entry names no `unit_kind` is refused, naming the key, with nothing written. A drop, a cancel and a fix launch nothing of the plan's work, and go on as before.
- `requests.rec`'s descriptor takes a kind's identity in `Kind`, beside `change`, `chore`, `fix` and `crew/bolt`. crew's own rules refuse crew's bolt kind, at any version, on any work but a bolt's base place.
- The host module, `services.boomdrive-crew`, writes `unit_kind = "change"` into each drive's entry, which a host's own value overrides. The runner's account and the cloud get nothing of it. So nothing changes on a drive until its entry names another kind.
- The planner's brief keeps no copy of the rule for whether work is a unit, a fix or a chore. It points to plugin-openspec's `change-or-fix` skill, which holds the rule (`plugin-openspec-gives-openspecs-skills-and-the-change-or-fix-skill`).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `bolt-teams`: a start launches each unit as its drive's `unit_kind`, and a write that would launch a drive's work with none named is refused; crew's bolt kind is refused at any version on other work.
- `drive-state`: a launch's `Kind` may be a kind's identity.
- `main-level`: a drive's entry may name `unit_kind`, checked at load.
- `crew-flake`: the host module writes `unit_kind` `change` into each drive's entry.

## Impact

- `plugin/lib/runner.py`: `REQUESTS`'s `Kind` type, `reach`, `request_refusal`, and a decision that refuses a launch with no unit kind.
- `plugin/lib/plan.py`: `reach_places` reads the drive's `unit_kind` and refuses as that decision says.
- `plugin/lib/crew.py`: `fleet_of` checks `unit_kind`.
- `nix/modules/host.nix`, and the pinned files `nix/tests/files/developer.json`, `developer-cloud.json` and `developer-drives.json`.
- `plugin/roles/planner.md`; `README.md` and `plugin/skills/crew/SKILL.md`, which describe the teams file's keys.
- Tests: `tests/py/test_cross.py`, `tests/py/test_teams.py`, `tests/py/test_module_file.py`, `tests/py/facts.py`, `tests/contract/test_recfix.py`, `tests/lib.sh`, `nix/tests/host-darwin.nix`.

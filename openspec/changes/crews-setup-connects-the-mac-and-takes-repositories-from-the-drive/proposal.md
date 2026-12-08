# Proposal

## Why

A new person's first run on Boomdrive Cloud ends with one line for their coding agent: crew's setup skill, the cloud's address and a fresh attach code (`the-first-runs-machine-step-gives-the-agents-line-with-an-attach-code`). crew's setup does not attach the Mac today. It still asks the person for the drive's repositories and name, and it writes them into the Mac's flake. So the page and the flake each hold a list of the drive's repositories, which breaks `crews-setup-takes-an-attached-macs-repositories-from-its-drive`. The runner already keeps each repository the cloud registers to a drive (boomdrive's registered-repositories spec), and flume keeps that list in each account's `host.toml`. crew is the one tool that still needs the list in the flake.

## What Changes

- crew's setup skill runs the line's `flume host attach` as soon as flume is installed, before the flake's long first switch, so the code is used within its ten minutes. Where the cloud refuses the code, the skill asks the person for a new one and attaches again.
- On a Mac it attached, the setup takes the drive and its blueprints repository from the account and asks the person for neither. The drive is the one the attach names. Its label is the drive's name, read as the runner reads it. Its blueprints repository is the one repository the account's first run registered. The setup writes the drive's `cloud_id` and that one blueprints repository into the flake, and no list of repositories. A Mac with no attach is set up as before.
- The template's `let` gains `cloud_id` and `blueprints` beside `repositories`. Each Mac gives one form or the other.
- The host module `services.boomdrive-crew` takes the drive's repositories in one of two forms: `repositories`, or `cloud_id` with `blueprints`. In the cloud form, the runner's drive takes the `cloud_id` and keeps no repository of its own. crew's teams file names the drive with its `cloud_id`, its one blueprints repository and the runner's two folders, and with no `repos`.
- crew's own module takes a drive's `cloud_id`, `clones` and `views`, and takes `repos` as optional. A drive gives `repos` or `cloud_id`, never both and never neither.
- crew's load reads a cloud drive's repositories at each load from the `registered_repositories` of every `host.toml` in flume's accounts folder that names the drive. Each repository's folder and checkout are found under the runner's two folders. crew refuses the load where it cannot read those repositories, or where the drive's blueprints repository is not among them, and names what it could not read. A repository registered later on the page reaches crew at its next load, with no change to the flake.
- `crew drive set` takes `--cloud-id`, `--clones` and `--views` in place of `--repos`, since it takes every key that crew's module writes for a drive.

## Capabilities

### New Capabilities

- `cloud-drives`: a drive whose repositories are the ones the cloud registers to it. This capability covers how crew reads them from flume's `host.toml` at each load, where each repository is kept on the host, and what crew refuses.

### Modified Capabilities

- `host-setup`: the setup attaches the Mac from the line's code, and on an attached Mac it takes the drive and its blueprints repository from the account. The template names the cloud form beside the repositories.
- `crew-flake`: the host module's settings take the cloud form, and the runner's account and crew's teams file are written from it. crew's module takes a drive's `cloud_id`, `clones` and `views`, and takes `repos` only where the drive gives no `cloud_id`.
- `drive-setup`: `crew drive set` takes a cloud drive's three keys in place of `--repos`, and checks that its flags agree with the cloud form.

## Impact

- `plugin/skills/setting-up-crew/SKILL.md`: the attach step, the choices and the flake's edit.
- `nix/templates/darwin/flake.nix`; `nix/modules/host.nix`, `nix/modules/host-options.nix`, `nix/modules/options.nix`; nix cases under `nix/tests/`, and a new fixture, `nix/tests/files/developer-cloud.json`.
- `plugin/lib/crew.py`: `fleet_of`, `kept_at`, the reader of flume's `host.toml` files, and `crew drive set`'s parser and checks; `plugin/bin/crew`'s usage header; README; `plugin/skills/crew/SKILL.md`.
- Logic cases in `tests/py/` (`test_cloud_drives.py`, which is new, `test_drive_set.py` and `test_module_file.py`).
- No change to the runner, flume, or boomdrive-cloud. crew newly reads flume's `host.toml`, with Python's standard `tomllib` (`code.1`).

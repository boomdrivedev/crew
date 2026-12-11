# Proposal

## Why

On a Mac that crew's setup sets up, the runner keeps each of the drive's repositories as a read-only checkout under `~/Code/<drive>`. That is the folder where a person keeps their own clones, so the drive's copies sit among the person's own code and look like work they can edit. One folder named Boomdrive in the person's home keeps the drive's code apart. The setup then tells the person, in one line, where that code is.

## What Changes

- crew's host module, `boomdrive-crew`, sets the runner's repository root to `~/Boomdrive/<drive>`, where it was `~/Code/<drive>`. So each of the drive's repositories has its checkout at `~/Boomdrive/<drive>/<owner>/<name>`, and the drive's folder and console are `~/Boomdrive/<drive>`. This holds on both platforms, since the module is one. A host that gives its own `services.boomdrive.settings.repository_root` keeps it, as it does now.
- **BREAKING** for a host that runs the host module with no repository root of its own: at the switch that takes this release, the runner keeps the drive's views under `~/Boomdrive/<drive>`. The views it kept under `~/Code/<drive>` are left where they stand. The release's notes name this as a host's move, with the line that keeps the old folder.
- The template's comment, the module's comment, README's paragraph on the host module, and the pinned teams files `nix/tests/files/developer.json` and `developer-cloud.json` name the new folder.
- crew's setup skill ends by telling the person, in one line, where the drive's code is: the runner's repository root as the Mac's flake sets it. It says that this code is the drive's to read, and that the person's own work stays in their own clones.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-flake`: the host module's repository root becomes `~/Boomdrive/<drive>`. This is a new requirement, since no requirement stated the old default. The pinned files' scenarios in "The host module writes the drive into crew's teams file" and "An attached Mac's host module names its cloud drive to the runner and to crew" name the new paths.
- `host-setup`: the setup tells the person, in one line, where the drive's code is.

## Impact

- `nix/modules/host.nix`: the default of `services.boomdrive.settings.repository_root`, and its comment.
- `nix/templates/darwin/flake.nix`: the `drive` comment.
- `nix/tests/files/developer.json`, `nix/tests/files/developer-cloud.json`, `nix/tests/host-darwin.nix` and `nix/tests/host-nixos.nix`.
- `tests/py/test_module_file.py`, which loads both pinned files, and `tests/py/test_cloud_drives.py`, which loads `developer-cloud.json`.
- `plugin/skills/setting-up-crew/SKILL.md`, step 12.
- `README.md`, the host module's paragraph.
- Hosts: a Mac set up from the template, or any host running `boomdrive-crew` with no root of its own, moves its views at its next switch onto this release. Fleet hosts keep `services.boomdrive-crew` off and set their own root, so they do not move. Boomdrive's runner and its own default of `~/Code` do not change.

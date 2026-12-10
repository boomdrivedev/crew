# crew's flake takes Boomdrive v0.55.3

## Why

crew's flake pins Boomdrive v0.55.2, so `boomdrive-crew` gives a crew host that release's set: boom v0.37.0, millpond v0.1.0 and timber v0.9.0. Boomdrive v0.55.3 (`f6d9e0e6`, 2026-12-10) is the set installed on 2026-12-11, whose tools' stores match the cloud's pins: boom v0.39.0, millpond v0.2.0 and timber v0.12.0, with Flume v0.51.0 and sluice v0.122.0 unchanged. Its millpond keeps each drive's inbox in its store for the drive, so the set's module ticks each drive a host names in `services.boomdrive.millpond.drives` and fails evaluation on `services.boomdrive.millpond.settings.inbox`, which the flake's case on the runner's file sets. `crew-flake`'s requirement still names `v0.52.1`, which the lock has left.

## What Changes

- crew's flake takes Boomdrive's flake at `v0.55.3`, and `flake.lock` locks it at `f6d9e0e6`, moving the `boomdrive` node and the three nodes it brings: boom to v0.39.0 (`abbdb262`), millpond to v0.2.0 (`67388e05`) and timber to v0.12.0 (`1cb3e864`).
- `crew-flake`'s requirement and the lock's case name `v0.55.3`.
- `host-runner`'s case on the runner's file with millpond on names two drives for millpond's module to tick, since v0.55.3's module names no inbox; the runner's file still holds no `inboxes`.
- The comments of the runner's and the companions' modules, and README's The flake, name v0.55.3. README says that the runner's own tick of an inbox is one millpond v0.2.0 refuses.
- The fix's commit names, in `Host-move:` footers, each step Boomdrive v0.55.3's notes give that a crew host takes by hand, so crew's release notes carry them under `### Moving a host`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-flake`: the flake takes Boomdrive at `v0.55.3`.
- `host-runner`: the case of the runner's file beside millpond names two drives, not two inboxes.

## Impact

- `flake.nix`, `flake.lock`: Boomdrive at `v0.55.3` (`f6d9e0e6`), with its boom, millpond and timber; no other input moves.
- `nix/tests/inputs.nix`, `nix/tests/runner-file.nix`; the comments of `nix/modules/host-activate.sh`, `nix/modules/runner/launcher.nix`, `nix/modules/runner/darwin.nix`, `nix/modules/runner/nixos.nix`, `nix/modules/companions/options.nix` and `nix/modules/companions/portless.nix`.
- `README.md`: The flake.
- Hosts: a crew host's runner and set tools run at Boomdrive v0.55.3 once it takes the crew release this lands in; the release's notes name it under `### Boomdrive`, and each step a crew host takes by hand under `### Moving a host`.
- Unchanged: crew's command, plugin, views and mod (`code.8`); the runner's options and the file it renders; `docs/architecture/` and `docs/adr/` (`docs.7`).

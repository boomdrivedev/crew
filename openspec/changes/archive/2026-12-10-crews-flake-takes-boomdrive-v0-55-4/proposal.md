# crew's flake takes Boomdrive v0.55.4

## Why

crew's flake pins Boomdrive v0.55.3, so `boomdrive-crew` gives a crew host that release's Flume, v0.51.0, whose held start on Linux finds `systemd-run` in place of the agent's program, so a client's Linux machine starts no agent. Boomdrive v0.55.4 (`74977d7d`, 2026-12-10) is v0.55.3 with Flume v0.51.1 (`b3b3c00c`), which carries that fix and the one by which `flume confirm` takes every key `flume inbox` gives. Every other tool stays: boom v0.39.0, millpond v0.2.0, sluice v0.122.0, timber v0.12.0, herdr v0.9.5 and headwater v0.4.0. Flume's store schema is the one production's pins name (boomdrive-cloud `d33018ac`). `crew-flake`'s requirement names `v0.55.3`.

## What Changes

- crew's flake takes Boomdrive's flake at `v0.55.4`, and `flake.lock` locks it at `74977d7d`, moving the `boomdrive` node and the one node it brings: Flume to v0.51.1 (`b3b3c00c`).
- `crew-flake`'s requirement and the lock's case name `v0.55.4`.
- The comments of the flake's `boomdrive` input, the runner's and the companions' modules, the runner's case beside millpond, and README's The flake, name v0.55.4 and its Flume.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-flake`: the flake takes Boomdrive at `v0.55.4`.

## Impact

- `flake.nix`, `flake.lock`: Boomdrive at `v0.55.4` (`74977d7d`), with its Flume; no other input moves.
- `nix/tests/inputs.nix`; the comments of `nix/tests/runner-file.nix`, `nix/modules/host-activate.sh`, `nix/modules/runner/launcher.nix`, `nix/modules/companions/options.nix` and `nix/modules/companions/portless.nix`.
- `README.md`: The flake.
- Hosts: a crew host's runner and set tools run at Boomdrive v0.55.4 once it takes the crew release this lands in; the release's notes name it under `### Boomdrive`, and a host moving from v0.55.3 takes no step by hand, so the notes carry no `### Moving a host` step for it.
- Unchanged: crew's command, plugin, views and mod (`code.8`); the runner's options and the file it renders; `docs/architecture/` and `docs/adr/` (`docs.7`).

# crew's flake takes Boomdrive v0.55.5

## Why

crew's flake pins Boomdrive v0.55.4, so `boomdrive-crew` gives a crew host that release's sluice, v0.122.0, whose host can leave a slow submit's client with no answer: Flume's submit ends in "reading its answer from sluice host: Resource temporarily unavailable", which has held a chore on a client's machine for about ten hours. Boomdrive v0.55.5 (`83f0ce03`, 2026-12-11) is v0.55.4 with sluice v0.124.0 (`b51bf13c`), which carries that fix. Every other tool stays: flume v0.51.1, boom v0.39.0, millpond v0.2.0, timber v0.12.0, herdr v0.9.5 and headwater v0.4.0. sluice's store keeps versions 1 to 5, with no new schema. `crew-flake`'s requirement names `v0.55.4`.

## What Changes

- crew's flake takes Boomdrive's flake at `v0.55.5`, and `flake.lock` locks it at `83f0ce03`, moving the `boomdrive` node and the one node it brings: sluice to v0.124.0 (`b51bf13c`).
- `crew-flake`'s requirement and the lock's case name `v0.55.5`.
- The comments of the flake's `boomdrive` input, the runner's and the companions' modules, the runner's case beside millpond, and README's The flake, name v0.55.5 and its sluice.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-flake`: the flake takes Boomdrive at `v0.55.5`.

## Impact

- `flake.nix`, `flake.lock`: Boomdrive at `v0.55.5` (`83f0ce03`), with its sluice; no other input moves.
- `nix/tests/inputs.nix`; the comments of `nix/tests/runner-file.nix`, `nix/modules/host-activate.sh`, `nix/modules/runner/launcher.nix`, `nix/modules/companions/options.nix` and `nix/modules/companions/portless.nix`.
- `README.md`: The flake.
- Hosts: a crew host's runner and set tools run at Boomdrive v0.55.5 once it takes the crew release this lands in; the release's notes name it under `### Boomdrive`, and a host moving from v0.55.4 takes no step by hand, so the notes carry no `### Moving a host` step for it.
- Unchanged: crew's command, plugin, views and mod (`code.8`); the runner's options and the file it renders; `docs/architecture/` and `docs/adr/` (`docs.7`).

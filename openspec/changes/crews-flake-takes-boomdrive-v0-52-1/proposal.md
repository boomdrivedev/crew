# crew's flake takes Boomdrive v0.52.1

## Why

crew's flake pins Boomdrive v0.52.0, so `boomdrive-crew` gives a crew host that release's set, with Flume v0.46.0, and its runner. Boomdrive v0.52.1 (`ef90f1d8`) is out: its set takes Flume v0.48.0, which writes each drive's registered repositories into `host.toml`, the table v0.52.0's runner reads to take a drive's cloud drive; and its runner reads `host.toml` through the weir crates that Flume writes it with. Its lock moves the `flume` node alone, so the set's Flume and the runner move and nothing else.

## What Changes

- crew's flake takes Boomdrive's flake at `v0.52.1`, and `flake.lock` locks it at `ef90f1d8`, moving the `boomdrive` node and the `flume` node it brings, to v0.48.0 (`204eafd1`); crew's `nixpkgs` and `nix-darwin` still follow Boomdrive's, which lock the same revisions as v0.52.0's.
- The flake's case on Boomdrive's release in the lock checks `v0.52.1`.
- The comments of the runner's and the companions' modules name v0.52.1 as the set they are carried beside.
- README's The flake names `v0.52.1`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-flake`: the flake takes Boomdrive at `v0.52.1`.

## Impact

- `flake.nix`, `flake.lock`: Boomdrive at `v0.52.1` (`ef90f1d8`), with its `flume` at `v0.48.0` (`204eafd1`); no other input moves.
- `nix/tests/inputs.nix`; the comments of `nix/modules/host-activate.sh`, `nix/modules/runner/launcher.nix`, `nix/modules/companions/options.nix` and `nix/modules/companions/portless.nix`.
- `README.md`: The flake.
- Hosts: a crew host's runner and set tools run at Boomdrive v0.52.1, its Flume at v0.48.0, once it takes the crew release this lands in; the release's notes name it under `### Boomdrive`. No step by hand: Boomdrive v0.52.1 names none, and no commit of this change carries a `Host-move:` footer.
- Unchanged: crew's command, plugin, views and mod (`code.8`); the runner's file and options; `host-runner`'s requirements, whose case on Boomdrive's module alone reads the release the flake locks; `docs/architecture/` and `docs/adr/` (`docs.7`).

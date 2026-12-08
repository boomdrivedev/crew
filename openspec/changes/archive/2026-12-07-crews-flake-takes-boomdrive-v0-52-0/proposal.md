# crew's flake takes Boomdrive v0.52.0

## Why

crew's flake pins Boomdrive v0.50.3, so `boomdrive-crew` gives a crew host that release's set and runner. Boomdrive v0.52.0 (`cc9b50d3`) is out: its runner keeps the repositories each drive registers in `host.toml`, reports each drive's cloud drive on its branch as `drive.rec`, which crew already reads (`main-level`, `drive-state`), and takes a drive's cloud drive from the repositories the cloud registers, never by the drive's name. Its set's interval jobs end a run at their bound. Its lock is v0.50.3's, input for input, so only the set's modules and the runner move.

## What Changes

- crew's flake takes Boomdrive's flake at `v0.52.0`, and `flake.lock` locks it at `cc9b50d3`; crew's `nixpkgs` and `nix-darwin` still follow Boomdrive's, which lock the same revisions as v0.50.3's.
- The flake's case on Boomdrive's release in the lock checks `v0.52.0`.
- The comments of the runner's and the companions' modules name v0.52.0 as the set they are carried beside, and the `cloud_id` option says what v0.52.0's runner does for a drive that gives none.
- README's The flake names `v0.52.0`.
- The bump's commit names the host's step Boomdrive v0.52.0 names, in a `Host-move:` footer: a host whose runner linked a drive by its name gives that drive's `cloud_id`, or runs a Flume that writes `registered_repositories` into `host.toml`, before it takes this release.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-flake`: the flake takes Boomdrive at `v0.52.0`.
- `host-runner`: the case on Boomdrive's module alone reads the release the flake takes, not a release named in the spec.

## Impact

- `flake.nix`, `flake.lock`: Boomdrive at `v0.52.0` (`cc9b50d3`); no other input moves.
- `nix/tests/inputs.nix`; the comments of `nix/modules/host-activate.sh`, `nix/modules/runner/launcher.nix`, `nix/modules/companions/options.nix`, `nix/modules/companions/portless.nix` and `nix/tests/runner-darwin.nix`; the `cloud_id` option's description in `nix/modules/runner/options.nix`.
- `README.md`: The flake.
- Hosts: a crew host's runner and set tools run at Boomdrive v0.52.0 once it takes the crew release this lands in; the release's notes name it under `### Boomdrive`, and the host's step under `### Moving a host`.
- Unchanged: crew's command, plugin, views and mod (`code.8`); the runner's file and options; `docs/architecture/` and `docs/adr/` (`docs.7`).

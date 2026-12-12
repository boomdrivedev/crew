# crew's flake takes Boomdrive v0.55.8

## Why

crew's flake pins Boomdrive v0.55.5, so `boomdrive-crew` gives a crew host that release's set: timber v0.12.0, sluice v0.124.0 and flume v0.51.1. Production runs boomdrive-cloud `3ac9db7` since 2026-12-11 20:28Z, and the schemas it publishes are the store trees of Boomdrive v0.55.8's tools (`cab50639`, released 2026-12-11 21:34Z): timber v1 `2b61b1ee`, sluice v1 to v5, flume v1 to v4, millpond v1 and v2, boom v1. The user chose to move every host now, and the planner agreed to one move with v0.55.8. Over v0.55.5 it carries timber v0.16.0 (v0.55.7), sluice v0.125.0 and flume v0.51.4 (v0.55.8), and the set's herdr configuration, `shell_mode = "login"`, written where a host has none (v0.55.6). boom v0.39.0, millpond v0.2.0, headwater v0.4.0 and herdr v0.9.5 stay. `crew-flake`'s requirement names `v0.55.5`.

## What Changes

- crew's flake takes Boomdrive's flake at `v0.55.8`, and `flake.lock` locks it at `cab50639`, moving the `boomdrive` node and the three nodes it brings: flume to v0.51.4 (`44180630`), sluice to v0.125.0 (`4a293882`) and timber to v0.16.0 (`794b6b38`), whose own `sluice` input follows the set's.
- `crew-flake`'s requirement and the lock's case name `v0.55.8`.
- The comments of the flake's `boomdrive` input, the runner's and the companions' modules, the runner's case beside millpond, and README's The flake, name v0.55.8 and its tools.
- crew's release notes name, under `### Moving a host`, each step Boomdrive v0.55.6 and v0.55.7 give a host: herdr's configuration reloaded, or written by hand where a host's own file stands, and timber's serving process ended, its old store rebuilt, a repository's policy renamed and an adapter's placeholder renamed.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-flake`: the flake takes Boomdrive at `v0.55.8`.

## Impact

- `flake.nix`, `flake.lock`: Boomdrive at `v0.55.8` (`cab50639`), with its flume, sluice and timber; no other input moves.
- `nix/tests/inputs.nix`; the comments of `nix/tests/runner-file.nix`, `nix/modules/host-activate.sh`, `nix/modules/runner/launcher.nix`, `nix/modules/companions/options.nix` and `nix/modules/companions/portless.nix`.
- `README.md`: The flake.
- Hosts: a crew host's runner and set tools run at Boomdrive v0.55.8 once it takes the crew release this lands in; the release's notes name it under `### Boomdrive`, and list under `### Moving a host` the six steps Boomdrive v0.55.6 and v0.55.7 name.
- Unchanged: crew's command, plugin, views and mod (`code.8`); the runner's options and the file it renders; `docs/architecture/` and `docs/adr/` (`docs.7`).

# crew's flake takes Boomdrive v0.55.9

## Why

crew's flake pins Boomdrive v0.55.8 (`cab50639`), and crew v0.74.1 released it. Boomdrive v0.55.9 (`c350ee1e`, released 2026-12-11 23:16Z) is v0.55.8 with the boot's place lookup fixed alone (`main--the-boot-finds-its-place-by-statuss-name`: `nix/boot.nix`, `nix/tests/boot.nix` and `install.sh`'s version line), so the boot finds its place by the name Flume v0.51.4's status gives. Its cache run 48896412699 passed boot (aarch64-linux) and every build, the first set since v0.46.1 whose boot passes, which design's rule `the-boot-starts-a-place-before-a-set-reaches-a-box` requires before the client's machine takes a set. Every tool stays as in v0.55.8: timber 0.16.0, sluice 0.125.0, flume 0.51.4, boom 0.39.0, millpond 0.2.0, headwater 0.4.0 and herdr 0.9.5. swancloud's `chore--the-hosts-take-crew-v0-74-1` waits on a crew release that locks it, so every host moves together. `crew-flake`'s requirement names `v0.55.8`.

## What Changes

- crew's flake takes Boomdrive's flake at `v0.55.9`, and `flake.lock` locks it at `c350ee1e`, moving the `boomdrive` node alone: Boomdrive's own lock is the same at both tags, so every tool's node stays.
- `crew-flake`'s requirement and the lock's case name `v0.55.9`.
- The comments of the flake's `boomdrive` input, the runner's and the companions' modules, the runner's case beside millpond, and README's The flake, name v0.55.9.
- crew's release notes name Boomdrive v0.55.9 and no step under `### Moving a host`: Boomdrive v0.55.9's notes give a host none, and the six crew v0.74.1 carried for v0.55.8 stand.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-flake`: the flake takes Boomdrive at `v0.55.9`.

## Impact

- `flake.nix`, `flake.lock`: Boomdrive at `v0.55.9` (`c350ee1e`); no other input moves.
- `nix/tests/inputs.nix`; the comments of `nix/tests/runner-file.nix`, `nix/modules/host-activate.sh`, `nix/modules/runner/launcher.nix`, `nix/modules/companions/options.nix` and `nix/modules/companions/portless.nix`.
- `README.md`: The flake.
- Hosts: a crew host's runner and set tools run at Boomdrive v0.55.9 once it takes the crew release this lands in; the release's notes name it under `### Boomdrive`, and its host takes no step by hand beyond crew v0.74.1's.
- Unchanged: crew's command, plugin, views and mod (`code.8`); the runner's options and the file it renders; `docs/architecture/` and `docs/adr/` (`docs.7`).

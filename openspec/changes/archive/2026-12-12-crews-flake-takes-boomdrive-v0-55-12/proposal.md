# crew's flake takes Boomdrive v0.55.12

## Why

crew's flake pins Boomdrive v0.55.11 (`97c5cc1c`), and crew v0.77.1 released it. That set's cache run 48937287034 failed its boot (aarch64-linux): the boot's test repository has no `origin/HEAD`, which flume v0.52.0 reads only from the copy. Design's rule `the-boot-starts-a-place-before-a-set-reaches-a-box` holds the client's machine at its set until a set's boot passes, so crew v0.77.1 is never to be pinned. Boomdrive v0.55.12 (`d37cabbf`, released 2026-12-12 14:03Z from main at `0b6958e7`) is v0.55.11 with one fix, `b7c6f2b7`: the boot makes its test repository by `git clone`, so git names its default branch there. Its cache run 48983140685 passed boot (aarch64-linux) and every build, so this set may reach every host, the client's machine among them. Every tool stays as in v0.55.11: flume 0.52.0, sluice 0.126.0, boom 0.39.0, timber 0.16.0, millpond 0.2.0, headwater 0.4.0 and herdr 0.9.5. Its notes say a host takes no step by hand. `crew-flake`'s requirement names `v0.55.11`.

## What Changes

- crew's flake takes Boomdrive's flake at `v0.55.12`, and `flake.lock` locks it at `d37cabbf`, moving the `boomdrive` node alone: Boomdrive's own lock is the same at both tags, so every tool's node stays.
- `crew-flake`'s requirement and the lock's case name `v0.55.12`.
- The comments of the flake's `boomdrive` input, the runner's and the companions' modules, the runner's case beside millpond, and README's The flake, name v0.55.12.
- crew's release notes name Boomdrive v0.55.12 and no step under `### Moving a host`: Boomdrive v0.55.12's notes give a host none.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-flake`: the flake takes Boomdrive at `v0.55.12`.

## Impact

- `flake.nix`, `flake.lock`: Boomdrive at `v0.55.12` (`d37cabbf`); no other input moves.
- `nix/tests/inputs.nix`; the comments of `nix/tests/runner-file.nix`, `nix/modules/host-activate.sh`, `nix/modules/runner/launcher.nix`, `nix/modules/companions/options.nix` and `nix/modules/companions/portless.nix`.
- `README.md`: The flake.
- Hosts: a crew host's runner and set tools run at Boomdrive v0.55.12 once it takes the crew release this lands in, the client's machine among them, since its set's boot passed; the release's notes name it under `### Boomdrive`, and its host takes no step by hand.
- Unchanged: crew's command, plugin, views and mod (`code.8`); the runner's options and the file it renders; `docs/architecture/` and `docs/adr/` (`docs.7`).

# crew's flake takes Boomdrive v0.55.11

## Why

crew's flake pins Boomdrive v0.55.9 (`c350ee1e`), and crew v0.74.3 released it. Boomdrive v0.55.11 (`97c5cc1c`, released 2026-12-12 05:38Z from main at `e01586e0`) carries the fixes for the GitHub flood, two releases over it: v0.55.10 (released 04:26Z) gives the runner's crew parts a floor of 15 seconds between the passes a change of Flume's status wakes (`d2eb023e`), and v0.55.11 has the set take flume v0.52.0 and sluice v0.126.0 (`323a467b`), each of which fetches its copy of a repository only when it needs to and says how old that copy is. boom v0.39.0, timber v0.16.0, millpond v0.2.0, headwater v0.4.0 and herdr v0.9.5 stay. Both releases' notes say a host takes no step by hand.

Its cache run 48937287034 built every system, but its boot (aarch64-linux) failed: the boot's test repository has no `origin/HEAD`, which flume v0.52.0 reads only from the copy. Design's rule `the-boot-starts-a-place-before-a-set-reaches-a-box` holds the client's machine at its set until a set's boot passes; it holds no other host, so a host other than the box takes this release, and the box waits for a later set whose boot passes. `crew-flake`'s requirement names `v0.55.9`.

## What Changes

- crew's flake takes Boomdrive's flake at `v0.55.11`, and `flake.lock` locks it at `97c5cc1c`, moving the `boomdrive` node and the two nodes it brings: flume to v0.52.0 (`ddd49f47`) and sluice to v0.126.0 (`92f0b748`).
- `crew-flake`'s requirement and the lock's case name `v0.55.11`.
- The comments of the flake's `boomdrive` input, the runner's and the companions' modules, the runner's case beside millpond, and README's The flake, name v0.55.11 and what its moved tools and runner now do.
- crew's release notes name Boomdrive v0.55.11 and no step under `### Moving a host`: neither release's notes give a host one.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-flake`: the flake takes Boomdrive at `v0.55.11`.

## Impact

- `flake.nix`, `flake.lock`: Boomdrive at `v0.55.11` (`97c5cc1c`), with its flume and sluice; no other input moves.
- `nix/tests/inputs.nix`; the comments of `nix/tests/runner-file.nix`, `nix/modules/host-activate.sh`, `nix/modules/runner/launcher.nix`, `nix/modules/companions/options.nix` and `nix/modules/companions/portless.nix`.
- `README.md`: The flake.
- Hosts: a crew host's runner and set tools run at Boomdrive v0.55.11 once it takes the crew release this lands in; the release's notes name it under `### Boomdrive`, and its host takes no step by hand. A Mac's sluice agent reloads once at its switch. The client's machine does not take this release, since its set's boot failed.
- Unchanged: crew's command, plugin, views and mod (`code.8`); the runner's options and the file it renders; `docs/architecture/` and `docs/adr/` (`docs.7`).

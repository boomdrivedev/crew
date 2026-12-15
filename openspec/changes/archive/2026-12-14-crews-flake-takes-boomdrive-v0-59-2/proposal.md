# crew's flake takes Boomdrive v0.59.2

## Why

crew's flake pins Boomdrive v0.55.12 (`d37cabbf`), and every host takes the set only through crew's lock, so each stays at crew v0.77.2's set until a crew release locks a newer one. Boomdrive v0.59.2 (`801f25b7`, landed 2026-12-15 03:19Z by #103) is the first release since v0.57.1 whose runner builds from source in Nix: from v0.58.0 the runner takes weir-resident, whose bindgen found no libclang in the Linux sandbox until #103 gave the package `rustPlatform.bindgenHook`. Its publish run 49454103928 is green: the cache built on x86_64-linux, aarch64-linux and aarch64-darwin, and the boot (aarch64-linux) passed. Its tools: flume v0.55.0, sluice v0.133.0, timber v0.16.0, boom v0.39.0; millpond, headwater and herdr stay.

From v0.58.0 the set's modules give Flume a `[set]`, the set's version and each tool's, only where `services.boomdrive.version` holds the set's tag, which "the flake that pins the set" fills with `boomdrive.lib.pinnedTag ./flake.lock "boomdrive"`. For a crew host that flake is crew's: a host's own lock follows crew's `boomdrive`, and `pinnedTag` gives null for a follows. `crew-flake`'s requirement names `v0.55.12`.

## What Changes

- crew's flake takes Boomdrive's flake at `v0.59.2`, and `flake.lock` locks it at `801f25b7` by `nix flake update boomdrive`, moving the `boomdrive` node and the two it brings: flume to v0.55.0 (`150da3e2`) and sluice to v0.133.0 (`be84fe88`).
- `boomdrive-crew` gives `services.boomdrive.version` the tag crew's lock pins Boomdrive at, read by Boomdrive's `lib.pinnedTag`, at `mkDefault`, so Flume's `[set]` names the set's version and each tool's on every crew host, and a host that pins the set itself gives its own.
- `crew-flake`'s requirement and the lock's case name `v0.59.2`; a new requirement and its cases hold the set's tag.
- The comments of the flake's `boomdrive` input, the runner's and the companions' modules, the runner's case beside millpond, and README's The flake, name v0.59.2 and its tools; README says the host module gives the set its tag.
- crew's release notes name, under `### Moving a host`, the two steps sluice v0.133.0 gives each host (Boomdrive v0.58.1), and the tag's step for a host that pins the set itself (Boomdrive v0.58.0).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-flake`: the flake takes Boomdrive at `v0.59.2`, and the host module gives the set its release tag from crew's lock.

## Impact

- `flake.nix`, `flake.lock`: Boomdrive at `v0.59.2` (`801f25b7`), with its flume and sluice; no other input moves. `hostModuleOf` gives the set's tag.
- `nix/tests/inputs.nix`, `nix/tests/set-version.nix` (new), `nix/tests/default.nix`; the comments of `nix/tests/runner-file.nix`, `nix/modules/host-activate.sh`, `nix/modules/runner/launcher.nix`, `nix/modules/companions/options.nix` and `nix/modules/companions/portless.nix`.
- `README.md`: The flake.
- Hosts: a crew host's runner and set tools run at Boomdrive v0.59.2 once it takes the crew release this lands in, and its flume host tells the cloud the set's version and each tool's. Each host's operator takes sluice's two steps around the switch; the release's notes list them.
- Unchanged: crew's command, plugin, views and mod (`code.8`); the runner's options and the file it renders; `docs/architecture/` and `docs/adr/` (`docs.7`).

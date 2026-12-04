# crew's flake sets up a crew host

## Why

A developer other than the owner runs a drive of their own on an Apple silicon Mac or a NixOS machine, set up by their coding agent, and the host that runs crew takes the `boomdrive-crew` flake: Boomdrive's set with crew and everything crew needs, chosen by a few settings in the host's flake (Boom: `a-host-that-runs-crew-takes-the-boomdrive-crew-flake`, accepted 2026-12-04; `a-developer-runs-a-drive-of-their-own`). Today crew's flake gives only `services.crew`, which writes crew's teams file; recutils, crit, crew's follower and the service that brings crew's agents back after a restart come from the fleet's own configuration, which another developer does not have, and the drive, the runner's account and the kept repositories are written by hand in three modules. crew's setup skill (`crews-setup-skill-writes-the-hosts-flake`, after this unit) writes one flake that imports this module.

## What Changes

- crew's flake takes Boomdrive's flake as an input, at its release tag, with Boomdrive's own `crew` input following this flake, so the set's crew is this crew.
- crew's flake gives `darwinModules.boomdrive-crew` and `nixosModules.boomdrive-crew`, a host module that imports Boomdrive's set module and crew's own `services.crew` module.
- The host module's settings, `services.boomdrive-crew`, are what the host's flake chooses: `enable`, the `drive`'s label, the drive's `repositories`, its `state` repository, the Claude `accounts` its roles run under, and the `link_host` review links name, `localhost` or the host's Tailscale name. None has a default.
- With it on, the module turns on the runner and gives it one account named for the drive, serving the drive's repositories under crew as its control plane, with the drive's state repository; it turns on crew's module with this host's drive and host, Pending You and portless; and it installs recutils and crit.
- crew's follower, `crew _follow`, runs as a service of the user who runs crew, started at login or boot and again whenever it ends.
- A service brings crew's agents back after a restart: once the drive's herdr session has restored its layout, or after a bounded wait, it runs `crew revive` once.
- The module writes the drive into crew's teams file from the settings: its blueprints repository is the first of its repositories, its herdr session and console folder are the drive's, under the runner's repository root, every role stands, and its batch setting is 5 changes or 4 hours. A host's own value for any of these keys wins.
- The teams file carries the link host as `link_host`, which crew's reading ignores until `crew-names-no-host` reads it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-flake`: the flake gives the `boomdrive-crew` host module beside `services.crew`, with its settings, what it turns on and installs, the teams file it writes for the drive, and crew's follower and revive services.

## Impact

- `flake.nix` and `flake.lock`: the `boomdrive` input, with its `crew` following this flake and this flake's `nixpkgs` and `nix-darwin` following Boomdrive's; the `boomdrive-crew` outputs.
- `nix/modules/`: the host module, its options, its darwin and NixOS halves, and the revive script.
- `nix/inputs.nix`: an input that follows the root flake resolves to the flake under check.
- `nix/tests/`: the host module's cases, a pinned file `nix/tests/files/developer.json`, and the revive script's cases.
- `tests/py/test_module_file.py`: crew loads the pinned developer file.
- `devenv.nix`: `CREW_FLAKE_INPUTS` gives Boomdrive's inputs too, since the checks evaluate its module.
- `README.md`: The flake section names the host module, its settings and what it runs.
- Unchanged: `services.crew`'s options, its file's rendering and its activation; crew's command, plugin, views and mod (`code.8`), since nothing crew models changes; `docs/architecture/` and `docs/adr/` (`docs.7`).

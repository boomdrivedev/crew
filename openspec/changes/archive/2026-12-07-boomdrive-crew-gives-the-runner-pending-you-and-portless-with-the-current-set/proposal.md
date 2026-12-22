# boomdrive-crew gives the runner, Pending You and portless with the current set

## Why

Boomdrive v0.50.0 took the runner, crew, crew's companions (Pending You, Plannotator, plannotator-tui) and portless out of its set, since a host that runs crew takes the `boomdrive-crew` flake, which adds them, and the set carries none of them (Boom: `a-host-that-runs-crew-takes-the-boomdrive-crew-flake`, `a-host-has-no-runner`; Boomdrive's archived change `the-set-runs-flume-host-and-no-runner`). crew's flake still pins Boomdrive v0.42.3 and leaves the runner and the companions to Boomdrive's module, so the fleet's four runner hosts and a client's machine cannot move past Boomdrive v0.49.2 until a crew release gives a host the runner with Boomdrive v0.50.x's set and its notes say where the runner now comes from (boomdrive-planner's signal `2026-12-07-boomdrive-planner-b13a692b/01`). Boomdrive v0.50.3 is the first release whose runner confirms in the host's feed order beside Flume 0.46.0, which its set holds.

## What Changes

- crew's flake takes Boomdrive's flake at `v0.50.3`. Boomdrive's set holds no crew, so the `crew` follow goes; crew's `nixpkgs` and `nix-darwin` still follow Boomdrive's.
- `boomdrive-crew` carries the runner's module, which Boomdrive v0.49.2 held, at the same option paths: `services.boomdrive.package`, `accounts`, `settings`, `logFile`, `dataDir` and `cloneDirs`. The runner runs where the set's switch, `services.boomdrive.enable`, is on, as it did: a launchd agent on nix-darwin that runs the copy the host's identity signs, a systemd user unit on NixOS that is kept on the current file and package. Its file is rendered and linked as before, with no `inboxes`, since the set's own job now ticks millpond. The runner's package is Boomdrive v0.50.3's `packages.<system>.boomdrive`.
- `boomdrive-crew` gives, as Boomdrive's module gave: each drive's stream and repositories to Flume, each crew drive's `machine` and `state`, crew's kept repositories from the runner's clones and views, crew's source to Flume, the launcher's entry for each drive of the host, and, on NixOS, `services.crew.user` from the set's user.
- `boomdrive-crew` carries Pending You, Plannotator, plannotator-tui and portless at the same option paths, `services.boomdrive.<tool>.enable` and `.package`, with the same defaults, at the versions Boomdrive v0.49.2 gave: Pending You's folder, its sign-in command, its MCP server, its wake mod and its herdr plugin; Annotate, Plannotator's herdr plugin; and crew's, Pending You's and Plannotator's Claude Code plugins, from crew's own marketplace, `boomdrive-crew`, in place of their `@boomdrive` installs.
- crew's release notes end with `### Moving a host`, a line for each `Host-move:` footer of the release's commits, as Boomdrive's notes do, and `### Boomdrive`, the Boomdrive release the release's flake takes, at which a crew host's runner and set tools run. A commit with the footer is released whatever its type.
- The commit that moves the runner's source names each host's move in `Host-move:` footers: a host that took Boomdrive's module for the runner, the companions or portless takes `boomdrive-crew` from this crew release, with the same settings.

## Capabilities

### New Capabilities

- `host-runner`: the runner's module that `boomdrive-crew` carries: its options, its file, its service on each platform, its folders, and what it gives Flume, crew and the launcher.
- `host-companions`: Pending You, Plannotator, plannotator-tui and portless as `boomdrive-crew` gives them: their switches and packages, Pending You's folder, sign-in, server and wake mod, their herdr plugins, and the Claude Code plugins of crew's marketplace.

### Modified Capabilities

- `crew-flake`: the flake takes Boomdrive at `v0.50.3`, whose set holds no crew; the host module imports the runner's and the companions' modules; it turns on Plannotator and plannotator-tui beside Pending You and portless; and on NixOS it gives crew's user.
- `crew-release`: the notes name each host's move and the Boomdrive release the flake takes.

## Impact

- `flake.nix`, `flake.lock`: Boomdrive at `v0.50.3` with no `crew` follow; the inputs `pendingyou`, `llm-agents`, `herdr-pendingyou`, `herdr-annotate` and `portless` at the revisions Boomdrive v0.49.2 locked; the companions' packages and crew's marketplace as outputs.
- `nix/modules/`: the runner's and the companions' modules, their activation script, and the host module's imports; `nix/packages/`: the companions', portless's and the marketplace's recipes.
- `nix/tests/`: the cases Boomdrive v0.49.2 held for the runner's module and the companions, carried, with their fixtures; `nix/inputs.nix`, `devenv.nix` as the new inputs need.
- `cliff.toml`, `release.sh`, `tests/contract/test_release.py`: the notes' two sections.
- `README.md`: The flake and the release's notes.
- Hosts: a host that took Boomdrive's module for the runner or the companions takes `boomdrive-crew` from this release, at the same settings. Its activation moves each Claude Code home's crew, Pending You and Plannotator plugins from `@boomdrive` to `@boomdrive-crew`, with no step by hand.
- Unchanged: `services.crew`'s options and file; crew's command, plugin, views and mod (`code.8`); `docs/architecture/` and `docs/adr/` (`docs.7`).

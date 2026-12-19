# Proposal

## Why

A host has no runner (Boom `a-host-has-no-runner@b96f3f7f475b`, accepted 2026-12-18 with its cause `a-machine-attaches-once-through-weir-attach-for-every-tool@2d3bc0d0975c`): `boomdrive run`, its service and the runner's protocol go, and the closed `boomdrive` binary takes the name. crew's flake still installs Boomdrive's runner and runs `boomdrive run --config` as a service (`nix/modules/runner/darwin.nix:62-74`, `nix/modules/runner/nixos.nix`), so a crew host would hold two `bin/boomdrive`. And crew's places reach Flume only through that runner: crew appends a request to `requests.rec`, and the runner's crew part carries it into Flume and reports Flume's status on `<label>/runner/<host>`. So the release that drops the runner must also carry crew's requests itself, and no crew release with neither reaches a host.

## What Changes

- **crew carries its own requests into Flume.** A carry pass, `crew _carry <label>`, runs on the drive's machine: it answers each request in order by the Flume command, or the sluice command for a preview, that Boomdrive's runner ran for it at v0.64.1, with the same outcomes, and launches each place in the repository folder crew's teams file names.
- **crew writes the report it reads.** The pass writes `<label>/runner/<host>` itself, in the files and the formats crew reads there now: `runner.rec`, `answers.rec`, `places.rec`, `repositories.rec`, `previews.rec` and `drive.rec`. The branch keeps its name, so each answer Boomdrive's runner wrote stays answered and each place it launched keeps its record. Every reader of the branch reads as before.
- **The host's follower runs the passes.** For each drive whose machine is its host, the follower starts a pass once the drive's branch moves and at each tick, while the drive holds work to carry or a place to read, never two at once. After a pass whose places changed, the pass raises each landings card due a land on proof, as `crew _reported` does.
- **A pass carries nothing while Boomdrive's runner runs.** It takes the runner's lock, `<data>/lock`, as the runner takes it, so on a host where crew's new release is live before the host's switch removes the runner, only one of them carries.
- **crew's flake runs and installs no runner.** **BREAKING** for a host's configuration: the runner's agent and unit, its package in the profile, its rendered file and its link, the signing of its copy and NixOS's keep step go, and so do the options `services.boomdrive.package` and `logFile`, which fail evaluation where a host sets them. The activation removes crew's old link of the runner's file and, on NixOS, stops a runner unit still running. The accounts, the drives' streams to Flume, crew's drives, crew's kept repositories, crew's Flume source and the launcher stay, each as it is now. Each key that only the runner's file read is said in a warning.
- **The words follow.** README, the crew skill, the setup skill, the usage header and the briefs say that crew carries its requests itself.
- **Boom.** This change proposes `a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa`, amending `@4f8e489fa0ba`: the flake adds no runner, and crew's follower carries each request into flume. Its cause is `a-machine-attaches-once-through-weir-attach-for-every-tool@2d3bc0d0975c`. It waits for the person's accept in Boom.

## Capabilities

### New Capabilities

- `request-carry`: crew carries each request of a drive into Flume itself, on the drive's machine, writes the report on `<label>/runner/<host>`, and raises the landings due after a report whose places changed.

### Modified Capabilities

- `host-runner`: crew's flake runs no runner and installs none. The runner's service, package, file, link, signing and keep step go. The activation removes crew's link of the runner's file and stops a runner unit still running on NixOS. The options keep what crew's other modules read.
- `crew-flake`: the host module turns on the set with one account for each drive, and gives the runner no `cloud_id` and no control plane.
- `drive-state`: crew's carry on the drive's machine takes a kit's work, and crew writes the host's branch it reads.
- `bolt-teams`: a started bolt's launches are carried by crew on the drive's machine.
- `bolt-plan`: a start's launches are carried by crew on the drive's machine.
- `rail-cards`: crew's carry raises the landings due after each report whose places changed.
- `crew-board`: the follower starts a drive's carry pass where the drive holds work to carry.
- `host-setup`: setup's last line no longer says the runner keeps the drives' code current.

## Impact

- `plugin/lib/`: a new `carry.py`, the pass's decisions as functions of facts; `plan.py` gains the pass's reads and acts and `crew _carry`; `board.py`'s follower starts passes; `runner.py`'s words on who writes the branch; `crew.py` the drive a launch goes to.
- `plugin/bin/crew`: `_carry`, and the usage header.
- `nix/modules/runner/`, `nix/modules/host.nix`, `nix/modules/host-activate.sh`, `flake.nix`, and `nix/tests/`: the runner leaves; the files keep their names.
- `tests/`: the logic, contract and end-to-end cases of the carry; stub flume and stub sluice answer what the carry runs; `tests/moon.yml`.
- `README.md`, `plugin/skills/crew/SKILL.md`, `plugin/skills/setting-up-crew/SKILL.md`, `plugin/roles/*.md`.
- Other repositories: swancloud's pin of crew's flake moves only once swancloud's configuration and checks stop naming the runner's package, `logFile` and command line (`lib/boomdrive.nix`, `flake.nix`). Boomdrive frees the `boomdrive` name (its own unit) after this release.
- Hosts: each host stops its runner at the switch that takes this release. Each clone and view the runner made stays where it is.

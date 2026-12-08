# Design: crew's flake takes Boomdrive v0.52.0

## Context

crew's flake takes Boomdrive's flake at a release tag; `boomdrive-crew` imports that release's set module and runs its runner, `packages.<system>.boomdrive` (`host-runner`, "The runner is Boomdrive's release's"). It stands at v0.50.3. Boomdrive v0.52.0 (`cc9b50d3`, 2026-12-08) is the newest release. Read from Boomdrive's tags:

- `flake.nix` and `flake.lock` are v0.50.3's byte for byte: the same nixpkgs (`1d060086`), nix-darwin (`ff0e21a4`) and tools (Flume 0.46.0, sluice 0.116.8, herdr 0.9.5, boom 0.30.0, timber 0.9.0, millpond 0.1.0, worktrunk 0.82.0). The lock moves the `boomdrive` node alone.
- Under `nix/`, the set's interval jobs, the places' cache refresh and millpond's tick, end a run at their bound (`interval.nix`). Nothing crew's carried modules call changed: Boomdrive's `toml.nix`, its signing step, its launcher and its option paths are as v0.50.3 had them.
- The runner (v0.51.0) writes `drive.rec` on its branch, the drive its launches go to, which crew's `main-level` and `drive-state` already read; and (v0.52.0) keeps each drive's registered repositories from `host.toml` and links no drive to a cloud drive by its name, `<data>/drive-links.json` read no more. Its one breaking change, and its one step for a host.

Rules this relies on: `flake.3` (the checks evaluate the locked inputs offline; the lock's case in `nix:test`); `code.10` (the release's notes name the Boomdrive the lock takes, and each `Host-move` footer); `roles.5` (the runner is Boomdrive's, crew carries no mechanism of it). The change touches `flake.md`'s area (`flake.nix`, `flake.lock`, `nix/`) and `docs.md`'s (`README.md`, `openspec/`).

## Goals / Non-Goals

**Goals:** a crew host's runner and set tools run at Boomdrive v0.52.0; the release's notes name the host's step.

**Non-Goals:** any change to the runner's options, file or service; following a newer Flume than v0.52.0's set holds.

## Decisions

### 1. Boomdrive at `v0.52.0`, the lock moving the `boomdrive` node alone

`inputs.boomdrive.url = "github:boomdrivedev/boomdrive/v0.52.0"`, locked by `nix flake lock --update-input boomdrive`. Since v0.52.0 locks what v0.50.3 locked, every follow of crew's resolves to the same revision, and crew's package, its companions and portless build from the same nixpkgs.

Not v0.51.0: it carries the runner's `drive.rec` but keeps the link by name, which v0.52.0 drops for the registered repositories; crew takes the newest release, as the drive's plan asks.

### 2. The spec names the pin once

`crew-flake`'s requirement names the tag, since the pin is the requirement. `host-runner`'s case on Boomdrive's module alone reads the release the flake takes, so the next bump modifies one requirement, not two.

### 3. The comments and the `cloud_id` option name what v0.52.0 does

The runner's and the companions' modules say they are carried since Boomdrive's set declares none of them; that set is now v0.52.0's, which still declares none. The `cloud_id` option's description said a drive that gives none keeps its places on the host; v0.52.0's runner gives such a drive the cloud drive that registers the most of its repositories, and none on a tie, and links none by name, as Boomdrive's README says.

### 4. The host's step in a `Host-move:` footer

Boomdrive v0.52.0's notes name one step: move the host's Flume to the release that writes `registered_repositories` into `host.toml` before this runner, or set the `cloud_id` of each drive the earlier runner linked by name. A crew host takes the runner through `boomdrive-crew`, so crew's bump commit carries that step in crew's words, naming `services.boomdrive.accounts`, where a host gives a drive's `cloud_id`. The commit is a `feat(flake)`, as the bump to v0.50.3 was; the footer carries the step into `### Moving a host`.

## Risks / Trade-offs

- A host whose drives were linked by name, with no `cloud_id` and no registered repositories, sends its launches to `local` until it gives a `cloud_id`. The footer says so; Boomdrive's runner says what each drive takes once while it stands.

## After deploy

None: the flake's cases check the lock and every module's evaluation at v0.52.0, and what a host takes is its own release bump.

## Task notes

**1.1** `flake.nix`'s `boomdrive` input and its comment; `flake.lock` by `nix flake lock --update-input boomdrive`. The commit's footer: `Host-move: A host whose runner linked a drive to its cloud drive by the drive's name gives that drive's cloud_id in services.boomdrive.accounts, or moves its Flume to the release that writes registered_repositories into host.toml, before it takes this release: Boomdrive v0.52.0's runner, which boomdrive-crew runs, links no drive by its name and reads <data>/drive-links.json no more.`

**1.2** `nix/tests/inputs.nix`: the tag `v0.52.0` in its comment, its check and its messages.

**1.3** The comments naming the set beside which the modules are carried, and `nix/modules/runner/options.nix`'s `cloud_id` description.

**1.4** README's The flake: the tag in its first paragraph.

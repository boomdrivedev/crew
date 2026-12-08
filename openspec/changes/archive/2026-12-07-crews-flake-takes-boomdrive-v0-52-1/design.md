# Design: crew's flake takes Boomdrive v0.52.1

## Context

crew's flake takes Boomdrive's flake at a release tag; `boomdrive-crew` imports that release's set module and runs its runner, `packages.<system>.boomdrive` (`host-runner`, "The runner is Boomdrive's release's"). It stands at v0.52.0. Boomdrive v0.52.1 (`ef90f1d8`, 2026-12-08) is the newest release, one fix, `fix(nix): the set takes flume v0.48.0` (`37172abe`). Read from Boomdrive's tags:

- `flake.nix` moves its `flume` input from `v0.46.0` to `v0.48.0`, and `flake.lock` moves the `flume` node alone, to `204eafd1`: nixpkgs, nix-darwin, rust-overlay and every other tool stay as v0.52.0 locked them. Flume v0.48.0's own flake and lock are v0.46.0's, so its follows stand.
- Under `nix/`, only `least-versions.nix` (Flume's least version rises to 0.48.0) and `packages/git-crates.nix` (the runner's weir crates at `e1109212`, the revision Flume v0.48.0 takes) move. Nothing crew's carried modules call changed: Boomdrive's `toml.nix`, its signing step, its launcher and its option paths are as v0.52.0 had them, and Flume's module takes no new option.
- Flume v0.48.0 writes each drive's registered repositories into `host.toml`, the table `registered_repositories`, which v0.52.0's runner already reads to take a drive's cloud drive where the drive gives no `cloud_id`. With v0.52.0 a host met that by giving a `cloud_id` or running a Flume of its own that writes the table; v0.52.1's set gives it the Flume that does.
- Boomdrive's notes name no step: a host moving from the set's Flume v0.46.0 to v0.48.0 keeps Flume's state, its places in flight among them, and `registered_repositories` fills at the cloud's next `v3.DriveRepositories`.

Rules this relies on: `flake.3` (the checks evaluate the locked inputs offline; the lock's case in `nix:test`); `code.10` (the release's notes name the Boomdrive the lock takes, and each `Host-move` footer); `roles.5` (the runner and Flume are Boomdrive's and Flume's, crew carries no mechanism of either). The change touches `flake.md`'s area (`flake.nix`, `flake.lock`, `nix/`) and `docs.md`'s (`README.md`, `openspec/`).

## Goals / Non-Goals

**Goals:** a crew host's runner and set tools run at Boomdrive v0.52.1, its Flume at v0.48.0.

**Non-Goals:** any change to the runner's options, file or service; a Flume newer than v0.52.1's set holds.

## Decisions

### 1. Boomdrive at `v0.52.1`, the lock moving `boomdrive` and `flume`

`inputs.boomdrive.url = "github:boomdrivedev/boomdrive/v0.52.1"`, locked by `nix flake lock --update-input boomdrive`. crew's lock holds Boomdrive's inputs as its own nodes, so the `flume` node moves with it, to the revision Boomdrive's lock names; every follow of crew's resolves to the same revision as before, and crew's package, its companions and portless build from the same nixpkgs.

### 2. The spec names the pin once

`crew-flake`'s requirement names the tag, since the pin is the requirement; `host-runner`'s case reads the release the flake locks and does not move.

### 3. The comments name v0.52.1's set

The runner's and the companions' modules say they are carried since Boomdrive's set declares none of them; that set is now v0.52.1's, which still declares none. The `cloud_id` option's description already says what the runner does for a drive that gives none, which v0.52.1's runner does as v0.52.0's did.

### 4. A `fix(flake)` commit with no `Host-move:` footer

Boomdrive v0.52.1 is a patch release of one fix, and names no step for a host, so crew's bump is a `fix(flake)`, a patch of crew's release by `code.10`'s reading of the commits, and carries no `Host-move:` footer. Not a `feat(flake)`, as the bumps to v0.50.3 and v0.52.0 were: those took releases that gave a host new behaviour of the runner's; this one takes the set's Flume to the release the runner already relied on, which Boomdrive itself files as a fix.

## Risks / Trade-offs

- A host with a Flume of its own newer than the set's keeps it where its configuration gives it; nothing here changes which Flume wins.

## After deploy

None: the flake's cases check the lock and every module's evaluation at v0.52.1, and what a host takes is its own release bump.

## Task notes

**1.1** `flake.nix`'s `boomdrive` input and its comment; `flake.lock` by `nix flake lock --update-input boomdrive`, which moves the `boomdrive` and `flume` nodes and no other.

**1.2** `nix/tests/inputs.nix`: the tag `v0.52.1` in its comment, its check and its messages.

**1.3** The comments naming the set beside which the modules are carried: `nix/modules/host-activate.sh`, `nix/modules/runner/launcher.nix`, `nix/modules/companions/options.nix`, `nix/modules/companions/portless.nix`.

**1.4** README's The flake: the tag in its first paragraph.

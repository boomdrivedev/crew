# Design: crew's flake takes Boomdrive v0.55.9

## Context

crew's flake takes Boomdrive's flake at a release tag; `boomdrive-crew` imports that release's set module and runs its runner (`host-runner`, "The runner is Boomdrive's release's"). It stands at v0.55.8, released in crew v0.74.1. Boomdrive v0.55.9 (`c350ee1e`, 2026-12-11 23:16Z) is one fix over it, read from Boomdrive's compare of the two tags and its notes:

- **v0.55.9** (`c563918f`, landed by `b0e59252`): the boot's stage lookup finds its place by `line.name`, which Flume's place-status spec gives every place, where it matched by `place`, which Flume v0.51.4 gives as the folder's full path, so the boot matched no place and waited out its 30 minutes. It touches `nix/boot.nix`, `nix/tests/boot.nix`, `install.sh`'s version line, and the release's `Cargo.toml` and `Cargo.lock`. Its notes say a host takes no step by hand. Its Tools table is v0.55.8's: boom 0.39.0, flume 0.51.4, headwater 0.4.0, herdr 0.9.5, millpond 0.2.0, sluice 0.125.0, timber 0.16.0.

Its cache run, 48896412699 at `c350ee1e`, passed boot (aarch64-linux) and the three builds: the first set since v0.46.1 whose boot passes, which design's rule `the-boot-starts-a-place-before-a-set-reaches-a-box` asks of a set before the client's machine takes it.

No option crew's carried modules set moves: the release touches nothing under Boomdrive's `nix/modules/`.

Rules this relies on: `flake.3` (the checks evaluate the locked inputs offline; the lock's case in `nix:test`); `code.10` (the release's notes name the Boomdrive the lock takes, and a `Host-move` footer for each step a host takes by hand); `code.12` (crew's notes name no fleet); `roles.5` (the runner, Flume, sluice, timber and herdr are their tools', crew carries no mechanism of theirs). The change touches `flake.md`'s area (`flake.nix`, `flake.lock`, `nix/`) and `docs.md`'s (`README.md`, `openspec/`).

## Goals / Non-Goals

**Goals:** a crew host's runner and set run at Boomdrive v0.55.9, the set whose boot passes, so every host and the client's machine move to one crew release together.

**Non-Goals:** any change to the runner's options, file or service, or to any module crew carries; any tool's version; acting on any host's step, which is the host's operator's.

## Decisions

### 1. Boomdrive at `v0.55.9`, the lock moving `boomdrive` alone

`inputs.boomdrive.url = "github:boomdrivedev/boomdrive/v0.55.9"`, locked by `nix flake update boomdrive`. crew's lock holds Boomdrive's inputs as its own nodes; Boomdrive's `flake.lock` is the same at both tags, so only the `boomdrive` node moves, and every follow of crew's resolves to the same revision as before.

### 2. The spec names the pin

`crew-flake`'s requirement names the tag, since the pin is the requirement, and moves to `v0.55.9` with the lock's case.

### 3. The comments and README name the set's release

The comments that name the set beside which crew's modules are carried, the flake input's comment, the runner's case beside millpond, and README's The flake name v0.55.9, as each bump before this one has. The flake input's comment names no new behaviour of a tool, since none moves.

### 4. A `fix(flake)` commit with no `Host-move:` footer

Boomdrive v0.55.9 is a patch release of one fix, so crew's bump is a `fix(flake)`, a patch of crew's release by `code.10`, as the bumps to v0.55.0 to v0.55.8 were. Its notes give a host no step, so the commit carries no `Host-move:` footer, and `### Moving a host` lists none. The six steps crew v0.74.1 carried for Boomdrive v0.55.6 and v0.55.7 stand in that release's notes for a host moving from before it; they are not repeated, since a release's notes name what moves over the release before.

## Risks / Trade-offs

- A host moving straight from a crew release before v0.74.1 to this one reads v0.74.1's notes for its six steps, as a host skipping a release reads every release it skips.

## After deploy

None: the flake's cases check the lock and every module's evaluation at v0.55.9.

## Task notes

**1.1** `flake.nix`'s `boomdrive` input and its comment; `flake.lock` by `nix flake update boomdrive`, which moves the `boomdrive` node and no other.

**1.2** `nix/tests/inputs.nix`: the tag `v0.55.9` in its comment, its check and its messages.

**1.3** The comments naming the set beside which the modules are carried: `nix/modules/host-activate.sh`, `nix/modules/runner/launcher.nix`, `nix/modules/companions/options.nix`, `nix/modules/companions/portless.nix`; and `nix/tests/runner-file.nix`'s comment on millpond's module.

**1.4** README's The flake: the tag in its first paragraph.

**1.5** The fix's commit: no `Host-move:` footer (Decision 4), checked with `devenv shell -- release-preview`.

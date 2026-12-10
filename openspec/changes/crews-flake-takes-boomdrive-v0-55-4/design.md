# Design: crew's flake takes Boomdrive v0.55.4

## Context

crew's flake takes Boomdrive's flake at a release tag; `boomdrive-crew` imports that release's set module and runs its runner (`host-runner`, "The runner is Boomdrive's release's"). It stands at v0.55.3. Boomdrive v0.55.4 (`74977d7d`, 2026-12-10) is one fix, `fix(nix): the set takes flume v0.51.1` (`796099b6`). Read from Boomdrive's tags:

- `flake.nix` moves its `flume` input and the comment beside it, and `flake.lock` moves that node alone: nixpkgs, nix-darwin, rust-overlay, boom v0.39.0, millpond v0.2.0, sluice v0.122.0, timber v0.12.0 and headwater v0.4.0 stay as v0.55.3 locked them, and herdr v0.9.5 stays where Flume's tree pins it. Nothing under `nix/` moves, so every option path crew's carried modules use, `toml.nix`, the signing step and the launcher are as v0.55.3 had them.
- Flume v0.51.1 carries two fixes over v0.51.0: a held start's kind names its program on the agent's PATH, so a held start on Linux begins, where on v0.51.0 its SessionStart hook found `systemd-run` in place of the program; and `flume confirm` takes every key `flume inbox` gives, past a host's first 100 delivery events. Its store schema is unchanged, the trees production's pin names (boomdrive-cloud `d33018ac`), and its settings are v0.48.0's.
- Boomdrive's notes say "A host takes no step by hand to move to this release."

Rules this relies on: `flake.3` (the checks evaluate the locked inputs offline; the lock's case in `nix:test`); `code.10` (the release's notes name the Boomdrive the lock takes, and a `Host-move` footer only for a step a host takes by hand); `roles.5` (the runner and Flume are their tools', crew carries no mechanism of theirs). The change touches `flake.md`'s area (`flake.nix`, `flake.lock`, `nix/`) and `docs.md`'s (`README.md`, `openspec/`).

## Goals / Non-Goals

**Goals:** a crew host's runner and set tools run at Boomdrive v0.55.4, its Flume at v0.51.1.

**Non-Goals:** any change to the runner's options, file or service, or to any module's evaluation; a step by hand in crew's release notes.

## Decisions

### 1. Boomdrive at `v0.55.4`, the lock moving `boomdrive` and `flume`

`inputs.boomdrive.url = "github:boomdrivedev/boomdrive/v0.55.4"`, locked by `nix flake update boomdrive`. crew's lock holds Boomdrive's inputs as its own nodes, so Flume's node moves with it, to the revision Boomdrive's lock names; every follow of crew's resolves to the same revision as before.

### 2. The spec names the pin

`crew-flake`'s requirement names the tag, since the pin is the requirement, and moves to `v0.55.4` with the lock's case.

### 3. The comments and README name the set's release

The comments that name the set beside which crew's modules are carried, the flake input's comment on the set's Flume, the runner's case beside millpond, and README's The flake name v0.55.4, as each bump before this one has. The flake input's comment says what Flume v0.51.1 adds, as Boomdrive's own comment beside its pin does.

### 4. A `fix(flake)` commit with no `Host-move:` footer

Boomdrive v0.55.4 is a patch release of one fix, so crew's bump is a `fix(flake)`, a patch of crew's release by `code.10`, as the bumps to v0.55.0 to v0.55.3 were. A host moving from v0.55.3 takes no step by hand, by Boomdrive's notes and by this change's own reading, which moves no module crew carries or imports in any option, so the commit carries no `Host-move:` footer and crew's notes add no step under `### Moving a host`.

## Risks / Trade-offs

- None beyond Flume's own: the set's evaluation and every option crew sets are as v0.55.3 had them.

## After deploy

None: the flake's cases check the lock and every module's evaluation at v0.55.4.

## Task notes

**1.1** `flake.nix`'s `boomdrive` input and its comment, which names the set's Flume and what v0.51.1 adds; `flake.lock` by `nix flake update boomdrive`, which moves the `boomdrive` and `flume` nodes and no other.

**1.2** `nix/tests/inputs.nix`: the tag `v0.55.4` in its comment, its check and its messages.

**1.3** The comments naming the set beside which the modules are carried: `nix/modules/host-activate.sh`, `nix/modules/runner/launcher.nix`, `nix/modules/companions/options.nix`, `nix/modules/companions/portless.nix`; and `nix/tests/runner-file.nix`'s comment on millpond's module.

**1.4** README's The flake: the tag in its first paragraph.

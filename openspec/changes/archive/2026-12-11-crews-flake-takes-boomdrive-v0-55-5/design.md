# Design: crew's flake takes Boomdrive v0.55.5

## Context

crew's flake takes Boomdrive's flake at a release tag; `boomdrive-crew` imports that release's set module and runs its runner (`host-runner`, "The runner is Boomdrive's release's"). It stands at v0.55.4. Boomdrive v0.55.5 (`83f0ce03`, 2026-12-11) is one fix, `fix(nix): the set takes sluice v0.124.0` (`f713b4fd`, landed as `563431aa`). Read from Boomdrive's tags:

- `flake.nix` moves its `sluice` input and the comment beside it, and `flake.lock` moves that node alone: nixpkgs, nix-darwin, rust-overlay, boom v0.39.0, flume v0.51.1, millpond v0.2.0, timber v0.12.0 and headwater v0.4.0 stay as v0.55.4 locked them, and herdr v0.9.5 and worktrunk stay where their trees pin them. Nothing under `nix/` moves, so every option path crew's carried modules use, `toml.nix`, the signing step and the launcher are as v0.55.4 had them.
- sluice v0.124.0 carries, over v0.122.0, three fixes and v0.123.0's two bolts. The one wanted here: until sluice host answers a change, it sends its client a `stderr` line every ten seconds, which Flume v0.51.1's submit passes over, so a slow submit reaches its answer where it ended in "reading its answer from sluice host: Resource temporarily unavailable"; and a submit asked again at its live entry's head gives that entry back. Neither of sluice's modules takes a new option or renames or removes a setting, and its store keeps versions 1 to 5 with no new schema, so production's pins and the hosts' clouds speak it as before.
- Boomdrive's notes say "A host takes no step by hand to move to this release."

Rules this relies on: `flake.3` (the checks evaluate the locked inputs offline; the lock's case in `nix:test`); `code.10` (the release's notes name the Boomdrive the lock takes, and a `Host-move` footer only for a step a host takes by hand); `roles.5` (the runner, Flume and sluice are their tools', crew carries no mechanism of theirs). The change touches `flake.md`'s area (`flake.nix`, `flake.lock`, `nix/`) and `docs.md`'s (`README.md`, `openspec/`).

## Goals / Non-Goals

**Goals:** a crew host's runner and set tools run at Boomdrive v0.55.5, its sluice at v0.124.0.

**Non-Goals:** any change to the runner's options, file or service, or to any module's evaluation; a step by hand in crew's release notes.

## Decisions

### 1. Boomdrive at `v0.55.5`, the lock moving `boomdrive` and `sluice`

`inputs.boomdrive.url = "github:boomdrivedev/boomdrive/v0.55.5"`, locked by `nix flake update boomdrive`. crew's lock holds Boomdrive's inputs as its own nodes, so sluice's node moves with it, to the revision Boomdrive's lock names; every follow of crew's resolves to the same revision as before.

### 2. The spec names the pin

`crew-flake`'s requirement names the tag, since the pin is the requirement, and moves to `v0.55.5` with the lock's case.

### 3. The comments and README name the set's release

The comments that name the set beside which crew's modules are carried, the flake input's comment on the set's sluice, the runner's case beside millpond, and README's The flake name v0.55.5, as each bump before this one has. The flake input's comment says what sluice v0.124.0 adds that Flume's submit relies on, as Boomdrive's own comment beside its pin does.

### 4. A `fix(flake)` commit with no `Host-move:` footer

Boomdrive v0.55.5 is a patch release of one fix, so crew's bump is a `fix(flake)`, a patch of crew's release by `code.10`, as the bumps to v0.55.0 to v0.55.4 were. A host moving from v0.55.4 takes no step by hand, by Boomdrive's notes and by this change's own reading, which moves no module crew carries or imports in any option, so the commit carries no `Host-move:` footer and crew's notes add no step under `### Moving a host`.

## Risks / Trade-offs

- None beyond sluice's own: the set's evaluation and every option crew sets are as v0.55.4 had them.

## After deploy

None: the flake's cases check the lock and every module's evaluation at v0.55.5.

## Task notes

**1.1** `flake.nix`'s `boomdrive` input and its comment, which names the set's sluice and what v0.124.0 adds; `flake.lock` by `nix flake update boomdrive`, which moves the `boomdrive` and `sluice` nodes and no other.

**1.2** `nix/tests/inputs.nix`: the tag `v0.55.5` in its comment, its check and its messages.

**1.3** The comments naming the set beside which the modules are carried: `nix/modules/host-activate.sh`, `nix/modules/runner/launcher.nix`, `nix/modules/companions/options.nix`, `nix/modules/companions/portless.nix`; and `nix/tests/runner-file.nix`'s comment on millpond's module.

**1.4** README's The flake: the tag in its first paragraph.

# Design: crew's flake takes Boomdrive v0.55.11

## Context

crew's flake takes Boomdrive's flake at a release tag; `boomdrive-crew` imports that release's set module and runs its runner (`host-runner`, "The runner is Boomdrive's release's"). It stands at v0.55.9, released in crew v0.74.3. Boomdrive v0.55.11 (`97c5cc1c`, 2026-12-12 05:38Z, released from main at `e01586e0`) is two patch releases over it, read from Boomdrive's compare of the tags, its notes and the fixes' commits:

- **v0.55.10** (`d2eb023e`, landed by `54f02ca0`, released 04:26Z): a crew part that a change of Flume's status wakes passes once in each 15 seconds at most, where each document from `flume host` that differed woke every part at once, and each crew pass calls its state repository's remote. A pass takes every change heard before it began, so the last change of a burst is read. It touches the runner's crates and Boomdrive's specs, and nothing under `nix/`. Its notes say a host takes no step by hand; its Tools table is v0.55.9's.
- **v0.55.11** (`323a467b`, landed by `e01586e0`): the set takes flume v0.52.0 and sluice v0.126.0, Boomdrive's lock moving those two nodes alone. sluice v0.126.0: `sluice host` fetches a repository only when an act asks, the acts that ask at once sharing one fetch; its overview gives the age of the host's copy of each repository; and on nix-darwin its agent waits at a Mac's first switch until sluice is in place, so a Mac's sluice agent reloads once at its switch. flume v0.52.0: status, settles, wakes and the binding read the host's copy of each repository and give its age; `change@7` keeps its released prompts and `change@8` asks its caller by a stop that needs an answer; `flume host` takes the work the cloud offers under a lease and declines an offer naming the first thing it lacks, a decline written only to a store that speaks version 5; it adds an optional `[host] clones`, unset by default and left out of the file where unset. Neither module renames or removes a setting, neither tag's own `flake.nix` or `flake.lock` moves, and neither store's spoken versions move. Its notes say a host takes no step by hand.

Its cache run, 48937287034 at `97c5cc1c`, built every system, but boot (aarch64-linux) failed: `flume launch` in the boot's test repository was refused, "names no default branch: the copy's refs/remotes/origin/HEAD names no branch it holds, and flume asks origin for none", since flume v0.52.0 reads the default branch only from the copy. Design's rule `the-boot-starts-a-place-before-a-set-reaches-a-box` asks a set's boot to pass before the client's machine takes it, and holds no other host.

No option crew's carried modules set moves: neither release changes a key the set's modules write, and crew's modules write neither tool's new setting.

Rules this relies on: `flake.3` (the checks evaluate the locked inputs offline; the lock's case in `nix:test`); `code.10` (the release's notes name the Boomdrive the lock takes, and a `Host-move` footer for each step a host takes by hand); `code.12` (crew's notes name no fleet); `roles.5` (the runner, Flume, sluice, timber and herdr are their tools', crew carries no mechanism of theirs). The change touches `flake.md`'s area (`flake.nix`, `flake.lock`, `nix/`) and `docs.md`'s (`README.md`, `openspec/`).

## Goals / Non-Goals

**Goals:** a crew host's runner and set tools run at Boomdrive v0.55.11, its flume at v0.52.0 and its sluice at v0.126.0, so a host fetches from GitHub only when an act asks.

**Non-Goals:** any change to the runner's options, file or service, or to any module crew carries; crew setting flume's `[host] clones`; any other tool's version; the boot's test repository, which is Boomdrive's; acting on any host's step, which is the host's operator's.

## Decisions

### 1. Boomdrive at `v0.55.11`, the lock moving `boomdrive`, `flume` and `sluice`

`inputs.boomdrive.url = "github:boomdrivedev/boomdrive/v0.55.11"`, locked by `nix flake update boomdrive`. crew's lock holds Boomdrive's inputs as its own nodes, so flume's and sluice's nodes move with it, to the revisions Boomdrive's lock names, `ddd49f47` and `92f0b748`; every other node, and every follow of crew's, resolves to the same revision as before.

### 2. The spec names the pin

`crew-flake`'s requirement names the tag, since the pin is the requirement, and moves to `v0.55.11` with the lock's case.

### 3. The comments and README name the set's release

The comments that name the set beside which crew's modules are carried, the flake input's comment on the set's runner and tools, the runner's case beside millpond, and README's The flake name v0.55.11, as each bump before this one has. The flake input's comment says what the runner and each moved tool now do, as Boomdrive's own comments beside its pins do.

### 4. A `fix(flake)` commit with no `Host-move:` footer

Boomdrive v0.55.10 and v0.55.11 are patch releases of one fix each, so crew's bump is a `fix(flake)`, a patch of crew's release by `code.10`, as the bumps to v0.55.0 to v0.55.9 were. Neither release's notes give a host a step, so the commit carries no `Host-move:` footer, and `### Moving a host` lists none: a Mac's sluice agent reloads itself at the switch, and a host that leaves flume's `[host] clones` unset runs as before.

### 5. The commit says the boot failed, so the client's machine waits

The fix's commit message says that cache run 48937287034's boot failed and why, and that `the-boot-starts-a-place-before-a-set-reaches-a-box` holds the client's machine at its set, so whoever moves a host to this crew release holds the box until a later set's boot passes. The release notes take the commit's subject alone, so they name no fleet (`code.12`).

## Risks / Trade-offs

- The boot's failure is in its test repository, which has no `origin/HEAD`; a host's clone made by `git clone` has one, so a host other than the box runs this set as before. Boomdrive's next set mends the boot; crew takes it by a bump of its own.

## After deploy

None: the flake's cases check the lock and every module's evaluation at v0.55.11.

## Task notes

**1.1** `flake.nix`'s `boomdrive` input and its comment; `flake.lock` by `nix flake update boomdrive`, which moves the `boomdrive`, `flume` and `sluice` nodes and no other.

**1.2** `nix/tests/inputs.nix`: the tag `v0.55.11` in its comment, its check and its messages.

**1.3** The comments naming the set beside which the modules are carried: `nix/modules/host-activate.sh`, `nix/modules/runner/launcher.nix`, `nix/modules/companions/options.nix`, `nix/modules/companions/portless.nix`; and `nix/tests/runner-file.nix`'s comment on millpond's module.

**1.4** README's The flake: the tag in its first paragraph.

**1.5** The fix's commit: no `Host-move:` footer (Decision 4), checked with `devenv shell -- release-preview`; its body says the boot failed (Decision 5).

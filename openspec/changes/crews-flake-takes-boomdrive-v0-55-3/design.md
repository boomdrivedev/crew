# Design: crew's flake takes Boomdrive v0.55.3

## Context

crew's flake takes Boomdrive's flake at a release tag; `boomdrive-crew` imports that release's set module and runs its runner (`host-runner`, "The runner is Boomdrive's release's"). It stands at v0.55.2. Boomdrive v0.55.3 (`f6d9e0e6`, 2026-12-10) is one fix, `fix(nix): the set takes boom v0.39.0, timber v0.12.0 and millpond v0.2.0` (`06d5471a`). Read from Boomdrive's tags:

- `flake.nix` moves its `boom`, `timber` and `millpond` inputs, and `flake.lock` moves those three nodes alone: nixpkgs, nix-darwin, rust-overlay, Flume v0.51.0 and sluice v0.122.0 stay as v0.55.2 locked them.
- Under `nix/`, `modules/millpond.nix` takes `services.boomdrive.millpond.drives`, the drives whose inbox, millpond's store for the drive, the service manager ticks by `millpond tick --drive <drive>`, and writes millpond's host configuration only where a drive is named; a `settings.inbox` fails evaluation naming the move. timber's own module, at v0.12.0, fails evaluation on `services.timber.settings.gate` or `.ledger`. `toml.nix`, the signing step, the launcher and every option path crew's carried modules use are as v0.55.2 had them.
- millpond v0.2.0 refuses `--inbox` on its command line. The runner still ticks each inbox its file's `inboxes` names by `millpond tick --inbox <name>` after each pass, so a runner's file that names `inboxes` gives a refused tick each pass, where under v0.55.2 it gave a second tick beside the set's.
- Boomdrive's notes name five steps under "Moving a host": three on millpond (remove `settings.inbox` and name `drives`; record each drive's settings once), two on timber (remove `gate` and `ledger`; run `timber rebuild` in each repository published through timber), and one on a repository's timber policy and CI.

Rules this relies on: `flake.3` (the checks evaluate the locked inputs offline; the lock's case in `nix:test`); `code.10` (the release's notes name the Boomdrive the lock takes, and each `Host-move` footer); `roles.5` (the runner, millpond and timber are their tools', crew carries no mechanism of theirs). The change touches `flake.md`'s area (`flake.nix`, `flake.lock`, `nix/`) and `docs.md`'s (`README.md`, `openspec/`).

## Goals / Non-Goals

**Goals:** a crew host's runner and set tools run at Boomdrive v0.55.3; crew's release notes name each step a crew host takes by hand to move to it.

**Non-Goals:** any change to the runner's options, file or service; an option of crew's for millpond's drives or timber's settings, which stay the set's and timber's.

## Decisions

### 1. Boomdrive at `v0.55.3`, the lock moving `boomdrive`, `boom`, `millpond` and `timber`

`inputs.boomdrive.url = "github:boomdrivedev/boomdrive/v0.55.3"`, locked by `nix flake update boomdrive`. crew's lock holds Boomdrive's inputs as its own nodes, so the three tools' nodes move with it, to the revisions Boomdrive's lock names; every follow of crew's resolves to the same revision as before.

### 2. The spec names the pin

`crew-flake`'s requirement names the tag, since the pin is the requirement, and moves to `v0.55.3` with the lock's case. It had stood at `v0.52.1` while the lock moved through four releases by fixes that carried no delta; this change reconciles it.

### 3. The runner's case beside millpond names drives

`host-runner`'s "No inboxes" case proves that the runner's file holds no `inboxes` in a system whose millpond module is writing its configuration. Under v0.55.3 that module writes it where `drives` names a drive, and `settings.inbox` fails evaluation, so the case names two drives, `first` and `second`, and keeps its four checks: millpond's configuration is written, `services.boomdrive.settings` holds no `inboxes`, the runner's file holds none, and the runner's agent runs the file the module renders. The requirement's text, that the runner's file holds no `inboxes`, which the set's own job ticks, stands: the set's job ticks each drive's inbox.

### 4. README says the runner's inbox tick is refused

README said a host that writes `services.boomdrive.settings.inboxes` itself has each inbox ticked twice. Under v0.55.3 the runner's tick, `millpond tick --inbox`, is one millpond v0.2.0 refuses, so README says the runner says a refused tick for each such inbox each pass, and the set ticks each drive `services.boomdrive.millpond.drives` names.

### 5. A `fix(flake)` commit with a `Host-move:` footer for each step a crew host takes

Boomdrive v0.55.3 is a patch release of one fix, so crew's bump is a `fix(flake)`, a patch of crew's release by `code.10`, as the bumps to v0.55.0 to v0.55.2 were. Its commit carries a `Host-move:` footer for each step of Boomdrive's notes a crew host takes on its own configuration or drives, in Boomdrive's order and words, so `### Moving a host` lists them: remove `services.boomdrive.millpond.settings.inbox` and name `drives`; record each drive's millpond settings once; remove timber's `gate` and `ledger`; run `timber rebuild` in each repository the host publishes through timber. One more is crew's own: remove `services.boomdrive.settings.inboxes`, the runner's, which crew's runner module carries (Decision 4). The step on a repository's timber policy and its CI job is the repository's, not a host's, and is left to Boomdrive's notes, which crew's `### Boomdrive` names.

## Risks / Trade-offs

- A host that takes this crew release before acting on the millpond and timber steps fails evaluation, naming the move, and keeps its running system; nothing breaks on the host until it switches.

## After deploy

None: the flake's cases check the lock and every module's evaluation at v0.55.3; the steps a host takes by hand are in the release's notes, for its operator.

## Task notes

**1.1** `flake.nix`'s `boomdrive` input and its comment, which names the set's boom, millpond and timber; `flake.lock` by `nix flake update boomdrive`, which moves the `boomdrive`, `boom`, `millpond` and `timber` nodes and no other.

**1.2** `nix/tests/inputs.nix`: the tag `v0.55.3` in its comment, its check and its messages.

**1.3** `nix/tests/runner-file.nix`: the system `inboxed` sets `services.boomdrive.millpond.drives = [ "first" "second" ]` in place of `settings.inbox`; its comment and the case's message say drives.

**1.4** The comments naming the set beside which the modules are carried: `nix/modules/host-activate.sh`, `nix/modules/runner/launcher.nix`, `nix/modules/companions/options.nix`, `nix/modules/companions/portless.nix`; and the runner modules' `inboxes` sentence, `nix/modules/runner/darwin.nix` and `nix/modules/runner/nixos.nix`.

**1.5** README's The flake: the tag in its first paragraph, and the runner's `inboxes` sentence (Decision 4).

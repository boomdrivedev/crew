# Design: crew's flake takes Boomdrive v0.55.8

## Context

crew's flake takes Boomdrive's flake at a release tag; `boomdrive-crew` imports that release's set module and runs its runner (`host-runner`, "The runner is Boomdrive's release's"). It stands at v0.55.5. Boomdrive v0.55.8 (`cab50639`, 2026-12-11 21:34Z) is three patch releases over it, read from Boomdrive's tags and notes:

- **v0.55.6** (`e48438fa`): where `services.boomdrive.herdr.enable` is on with a package, the set's user's activation writes the set's herdr configuration, `[terminal] shell_mode = "login"`, to `~/.config/herdr/config.toml` where nothing stands at that path, and never over a file of the host's own, so a pane Flume opens on Linux runs Flume's pane shell. Its notes give a host two steps: on Linux, a herdr server running when the host moved runs `herdr server reload-config` once, or restarts; and a host whose herdr file is its own sets `shell_mode = "login"` in it and reloads. On macOS nothing changes.
- **v0.55.7** (`ecba3de5`): the set takes timber v0.16.0 (least version 0.15.0), whose store speaks version 1 as the cloud's pin has it from boomdrive-cloud `3ac9db7`, naming what follows a channel an installation. timber's flake gains an input `sluice`, which the set makes follow its own, so the lock holds no second sluice. Its notes give four steps: end a `timber serve` a timber before 0.15.0 started, whose socket speaks protocol 3; delete and rebuild a drive's store holding a Declared, Reported or Refused event of before 0.15.0; declare a policy's `[environments]` as `[installations]`; and name `{{installation}}` for `{{environment}}` in an adapter's definition.
- **v0.55.8** (`f480ea81`): the set takes sluice v0.125.0, whose host attached to the cloud with no `[forge]` pushes as the cloud's app, asking the cloud for each repository's token, a `[forge]` winning; and flume v0.51.4, whose submit reads its base's records first, so a landed place is never submitted again, and whose host's service PATH ends with the user's `~/.local/bin`, where Claude Code's own installer puts `claude`. Its notes say a host takes no step by hand.

Every option crew's carried modules set keeps its path: v0.55.6 adds an activation step and changes no option's name, and neither later release touches `nix/modules/`. The stores' schemas are the ones production's boomdrive-cloud `3ac9db7` publishes (timber v1 `2b61b1ee`, sluice v1 to v5, flume v1 to v4, millpond v1 and v2, boom v1), read by ops for the pair.

Rules this relies on: `flake.3` (the checks evaluate the locked inputs offline; the lock's case in `nix:test`); `code.10` (the release's notes name the Boomdrive the lock takes, and a `Host-move` footer for each step a host takes by hand); `code.12` (crew's notes name no fleet); `roles.5` (the runner, Flume, sluice, timber and herdr are their tools', crew carries no mechanism of theirs). The change touches `flake.md`'s area (`flake.nix`, `flake.lock`, `nix/`) and `docs.md`'s (`README.md`, `openspec/`).

## Goals / Non-Goals

**Goals:** a crew host's runner and set tools run at Boomdrive v0.55.8, its timber at v0.16.0, its sluice at v0.125.0 and its flume at v0.51.4; crew's release notes name every step a host takes by hand to move there.

**Non-Goals:** any change to the runner's options, file or service, or to any module crew carries; a herdr configuration of crew's own; acting on any host's step, which is the host's operator's.

## Decisions

### 1. Boomdrive at `v0.55.8`, the lock moving `boomdrive`, `flume`, `sluice` and `timber`

`inputs.boomdrive.url = "github:boomdrivedev/boomdrive/v0.55.8"`, locked by `nix flake update boomdrive`. crew's lock holds Boomdrive's inputs as its own nodes, so the three tools' nodes move with it, to the revisions Boomdrive's lock names, and timber's node gains its `sluice` follow of the set's; every follow of crew's resolves to the same revision as before.

### 2. The spec names the pin

`crew-flake`'s requirement names the tag, since the pin is the requirement, and moves to `v0.55.8` with the lock's case.

### 3. The comments and README name the set's release

The comments that name the set beside which crew's modules are carried, the flake input's comment on the set's tools, the runner's case beside millpond, and README's The flake name v0.55.8, as each bump before this one has. The flake input's comment says what each moved tool now does, as Boomdrive's own comments beside its pins do, and that the set writes herdr's configuration where a host has none.

### 4. A `fix(flake)` commit with a `Host-move:` footer for each of the six steps

Boomdrive v0.55.6 to v0.55.8 are patch releases of one fix each, so crew's bump is a `fix(flake)`, a patch of crew's release by `code.10`, as the bumps to v0.55.0 to v0.55.5 were. Its commit carries a `Host-move:` footer for each step Boomdrive's notes give, in their order and close to their words, said of a crew host and naming no fleet (`code.12`), so `### Moving a host` lists them: herdr's reload on a Linux host whose server was running; herdr's `shell_mode` set by hand where the host's file is its own; a pre-0.15.0 `timber serve` ended; a pre-0.15.0 store deleted and rebuilt; a policy's `[environments]` declared as `[installations]`; and `{{environment}}` named `{{installation}}` in an adapter.

The policy step is a repository's commit rather than a host's own act, which the bump to v0.55.3 left to Boomdrive's notes for its timber policy and CI step. It is carried here because timber 0.15.0 reads such a policy as unreadable, so a crew host publishing through timber stops publishing that repository until it is done; a step that stops a host's work belongs in the notes its operator reads.

sluice v0.125.0 changes only a host attached to the cloud whose settings name no `[forge]`, and flume v0.51.4 none's configuration, so neither gives a footer.

## Risks / Trade-offs

- A Linux crew host that switches without reloading herdr keeps starting panes in herdr's `auto` mode, so Flume's agents do not start there until the reload; the first footer names it.
- A host that switches with a pre-0.15.0 `timber serve` running or an old store has timber's commands refuse until the steps are done; nothing is lost, and the store's refusals go with the folder, as timber's ledgers guide gives.

## After deploy

None: the flake's cases check the lock and every module's evaluation at v0.55.8; the steps a host takes by hand are in the release's notes, for its operator.

## Task notes

**1.1** `flake.nix`'s `boomdrive` input and its comment, which names the set's flume, sluice, timber and herdr configuration; `flake.lock` by `nix flake update boomdrive`, which moves the `boomdrive`, `flume`, `sluice` and `timber` nodes and no other.

**1.2** `nix/tests/inputs.nix`: the tag `v0.55.8` in its comment, its check and its messages.

**1.3** The comments naming the set beside which the modules are carried: `nix/modules/host-activate.sh`, `nix/modules/runner/launcher.nix`, `nix/modules/companions/options.nix`, `nix/modules/companions/portless.nix`; and `nix/tests/runner-file.nix`'s comment on millpond's module.

**1.4** README's The flake: the tag in its first paragraph.

**1.5** The fix's commit: a `Host-move:` footer for each of the six steps (Decision 4), checked with `devenv shell -- release-preview`.

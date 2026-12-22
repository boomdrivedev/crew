# Design: crew's flake takes Boomdrive v0.59.2

## Context

crew's flake takes Boomdrive's flake at a release tag; `boomdrive-crew` imports that release's set module and runs its runner (`host-runner`, "The runner is Boomdrive's release's"). It stands at v0.55.12, which crew v0.77.2 released. A host takes the set only through crew's lock: swancloud's root input `boomdrive` follows `crew/boomdrive` (read at afterthought/swancloud `f5510fcc`).

Boomdrive v0.59.2 (`801f25b7`, #103, 2026-12-15 03:19Z) is eight releases over v0.55.12. From v0.58.0 Boomdrive makes no GitHub release of its own: timber's publish tags each landing of main and keeps its notes, which git-cliff makes from the landings, a `Host-move:` footer each giving a line of `### Moving a host`. Read from the notes of v0.56.0 to v0.57.1 and from `git log v0.55.12..v0.59.2` for the rest:

- **v0.56.0** (`4ceec3c0`): the set gives Flume its versions in its `[set]` table; a run of crew's command asked for still runs at the crew part's drop. No step.
- **v0.57.0** (`f3b9be11`): the runner's pass reads Flume's status once. No step.
- **v0.57.1** (`02deae4c`): Boomdrive is licensed MIT OR Apache-2.0. No step.
- **v0.58.0** (`0d4ea3c1`, #96): every landing from #72 to #96. The runner's processes go through weir-resident's child call; the runner names its revision and its build and no version (`3630bfa4`, breaking; crew reads no runner version); Boomdrive makes no tag or release of its own (`40fbc3da`, breaking, CI alone); `install.sh` finds the tag it adds (`519eabf4`, breaking, not a Nix host's path); each tool's range in `versions.json`; the set takes sluice v0.130.0 and flume v0.55.0, neither naming a step; and `services.boomdrive.version` gives Flume's `[set]` the set's tag (`2447e4e5`, breaking: a host gives Flume no `[set]` until its flake sets it), whose one footer reads "In the flake that pins the set, set `services.boomdrive.version = boomdrive.lib.pinnedTag ./flake.lock "boomdrive";` so flume host tells the cloud the set's versions."
- **v0.58.1** (`87f7f04a`, #98): the set takes sluice v0.133.0 (`0f23a2ff`). sluice v0.132.0 keeps each worktree's claim in the store of the host, `sluice_host`, and no longer reads the claims in `sluice_local`. Two footers: before the switch, look for `~/.local/state/sluice/host/stores/sluice_host/`, none being expected, and where it is there stop sluice host and move it out of `host/stores/`; once the switch installs sluice 0.133.0, restart flume host so it claims each live place's worktree again, since until then any process may submit one.
- **v0.59.0** (`e4a428c0`, #99): `boomdrive setup` asks where a drive's release history is kept. Nothing under `nix/`. No step.
- **v0.59.1** (`1ad55134`, #100): the publish job passes the cache its service account's token. CI alone. No step.
- **v0.59.2** (`801f25b7`, #103): the runner's package takes `rustPlatform.bindgenHook` on every system, so it builds from source in Nix again (`2b4c8356`); no release from v0.58.0 to v0.59.1 had a runner that built. No step.

Its publish run 49454103928 passed: the cache built x86_64-linux, aarch64-linux and aarch64-darwin, and boot (aarch64-linux) passed, which `the-boot-starts-a-place-before-a-set-reaches-a-box` asks of a set before the client's machine takes it. v0.59.3 (`b6f8f1a7`) changes only the publish job, so the set is v0.59.2's either way.

Under Boomdrive's `nix/modules/`, `options.nix` adds `services.boomdrive.version`, and `darwin.nix` and `nixos.nix` import `set-versions.nix`, which gives `services.flume.settings.set` where Flume is on and that option holds a tag; no option crew's carried modules set moves, and the launcher and millpond's module stand as crew's comments describe them. Boomdrive's lock moves flume and sluice alone.

crew runs no sluice command and reads no runner version, so neither sluice's refusal of `--drive host`, its following branches, nor the runner's revision line reaches crew's code.

Rules this relies on: `flake.3` (the checks evaluate the locked inputs offline; the lock's case in `nix:test`); `code.10` (the release's notes name the Boomdrive the lock takes, and a `Host-move` footer for each step a host takes by hand); `code.12` (crew's notes name no fleet); `roles.5` (the runner, Flume, sluice and timber are their tools', and crew carries no mechanism of theirs). The change touches `flake.md`'s area (`flake.nix`, `flake.lock`, `nix/`) and `docs.md`'s (`README.md`, `openspec/`).

## Goals / Non-Goals

**Goals:** a crew host's runner and set run at Boomdrive v0.59.2, whose runner builds and whose boot passed, so every host and the client's machine move to one crew release; its flume host tells the cloud the set's version and each tool's; crew's release notes name every step a host takes by hand to move there.

**Non-Goals:** any change to the runner's options, file or service, or to any module crew carries; any tool's version but the set's own pins; acting on any host's step, which is the host's operator's.

## Decisions

### 1. Boomdrive at `v0.59.2`, the lock moving `boomdrive`, `flume` and `sluice`

`inputs.boomdrive.url = "github:boomdrivedev/boomdrive/v0.59.2"`, locked by `nix flake update boomdrive`. crew's lock holds Boomdrive's inputs as its own nodes, so flume's and sluice's move with it to the revisions Boomdrive's lock names; every other node and every follow of crew's resolves as before.

### 2. The spec names the pin

`crew-flake`'s requirement names the tag, since the pin is the requirement, and moves to `v0.59.2` with the lock's case.

### 3. `boomdrive-crew` gives the set its tag from crew's lock

`hostModuleOf` adds a module giving `services.boomdrive.version = lib.mkDefault (boomdrive.lib.pinnedTag ./flake.lock "boomdrive")`, `./flake.lock` being crew's own. Boomdrive's design is that the flake that pins the set fills the option, since a flake knows its revision and never its tag; for a host that takes the set through crew's lock, that flake is crew's, so crew fills it and the host types nothing. It is given whenever a system imports `boomdrive-crew`, with `services.boomdrive-crew` on or off, since the tag says which set's module the system imports; Boomdrive's `set-versions.nix` gives Flume's `[set]` only where Flume is on.

Paths not taken:
- **Carry Boomdrive's footer for every crew host.** A host's own `pinnedTag ./flake.lock "boomdrive"` gives null where its `boomdrive` input follows crew's, as swancloud's does, so Flume would get no `[set]`; a host with no `boomdrive` input of its own fails evaluation. The step cannot be followed as written, and typing the tag by hand is what the option exists to end.
- **The modules' normal priority**, as Boomdrive gives Flume's `[set]`. A host that pins the set itself, by a follows of crew's `boomdrive` input onto its own, runs a set crew's lock does not name; at normal priority its own tag would clash with crew's and need `mkForce`. At `mkDefault` its own value wins, so crew's tag stands only where crew's lock is what pins the set.

The footer stays for that one kind of host (Decision 5).

### 4. The comments and README name the set's release

The comments that name the set beside which crew's modules are carried, the flake input's comment on the set's tools, the runner's case beside millpond, and README's The flake name v0.59.2, as each bump before this one has. The flake input's comment says what each moved tool now does, as Boomdrive's own comments beside its pins do. README's host module says it gives the set its tag.

### 5. A `fix(flake)` bump with three `Host-move:` footers, and a `feat(flake)` for the tag

The bump is a `fix(flake)`, as every bump before it. The set's tag is behaviour crew's module adds, so it is a `feat(flake)` commit of its own after the bump (the option exists only from v0.58.0), and crew's next release is a minor.

The bump's commit carries a `Host-move:` footer for each step, said of a crew host and naming no fleet (`code.12`), in Boomdrive's order:
- sluice's store of the host looked for before the switch, and moved out where it is there, with sluice host stopped;
- flume host restarted once the switch has installed sluice 0.133.0, with each platform's command, `launchctl kickstart -k gui/$(id -u)/org.nixos.flume-host` on nix-darwin and `systemctl --user restart flume-host` on NixOS, as the set's user. The switch moves flume's package too, so launchd or systemd may restart flume host during the switch, possibly before sluice host is at 0.133.0; one restart after the switch is safe either way;
- `services.boomdrive.version` set in the host's own flake only where that flake pins the set itself, by a follows of crew's `boomdrive` input; a host that takes the set through crew's lock takes no step for it (Decision 3).

None needs the user's own hand: each is a shell step or a configuration edit the host's operator takes as the set's user, with no sign-in, no browser and no secret.

## Risks / Trade-offs

- A host that switches and does not restart flume host after sluice host is at 0.133.0 keeps claims sluice no longer reads, so any process may submit a live place's worktree until flume host restarts; the second footer names it.
- A host that pins the set itself and does not set the tag tells the cloud crew's lock's tag rather than its own set's; the third footer names it.

## After deploy

On each crew host, by its operator, as the set's user, when the host takes the crew release this lands in: the two sluice steps of Decision 5, one before the switch and one after it. No check of crew's can do them, since they act on a host's own state and services at its switch, which no evaluation reaches; the release's notes carry them as `Host-move:` footers.

## Task notes

**1.1** `flake.nix`'s `boomdrive` input and its comment, which names the set's flume and sluice; `flake.lock` by `nix flake update boomdrive`, which moves the `boomdrive`, `flume` and `sluice` nodes and no other.

**1.2** `nix/tests/inputs.nix`: the tag `v0.59.2` in its comment, its check and its messages.

**1.3** The comments naming the set beside which the modules are carried: `nix/modules/host-activate.sh`, `nix/modules/runner/launcher.nix`, `nix/modules/companions/options.nix`, `nix/modules/companions/portless.nix`; and `nix/tests/runner-file.nix`'s comment on millpond's module.

**1.4** README's The flake: the tag in its first paragraph.

**1.5** The bump's commit: the three `Host-move:` footers (Decision 5).

**2.1** `flake.nix`'s `hostModuleOf`: the module giving `services.boomdrive.version` at `mkDefault`, with its comment.

**2.2** `nix/tests/set-version.nix`, imported by `nix/tests/default.nix`: on nix-darwin and NixOS with the set's switch on, the tag is the lock's `boomdrive` ref and Flume's `set.version` is it without its `v`; with the developer's host module on, the tag is the lock's; and a host's own `v0.1.0` wins, Flume's `set.version` being `0.1.0`.

**2.3** README's The flake: a line under the host module saying it gives the set its tag from crew's lock, a host's own winning.

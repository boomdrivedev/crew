# Design

## Context

See proposal.md, Why. crew's flake pins Boomdrive at `v0.42.3`, with `inputs.crew.follows = ""`, and `boomdrive-crew` (`nix/modules/host*.nix`) sets options of Boomdrive's module: `services.boomdrive.enable`, `accounts`, `settings.repository_root`, `pendingyou.enable` and `portless.enable`. It relies on Boomdrive's module to run the runner, write its file, give crew each drive's `machine`, `state` and kept repositories, give Flume each drive's stream and crew's source, give `services.crew.user` on NixOS, install Pending You, Plannotator, plannotator-tui and portless, write Pending You's folder, link their herdr plugins, and install crew's, Pending You's and Plannotator's Claude Code plugins from the set's marketplace.

Boomdrive v0.50.0 (`the-set-runs-flume-host-and-no-runner`) removed all of that from its set. What v0.50.3 keeps and what left:

- `services.boomdrive.enable` is the set's switch: Flume's `flume host`, sluice's daemon, timber, the set's tools; no runner. `services.boomdrive.user` stays on NixOS.
- The runner's options `package`, `accounts`, `settings`, `logFile`, `dataDir` and `cloneDirs` are undeclared, with no removed-option module holding their paths, so that crew's flake can declare them again (its Decision 2). So are the companions' and portless's switches.
- `packages.<system>.boomdrive`, the runner, stays an output of Boomdrive's flake, built from its tree for crew's flake to take, and the family's cache holds it (its Decision 3). `boomdrive-launcher` stays, with its `override { drives }`.
- Boomdrive's `nix/modules/activate.sh sign <keychain> <folder> <program>` names the copy after the program's base name, under the identity `Boomdrive runner`; its `link`, `keep`, `pendingyou` and server steps are gone. `nix/modules/toml.nix` renders TOML from `{ lib, root, header }`.
- `services.boomdrive.herdr.plugins` stays, a list whose default is the set's tools' plugins. No option adds a Claude Code plugin, marketplace or MCP server.
- Boomdrive v0.49.2 and v0.50.3 lock the same nixpkgs (`1d060086`) and nix-darwin (`ff0e21a4`), and v0.50.3's set holds Flume 0.46.0, beside which only v0.50.3's runner confirms ends in the host's feed order (its `Host-move:` of `4a0178c0`).

The four runner hosts the fleet configures set `services.boomdrive.enable`, `accounts` (with `machine`, `stream`, `state_repository`), `settings` (`repository_root`, `fetch_interval`, `control_plane`, `forge`), `package` and `logFile`, and read `dataDir` and `cloneDirs`.

The claims this design rests on:

- `a-host-that-runs-crew-takes-the-boomdrive-crew-flake`: crew, recutils, the runner, crit, portless, Pending You and crew's services come from `boomdrive-crew`, and a host's choices are settings of that module.
- `a-host-has-no-runner`: the set's hosts run none; a crew host runs one through crew's flake.
- `a-release-that-changes-a-kept-field-names-the-hosts-move-in-its-notes` and `each-release-names-each-tools-least-version`: a release names each host's step by hand in its notes. Both bind Boomdrive; crew takes the same practice for its own releases (Decision 10).
- `the-set-installs-its-plugins-into-claude-code-only-by-claude-codes-own-commands`: binds Boomdrive; crew's marketplace step keeps to it (Decision 8).

The areas this touches: `flake.md` (`flake.nix`, `flake.lock`, `nix/`), `tests.md` (`tests/contract/`, `devenv.nix`) and `docs.md` (README, `openspec/`). Rules relied on: `flake.1`, `flake.2`, `flake.3`, `roles.5`, `code.1`, `code.6`, `code.10`, `code.12`, `read.1`, `state.4`, `docs.7`.

## Goals / Non-Goals

**Goals:**

- A host that took Boomdrive v0.49.2's module for the runner, the companions or portless takes `boomdrive-crew` with Boomdrive v0.50.3's set and keeps every setting it gave, with the same runner's file, services, folders and installs.
- One owner for each part: the set's tools stay Boomdrive's module's; the runner's module, the companions and portless are crew's flake's, as the claim gives them; the runner's build and the signing step stay Boomdrive's, which crew's module calls.
- crew's release notes say each host's step by hand and the Boomdrive release a crew host runs.

**Non-Goals:**

- A change to the runner's program, its protocol or its file's keys: the runner is Boomdrive v0.50.3's, and the file is the one v0.49.2's module wrote.
- New companion versions. Each stays at the version Boomdrive v0.49.2 gave; a bump is a change of its own.
- A second `services.boomdrive-crew` setting, or a change to `services.crew`.
- Retiring the runner, which a later change of Boomdrive's and crew's does.
- Building on GitHub: crew's checks evaluate and build nothing (`flake.3`, `code.10`).

## Decisions

### 1. Boomdrive at `v0.50.3`, and no `crew` follow

`inputs.boomdrive.url = "github:boomdrivedev/boomdrive/v0.50.3"`. Its flake has no `crew` input, so `inputs.crew.follows = ""` goes; Nix would warn of an override for an input that is not there. crew's `nixpkgs` and `nix-darwin` keep following `boomdrive/nixpkgs` and `boomdrive/nix-darwin`. One crew then holds by itself: the set installs none, and crew's module installs the flake's.

`v0.50.3`, not `v0.50.0`: from v0.50.0 the set holds Flume 0.46.0, and only v0.50.3's runner confirms beside it in the host's feed order. A host that follows a later Boomdrive by its own input override gets that release's runner and set together, since the runner is built by the same input.

Not taken: `v0.49.2`, the last release with the runner. The hosts cannot move past it, which is the signal's point.

### 2. The runner's module is carried from Boomdrive v0.49.2, at the same paths

crew's flake carries the runner's part of Boomdrive v0.49.2's modules into `nix/modules/runner/`, file for file, changed only where v0.50.3 changed what they call:

| Boomdrive v0.49.2 | crew |
|---|---|
| `options.nix`, the runner's options and assertions (not `enable`, not `user`) | `nix/modules/runner/options.nix` |
| `accounts.nix`, `drives.nix`, `clones.nix`, `clone-dir.nix`, `data-dir.nix`, `view-dir.nix`, `kept.nix`, `crew-drives.nix`, `sources.nix` | the same names under `nix/modules/runner/` |
| the runner's parts of `darwin.nix` and `nixos.nix`: the file, the agent or unit, `logFile`, `dataDir`, kept repositories, `services.crew.user`, signing, link, keep | `nix/modules/runner/darwin.nix`, `nix/modules/runner/nixos.nix` |
| the launcher's drive entries of `apps.nix` | `nix/modules/runner/launcher.nix` |
| `activate.sh`'s `link` and `keep` | `nix/modules/host-activate.sh` (Decision 6) |

The options keep their paths, types, defaults and descriptions, with "the runner" in place of anything that read as the set's: `enable` and `user` are Boomdrive's and are not declared again. Everything the runner did under `services.boomdrive.enable` it does under the same switch, now the set's switch, in a system that imports `boomdrive-crew`: a host that set the switch and the runner's options keeps both lines.

Why carry and not rewrite: the brief is the same settings and the same behaviour; v0.49.2's code and cases are that behaviour, held by its tests. The carried files cite Boomdrive's claims as they did, plus `a-host-that-runs-crew-takes-the-boomdrive-crew-flake`, and name no fleet (`code.12`).

Not taken:
- A separate switch, `services.boomdrive.runner.enable`. Every host would add a line, against the brief.
- A runner that runs wherever `accounts` is non-empty. A host that keeps accounts with the switch off would gain a runner.
- An output `<platform>Modules.runner` beside `boomdrive-crew`. Boomdrive's move note names `boomdrive-crew`, and a host that wants the runner wants crew's other parts.

**Departure:** `flake.1` says crew's modules write crew's teams file and no other tool's file, and run no service. `services.crew` still keeps to it. `boomdrive-crew` already ran crew's follower; now it also writes the runner's file and Pending You's folder and runs the runner, because the claim gives those to crew's flake. `state.4` holds for crew: the runner is Boomdrive's program, and crew's code requires no service. `docs.7` leaves `flake.1`'s amendment to the design agent after the landing.

### 3. The runner is Boomdrive's build

`services.boomdrive.package` defaults to `inputs.boomdrive.packages.${system}.boomdrive`, with `defaultText` `boomdrive.packages.${pkgs.stdenv.hostPlatform.system}.boomdrive`, as v0.49.2 named it. The runner's crates, hashes and lock stay Boomdrive's, and the family's cache holds the build (Boomdrive's Decision 3).

Not taken: a recipe of crew's that builds the runner from Boomdrive's source. Every crew host would compile it, and its crate hashes would live apart from the lock they follow.

### 4. The runner's file: v0.49.2's bytes, Boomdrive's renderer, no `inboxes`

`runner/darwin.nix` and `runner/nixos.nix` render the file with Boomdrive's `nix/modules/toml.nix`, read from the input's tree, `import "${boomdrive}/nix/modules/toml.nix" { inherit lib; root = "services.boomdrive.settings"; header = <v0.49.2's header line>; }`. The header stays `# Written by the boomdrive flake's module from services.boomdrive.accounts and services.boomdrive.settings; a change goes there.`, so a host's file is byte for byte what it was. Read by path, since the renderer is no output: one renderer, Boomdrive's, which its own tests hold.

v0.49.2's millpond module set `services.boomdrive.settings.inboxes`; v0.50.3's does not, and the set's own job ticks each inbox once a minute. crew's module writes no `inboxes`, so no inbox is ticked twice. A host that writes `settings.inboxes` itself gets the runner's tick beside the set's; README says so.

### 5. Signing: Boomdrive's step, called for the runner

nix-darwin's `system.activationScripts.extraActivation` gains, under the set's switch:

```sh
/usr/bin/env PATH=/usr/bin:/bin:/usr/sbin:/sbin /bin/sh ${boomdrive}/nix/modules/activate.sh sign /Library/Keychains/System.keychain '/Library/Application Support/Boomdrive' ${package}/bin/boomdrive || true
```

Boomdrive's step names the copy `boomdrive`, its source file `boomdrive.source` and its identifier `boomdrive` from the program's base name, the same layout v0.49.2 signed, so the host's grant holds. The identity, `Boomdrive runner`, is the one Flume's copy is signed with. The agent's line is v0.49.2's (`run --config`), choosing the signed copy by its source file.

Not taken: a signing step of crew's own. Two steps would sign under one identity, and the family's rule is one owner that the others call.

### 6. crew's activation script for the runner's and the companions' steps

`nix/modules/host-activate.sh` carries v0.49.2's `link`, `keep`, `pendingyou` and `claude` subcommands of Boomdrive's `activate.sh`, with their usage lines, and nothing else; crew's own `nix/modules/activate.sh`, which links crew's teams file, stays as it is. `claude` takes the marketplace's name as an argument, `boomdrive-crew` (Decision 8), and a list of plugins to uninstall from Boomdrive's marketplace. Its messages say `crew:`.

On nix-darwin, the steps run in `system.activationScripts.postActivation` after Boomdrive's (`lib.mkAfter`), each as the primary user under their home, `|| true` as Boomdrive's are: link, Pending You's folder, then `claude`. On NixOS they run as `system.userActivationScripts.boomdrive-crew`, after Boomdrive's script (`deps = [ "boomdrive" ]` where that script is declared), as the set's user, with procps and systemd on PATH: link, Pending You's folder, `claude`, then `keep`. A second name, since Boomdrive's script keeps `boomdrive` for its own steps.

### 7. The companions and portless: crew's recipes at v0.49.2's versions

`nix/modules/companions/` carries `companions.nix` (switches, packages, `pendingyou-signin`), `pendingyou-folder.nix`, `plugin-dirs.sh`, and portless's switch from `apps.nix`, at the same option paths and defaults: `pendingyou`, `plannotator` and `plannotator-tui` on with `services.boomdrive.enable && services.crew.enable`; portless on with `services.boomdrive.enable`.

`nix/packages/` carries v0.49.2's `pendingyou.nix`, `pendingyou-skill.md`, `pendingyou-herdr-plugin.nix`, `plannotator-herdr-plugin.nix` and `portless.nix`. The flake takes the inputs they read at v0.49.2's locks: `pendingyou` (npm tarball 0.41.0, `flake = false`), `llm-agents` (`github:numtide/llm-agents.nix/3c4f3e7c…`, its `nixpkgs` following `boomdrive/nixpkgs`), `herdr-pendingyou` (`d930a007…`), `herdr-annotate` (`a9973b43…`) and `portless` (`v0.17.0`). Its packages gain `pendingyou`, `plannotator` and `plannotator-tui` (llm-agents'), `portless`, `pendingyou-herdr-plugin`, `plannotator-herdr-plugin` and `boomdrive-crew-claude-plugins`. With the same nixpkgs and sources as v0.49.2, each is the derivation the set built.

The herdr plugins join Boomdrive's list as v0.49.2 ordered them, after the set's own: `services.boomdrive.herdr.plugins = lib.mkOptionDefault (lib.mkAfter [ … ])`, each only where its switch is on and its package is the flake's; at the option's default priority the module's definition merges with Boomdrive's default, and a host's plain list replaces both. The wake mod's lines go on `environment.extraInit` where Pending You is installed.

Not taken:
- Newer companion versions. The brief is the same host; a bump is its own change, tested on its own.
- Plannotator from crit's flake or nixpkgs. llm-agents is what the set used, and it is locked once.

### 8. crew's marketplace, `boomdrive-crew`, and the move off `@boomdrive`

`nix/packages/claude-plugins.nix` builds crew's marketplace, named `boomdrive-crew`, from v0.49.2's recipe of the set's: crew's plugin from the package's `plugin/`, Pending You's generated plugin (its hooks and skill), and Plannotator's from its source. The `claude` step installs it into each Claude Code home of Flume's accounts and the default home by Claude Code's own commands, with crew's plugin where `services.crew` is installed and Pending You's and Plannotator's by their switches, uninstalling each of the three its switch leaves out. Where Pending You's folder is written, it adds Pending You's MCP server to each home that names none.

It first uninstalls `crew@boomdrive`, `pendingyou@boomdrive` and `plannotator@boomdrive` from each home that holds them, by `claude plugin uninstall`, so no home loads crew's hooks twice. Boomdrive v0.50.3's own step never removes them, since its marketplace no longer lists them.

Not taken: the name `boomdrive`. Boomdrive's step installs and prunes its own marketplace by that name, and two marketplaces under one name would undo each other.

### 9. What else Boomdrive's module gave a crew host

- **crew's drives** (`runner/crew-drives.nix`): each drive's `machine` and `state` from the accounts, with the switch on or off, as v0.49.2 gave them.
- **Kept repositories** (`runner/kept.nix`): `services.crew.settings.repositories` from `cloneDirs` and the views, where the set's switch and crew are on.
- **crew's source to Flume** (`runner/sources.nix`).
- **The launcher's entries** (`runner/launcher.nix`): `services.boomdrive.launcher.package = lib.mkDefault (boomdrive.packages.${system}.boomdrive-launcher.override { drives = …; })` where the set's switch is on and a drive is on this host, as v0.49.2's `apps.nix` gave them.
- **`services.crew.user` on NixOS**: `lib.mkDefault config.services.boomdrive.user` where that is given.

### 10. Release notes: Boomdrive's `Moving a host`, and the Boomdrive release

`cliff.toml` takes Boomdrive's design for a host's step (its `cliff.toml`, its `releases` spec): after the groups, `### Moving a host` lists each `Host-move` footer of the release's commits, any case, in the commits' order, with the commit's link, or the line `A host takes no step by hand to move to this release.`; a parser `{ footer = "(?i)^host-move", group = "<!-- 99 -->Host moves" }`, after the kept types and before `^chore`, keeps a skipped type's commit in the release, in a group the body does not print. One footer, one section, one wording across the family.

`release.sh notes` reads the `boomdrive` input's `original.ref` from the tree's `flake.lock` with jq, refuses naming `flake.lock` where it is no `v<x.y.z>` tag (`read.1`), sets it in git-cliff's context as `extra.boomdrive`, as Boomdrive's sets `extra.tools`, and has git-cliff render the context (`git-cliff … --context`, then `--from-context -`). The body ends `### Boomdrive` with: `A crew host's runner and set tools run at Boomdrive <tag>, the release boomdrive-crew takes.` CI's release job already has jq.

The commit that switches the runner's source to crew's module carries these footers, which the notes then print (`code.6` keeps it a Conventional Commit):

```
Host-move: A host that took Boomdrive's module for the runner, Pending You, Plannotator or portless, by services.boomdrive.accounts, settings, package, logFile or a companion's switch, takes crew's flake's darwinModules.boomdrive-crew or nixosModules.boomdrive-crew at this release in place of Boomdrive's module, with the same settings: its runner is Boomdrive v0.50.3's build, which boomdrive-crew runs, and its set's tools run at Boomdrive v0.50.3.
Host-move: A host whose flake gives crew's boomdrive input a follows of its own follows Boomdrive v0.50.3 or later.
```

Not taken:
- A move note in README alone. The notes are where a host's agent reads a release (setting-up-crew's "take a new release").
- The Boomdrive release only in a footer. The next bump would have to remember to write it; the lock already says it.

### 11. Cases

The nix project's test carries v0.49.2's cases of what crew now holds, with their fixtures under `nix/tests/files/runner/` and the made-up fleet's names (`birch/tool`, `alder/site`, alice, `host-a`, `host-b`), not Boomdrive's: `runner-file.nix` (the file and its refusals, from `file.nix` and `settings.nix`), `runner-drives.nix`, `runner-crew-drives.nix`, `runner-sources.nix`, `runner-folders.nix` (data, clone and view folders against `data-dirs.json`, `clone-dirs.json` and `view-dirs.json`), `runner-darwin.nix`, `runner-nixos.nix`, `runner-launcher.nix`, `companions.nix` (the packages, the marketplace and the module) and `portless.nix`; `inputs.nix`, Boomdrive's release in the lock; and `nix/tests/host-activate.sh`, the carried shell cases of `link`, `keep`, `pendingyou`, `claude`'s server and `plugin-dirs.sh`, which `nix/check.sh test` runs beside crew's own. `nix/tests/default.nix` imports each. Cases that were Boomdrive's set's alone (the set's tools, caches, collector, boot) stay Boomdrive's.

The fixtures are rendered once by Boomdrive v0.49.2's module for the made-up settings, so byte for byte means what v0.49.2 wrote.

### 12. The checks' inputs

`nix/inputs.nix` resolves the new inputs as it does the rest. `devenv.nix`'s `CREW_FLAKE_INPUTS` then holds them, so the checks read them offline (`flake.3`). The nix project's tasks already take `/nix/**/*` and `/flake.lock`, and the contract tier already takes `/release.sh`, `/cliff.toml` and `/flake.lock` (`tests/moon-tasks`), so no task's inputs change.

## Risks / Trade-offs

- [The runner's folder rules are now copied twice, Boomdrive's Rust and crew's Nix, and Boomdrive's cross-check of the two left with v0.50.0] → crew's cases hold the Nix side to the same tables v0.49.2's Rust test read; a change of the runner's rules is a Boomdrive release that a crew bump reads in its notes.
- [crew reads two files of Boomdrive's tree by path, `toml.nix` and `activate.sh`] → They move only with the lock, and crew's cases render the file and run the signing step's line against the locked tree, so a bump that changes either fails crew's test.
- [The companions are no longer built by Boomdrive's cache workflow] → Their derivations equal v0.49.2's, which the cache holds while it keeps them; portless's and Annotate's builds are small. A later bump is built by the hosts.
- [A host that writes `settings.inboxes` gets two ticks] → README names it; crew writes none.
- [A home keeps `@boomdrive` plugins until the first activation of this release] → The activation removes them; until then the home is as it was.

## Migration Plan

- A runner host moves by one change to its flake: it imports `boomdrive-crew` in place of Boomdrive's module, with crew's input at this release and Boomdrive following crew's or at v0.50.3 or later; its settings stay. The release's `Moving a host` says so.
- The first activation signs the runner's copy as before (the same name, so the grant holds), links the same file, keeps the unit on NixOS, writes Pending You's folder as it stood, and moves each home's plugins to `@boomdrive-crew`.
- Rollback is the earlier crew release with Boomdrive v0.49.2's module.

## After deploy

None: what must hold on a host is the module's evaluation and its activation's steps, which the nix project's cases hold. A host's move is the host's own change, which its configuration's checks gate.

## Task notes

Boomdrive v0.49.2's files are read with `git -C <a clone of boomdrivedev/boomdrive> show v0.49.2:<path>`; Boomdrive v0.50.3's from the locked input once 4.1 locks it. Each carried file keeps its comments' reasoning, cites Boomdrive's claims by name as it did, adds `a-host-that-runs-crew-takes-the-boomdrive-crew-flake`, and names no fleet (`code.12`). The order matters: Boomdrive v0.50.3 declares none of the options `nix/modules/host.nix` sets, and Boomdrive v0.42.3 declares every option the carried modules declare, so the bump and the modules' import are one task, 4.1, and the carried modules are written before it and imported by it.

**1.1** `flake.nix` gains the inputs `pendingyou` (`url = "https://registry.npmjs.org/pendingyou/-/pendingyou-0.41.0.tgz"; flake = false;`), `llm-agents` (`github:numtide/llm-agents.nix/3c4f3e7ccf54c7279659536160f9c58de38073c1`, `inputs.nixpkgs.follows = "boomdrive/nixpkgs"`), `herdr-pendingyou` (`github:recordplane/herdr-pendingyou/d930a00715c2284254f8cb938fe683dca17163ac`, `flake = false`), `herdr-annotate` (`github:plannotator/herdr-annotate/a9973b43c1fc90044a9f15755e310e12b8465abb`, `flake = false`) and `portless` (`github:vercel-labs/portless/v0.17.0`, `flake = false`), each commented as the one Boomdrive v0.49.2's set took. `devenv shell -- nix flake lock` locks each at v0.49.2's narHash (Boomdrive v0.49.2's `flake.lock`: `pendingyou` `sha256-FfKPDdyi9HChxqO6gvOY5JeLDJmoKAtBnG5b7BNuIqc=`, `llm-agents` `sha256-ldRd1UWymZ+B1ngo5vNM2WYUbUYE0p8yTY6XIZJoc7A=`, `herdr-pendingyou` `sha256-ppW2wcVCrDcVGcCBhB6QFOp+KS4Yj0dyeXzjxOxpiQQ=`, `herdr-annotate` `sha256-H25wm/TuGho1u4b3ae/hzBMGGlGfcIfe5ywyaKk23gg=`, `portless` `sha256-kvQYBP/gBlS0aBaaXQPi09CZGbq2pyc/GRU237cZhi8=`); llm-agents' own inputs lock as it gives them. `devenv.nix` needs no change: `CREW_FLAKE_INPUTS` reads the lock through `nix/inputs.nix`.

**1.2** `nix/packages/`: Boomdrive v0.49.2's `pendingyou.nix`, `pendingyou-skill.md`, `pendingyou-herdr-plugin.nix`, `plannotator-herdr-plugin.nix` and `portless.nix`, as they were; and `claude-plugins.nix`, v0.49.2's recipe of the set's marketplace reduced to crew's three plugins, crew's from the package's `plugin/`, Pending You's generated plugin (its `plugin.json`, its nine hook groups, its skill) and Plannotator's from `${plannotator.src}/apps/hook`, under the marketplace name `boomdrive-crew` (Decision 8). `flake.nix`'s `packages.<system>` gains `pendingyou`, `plannotator` and `plannotator-tui` (`inputs.llm-agents.packages.${system}.…`), `portless`, `pendingyou-herdr-plugin`, `plannotator-herdr-plugin` and `boomdrive-crew-claude-plugins`, for each of the three systems. `nix/tests/typecheck.nix` evaluates each.

**1.3** `nix/tests/companions.nix`, imported by `nix/tests/default.nix`'s `test`, holds v0.49.2's package cases of `nix/tests/companions.nix` with the flake's packages in place of the set's: "Pending You from its npm package", "Pending You's Node.js", "Plannotator and plannotator-tui through llm-agents.nix", "Pending You for Herdr names the flake's Pending You", "Annotate holds its runtime and the flake's plannotator-tui", "Pending You's hooks", "No wake mod in the plugin", "No MCP server in the plugin", "Plannotator's plugin from its command's source", "The marketplace's plugins" (crew, pendingyou and plannotator, the marketplace named `boomdrive-crew`), and the spec's "The versions". `nix/tests/portless.nix` holds v0.49.2's "portless from its source", "One fetch for every system" and "portless runs the host's git" of `nix/tests/packages.nix`.

**2.1** `nix/modules/host-activate.sh`: Boomdrive v0.49.2's `activate.sh` header for these steps, `link` with `linked` (the runner's file alone, not millpond's), `keep`, `pendingyou`, and `claude`, given the marketplace's name: `claude <flume> <jq> <name> <marketplace> <server> <plugin>... [-- <plugin>...] [--old <plugin>...]`, where each `--old` plugin a home holds as `<plugin>@boomdrive` is uninstalled by `claude plugin uninstall` before the install. Its messages say `crew:`. shellcheck- and shfmt-clean as crew's other scripts. `nix/tests/host-activate.sh` carries v0.49.2's shell cases of these steps from Boomdrive's `nix/tests/activate.sh`: link's "An empty home", "A person's own file", "Already linked", "A link to another file", "A file moved aside before"; keep's "Not running", "Nothing changed", "A new file", "A new package", "Another user's activation"; pendingyou's "A fresh home", "The wake mod's order", "Nothing differs", "A file that differs", "A file it cannot write"; the server's "A home with no server", "A home that names one", "No server given"; and the spec's "A home of an earlier set" and "A home with none" for `--old`, with stub `claude`, `systemctl`, `ps` and `id` first on PATH, each failure one line `nix: <case>: <what>`. `nix/check.sh test` runs it beside `activate.sh` and `revive.sh`, and its header says so.

**2.2** `nix/modules/companions/plugin-dirs.sh`, Boomdrive v0.49.2's `nix/modules/plugin-dirs.sh`, and its cases in `nix/tests/host-activate.sh`: "A fresh environment", "A person's own value", "Run twice", "No folder".

**3.1** `nix/modules/runner/`: Boomdrive v0.49.2's `accounts.nix`, `drives.nix`, `clones.nix`, `clone-dir.nix`, `data-dir.nix`, `view-dir.nix`, `kept.nix`, `crew-drives.nix` and `sources.nix`, and `options.nix` holding the runner's options and assertions of v0.49.2's `options.nix` (`package`, `accounts`, `settings` and their submodules), with neither `enable` nor `user`, which Boomdrive v0.50.3 declares, and `package`'s default the input's runner (Decision 3). Each is a function of `{ boomdrive, … }`, the input, where it needs its packages or files.

**3.2** `nix/modules/runner/darwin.nix`: the runner's parts of Boomdrive v0.49.2's `darwin.nix`: `logFile` and `dataDir`; the file, rendered by Boomdrive's `toml.nix` with v0.49.2's header and no `inboxes` (Decision 4); the agent `boomdrive` and its line; the runner in the profile; `system.requiresPrimaryUser`; signing by Boomdrive's step (Decision 5); `host-activate.sh link` in `postActivation` after Boomdrive's lines (Decision 6); and `services.crew.settings.repositories` from `kept.nix`; each under the set's switch as v0.49.2 had it under the runner's.

**3.3** `nix/modules/runner/nixos.nix`: the runner's parts of Boomdrive v0.49.2's `nixos.nix`: `dataDir`; the file as on darwin; the unit `boomdrive`; the runner in the profile; the assertion on a hosted plane with systemd below 256; `services.crew.user = lib.mkDefault cfg.user` where `services.boomdrive.user` is given; `system.userActivationScripts.boomdrive-crew` with link and keep (Decision 6); and the kept repositories as on darwin.

**3.4** `nix/modules/runner/launcher.nix`: the drive entries of Boomdrive v0.49.2's `apps.nix`, given as `services.boomdrive.launcher.package = lib.mkDefault (boomdrive.packages.${system}.boomdrive-launcher.override { drives = …; })` where the set's switch is on and a drive is on this host (Decision 9).

**3.5** `nix/modules/companions/`: `options.nix` (Boomdrive v0.49.2's `companions.nix`: the three switches, their packages, defaulting to the flake's, and `pendingyou-signin`), `portless.nix` (v0.49.2's portless switch and package of `apps.nix`), `pendingyou-folder.nix` (v0.49.2's), `herdr.nix` (Decision 7's list), and `darwin.nix` and `nixos.nix`: the folder step, the wake mod's `environment.extraInit`, and the `claude` step with crew's marketplace, Pending You's server and `--old crew pendingyou plannotator`, in Decision 6's order and conditions (the set's switch and Flume for `claude`, as v0.49.2 had them under the runner and Flume).

**4.1** `flake.nix`: `inputs.boomdrive.url` to `github:boomdrivedev/boomdrive/v0.50.3` with no `inputs.crew.follows`; `devenv shell -- nix flake lock --update-input boomdrive`, or the lock command crew's shell's nix takes, so the lock drops the set's `crew`, `crit`-under-crew and companion nodes. `hostModuleOf` imports, in order, `boomdrive."${platform}Modules".default`, crew's module, `nix/modules/runner/<platform>.nix`, `nix/modules/companions/<platform>.nix` and the host file, each given `boomdrive` (the input) and `packages`. The header comment, the inputs' comments and `nix/modules/host.nix`'s, `host-darwin.nix`'s and `host-nixos.nix`'s say the runner, the companions and portless are crew's flake's and `services.crew.user` comes from the runner's module; `host.nix` keeps its settings and lines; `host-options.nix`'s `enable` description names Plannotator. The commit carries Decision 10's two `Host-move:` footers verbatim, after its body and before `Co-Authored-By`.

**4.2** `nix/tests/inputs.nix`, imported by `nix/tests/default.nix`'s `test`: "Boomdrive's release", read from `flake.lock` (the node `boomdrive`'s `original.ref` `v0.50.3`, no `crew` among its inputs; the root's `nixpkgs` and `nix-darwin` follow `boomdrive`). `nix/tests/host-darwin.nix` and `host-nixos.nix`: "Crew's companions" checks the four switches; "One crew" checks the profile holds one crew and no longer compares with the set's crew (`t.inputs.boomdrive.packages.<system>.crew`, gone); the NixOS follower case reads `services.crew.user` as the host module gives it. `nix/tests/lib.nix` gives the systems what the new modules read.

**4.3** `nix/tests/runner-file.nix` and `nix/tests/files/runner/{empty,crew,hosted,cloud}.toml`, from Boomdrive v0.49.2's `file.nix`, `settings.nix` and fixtures, with the made-up names (`birch/tool`, `alder/site`, alice, `host-a`, `host-b`): "Only accounts", "Owners turned into addresses", "A host under crew", "A host under a hosted control plane", "A drive with its cloud id beside a drive with none", "No inboxes", "An address of no repository", "A drive's name under two accounts", "A repository in two drives", "A token in the hosted table", "A key file in the store", "A drive crew's settings do not configure", "A table written out wins", "No crew drive on this host". A fixture's bytes are what Boomdrive v0.49.2's renderer gives for the case's settings, the header line unchanged.

**4.4** `nix/tests/runner-drives.nix` ("A drive's stream by default", "A drive of another machine", "One stream for two drives", "A host's own room and rule"), `nix/tests/runner-crew-drives.nix` ("Each drive's machine and state", "Given without the runner", "An account naming no state repository", "A machine written twice") and `nix/tests/runner-sources.nix` ("crew's source with crew on", "No source with crew off", "A host's own kinds folder for crew"), from Boomdrive v0.49.2's `drives.nix`, `crew-drives.nix` and `sources.nix` cases.

**4.5** `nix/tests/runner-folders.nix` and `nix/tests/files/runner/{data-dirs,clone-dirs,view-dirs}.json`, from Boomdrive v0.49.2's `data-dir.nix`, `clone-dirs.nix` and `kept.nix` cases and tables: "The runner's own rule", "The clone folders", "crew's kept repositories", "The runner's own view rule", "A root the runner refuses", "A host's own kept repository".

**4.6** `nix/tests/runner-darwin.nix` ("A runner host's settings", "Boomdrive's module alone", "The runner's package", "The agent", "The agent waits for the Nix store", "The signing step", "No signing with the switch off", "The activation links the file", "Imported with the switch off"), `nix/tests/runner-nixos.nix` ("The unit", "The keep step's line", "The set's user", "The host's own user") and `nix/tests/runner-launcher.nix` ("Two drives"), from Boomdrive v0.49.2's `darwin.nix`, `nixos.nix` and `apps.nix` cases. "Boomdrive's module alone" evaluates a system of Boomdrive's module only.

**4.7** `nix/tests/companions.nix` gains the module's cases, from Boomdrive v0.49.2's `apps.nix` and `sessions.nix`: "The companions with the set's switch and crew", "No companions without crew", "A companion turned on without the set's switch", "A host's own Plannotator", "No package", "The sign-in's two commands", "The folder written on nix-darwin", "The folder written on NixOS", "A crew session's stop check", "The companions' plugins", "Annotate holds the profile's plannotator-tui", "Every plugin with the set's switch and crew", "A companion turned off"; `nix/tests/portless.nix`: "portless with the set's switch", "No portless without the switch".

**4.8** README's The flake: Boomdrive at `v0.50.3`, whose set holds no crew; the runner's module, its options, service, file and signing by Boomdrive's step, and no `inboxes`, with the double tick a host's own `inboxes` gets; the companions and portless, their versions, Pending You's folder and server, the herdr plugins, crew's marketplace `boomdrive-crew` and the move off `@boomdrive`; the new cases. CLAUDE.md is unchanged.

**5.1** `cliff.toml`: the `### Moving a host` section and the footer parser (Decision 10), and `### Boomdrive` from `extra.boomdrive`; its header comment says why, citing Boomdrive's `cliff.toml` as the design it shares. `release.sh notes`: read `.nodes.boomdrive.original.ref` from `flake.lock` with jq, refuse naming `flake.lock` unless it is `v<x.y.z>`, then render through git-cliff's context with `extra.boomdrive` set; the usage comment names the read and `jq`. `tests/contract/test_release.py`: the `released` and `history` fixtures commit a `flake.lock` locking `boomdrive` at `v0.50.3`; new cases "Two steps", "No step", "A chore with a step", "The flake's Boomdrive", "No Boomdrive in the lock".

**5.2** README's release paragraph: the notes end with `### Moving a host`, each step a release's commits name in a `Host-move:` footer, and `### Boomdrive`, the Boomdrive release `flake.lock` locks.

**6.1** After 4.1's commit and 5.1's, `devenv shell -- release-preview` prints Decision 10's two footers under `### Moving a host`, and `### Boomdrive` naming `v0.50.3`.

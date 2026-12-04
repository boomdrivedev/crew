# Design

## Context

See proposal.md, Why. crew's flake gives `packages.<system>.crew` and `services.crew` (`flake.1`, `flake.2`), keyed `github:boomdrivedev/crew#<platform>Modules.crew`. Boomdrive's flake, at its newest release `v0.42.3`, locks crew at `v0.68.5` as an input and re-exports crew's module inside its own `<platform>Modules.default`, which also holds the runner's service, `services.boomdrive`, and a switch for each of the set's tools. On a host that turns the runner and crew's module on, Boomdrive's module already does these things:

- `crew-drives.nix` gives each crew drive under an account its `machine` and its `state`, written once (crew-flake, "A drive's machine and state repository are written once").
- `darwin.nix` and `nixos.nix` give crew's kept repositories, `services.crew.settings.repositories`, from the runner's clones and views.
- `tools.nix` sets `services.crew.package` to the set's crew at `mkDefault`, which wins over the option's own default.
- `drives.nix` gives Flume the drive's stream, and `sources.nix` declares crew's source to Flume.
- Pending You (`companions.nix`) and portless (`apps.nix`) each have a switch of their own.
- On NixOS, Boomdrive gives `services.crew.user` the set's user, `services.boomdrive.user`.

The fleet gives everything else from its own configuration: recutils, crit (numtide/llm-agents.nix's), crew's follower job (swancloud `lib/crew-follow.nix`), the revive job (swancloud `lib/crew-revive.nix`), and the drive's own keys.

The areas this touches: `flake.md` (`flake.nix`, `flake.lock`, `nix/`), `tests.md` (`tests/py/`) and `docs.md` (README, `openspec/`).

## Goals / Non-Goals

**Goals:**
- One module, imported by a host's flake, that makes the host run a crew drive from five settings.
- One crew on the host: the set's crew is crew's own.
- Each part keeps its owner. The runner, Pending You and portless stay Boomdrive's and are turned on by their own switches. crew's flake adds only crew's own parts and the two tools the set lacks.

**Non-Goals:**
- No change to `services.crew`'s options, file, activation or package. A fleet host that imports `services.crew` alone sees nothing new.
- Writing the host's flake, making the state repository, signing in and starting the drive's agents. Those belong to crew's setup skill (`crews-setup-skill-writes-the-hosts-flake`).
- crew reading `link_host`, and opening review links through crit. Those belong to `crew-names-no-host`.
- Moving the runner, Pending You or portless out of Boomdrive's set (Boomdrive's `the-set-and-its-one-install-carry-no-crew`).
- crit's Claude Code plugin. The host's own settings or crit's install add it.
- More than one drive on a host. A host with several drives writes `services.crew` and `services.boomdrive` itself.

## Decisions

### 1. The host module is a module of crew's flake, `boomdrive-crew`

The Boom decision calls it "a flake of its own, `boomdrive-crew`", and the unit gives it to crew's flake. So crew's flake is that flake. Its host modules are `darwinModules.boomdrive-crew` and `nixosModules.boomdrive-crew`, beside `crew` and `default`, and the flake retires with crew as one piece. Each is keyed `github:boomdrivedev/crew#<platform>Modules.boomdrive-crew`, as crew's own modules are. Its `imports` hold three modules:

- Boomdrive's module of the platform, `inputs.boomdrive.<platform>Modules.default`.
- crew's own keyed module.
- The host module's own file for the platform.

Alternatives:
- A repository of its own, `boomdrive-crew`. It would need a second release line and a second lock for one module whose parts are crew's.
- A second module in Boomdrive's flake. The decision rejects this: crew's parts would stay in the cloud's distribution.

**Departure:** `flake.1` names the modules `crew` and `default`, and says `services.crew` runs no service. `services.crew` still runs none. The host module is a third output, and it runs two jobs. `docs.7` keeps `flake.1`'s wording for the design agent to amend after the landing.

### 2. Boomdrive is an input, and its crew is this flake

`inputs.boomdrive` is `github:boomdrivedev/boomdrive/v0.42.3`, with:

- `inputs.crew.follows = ""`, so Boomdrive's `crew` input is the root flake: this crew.
- `inputs.rust-overlay` and the rest of Boomdrive's inputs left as Boomdrive locks them.

crew's own `nixpkgs` follows `boomdrive/nixpkgs`, and its `nix-darwin` follows `boomdrive/nix-darwin`.

Nix 2.34, the family's, locks a `follows` of `""` as `[]` and gives the root flake. This was read on 2026-12-04 by locking two scratch flakes, where the inner flake's input that followed `""` evaluated to the root's outputs.

Why:
- **One crew.** Without the follow, the lock holds crew `v0.68.5` beside this crew. The two modules share one key, so the module system keeps whichever revision it meets first. Boomdrive's `tools.nix` also sets the older package at `mkDefault`, which wins over the option's default.
- **One nixpkgs.** With crew following Boomdrive's nixpkgs, the set keeps the paths its cache holds (Boomdrive `core.47`), and crew's package is built from the same nixpkgs.

Alternatives:
- Leave Boomdrive's crew at its own pin, and override `services.crew.package` with `mkOverride 900`. This keeps two crews in the lock, and the older module can still win the key.
- Have Boomdrive follow crew's nixpkgs. This loses the family's cache for the whole set.
- Wait for Boomdrive to drop crew first. Boomdrive's unit says a crew host then takes crew from crew's flake, so this module has to exist first.

`nix/inputs.nix` resolves an input that follows the root, `[]`, to the `self` its caller gives. `nix/tests/lib.nix` gives it the flake under check. devenv's call reads `paths` alone, and the root has no source to fetch, so devenv's call is unchanged.

### 3. The settings: `services.boomdrive-crew`

`enable`, then five settings with no default (`flake.2`'s practice):

- `drive`: a name crew accepts (`code.4`).
- `repositories`: a non-empty list of `<owner>/<name>`, in the order given. The first is the drive's blueprints repository, where its main level works.
- `state`: `<owner>/<name>`, the drive's state repository.
- `accounts`: exactly the five main-level roles, each a name crew accepts. This is crew's own shape, so the host writes the key as crew's file names it.
- `link_host`: a non-empty string, `localhost` or the host's Tailscale name.

`services.crew.host` stays crew's module's option, which the host gives. Its name is not guessed from `networking.hostName` (`read.1`).

Each setting's description says what it holds. The names are crew's file's snake case, so `link_host` is written as the file names it.

### 4. What the module turns on, and who owns each part

With `enable` on, all of these are set in one shared file, `nix/modules/host.nix`:

- **The runner (Boomdrive's).**
  - `services.boomdrive.enable = true`.
  - `services.boomdrive.accounts.<drive>`, defined plainly, so a host that also writes it merges its keys with this one: `control_plane = "crew"`, `state_repository = state`, and `drives.<drive>.repositories` grouped by owner in the order of `repositories`.
  - Boomdrive's own modules then give crew the drive's `machine` and `state` and the kept `repositories`, and give Flume the drive's stream.
  - The account is named for the drive. A developer's host has one account and one drive.
- **Pending You and portless (Boomdrive's).** `services.boomdrive.pendingyou.enable` and `services.boomdrive.portless.enable` are set to `lib.mkDefault true`. The runner's own default turns them on today, but setting them here keeps the module's list independent of that default. Flume and sluice come from the runner's switch. Plannotator is left at the set's own default.
- **crew (crew's).** `services.crew.enable = true`. The package is crew's own through decision 2, so nothing more is set.
- **recutils.** `nixpkgs`'s recutils in the system profile, the same one crew's wrapper puts on crew's path. Agents run `recsel` in their own shells.
- **crit.** `inputs.boomdrive.inputs.llm-agents.packages.<system>.crit`, the numtide/llm-agents.nix that Boomdrive's lock already holds (crit 0.23.2 at commit `3c4f3e7c`), in the system profile. A second llm-agents input would put a second lock beside it.
- **The follower and revive services (crew's).** See decision 7.

This is `roles.5`: crew builds no mechanism that another tool holds. It turns each tool on by that tool's own switch, and crew's flake adds only crew's own jobs and two packages.

### 5. The drive's keys are the module's values, and a host's own win

The module writes into `services.crew.settings`, each value at `lib.mkDefault`:

- `drives.<drive>`:
  - `blueprints = [ first of repositories ]`
  - `repos = repositories`
  - `accounts = accounts`
  - `session = drive`
  - `folder = <root>`
  - `review = { after_changes = 5; after_hours = 4; }`
  - `runs`: every role `"standing"`
- `hosts.<host> = { ssh = <host>; kind = "darwin" | "nixos"; }`
- `consoles.<drive> = <root>`
- `link_host = link_host`

`<root>` is the runner's repository root as an absolute path.

Each value is at `mkDefault` because these are a developer host's values, the way a fleet's configuration writes its own, and not defaults of `services.crew`, which still has none (`flake.2`). A host's own definition of any of these keys replaces the module's. For `repos` and `blueprints`, a plain definition at equal priority would be concatenated, so `mkDefault` is required there.

`machine`, `state` and `repositories` are not written here. Boomdrive writes each of them once.

Why these values:
- `review` 5 and 4: the fleet's own values (`nix/tests/files/fleet.json`).
- Every role standing: crew's console, revive and band bring these roles back today.
- The session named for the drive: the fleet's form (deneb's `boomdrive`).

`link_host` is a top-level key of the teams file that `services.crew` passes through its free-form settings. crew's reading ignores it until `crew-names-no-host` reads `link_host`. That unit declares the key in `services.crew` and in crew's reading, as `flake.2` has a change to the file's shape do. Both units name it `link_host`.

**Departure:** `code.5` lists what the teams file holds, and this file adds one key. crew reads nothing new from it, so no rule changes in this change.

The module asserts that the roles sharing a herdr session name one account. This is crew's own load check (`fleet_of`), made at evaluation, so a host learns of it at switch time. The failure names each role with its account, and names `services.crew.settings.drives.<drive>.roles.<role>.session`, where a role is given a session of its own.

### 6. The runner's repository root is the drive's folder

The module sets `services.boomdrive.settings.repository_root = lib.mkDefault "<home>/Code/<drive>"`, so:

- The runner's views are `<home>/Code/<drive>/<owner>/<name>`, which does not reach a developer's own clones under `~/Code/<owner>/<name>`.
- The drive's folder and console have deneb's form (`/Users/chuck/Code/boomdrive`).

`<root>` is the root as the runner reads it, the base of Boomdrive's `view-dir.nix` rule:

- An absolute root: as written.
- `~/<rest>`: `<home>/<rest>`.
- No root: `<home>/Code`.

A host's own root therefore moves the folder, the console and every checkout together.

`<home>` is:
- On nix-darwin: `users.users.<system.primaryUser>.home`.
- On NixOS: `users.users.<services.crew.user>.home`.

### 7. crew's follower and revive run as the user's services

The jobs are crew's own. `state.4` allows the follower as a job of the host. `crew revive` is `teams.2`'s. They come from crew's flake and not from a fleet (`code.12`).

**PATH.** Each job runs with the runner's PATH, the profiles and then the system's folders as Boomdrive's modules give them, followed by `<home>/.local/bin`. That last folder is where Claude Code's installer puts `claude`, which crew starts.

**The follower** runs `<services.crew.package>/bin/crew _follow`:
- On nix-darwin: `launchd.user.agents.crew-follow`, with `RunAtLoad`, `KeepAlive`, `ThrottleInterval` 30, `WorkingDirectory` set to the home, `HOME`, `PATH`, and its log at `<home>/Library/Logs/crew-follow.log`.
- On NixOS: `systemd.user.services.crew-follow`, wanted by `default.target`, with `unitConfig.ConditionUser` set to `services.crew.user`, `Restart = "always"`, `RestartSec` 30, and `PATH`.

The follower needs no wrapper. Its crew is the store path, so it never waits for crew on the PATH, and this crew has `_follow`.

**Revive** runs the revive script with jq's store path and each herdr session the drive's roles run in on this host: the drive's `session`, plus any `roles.<role>.session`, read from the final `services.crew.settings`.
- On nix-darwin: `launchd.user.agents.crew-revive`, with `RunAtLoad`, no `KeepAlive`, and its log at `crew-revive.log`.
- On NixOS: `systemd.user.services.crew-revive`, `Type = "oneshot"`, wanted by `default.target`, with the same `ConditionUser`.

Revive runs once at each login or boot and never on a timer (swancloud's reason: an agent exited on purpose would otherwise come back).

The script is run by `/bin/sh` on nix-darwin and by `pkgs.runtimeShell` on NixOS, as Boomdrive's activations are.

### 8. The revive script is one form on both platforms

`nix/modules/revive.sh <jq> <session>...` is POSIX sh. It works in four steps:

1. For each session, it reads the saved layout's workspace count, `.workspaces | length` of `${XDG_CONFIG_HOME:-$HOME/.config}/herdr/sessions/<session>/session.json`, or 0.
2. Every `CREW_REVIVE_POLL` seconds (2 by default), until each session's `herdr --session <s> api snapshot` answers with at least that many workspaces, and at least one, or until `CREW_REVIVE_WAIT` seconds (300 by default) have passed, it waits. It names each session still not restored.
3. It runs `crew revive` once.
4. If crew answers with status 2, which is crew's usage for a command it does not have, the script says so and exits 0.

herdr and crew are found on the PATH, as crew calls them. jq is the store path the module gives.

The facts about herdr's snapshot and session file are the ones swancloud's `lib/crew-revive.nix` reads on the fleet's herdr (`read.2`).

The Mac's fixed delay in swancloud is replaced by the same wait the box uses, so one script serves both platforms, and a Mac that restores early is not kept waiting.

### 9. The checks

The checks are the `nix` project's, evaluated offline against no store (`flake.3`).

`nix:typecheck` evaluates each host module in a system of its platform.

`nix:test` holds the spec's cases:
- `nix/tests/host-darwin.nix` and `nix/tests/host-nixos.nix` evaluate the host module for a made-up developer: alice, the drive `elm`, `alice/notes` and `alice/app`, `alice/crew-state`, the account `alice-work`, `localhost`, on `host-a` and `host-b`.
- Each host's teams file is pinned byte for byte as `nix/tests/files/developer.json`. Only the Mac's file is pinned, since the NixOS file differs in its home and kind.
- `nix/tests/revive.sh` holds the revive script's cases with a stub herdr and crew, and `nix/check.sh test` runs it beside `activate.sh`.

The logic tier loads the pinned file (`tests/py/test_module_file.py`), as it loads `fleet.json` (`flake.3`, `tests.4`).

Boomdrive's whole module now evaluates in these checks, so `CREW_FLAKE_INPUTS` carries Boomdrive's inputs. devenv's `paths` already gives every node of the lock. Entering the shell fetches them once.

No decision is added to crew's Python (`code.7`). Nothing crew models changes, so neither the views nor the mod change (`code.8`).

## Risks / Trade-offs

- [Boomdrive's set takes crew's parts out (`the-set-and-its-one-install-carry-no-crew`)] → crew's flake locks `v0.42.3`. The bump past that change is a change of its own. That bump imports the runner's module from wherever Boomdrive then gives it, and carries Pending You's and portless's setup into this module. Boomdrive keeps the runner's module as an output of its own for crew's flake to import: the runner is Boomdrive's code, and crew calls it.
- [Boomdrive's next release changes the kept repositories' folders] → the pinned file changes in the bump's own change, with the module (`flake.2`).
- [`crew-names-no-host` names the key otherwise] → both units name it `link_host`. Whichever lands second takes the name of the first.
- [A fleet host that runs swancloud's follower job also takes the module] → the follower's OS lock (`board.py` `lock_follower`) keeps one running at a time. The fleet drops its own job when it takes the module.
- [The checks take longer] → evaluating Boomdrive's set adds its packages' evaluation to `nix:typecheck` and `nix:test`. This is what Boomdrive's own offline checks evaluate.
- [A Nix older than the family's cannot read a `follows` of `""`] → crew's flake is used through the family's Nix, 2.34.

## Migration Plan

Nothing on a host changes until its flake imports `boomdrive-crew`. The fleet's hosts import `services.crew` alone, and their files and jobs stay as they are. To roll back, a host stops importing the module, or a release reverts it.

**After deploy:** None. No host takes the module until crew's setup skill (`crews-setup-skill-writes-the-hosts-flake`) writes a host's flake. Every module-level behaviour is held by the evaluation checks and the revive script's cases.

## Task notes

**1.1** `nix/inputs.nix` takes `self ? null`. `resolve []` gives the root's name, and a node's input that resolves to the root is `self`: in `nodeOf`, the inputs map gives `self` where the resolved name is `root`. A `self` of `null` throws, naming the input, only when the input is read, so devenv's `paths` call stays as it is. `nix/tests/lib.nix` passes the `self` it builds: `import ../inputs.nix { inherit paths self; }`. The knot is lazy. The existing cases keep passing.

**1.2** `flake.nix` inputs:
```nix
boomdrive = {
  url = "github:boomdrivedev/boomdrive/v0.42.3";
  inputs.crew.follows = "";
};
nixpkgs.follows = "boomdrive/nixpkgs";
nix-darwin.follows = "boomdrive/nix-darwin";
```
Keep the comments' form: say why each follows. Relock in the devenv shell with `nix flake lock` (the network is needed once). Read `flake.lock`: `nodes.boomdrive.inputs.crew` is `[]`, and the root's `nixpkgs` and `nix-darwin` follow `["boomdrive", …]`. Enter the shell again, so `CREW_FLAKE_INPUTS` names Boomdrive's nodes. The flake's header comment says crew's flake takes Boomdrive's and gives the host module. Remove the line saying the Boomdrive flake takes crew as an input and re-exports the module, which is no longer this flake's account.

**2.1** `nix/modules/revive.sh`, as decision 8 describes. It takes its arguments as `<jq> <session>...`, with `CREW_REVIVE_WAIT` and `CREW_REVIVE_POLL` from the environment, and runs `herdr` and `crew` from the PATH. Each line it says starts `crew-revive:`.

`nix/tests/revive.sh` follows `nix/tests/activate.sh`'s form: cases in scratch folders, one line per failure. Each case uses a stub `herdr` that answers `--session <s> api snapshot` from a file the case writes, or fails, and a stub `crew` that records its arguments and exits with the status the case gives. Cases:
- Every session restored: crew is run once with `revive`.
- A session never restored, with `CREW_REVIVE_WAIT=1`: the session is named, and crew is still run.
- A crew answering with status 2: the line is said, and the exit is 0.
- No saved file: the session counts as restored once its server answers with one workspace.

`nix/check.sh test` runs it after `activate.sh`, its failures joined in the same way.

**3.1** `nix/modules/host-options.nix` declares `options.services.boomdrive-crew`: `enable` (`mkEnableOption`) and the five settings, typed as decision 3 says, each description saying what it holds. `accounts` is a submodule whose options are the five roles, as `options.nix`'s `accounts` type is. Share the role list by importing it, or write it the same, with the same names as crew.py's `KIND_ROLES`. No option has a default.

**3.2** `nix/modules/host.nix`: a function `{ crit, kind, userOf }`, returning a module, imported by both platforms' files: `kind` is the host's kind in crew's file, and `userOf` gives the platform's user from the system's configuration, whose `home` the module reads. Under `lib.mkIf cfg.enable` it sets:
- What decisions 4, 5 and 6 list.
- Each of decision 5's values as its own leaf at `lib.mkDefault`: `hosts.<host>.ssh` and `.kind`, each role of `runs`, `review.after_changes` and `review.after_hours`, and each key of the drive. Never `mkDefault` on a whole attribute set: the module system keeps only the highest-priority definitions of an option, so a host that gives one leaf of a submodule would drop every other leaf the module gave.
- The account's repositories, grouped by owner in their first-seen order: `lib.groupBy` keeps order within an owner. Owners are written in name order by Boomdrive's module.
- The assertion that one session names one account. Compute each role's session from the final `config.services.crew.settings.drives.${drive}` as crew.py's `role_session` does: its `roles.<role>.session` where given, ops's under `main-ops`, else its `session`, the reviewer's the planner's. The message names the roles and accounts and `services.crew.settings.drives.${drive}.roles.<role>.session`.
- `services.boomdrive-crew.sessions`, internal and read-only: each herdr session the drive's roles run in, the drive's `session` first, which the revive job is given.

**3.3** `nix/modules/host-darwin.nix` and `nix/modules/host-nixos.nix`, each a function `{ crit }` returning a module, import `host.nix` and declare the two jobs, as decision 7 describes.

On nix-darwin:
- The user is `config.system.primaryUser`, with `system.requiresPrimaryUser` naming `services.boomdrive-crew.enable`.
- The home is that user's `home`.
- The kind is `darwin`.

On NixOS:
- The user is `config.services.crew.user`.
- The home is `config.users.users.${user}.home`.
- The kind is `nixos`.

The PATH list is Boomdrive's runner's, copied with the source named in a comment, plus `<home>/.local/bin`. The revive line passes `${pkgs.jq}/bin/jq` and `services.boomdrive-crew.sessions`.

**3.4** `flake.nix`: build `hostModuleOf = platform: file:` as `moduleOf` is, keyed `github:boomdrivedev/crew#${platform}Modules.boomdrive-crew`, with `imports`:
- `inputs.boomdrive."${platform}Modules".default`
- this flake's `"${platform}Modules".crew`
- `import file { crit = …; }`, where `crit` is a function of the system that gives `inputs.boomdrive.inputs.llm-agents.packages.${system}.crit`, or a throw naming the system.

Add `boomdrive-crew` to `darwinModules` and `nixosModules`. Take `boomdrive` in the outputs' arguments.

`nix/tests/typecheck.nix` gains "The nix-darwin host module" and "The NixOS host module" cases. Each evaluates the made-up developer's system of its platform (`aarch64-darwin` and `x86_64-linux`). These need the made-up developer in `nix/tests/settings.nix` and its builders in `nix/tests/lib.nix`, which this task adds, and which 3.5 and 3.6 use:
- `hostDarwin settings given`: alice at `/Users/alice`, `host-a`, with `services.boomdrive-crew` the `settings`; `developerDarwin given` is it with the made-up developer's settings, enabled.
- `hostNixos settings given`: alice a normal user, `services.boomdrive.user = "alice"`, `host-b`, with the same boot and file-system stubs `nixosSystem` uses; `developerNixos given` likewise.

**3.5** `nix/tests/host-darwin.nix`, one case per scenario of the spec on nix-darwin:
- The file, compared as text to `nix/tests/files/developer.json`. Write the pinned file from the evaluated file once, then read it against the spec's scenario: one drive, `host-a` darwin, two kept repositories with checkouts under `/Users/alice/Code/elm`, and `link_host`.
- One crew: the system's `services.crew.package.drvPath` equals `t.outputs.packages.aarch64-darwin.crew.drvPath` and `t.inputs.boomdrive.packages.aarch64-darwin.crew.drvPath`, and no other profile entry is named crew.
- The runner's account, the companions' and tools' switches, and recutils and crit in the profile, checked by `pname` or name.
- The two agents' `serviceConfig`.
- Off: imported, not enabled.
- Imported twice.
- The host's own `review`, and the host's own `repository_root`.
- Two accounts in one session fails, with its words. Two sessions pass.
- Each missing setting fails, naming its option, through `t.failures` or `tryEval`.

Add the file to `nix/tests/default.nix`'s `test`.

**3.6** `nix/tests/host-nixos.nix`, the NixOS scenarios:
- It evaluates.
- `crew-follow` and `crew-revive` user services with `ConditionUser` alice, `Restart` and `Type` as decision 7 says.
- The file's host `host-b` of kind `nixos`, and its folder `/home/alice/Code/elm`.
- One crew, for `x86_64-linux`.

Add it to `default.nix`.

**3.7** `tests/py/test_module_file.py`: `test_crew_reads_the_file_the_host_module_writes` loads `developer.json` on `host-a` and asserts:
- Drives `["elm"]`, `blueprints[0]` `alice/notes`, every role standing, `sessions` all `elm`, and `accounts` all `alice-work`.
- `consoles == {"elm": "/Users/alice/Code/elm"}`.
- `kit_kept` gives each repository's folder and checkout as the file names them.

Update the module docstring to name the third pinned file.

**3.8** README's The flake section:
- The flake takes Boomdrive's at its release tag, its crew following this flake.
- A third bullet: `darwinModules.boomdrive-crew` and `nixosModules.boomdrive-crew`, their settings, what each turns on and installs, the drive's keys the module writes and that a host's own win, `link_host`, and the two jobs.
- The checks' paragraph names the host module's cases, `developer.json` and the revive cases.

Change the intro's sentence that says the Boomdrive flake takes crew as an input and re-exports its module. The Boomdrive flake still does that at its own pin, and its crew follows this flake when imported through the host module. Also update the services line: `services.crew` runs no service, and the host module runs two.

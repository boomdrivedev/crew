## Context

See proposal.md, Why. The rule is `teams.25` as amended 2026-12-11, and record 0057 as amended that day. Today:

- `plugin/lib/source.py` `keep` writes the roles file only where it has an entry or a file is already there. It makes the kinds folder, with `bolt@1/kind.toml`, only where the file has an entry. So a host that is no drive's machine gets no file and no folder.
- Two things call `keep`, through `crew.keep_roles`: the follower at each read of the teams file (`board.py` `Follower.fleet`), and each start of a main-level role (`crew.py` `Agents.start`).
- crew's module, `services.crew`, declares crew's Flume source wherever it is on (`nix/modules/runner/sources.nix`). It runs no service of its own (`flake.1`). The follower runs only where crew's host module, `services.boomdrive-crew`, is on, or where the fleet runs it as a job of its own. swancloud runs that job only on a host with an operator session (swancloud `modules/herdr-host.nix`). So on mac-studio, a runner host with crew's module on and no main level, no process of crew's runs to write the source.
- Flume 0.51.1 reads a roles file with no `roles` key as one that declares no role, with no fault (`crates/flume/src/host/roles.rs` `entries_of`). A missing roles file is `roles_cannot_read`, and a missing kinds folder refuses every launch that names the source.

Pages of `docs/architecture/` whose area the change touches: `teams.md` (`teams.25`, through `plugin/lib/crew.py` and `plugin/bin/crew`), `flake.md` (the module), `tests.md` (the cases), `docs.md` (README and the skill), and `core.md`.

## Goals / Non-Goals

**Goals:**

- On every host where crew's module is on, crew's source reads in Flume's status, with or without a follower or a main level.
- The kinds folder holds crew's kind packages wherever the roles file is kept, so the host can lock `crew/bolt@1`.

**Non-Goals:**

- Locking `crew/bolt@1`. That stays the host's, and crew runs no `flume` command (`teams.25`, the flume-source spec).
- Declaring crew's source only where a main level runs. Record 0057's amendment did not take that path.
- Hosts that run crew without its module. There the follower keeps the source as it does now.
- The teams file, its version, or any entry the file holds for a host with a main level.

## Decisions

### Decision 1: `keep` always keeps the roles file and the kinds folder

`source.keep` writes the roles file whole wherever it is called, with or without an entry, renamed over the old one only when its bytes differ (`teams.9`'s write, as now). It makes the kinds folder and keeps each package in `KIND_PACKAGES` the same way, with or without an entry. A host with no entry gets the file `text([], host)` gives: comment lines only, which Flume reads as declaring no role.

It returns the paths it wrote, in order: the packages first, then the roles file, so the folder is made before the file that names it. It returns an empty list where nothing differed.

Not taken: keeping the old branch for "no entry and no file" and adding a flag for the activation's call. The rule now asks for the file and folder on every such host, from every writer. A flag would keep two behaviours where `teams.25` names one.

### Decision 2: `crew _source` keeps the source on this host

The new hidden command `crew _source` loads the teams file (`crew.load`) and calls `crew.keep_roles`. It names each file written, one line each, as `crew: kept <path>`, and says nothing where nothing was written.

- A teams file crew refuses is a `Refusal`. It goes out through `main`'s exit, naming the teams file, before anything is written (`read.1`, `code.2`).
- A file it cannot write is said by `keep_roles` on standard error, naming the file, and the command then exits 1.
- It is this host's alone and never forwarded, like `_found`. It needs no label and reads no host but this one.
- It runs no `flume` command and locks no kind.

`keep_roles` returns the list `keep` returns, or `None` where it could not write. The follower and `Agents.start` ignore what it returns, as they do now.

Not taken: a public command. Only the module runs it, so it is a `_` command like `_follow`. Its usage is in `plugin/bin/crew`'s header all the same (`code.11`, `docs.2`).

### Decision 3: the module's activation runs `crew _source` after its link

`services.crew`'s activation runs `${cfg.package}/bin/crew _source` as the user who runs crew, right after `activate.sh link`, each with `|| true`, so a failure stops nothing else of the activation.

- **nix-darwin:** the line in `system.activationScripts.postActivation.text`, `sudo --user=<user> -- /usr/bin/env HOME=<home> PATH=<bash>/bin:/usr/bin:/bin <crew>/bin/crew _source || true`.
- **NixOS:** inside the `if [ "$(id -un)" = <user> ]` block of `system.userActivationScripts.crew`, `PATH=<bash>/bin:<hostname>/bin:$PATH <crew>/bin/crew _source || true`.

Why the PATH: `bin/crew` runs `plugin/bin/crew` by `/usr/bin/env bash`, and crew reads its host from `hostname -s` (`crew.this_host`). NixOS's user activation has coreutils on its PATH and neither of those. macOS has `hostname` in `/bin`, and its `/bin/bash` 3.2 is older than crew's bash, so nixpkgs' `bash` goes first on both platforms, with nixpkgs' `hostname` on NixOS. The wrapper puts Python, jq and recutils first itself.

So the source follows the teams file. On a host whose teams file the module links, the file moves only at an activation, and this run keeps the roles file in step with it. Where a follower runs too, the follower writes the same bytes and so writes nothing.

`flake.1` holds: the module writes, with Nix, only the teams file, and runs no service. The roles file and the kinds folder are crew's own files (record 0057, point 1), written by crew's own command as its user. The crew-flake requirement "The module writes no other tool's file" is amended in this change to name the one step its activation runs.

**Departure.** `teams.25` names two writers: the follower at each read of the teams file, and each start of a main-level role. This change adds a third, crew's module's activation. Without it, no writer runs on a host the rule now covers. Record 0057 did not take "the deploy runs a crew command that writes the file", because then the fleet would run crew's write and the follower already wrote the file. Neither reason holds here. crew's own module runs crew's own command, and on such a host no follower runs. `docs.7` keeps the rule pages the design agent's, so this design names the departure, and the design agent amends `teams.25` and record 0057 after the landing.

Not taken:

- **The module making the folder with Nix**, linking the packages from the store. This leaves the roles file unmade, and the module would write a file crew writes (`flake.1`).
- **The follower in `services.crew`**. That is a service (`flake.1`, `state.4`).
- **crew's session-start hook**. Record 0057 already did not take it: every Claude session on the host runs it.
- **A step in `nix/modules/activate.sh`**. The activation line runs crew directly, so the script's cases are unchanged. What the line runs is held by the module's evaluated cases.

### Decision 4: README, the skill and the usage say it

- `plugin/bin/crew`'s usage header gains `crew _source`.
- `plugin/skills/crew/SKILL.md` gains its row.
- README's paragraph on crew as Flume's source changes:
  - it covers every host where crew's module is on;
  - the folder holds crew's kind packages;
  - the module's activation runs `crew _source`;
  - a host with no main level keeps a file with no entry.
- README's module section says its activation runs `crew _source` after the link (`docs.2`).

## Risks / Trade-offs

- **[An activation on a host with an unreadable teams file]** → `crew _source` exits non-zero naming the teams file, and the activation goes on (`|| true`). The source stays as it was until the next activation or follower read, and Flume's status names its fault.
- **[mac-studio's home holds an old roles file of a former main level]** → `keep` writes it with no entry, as the follower already did. A main level that moved away is declared nowhere.
- **[nixpkgs' `hostname` attribute differs across the flake's nixpkgs]** → the module's typecheck and test evaluate the NixOS system with it. A wrong name fails there, not on a host.
- **[A host whose crew pin predates this change]** → nothing changes there until its pin reaches this release and its system is activated.

## Migration Plan

Nothing to migrate. A host takes it at its next activation after its crew pin reaches this release. Rollback is the earlier pin, which leaves the files as they are. Flume reads them the same either way.

## After deploy

None. Each outcome is a case in this change: the file and folder on a host with no main level, `crew _source`'s output and failures, and the activation line on both platforms. Locking `crew/bolt@1` stays the host's, outside crew.


## Task notes

**1.1** `plugin/lib/source.py` `keep`. Drop the early `return False` for no entry and no file. Make `kinds` and write each package on every call, not only where `found` has an entry. Then write the roles file. Return the list of `Path`s `replace` wrote: each package written, then the roles file if written. Update the module docstring and `keep`'s docstring to say what is kept on every host. In `tests/py/test_source.py`, replace `test_not_written_with_no_entry` and `test_no_package_where_the_roles_file_is_written_with_no_entry` with cases for:

- a host that is no drive's machine, with no file and no folder: the file is made, `tomllib.loads` gives `{}`, and the folder holds only `bolt@1/kind.toml`, byte for byte `BOLT_KIND`;
- a host with an old file: written with no entry, and the package kept;
- the returned paths: a first keep returns the package and the roles file, and a second keep with nothing moved returns `[]`.

Keep `test_a_host_that_is_no_drives_machine_declares_nothing` as it is.

**1.2** `tests/t-flume-source.sh`, the box's case. With wldn's main level moved to mac-studio, the box's follower now makes a roles file with no entry where none was: `[ -e "$(roles_file $box)" ]`, `entries $box` empty, and `package $box`. Update the case's `ok` line, and the opening comment's words "making no file where it had none".

**2.1** `plugin/lib/crew.py`. `keep_roles` returns `source.keep`'s list, or `None` where an `OSError` was said. Add an arm to `main`, after `fleet = load()`: `a == ["_source"]` calls `keep_roles(fleet)`. It prints `crew: kept <path>` for each path, and calls `sys.exit(1)` where `keep_roles` gave `None`. Add its line to the module docstring's usage. In `tests/py/test_source.py`, add a case that calls `crew.main(["_source"])` over the fixture's teams file, with:

- `crew.TEAMS` set as the fixture sets it;
- `source.ROLES_FILE` and `source.KINDS_DIR` monkeypatched under `tmp_path`;
- `crew.this_host` monkeypatched to return `"mac-studio"`.

Check that it prints the package's and the file's paths, and that a second call prints nothing. Add a second case where the roles file's folder is a file: it exits 1, naming the roles file on standard error. No process starts, since `this_host` is patched (`tests.11`).

**2.2** `plugin/bin/crew`. Add an arm among the commands section's `_` arms, never forwarded and needing no label: `_source) exec python3 "$here/../lib/crew.py" "${args[@]}" ;;`. Add the usage lines to the header beside `crew _follow`:

```
crew _source    crew's Flume roles file and kinds folder kept on this host from its teams file,
                the step crew's module runs at each activation: each file written named, nothing
                said where nothing differed, no flume command run
```

`-h` and `--help` are answered by the generic `usage "$cmd"` path, so the help case needs no arm. In `tests/t-help.sh`, add `_source` to the list of commands that answer `--help`.

**2.3** `tests/t-flume-source.sh`, the command's wiring:

- One case on the box with no main level, after `rm -rf` of its roles file and kinds folder. `HOST=$box crew _source` names both paths, `entries $box` is empty, `package $box` holds, and no `flume` call is logged.
- One case where a second `crew _source` with nothing moved says nothing.

Extend the opening comment. If `tests/moon-tasks` changes what it writes, run it and commit `tests/moon.yml` (`tests.10`).

**2.4** README:

- Change the paragraph that begins "On every host where it keeps a main level, crew is a **source**" so that it says the following:
  - it covers every host where crew's module is on, or a follower runs;
  - the kinds folder holds crew's kind packages, `bolt@1/kind.toml` today, which the host locks;
  - `crew _source` keeps both;
  - a host that is no drive's machine keeps a file with no entry, made where none was, and the folder with its packages.
- Add `crew _source` to the command block under "The main level and the console", after `crew _follow`.
- In `plugin/skills/crew/SKILL.md`, add a row after `crew _follow`'s: "keep crew's Flume roles file and kinds folder on this host from its teams file, as crew's module does at each activation | `crew _source`".

`tests/t-docs.sh` checks that every command README names is in the usage.

**3.1** `nix/modules/darwin.nix`. Add the line after the link in `postActivation.text`:

```
sudo --user=${lib.escapeShellArg user} -- /usr/bin/env HOME=${lib.escapeShellArg home} PATH=${lib.makeBinPath [ pkgs.bash ]}:/usr/bin:/bin ${cfg.package}/bin/crew _source || true
```

Update the file's opening comment: crew's Flume source is kept at each activation. In `nix/tests/darwin.nix`, add `source`, the same line as text, for alice and `/Users/alice`, with `set.crew` for the base and `ownPackage` for `own`. Then:

- add to "On nix-darwin" that the activation holds it after `link`;
- add to "A host's own crew" that it runs the host's own crew's `_source` and not `set.crew`'s;
- in "Nothing else on the host", remove `source` beside `link` before comparing with `off`.

Where a case under `nix/tests/host-darwin.nix` pins the activation's text, update it to match.

**3.2** `nix/modules/nixos.nix`. Inside the `if` block of `system.userActivationScripts.crew.text`, after the link, add:

```
PATH=${lib.makeBinPath [ pkgs.bash pkgs.hostname ]}:$PATH ${cfg.package}/bin/crew _source || true
```

Update the opening comment. In `nix/tests/nixos.nix`, either extend `link` into the block's whole text with the new line, or add `source` as its own text and check that it follows the link. Check that a host's own crew's `_source` runs. "Nothing else on the host on NixOS" holds through `without "crew"`. Where a case under `nix/tests/host-nixos.nix` pins this snippet's text, update it to match.

**3.3** README's module section. After "The system's activation links `~/.config/crew/teams.json`...", say that the activation then runs `crew _source` as that user, so the host keeps crew's Flume source with or without a follower or a main level, and that a failure stops nothing. Change "`services.crew` writes nothing else" so that it names that step as the one other thing its activation runs.

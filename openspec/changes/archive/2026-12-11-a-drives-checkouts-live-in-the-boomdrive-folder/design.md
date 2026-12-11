# Design

## Context

See proposal.md for why. Four facts shape the approach.

- **Who sets the root.** The runner keeps each repository's view, its read-only checkout, at `<repository_root>/<owner>/<name>`. That is a worktree of its hidden clone, detached at `origin/<default>` (Boomdrive's README; `roles.9`). Boomdrive's runner uses `~/Code` as its default root. On a crew host, crew's host module `boomdrive-crew` already gives the root, at `mkDefault`, as `${home}/Code/${drive}` (`nix/modules/host.nix`). The module's `root` then gives the drive's `folder`, its console and, on an attached Mac, its `views`. A host's own `services.boomdrive.settings.repository_root` wins over it, as the crew-flake requirement "A host's own value for a drive's key wins over the host module's" holds.
- **Which hosts run the module.** The template's Macs run it, and so does any host that turns `services.boomdrive-crew` on. The fleet's Macs and workspace boxes import the module with it off and set their own root (swancloud `modules/boomdrive-darwin.nix`, `modules/workspace-box/boomdrive.nix`, `boomdrive-set.nix`), so no fleet host moves.
- **What the runner does when the root moves.** The runner makes a view wherever the view's folder is missing and never makes one over a folder that is there. It moves a view only while the view stands where the runner last put it. So at a new root it makes fresh views and leaves the old ones as they stand (Boomdrive's README, *keeps a view of each repository*).
- **What no check reads.** The setup skill is read by no check (host-setup, "crew's plugin carries its setup skill"; the family's principle 16). The nix project's `test` pins crew's teams file byte for byte, and the logic tier loads that same pinned file (`flake.2`, `flake.3`).

No Boom claim, blueprints clause or record names the folder. I searched Boom for "views", "repository root", "checkout" and "Boomdrive folder" across every repository on 2026-12-11.

The rule pages this change touches: `core.md`; `flake.md` (`nix/`); `briefs.md` (`plugin/skills/`); `docs.md` (README, `openspec/`); `tests.md` (`tests/`). It edits none of them (`docs.7`).

## Goals / Non-Goals

**Goals:**
- On a host that runs crew's host module with no root of its own, each of the drive's repositories has its checkout at `~/Boomdrive/<drive>/<owner>/<name>`, and the drive's folder and console are `~/Boomdrive/<drive>`.
- The setup's last words name that folder, read from the Mac's own flake.

**Non-Goals:**
- Boomdrive's own default root of `~/Code`, which serves hosts without crew's host module. It stays Boomdrive's to choose.
- Moving or removing the views a host already keeps under `~/Code/<drive>`. Those are the person's to remove.
- Making the views read-only on disk. "Read-only" means what it means today: the runner's detached views, kept current only while nobody works in them.
- The fleet's hosts, which set their own root.

## Decisions

**1. crew's host module sets the root to `${home}/Boomdrive/${drive}`.** The one edit is the `mkDefault` of `services.boomdrive.settings.repository_root` in `nix/modules/host.nix`. Everything else follows from `root`, as it does today: `folder`, `consoles`, the cloud form's `views`, and every kept `checkout` that the runner's module derives. The path stays absolute, as the current value is, so `root` reads it as written. The name is the brief's: Boomdrive, the product's name as the family's glossary uses it, beside the person's `~/Code`. One folder per drive under it keeps a second drive's checkouts apart, as `<drive>` under `~/Code` did.

Not taken:
- `~/Boomdrive` as the root, with views at `~/Boomdrive/<owner>/<name>`. The brief names `<drive>` in the path, and two drives on one host would share one folder.
- Changing Boomdrive's runner default. That default is Boomdrive's, for hosts that run its runner without crew. On a crew host the host module already owns the root, so one owner sets the one value (`roles.5`; CLAUDE.md, *The family*).
- The `~/Boomdrive/<drive>` form of the value. It gives the same root, but the pinned files and the module's other keys are written absolute today. Keeping the value absolute changes one string.

**2. Both platforms take the folder.** `host.nix` is the one module for nix-darwin and NixOS. The reason in the brief, the drive's code apart from the person's own, holds on a developer's NixOS machine too. One rule for one thing stays one string. The NixOS case of the new requirement is proved where its folder case is proved today (`nix/tests/host-nixos.nix`). Not taken: the Mac alone, by a platform argument to `host.nix`. That would give two roots for one module and a parameter that exists only to tell them apart. No fleet host runs the module on, so no fleet host moves either way.

**3. The setup reads the root from the flake it switched to, and says it in one line.** At step 12, after the drive's agents are up, the skill evaluates the root the switch used:

```sh
nix eval --raw ~/.config/nix-darwin#darwinConfigurations.<host>.config.services.boomdrive.settings.repository_root
```

On a Mac with its own flake, that flake's folder takes the place of `~/.config/nix-darwin`. The skill writes the person's home as `~`. Its end then holds one line: the drive's code is in that folder, each repository at `<owner>/<name>` under it; the runner keeps these copies current, to read; and the person's own work stays in their own clones. Where the evaluation fails, the skill says what it could not read and names no folder (`read.1`). It asks the person for nothing (`briefs.6`).

Not taken:
- Writing `~/Boomdrive/<drive>` into the skill. That is wrong for a person's own flake that sets its own root.
- Reading crew's teams file. Its `folder` is a key a host may set apart from the views, and reading it needs a JSON tool the person's shell may lack. The flake is the one place the host's choices live (the skill's own words).

**4. The release names the move for hosts that have one.** The commit that changes the module carries a `Host-move:` footer, so the release's notes list it under *Moving a host* (`cliff.toml`; `code.10`). The footer says that a host running `boomdrive-crew` with no root of its own keeps its drive's checkouts under `~/Boomdrive/<drive>` from the switch that takes this release. The views under `~/Code/<drive>` are left where they stand, for the person to remove once nothing of theirs is in them. A host that would rather keep the old folder sets `services.boomdrive.settings.repository_root = "~/Code/<drive>";` in its flake. Not taken: a `feat!` commit. That marks a breaking change, not a host's step, and the notes read *Moving a host* for steps.

**5. Where the scenarios are proved.** The crew-flake scenarios are proved by the nix project's `test` (`flake.3`): the pinned files, and a case on the root itself for each platform. They are also proved by the logic tier's `tests/py/test_module_file.py`, which loads the pinned files, and `tests/py/test_cloud_drives.py`, which loads `developer-cloud.json`. The host-setup scenarios are proved by no check, since no check reads the skill (host-setup's first requirement; principle 16). This departs from `openspec/config.yaml`'s rule that every scenario is a check's, as the setup changes of 2026-12-04 and 2026-12-08 did. The skill's task names the case that finds the skill's file. No task runs `tests/suite --affected`, which `openspec/config.yaml` asks of a last task: CLAUDE.md, on the user's word of 2026-12-03, has no agent run it by hand, and the verify stage runs the whole checks once.

The cloud-drives spec's examples of `views` `/Users/alice/Code/elm` are inputs crew reads. They are not the module's default, so they stay as written. `tests/py/test_cloud_drives.py` loads the pinned `developer-cloud.json`, so its `VIEWS` is the folder that file names, `/Users/alice/Boomdrive/elm`. Its cases prove the cloud-drives rule, a checkout at `<views>/<owner>/<name>`, with that folder.

## Risks / Trade-offs

- [A Mac set up before this release moves its drive's checkouts at its next switch.] → The old views are left in place, so nothing an agent or the person was reading disappears. The release's *Moving a host* line says how to keep the old folder or remove it.
- [Standing agents started before that switch run in the old folder until their next start.] → The old views still stand and the runner no longer moves them, so what such an agent reads there falls behind until it restarts in the new folder. crew's restart of an agent at its next stop is unchanged by this change.
- [A person's own flake that sets the root is told its own folder only if the evaluation works.] → Where it fails, the setup names what it could not read rather than a folder it guessed (`read.1`).

## Migration Plan

A host that gives its own `repository_root` changes nothing. On any other host that runs `boomdrive-crew`, the switch that takes this release writes the new root into the runner's file and crew's teams file. The runner makes the views under `~/Boomdrive/<drive>` at its next pass. Rollback is the flake's previous commit or `darwin-rebuild --rollback`, which puts the old root back. The views under `~/Code/<drive>` are still there to be moved again.

## After deploy

None. Every behaviour of the module here is held by the nix project's cases and the logic tier. The skill's line is an agent's instruction, which no check reads, and a person's first run on their own Mac is what proves it.

## Task notes

**1.1** `nix/modules/host.nix`:
- `settings.repository_root = lib.mkDefault "${home}/Boomdrive/${drive}";`, its comment saying the drive's checkouts stand in the Boomdrive folder, apart from the person's own code under `~/Code`.
- The comment above `given`/`root` stays: it names Boomdrive's own rule for a root a host gives.

The pinned files:
- `nix/tests/files/developer.json`: every `/Users/alice/Code/elm` becomes `/Users/alice/Boomdrive/elm` (consoles, folder, each `checkout`).
- `nix/tests/files/developer-cloud.json`: the same for consoles, folder and `views`.
- Both stay as `json.nix` renders them: one line and no final newline, as now.

The case: in `nix/tests/host-darwin.nix`, a case "The host module keeps the drive's checkouts in the Boomdrive folder". It checks:
- `base.config.services.boomdrive.settings.repository_root == "/Users/alice/Boomdrive/elm"`;
- the drive's folder and console are that path;
- `alice/notes`'s `checkout` is `/Users/alice/Boomdrive/elm/alice/notes`.

Update the file's header comment to name it. README's host-module paragraph, the sentence "The runner's repository root is `~/Code/<drive>`, …": it now says `~/Boomdrive/<drive>`, so the drive's checkouts stand apart from the developer's own code under `~/Code`.

The commit carries the footer of Decision 4, `Host-move: <the step>`.

**1.2** `nix/tests/host-nixos.nix`, "The teams file on NixOS":
- the folder, console and checkout prefix become `/home/alice/Boomdrive/elm`;
- add the check that `config.services.boomdrive.settings.repository_root` is `/home/alice/Boomdrive/elm`;
- the header comment names the folder.

**1.3** `tests/py/test_module_file.py`:
- `test_crew_reads_the_file_the_host_module_writes`: `folder = "/Users/alice/Boomdrive/elm"`.
- `test_crew_reads_the_file_the_attached_macs_module_writes`: its checkout and `kit_kept`'s `main` are under `/Users/alice/Boomdrive/elm`.
- Each docstring's scenario words follow the crew-flake delta.

`tests/py/test_cloud_drives.py`: `VIEWS`, the `views` of the pinned `developer-cloud.json`, is `/Users/alice/Boomdrive/elm`.

**1.4** `nix/templates/darwin/flake.nix`: the `drive` comment names its folder as `~/Boomdrive/<drive>`, where each of its repositories has its checkout.

**2.1** `plugin/skills/setting-up-crew/SKILL.md`, step 12, *The drive*:
- After `crew console up <drive>`, the `nix eval --raw …repository_root` line of Decision 3, with the flake's folder and `<host>`.
- The note that a Mac with its own flake names its own folder there.
- The ending becomes "in three or four lines": where the console is, what the drive's agents do, and one line on where the drive's code is. That line gives the folder with `~` for the home, each repository at `<owner>/<name>` under it, kept current by the runner for reading, and the person's own work in their own clones.
- Where the evaluation fails: name what could not be read and give no folder.

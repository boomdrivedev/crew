# Design

## Context

See proposal.md, Why. The setup skill, `plugin/skills/setting-up-crew/SKILL.md`, and the template, `nix/templates/darwin/flake.nix`, name `darwin-rebuild` in five places. On the bolt's base they are:

| Where | Command | Full path |
|---|---|---|
| Skill, step 9, the first switch | `sudo -A /nix/var/nix/profiles/default/bin/nix run --inputs-from ~/.config/nix-darwin nix-darwin#darwin-rebuild -- switch …` | yes: Nix by its full path, `darwin-rebuild` from the flake's lock |
| Skill, step 9, every later switch | `sudo -A /run/current-system/sw/bin/darwin-rebuild switch …` | yes |
| Skill, A Mac with its own nix-darwin flake, its first switch | `sudo -A darwin-rebuild switch --flake <folder>#<host> --option …` | no |
| Skill, Keeping the flake, Undo a change | `darwin-rebuild --rollback` as root | no |
| Template, opening comment | `sudo darwin-rebuild switch --flake ~/.config/nix-darwin#<host>` | no |

nix-darwin puts `/run/current-system/sw/bin` on a shell's path through the start files that the switch writes: `/etc/zshenv` sources the system's `set-environment`, which adds the folder (read on mac-studio, 2026-12-11). A shell started before that file stood or changed does not have the folder on its path. The agent's own shell is such a shell: it starts with the session, before the setup's first switch, and step 10 already tells the agent to put the folder first where a command is not found. A terminal that the person opened during the setup is such a shell too. The skill gives the person a line to run in their own terminal wherever no dialog can show (The password).

nix-darwin's `darwin-rebuild` refuses `switch`, `activate`, `rollback` and `check` when it is not run as root ("system activation must now be run as root"). Its `--rollback` sets the action to a rollback of the system profile, and needs no other action word (read in the script that `/run/current-system/sw/bin/darwin-rebuild` names on mac-studio, 2026-12-11).

No other tool of the family names `darwin-rebuild`: flume, boomdrive, blueprints and boomdrive-cloud on main give no match (read 2026-12-11). No Boom claim names it. So crew's skill and template are the only owners of these commands, and the change is crew's alone.

Pages of `docs/architecture/` whose areas this change touches: `briefs.md` (`plugin/skills/`), and `flake.md` (`nix/`) for the template's comment, which changes no evaluated value. `code.12` holds: `/run/current-system` and `/nix/var/nix/profiles/default` are nix-darwin's and Nix's own paths on any Mac, not a fleet's.

## Goals / Non-Goals

**Goals:**

- Each `darwin-rebuild` line in the skill and the template runs as written in any shell on the Mac, whenever that shell was opened, and under plain `sudo` in the person's own terminal.

**Non-Goals:**

- Any change to the skill's other commands. Step 10 already tells the agent how to reach the system's other tools after the switch, and this change leaves that step as it stands.
- Any change to crew's command, its modules, or the template's evaluated system.
- A check of the skill's words or the template's comment. Decision 4 gives the reason.

## Decisions

### Decision 1: Two full paths, one for each state of the Mac

Each command names `darwin-rebuild` in one of two ways, by the state of the Mac:

- **A Mac that runs no nix-darwin yet** has no `/run/current-system`. Its first switch keeps step 9's form: Nix at `/nix/var/nix/profiles/default/bin/nix`, where Boomdrive's install puts it, runs nix-darwin's `darwin-rebuild` from the flake's own lock (`nix-darwin#darwin-rebuild` with `--inputs-from ~/.config/nix-darwin`). No name in that line depends on the path.
- **A Mac that runs nix-darwin** has `/run/current-system`, nix-darwin's link to the active system, and so `/run/current-system/sw/bin/darwin-rebuild`. Every other command names that path: each later switch, the first switch of a Mac with its own nix-darwin flake (which runs nix-darwin by definition, since the skill tells it apart by `/run/current-system/darwin-version`), the rollback, and the template's comment.

Alternative: keep the bare name and tell the person to open a new terminal, or have the agent add `/run/current-system/sw/bin` to its path first. Not taken: that is a second step to forget, and a line the skill gives the person must run as written in their own terminal. Alternative: the store path of the system's `darwin-rebuild`. Not taken: it changes at each switch, and `/run/current-system` is nix-darwin's stable name for it.

### Decision 2: The rollback runs as root through the password helper

The undo in Keeping the flake becomes `SUDO_ASKPASS="$askpass" sudo -A /run/current-system/sw/bin/darwin-rebuild --rollback`, in the form of step 9's later switch. It says "as root" today, which a bare `sudo darwin-rebuild` meets only in a shell that finds the command. With no dialog, the person gets the same line with plain `sudo`, as The password says for every root command.

### Decision 3: The template's comment gives the same switch

The opening comment of `nix/templates/darwin/flake.nix` is what a person reads in their own flake. It gives the switch as `sudo /run/current-system/sw/bin/darwin-rebuild switch --flake ~/.config/nix-darwin#<host>`, the later switch of step 9 with plain `sudo`. The brief's source names the skill alone. The comment is in scope because the skill starts the person's flake from this template, so the comment is a command that the setup gives the person. The comment's line stays within nixfmt's form, which does not wrap comments.

### Decision 4: No check reads the words

The host-setup spec says that no check reads the skill's words or form, and the family's invariant `no-task-reads-markdown` forbids a task or test that reads a Markdown file for its words. The new requirement's scenarios about the skill are therefore proved by no check. The case "The package holds the skill" proves the skill's file stands at its path. The template's comment changes no value that the template's cases evaluate, and a check of a comment's words would be a prose check in another file type. So each task's check is the narrowest one that the file it touches has: the `nix` project's `test` for the skill, and nixfmt, statix and deadnix for the template.

This departs from `docs.6`, which asks a change to add a check for a scenario that no check proves. Why: `docs.7`'s details cite principle 16 of the family, that no check reads Markdown, and the host-setup spec's first requirement holds the same for the skill. Those rules win over a check of the skill's words. The 2026-12-08 change `crews-setup-connects-the-mac-and-takes-repositories-from-the-drive` did the same for its skill scenarios.

## Risks / Trade-offs

- [A Mac whose nix-darwin system does not include `darwin-rebuild` under `sw/bin`] → nix-darwin installs it in every system it builds, so `/run/current-system/sw/bin/darwin-rebuild` stands on every Mac that runs nix-darwin. Step 9's later switch already depends on that path.
- [The person's own flake on a Mac with Determinate's Nix] → Determinate changes how Nix is configured, not where nix-darwin links its system, so the path holds there too.

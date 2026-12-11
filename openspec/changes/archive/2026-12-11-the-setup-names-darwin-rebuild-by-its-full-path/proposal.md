# Proposal

## Why

crew's setup skill names `darwin-rebuild` by its full path for the first switch and for later switches, but not everywhere. The first switch of a Mac with its own nix-darwin flake runs a bare `darwin-rebuild`, and so does the skill's undo, `darwin-rebuild --rollback`. The template's opening comment tells the person to switch with a bare `sudo darwin-rebuild` too. A shell opened before the Mac's first switch has no `/run/current-system/sw/bin` on its path: nix-darwin puts it there through the shell start files that the switch writes. This is true of the agent's own shell and of a terminal the person opened during the setup. In such a shell a bare `darwin-rebuild` is not found, and a line the skill gives the person fails as written.

## What Changes

- Every `darwin-rebuild` command that crew's setup skill runs or gives the person names it by its full path. On a Mac that runs nix-darwin, that is `/run/current-system/sw/bin/darwin-rebuild`. The first switch of a Mac that runs no nix-darwin yet stays as it is: it runs nix-darwin's own `darwin-rebuild` from the flake's lock, through Nix at `/nix/var/nix/profiles/default/bin/nix`.
- The first switch of a Mac with its own nix-darwin flake names `/run/current-system/sw/bin/darwin-rebuild`.
- The skill's undo of a change runs `/run/current-system/sw/bin/darwin-rebuild --rollback` as root, with the password helper.
- The opening comment of the template's `flake.nix` gives the switch as `sudo /run/current-system/sw/bin/darwin-rebuild switch --flake ~/.config/nix-darwin#<host>`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `host-setup`: adds a requirement that every `darwin-rebuild` command that crew's setup skill runs or gives the person, and the switch that the template's comment gives, names `darwin-rebuild` by its full path.

## Impact

- Changed: `plugin/skills/setting-up-crew/SKILL.md` (its section "A Mac with its own nix-darwin flake" and the undo in "Keeping the flake"); the opening comment of `nix/templates/darwin/flake.nix`.
- No change to crew's command, its modules, the template's evaluated system, Boomdrive's install or any other tool. No other tool of the family names `darwin-rebuild` (flume, boomdrive, blueprints and boomdrive-cloud on main, read 2026-12-11), so crew's skill and template are the only ones to change.

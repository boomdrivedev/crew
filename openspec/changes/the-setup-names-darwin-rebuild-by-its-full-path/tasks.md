# Tasks

## 1. The setup skill names darwin-rebuild by its full path

- [x] 1.1 In `plugin/skills/setting-up-crew/SKILL.md`, the first switch in "A Mac with its own nix-darwin flake" runs `SUDO_ASKPASS="$askpass" sudo -A /run/current-system/sw/bin/darwin-rebuild switch --flake <folder>#<host>` with its two `--option` lines as they stand, and Keeping the flake's "Undo a change" gives `git revert` and a switch, or `SUDO_ASKPASS="$askpass" sudo -A /run/current-system/sw/bin/darwin-rebuild --rollback`. Step 9's two switches stay as they stand, and no line of the skill names a bare `darwin-rebuild` command (design, Decisions 1 and 2; spec, "Setup names darwin-rebuild by its full path"). Verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds", its case "The package holds the skill" finding the skill's file.

## 2. The template's comment gives the same switch

- [ ] 2.1 The opening comment of `nix/templates/darwin/flake.nix` gives the switch as `sudo /run/current-system/sw/bin/darwin-rebuild switch --flake ~/.config/nix-darwin#<host>`, with no other line of the template changed (design, Decision 3; spec, scenario "The template's comment"). Verify `devenv shell -- sh -c 'nixfmt --check nix/templates/darwin/flake.nix && statix check nix/templates/darwin/flake.nix && deadnix --fail nix/templates/darwin/flake.nix'` exits 0.

## Workflow follow-up

- The verify stage proves the change once, after every task is done, with the `nix` project's `format`, `lint`, `typecheck` and `test`. The change touches no command, so no logic-tier or end-to-end test reads what it changes (crew's CLAUDE.md, Tests).

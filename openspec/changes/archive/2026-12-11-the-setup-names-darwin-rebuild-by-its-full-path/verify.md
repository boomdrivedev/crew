# Verify: the-setup-names-darwin-rebuild-by-its-full-path

Verified on `change/the-setup-names-darwin-rebuild-by-its-full-path` at dc9b234a, 2026-12-11. Verdict: the checks pass and the work holds; the change is ready to archive.

## The whole checks

Run once, `devenv shell -- moon run nix:format nix:lint nix:typecheck nix:test`: the `nix` project's static checks, which are the tag `#check-static` that `.config/sluice.toml` requires of every branch, and its `test`, which tasks.md's workflow follow-up names as this change's proof. The change touches no command, so no logic-tier or end-to-end test reads what it changes.

| Task | Outcome |
|---|---|
| `nix:format` | passed (360 ms) |
| `nix:lint` | passed (77 ms) |
| `nix:typecheck` | passed: "nix: typecheck: every case holds" (14 s) |
| `nix:test` | passed: "nix: test: every case holds" (1 min 2 s) |

"Tasks: 4 completed".

## OpenSpec

- `openspec instructions apply --change the-setup-names-darwin-rebuild-by-its-full-path --json`: state `all_done`, 2 of 2 tasks complete (1.1, 2.1).
- `openspec validate the-setup-names-darwin-rebuild-by-its-full-path --strict`: "Change 'the-setup-names-darwin-rebuild-by-its-full-path' is valid".
- The added requirement's text above its first scenario is 456 characters, under the 500 that `t-specs` holds every spec to.

## Tasks against the work

- **1.1** `plugin/skills/setting-up-crew/SKILL.md`: the first switch in "A Mac with its own nix-darwin flake" (line 215) runs `SUDO_ASKPASS="$askpass" sudo -A /run/current-system/sw/bin/darwin-rebuild switch --flake <folder>#<host>` with its two `--option` lines unchanged; "Undo a change" (line 249) gives `git revert` and a switch, or `SUDO_ASKPASS="$askpass" sudo -A /run/current-system/sw/bin/darwin-rebuild --rollback`. Step 9's two switches (lines 162 to 164 and 177) are unchanged. No line of the skill names a bare `darwin-rebuild` command: its five mentions are lines 164 (`nix-darwin#darwin-rebuild`, a flake output), 174 (prose), 177, 215 and 249. Its check, `nix:test`, holds every case, "The package holds the skill" among them.
- **2.1** `nix/templates/darwin/flake.nix` line 6 gives `sudo /run/current-system/sw/bin/darwin-rebuild switch --flake ~/.config/nix-darwin#<host>`; the diff against the bolt's base changes that line alone. Its check is within `nix:format` and `nix:lint`, which run nixfmt, statix and deadnix over every file under `nix/`, this template among them.

## Requirement and scenarios

Requirement "Setup names darwin-rebuild by its full path": met. Every `darwin-rebuild` the skill runs or gives names it by a full path, and the template's comment does too.

| Scenario | Where the work meets it |
|---|---|
| A later switch in a shell opened before the first | Skill line 177, step 9's later switch, which "Keeping the flake" names for every change: `/run/current-system/sw/bin/darwin-rebuild`. |
| The first switch of a Mac with no nix-darwin | Skill lines 162 to 164: `/nix/var/nix/profiles/default/bin/nix run --inputs-from ~/.config/nix-darwin nix-darwin#darwin-rebuild`; no `darwin-rebuild` is found on the path. |
| A Mac with its own nix-darwin flake | Skill line 215, its first switch, and every later switch through step 9's line 177: `/run/current-system/sw/bin/darwin-rebuild`. |
| Undoing a change by a rollback | Skill line 249: `SUDO_ASKPASS="$askpass" sudo -A /run/current-system/sw/bin/darwin-rebuild --rollback`, as root through the password helper. |
| A line the person runs in their own terminal | The password (line 237) gives the person "the one line to run in their own terminal, with plain `sudo`": the same line, so it names the same full path. |
| The template's comment | Template line 6, exactly as the scenario gives it. |

No check reads the skill's words or the template's comment; design Decision 4 departs from `docs.6` for that, citing the family's `no-task-reads-markdown` and host-setup's first requirement, as the 2026-12-08 change `crews-setup-connects-the-mac-and-takes-repositories-from-the-drive` did. The scenarios above were read by this stage against the files.

## Elsewhere in the tree

`grep -rn darwin-rebuild` finds no other live mention: the rest are this change's own artifacts and the archived design of `2026-12-04-crews-setup-skill-writes-the-hosts-flake`, which is history and is not changed.

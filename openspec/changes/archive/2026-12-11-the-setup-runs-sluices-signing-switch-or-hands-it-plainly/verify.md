# Verify: the-setup-runs-sluices-signing-switch-or-hands-it-plainly

Verified on `change/the-setup-runs-sluices-signing-switch-or-hands-it-plainly` at `7b0b1531`, 2026-12-11. The branch holds `bolt/the-mac-setup-says-each-step-plainly` at its head, `53a7e5fe`, by the merge `17e726a9`.

**Verdict: archived.** The gate's checks, the flake's test, the logic tier and `t-specs` pass. OpenSpec's checks pass. The work meets every requirement and scenario of the change's delta.

`t-word` fails, on main's own lines alone: `nix/modules/runner/nixos.nix:151` and `nix/modules/runner/options.nix:186`, `192`, `217`, `393` and `443`. The change touches none of them. boomdrive-ops ruled at this change's first verify that this red does not hold its archive (`87dfc2cd`). `t-word` is tagged `check-full`, and crew's gate requires only `#check-static` of every branch (`.config/sluice.toml`).

## Crew's checks

Run once, with nothing replayed, from the worktree's root:

`tests/suite --force logic nix:format nix:lint nix:typecheck nix:test word specs`

These are the gate's `#check-static` tasks, the flake's `test`, which every task of the change names as its check, the logic tier, and the two end-to-end tests whose inputs hold a file the change edits or the archive writes: `t-word` (`/plugin/**/*`, for the skill) and `t-specs` (`/openspec/specs/**/*`).

| Task | Outcome |
|---|---|
| `logic` | ok |
| `nix:format` | ok |
| `nix:lint` | ok |
| `nix:typecheck` | ok |
| `nix:test` | ok |
| `t-specs` | ok |
| `t-word` | FAIL |

The summary line: `6 passed (0 replayed), 1 failed`. `tests/suite` exited 1.

`t-word`'s words:

```
FAIL: crew's text says partition where crew's word is drive (Boomdrive record 0028), at:
nix/modules/runner/nixos.nix:151: message = "services.boomdrive.settings names a hosted control plane, whose partition's key systemd-creds of systemd 256 or later keeps for the user, and this sy
nix/modules/runner/options.nix:186: # partition by its label. The runner's own key stays `partitions`. None
nix/modules/runner/options.nix:192: partitions =
nix/modules/runner/options.nix:217: hosted = unset (types.attrsOf toml) "`[control_plane.hosted]`, handed whole to the hosted implementation, whose keys are its own. It holds no token or key: a pa
nix/modules/runner/options.nix:393: message = "services.boomdrive.settings names a credential at ${lib.concatStringsSep ", " found}: the runner's file is in the store, which every user reads, so i
nix/modules/runner/options.nix:443: && written.partitions == [ ]
```

Where these lines come from:

- `git diff --name-only origin/main...HEAD -- nix/modules/runner/` and `git diff --name-only 53a7e5fe..HEAD -- nix/modules/` name no file.
- `git blame` gives `nix/modules/runner/options.nix:186` to `a0366c97` and `nix/modules/runner/nixos.nix:151` to `12eeec30`, both of 2026-12-07.
- `origin/main` holds the same lines.

So the fix is main's work, not this change's.

## OpenSpec's checks

Both run through `devenv shell --`, OpenSpec 1.14.3:

- `openspec instructions apply --change the-setup-runs-sluices-signing-switch-or-hands-it-plainly --json`: `"state": "all_done"`, 5 of 5 tasks complete.
- `openspec validate the-setup-runs-sluices-signing-switch-or-hands-it-plainly --strict`: "Change 'the-setup-runs-sluices-signing-switch-or-hands-it-plainly' is valid", exit 0.
- Tasks 2.3's and 2.4's archive check, in a scratch copy of the place's `openspec` folder: `openspec archive the-setup-runs-sluices-signing-switch-or-hands-it-plainly --yes` gave host-setup `+ 4, ~ 0, - 0`. "Setup names darwin-rebuild by its full path" (line 99) and "The setup gives the Mac a name crew accepts and says why" (line 144) stay, and this change's four follow, at lines 163, 170, 181 and 200. `openspec validate host-setup --type spec --strict` gave "Specification 'host-setup' is valid". `openspec validate --specs --strict` gave "Totals: 34 passed, 0 failed (34 items)".

## The work against the delta

The delta is `specs/host-setup/spec.md`. It adds four requirements. Each is read against `plugin/skills/setting-up-crew/SKILL.md`, `nix/tests/template.nix` and `README.md` at `7b0b1531`.

**Setup runs each switch of the Mac's flake itself.** *A switch that is the person's*, under *The password*, opens "You run every switch, the person typing only their password in the dialog". It names three cases where the switch is the person's, and no other. *Keeping the flake* says each change ends in "a switch (step 9) you run". *Never* still says "Ask the person to run what you can run yourself."
- *A switch on the Mac at hand*: met. Step 9 runs `sudo -A` with the helper. It tells the person only that the dialog will ask for their password.

**Setup gives sluice the Mac's signing key through the flake.** *Keeping the flake* has the entry "Give sluice this Mac's signing key". It cites sluice's peers profile for the key, for its step 2 and for the allowed-signers line. It sets `services.sluice.settings.signing` in the system module, beside `services.boomdrive-crew`, which the template's system module holds (`nix/templates/darwin/flake.nix:111`). *Never* names sluice's host file among the files no one writes by hand.
- *A repository's policy is to count this Mac's runs*: met. The signer comes from the repository's `.config/sluice.toml`, else `sessions`. The key is made by the profile's step 1. The edit is made, committed and switched by the agent (step 9). The check reads `~/.config/sluice/config.toml` for `[signing]`. The line is given by the profile's step 3.
- *The Mac already has its key*: met. "A key that stands is kept." "A flake that already sets it to that signer and key gets no edit and no switch."

**A switch only the person can run is handed over plainly.** *A switch that is the person's* lists what the agent says: that the step is theirs and which case, what the switch does, the one command whole with the host filled in, that they allow Terminal to manage apps where macOS asks and run the line again, and to say when it ended. The command runs plain `sudo` and names `darwin-rebuild` by its full path, for a first switch, a later one and a rollback. The agent reads `readlink /run/current-system` before handing over and after the person's word. Step 9 sends nix-darwin's refusal to this section.
- *Over ssh*: met. The reason given is that the dialog shows on the Mac's screen, not to the person. The later command is `sudo /run/current-system/sw/bin/darwin-rebuild switch --flake ~/.config/nix-darwin#<host>`.
- *The password helper fails at once*: met. "No dialog can show from your session."
- *macOS will not let the agent's app update apps*: met. It quotes `permission denied when trying to update apps`. The person runs the switch in Terminal and allows Terminal to manage apps where macOS asks, then runs the line again.
- *The person says the switch ended*: met. The agent reads the generation, then the change, such as `~/.config/sluice/config.toml` holding `[signing]`, and says what it read. Where either does not hold, it says which, asks for the switch's last lines and guesses nothing.

**The template's system takes sluice's signing key.** `nix/tests/template.nix` holds the case "The template with sluice's signing key", as Task notes 1.1 give it. The file's header comment names it, and so does README's paragraph on the flake's checks.
- *The template with sluice's signing key*: met. `nix:test` passed above, which runs the case.

The merge of the bolt's head kept both sides' wording (tasks 2.3 and 2.4). The skill names `darwin-rebuild` in a command only by its full path. Its one other mention, step 9's "the system's own `darwin-rebuild`", is prose before the full-path command, as the bolt's head has it. host-setup's requirement "Setup names darwin-rebuild by its full path" stands as the bolt holds it, its scenario *A line the person runs in their own terminal* met by *A switch that is the person's*.

As design Decision 7 says, no check reads the skill, so the scenarios of the first three requirements are met by reading it.

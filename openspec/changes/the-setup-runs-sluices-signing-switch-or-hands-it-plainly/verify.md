# Verify: the-setup-runs-sluices-signing-switch-or-hands-it-plainly

Verified on `change/the-setup-runs-sluices-signing-switch-or-hands-it-plainly` at `05a10a34`, 2026-12-11.

**Verdict: archived.** Every check of the change's own passes. OpenSpec's checks pass. The work meets every requirement and scenario of the change's delta.

`t-word` fails, but only on main's own lines: `nix/modules/runner/nixos.nix:151` and `nix/modules/runner/options.nix:186`, `192`, `217`, `393` and `443`. Those lines are outside this change. boomdrive-ops ruled that this does not hold the archive. `t-word` is tagged `check-full`, and crew's gate requires only `#check-static` on every branch. So main has carried those lines since 2026-12-07 (`a0366c97`, `12eeec30`) and no gate refused them. This change does not edit them.

## Crew's checks

I ran them once, with nothing replayed, from the worktree's root: `tests/suite --force logic nix:format nix:lint nix:typecheck nix:test word`. These are the gate's `#check-static` tasks (`.config/sluice.toml`), the flake's `test`, which every task of the change names as its check, the logic tier, and `t-word`, the one end-to-end test whose inputs hold a file the change edits (`/plugin/**/*`, for the skill).

| Task | Outcome |
|---|---|
| `logic` | ok |
| `nix:format` | ok |
| `nix:lint` | ok |
| `nix:typecheck` | ok |
| `nix:test` | ok |
| `t-word` | FAIL |

The summary line: `5 passed (0 replayed), 1 failed`. `tests/suite` exited 1.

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

- `git diff --name-only 75fa243e..HEAD` names no file under `nix/modules/runner/`. `75fa243e` is main's landing #40, which this branch is cut from.
- `git blame` gives `nix/modules/runner/options.nix:186` to `a0366c97` and `nix/modules/runner/nixos.nix:151` to `12eeec30`, both of 2026-12-07.
- `75fa243e` is on `origin/main`.

So main holds these lines, and `t-word` reads them there too. To fix them is main's work, not this change's.

## Archive

I ran `openspec archive the-setup-runs-sluices-signing-switch-or-hands-it-plainly --yes` and then `openspec validate --specs --strict`, both through `devenv shell --`. The archive applied the delta to `openspec/specs/host-setup/spec.md` (`+ 4, ~ 0, - 0`). The validation answered "Totals: 34 passed, 0 failed (34 items)".

## OpenSpec's checks

Both run through `devenv shell --`, OpenSpec 1.14.3:

- `openspec instructions apply --change the-setup-runs-sluices-signing-switch-or-hands-it-plainly --json`: `"state": "all_done"`, `3` of `3` tasks complete.
- `openspec validate the-setup-runs-sluices-signing-switch-or-hands-it-plainly --strict`: "Change 'the-setup-runs-sluices-signing-switch-or-hands-it-plainly' is valid".

## The work against the delta

The delta is `specs/host-setup/spec.md`. It adds four requirements. I read them against `plugin/skills/setting-up-crew/SKILL.md`, `nix/tests/template.nix` and `README.md` as they stand at `05a10a34`.

**Setup runs each switch of the Mac's flake itself.** *A switch that is the person's* opens "You run every switch, the person typing only their password in the dialog". It names three cases where the person runs the switch, and no other case. *Keeping the flake* says the switch is "(step 9) you run". *Never* still says "Ask the person to run what you can run yourself".
- *A switch on the Mac at hand*: met. Step 9 runs `sudo -A` with the helper, and the person types only their password.

**Setup gives sluice the Mac's signing key through the flake.** *Keeping the flake* has a new entry, "Give sluice this Mac's signing key". It cites sluice's peers profile for the key, for step 2 and for the allowed-signers line. It sets `services.sluice.settings.signing` in the system module, beside `services.boomdrive-crew`, which the template's system module holds (`nix/templates/darwin/flake.nix:106`). *Never* adds sluice's host file to the files no one writes by hand.
- *A repository's policy is to count this Mac's runs*: met. The entry takes the signer from the policy, else `sessions`. It makes the key by the profile's step 1, does the edit, commits and runs the switch itself, then checks `~/.config/sluice/config.toml` and gives the line.
- *The Mac already has its key*: met. "A key that stands is kept." "A flake that already sets it to that signer and key gets no edit and no switch."

**A switch only the person can run is handed over plainly.** *A switch that is the person's* gives the five things the agent says. The command is whole, with plain `sudo` and the full path for a first switch and for a later one. The agent reads `readlink /run/current-system` before it hands over and after the person's word. Step 9 now sends nix-darwin's refusal to this section. The change adds no bare `darwin-rebuild` or `nix`.
- *Over ssh*: met. The reason given is that the dialog shows on the Mac's screen, not to the person. The later command is `sudo /run/current-system/sw/bin/darwin-rebuild switch --flake ~/.config/nix-darwin#<host>`.
- *The password helper fails at once*: met. "No dialog can show from your session."
- *macOS will not let the agent's app update apps*: met. It quotes `permission denied when trying to update apps`. The command is run in Terminal, and the person is told to allow Terminal to manage apps and run the line again.
- *The person says the switch ended*: met. The agent reads the generation and then the change, such as `~/.config/sluice/config.toml` holding `[signing]`, and says what it read. Where either does not hold, it asks for the switch's last lines and guesses nothing.

**The template's system takes sluice's signing key.** `nix/tests/template.nix` holds the case "The template with sluice's signing key", as Task notes 1.1 give it. The file's header comment names it, and so does README's paragraph on the flake's checks.
- *The template with sluice's signing key*: met. `nix:test` passed above. That is the case's run.

As design Decision 7 says, the scenarios of the first three requirements are the skill's steps, and no check reads them. I checked them by reading the skill.

# Verify: the-setup-asks-only-for-names-the-person-knows

Verified 2026-12-11 on `change/the-setup-asks-only-for-names-the-person-knows` at 7c803348, cut from `bolt/the-mac-setup-says-each-step-plainly` and holding it at 822b9ce8.

## The whole checks

What sluice requires of every branch is `#check-static` (`.config/sluice.toml`): the project nix's `format`, `lint` and `typecheck` (`nix/moon.yml`). The change's tasks name the same project's `test`, its one other task, tagged `check-full`. The four were run by name, once and afresh:

`devenv shell -- moon run nix:format nix:lint nix:typecheck nix:test --force`

| Task | Outcome |
|---|---|
| `nix:format` | passed (268 ms) |
| `nix:lint` | passed (53 ms) |
| `nix:typecheck` | passed (16.9 s): "nix: typecheck: every case holds" |
| `nix:test` | passed (1 min 18 s): "nix: test: every case holds" |

Tasks: 4 completed, exit 0, and no line of the run says "fail". `nix:test` printed no `nix:` failure line, so its case "The package holds the skill" found the skill's file. Task 2.1's `nixfmt --check nix/templates/darwin/flake.nix` is part of `nix:format`, which passed. No test of crew's tiers reads the skill or the template, and the change touches no code of crew's, so no logic or end-to-end test is the change's proof.

## OpenSpec

- `openspec instructions apply --change the-setup-asks-only-for-names-the-person-knows --json`: state `all_done`, 5 of 5 tasks done.
- `openspec validate the-setup-asks-only-for-names-the-person-knows --strict`: "Change 'the-setup-asks-only-for-names-the-person-knows' is valid", exit 0.
- Task 1.4's archive check, in a scratch copy of the place's `openspec` folder: `openspec archive the-setup-asks-only-for-names-the-person-knows --yes` added 3 requirements to host-setup, after "Setup names darwin-rebuild by its full path" (line 99), as lines 126, 137 and 144; `openspec validate host-setup --type spec --strict` gave "Specification 'host-setup' is valid", and `openspec validate --specs --strict`, what `t-specs` runs, 34 passed, 0 failed.

## Requirements and scenarios

Each is read against `plugin/skills/setting-up-crew/SKILL.md` and `nix/templates/darwin/flake.nix` as the branch holds them. No check reads the skill's words (design, *Departures*), so each is met by reading.

**The setup's choices are the person's own.** *What you ask the person* lists as *Their choices* only the repositories and the drive's name (on a Mac with no attach), the state repository and the review links' host, and adds "Ask for no name that only crew's own form needs." Step 6 asks those in one message, each with its proposal, and then "Ask for nothing else."
- *A Mac with no attach*: step 6 asks the repositories, the drive's name, the state repository and the review links' host, each with a proposal. Met.
- *An attached Mac*: the repositories' and the drive's name's bullets are "only on a Mac with no attach", leaving the state repository and the review links' host. Met.

**The setup names the Claude sign-in itself.** Step 6's message tells, and does not ask, "the name crew gives their Claude sign-in … the GitHub login in lower case, so `Alice-W` is `alice-w`"; step 8 writes every role in `accounts` on that name.
- *A GitHub login with capitals*: `Alice-W` gives `alice-w` in `accounts`, told in the message of choices, with no account's name asked. Met.

**The setup gives the Mac a name crew accepts and says why.** Step 6 reads `hostname -s` as step 3 reads a drive's name (lower case, each space and `_` read as `-`), tells the why in one sentence, the old name and the new, and that the name in Sharing stays. Step 8 sets `host` to it and adds `networking.hostName` and `networking.localHostName` where it differs from `hostname -s`, leaving `networking.computerName` unset.
- *A Mac named with capitals*: `Alices-MacBook-Pro` gives `alices-macbook-pro` as `host` and both host names, told with both names and the why, no name asked. Met.
- *A Mac whose name crew accepts*: step 8 adds the host names only where `host` differs from `hostname -s`, and step 6 says "Where `hostname -s` is already a name crew accepts, say nothing of it." Met.
- *A Mac with its own flake*: *A Mac with its own nix-darwin flake* gives `services.crew.host` the name step 8 gives `host`, sets both host names in the person's flake where it differs, changing a line that flake already sets in place, and tells the person as step 6 does. Met.
- *A name that reads as none*: step 6 stops "before step 7", ahead of step 8's edit of the flake, naming what `hostname -s` gave, saying it reads as no name crew accepts, and writing no name guessed; a name the person answers with is read the same way and stopped likewise. Met.

**Setup names darwin-rebuild by its full path** (task 1.4, the bolt's requirement kept). Every `darwin-rebuild` the skill runs or gives is `/run/current-system/sw/bin/darwin-rebuild` (lines 184, 222 and 256) or nix-darwin's own from the flake's lock, run by `/nix/var/nix/profiles/default/bin/nix` (line 171); the template's opening comment gives `sudo /run/current-system/sw/bin/darwin-rebuild switch --flake ~/.config/nix-darwin#<host>`. Met.

**The template's comments (Decision 7).** The comment on `host` says the name is in crew's form and that the setup sets `networking.hostName` and `networking.localHostName` where the Mac's own name is not; the comment on `accounts` says it is the name crew gives the Claude sign-in, taken from the GitHub login in lower case. No value changed, and `nix:test`, which pins the template's system, passed.

No existing requirement of `openspec/specs/host-setup/spec.md` asks the person for the Claude account's or the Mac's name, so the added requirements contradict none.

## Outcome

The whole checks pass and the work holds. The change is archived.

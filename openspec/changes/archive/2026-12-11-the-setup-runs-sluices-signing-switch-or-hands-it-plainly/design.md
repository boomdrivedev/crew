# Design

## Context

See proposal.md for why. The facts that shape the approach:

- **The skill's switches.** `plugin/skills/setting-up-crew/SKILL.md` runs every switch itself: step 9 with `sudo -A` and a helper, `SUDO_ASKPASS`, that shows macOS's own password dialog. *The password* says that where no dialog can show, over ssh or where the helper fails at once, the agent gives the person "the one line to run in their own terminal, with plain `sudo`". It says nothing of what the person is told beyond the line. *Keeping the flake* lists the changes the skill makes after setup, each an edit, a commit and a switch. Sluice's signing key is not among them.
- **Sluice's key is sluice's.** sluice's setup skill, `setting-up-sluice`, its peers profile (`references/profiles/peers.md`, "Set it up, in order"), has each host make its key with `ssh-keygen -t ed25519 -N "" -f ~/.config/sluice/signing`, mode `0600`. Each host names its signer and key in `[signing]`. Each public half becomes an allowed-signers line in the repository's policy, which one landing adds. Its step 2 says: "where a tool manages the host's configuration, have the user add it there." Boomdrive's set installs sluice's plugin on the Mac, so the agent there has that skill.
- **The Mac's flake has sluice's settings.** `darwinModules.boomdrive-crew` imports Boomdrive's set module, and through it sluice's own module. So the Mac's system takes `services.sluice.settings.signing`, `{ signer; key; }`. The module renders it into `services.sluice.text`, which it links at `~/.config/sluice/config.toml`. Its assertions refuse a key in the Nix store or one that is not absolute or under `~/`. Evaluated on 2026-12-11 against this tree's lock: the template's `host-a`, extended with `signing = { signer = "sessions"; key = "~/.config/sluice/signing"; }`, evaluates with no failed assertion, and its sluice text ends `[signing]`, `key = "~/.config/sluice/signing"`, `signer = "sessions"`.
- **nix-darwin's refusal to update apps.** nix-darwin aborts a switch's activation when macOS will not let the process update `/Applications`. Locally it prints `error: permission denied when trying to update apps, aborting activation`, and says to accept the notification and grant the terminal emulator App Management in System Settings. Over ssh it prints the same words with `over SSH`, and says Full Disk Access is needed (`modules/system/applications.nix` of the nix-darwin crew's lock holds). macOS counts the grant to the app the shell runs in: VS Code, Ghostty or Terminal.
- **What happened.** On Amy's Mac the agent was asked to make the Mac a sluice signer, "same as Willdan group repos". It made the key and set it in the flake. Then, following sluice's step 2, it told her: "the one step left is yours: run the switch in your own terminal so sluice's host config gets this Mac's signing key". Her VS Code terminal was refused App Management. A plain Terminal ran it after she allowed it.

The rule pages this change touches: `core.md`; `briefs.md` (`plugin/skills/`); `flake.md` (`nix/`); `docs.md` (README, `openspec/`).

## Goals / Non-Goals

**Goals:**
- The agent runs the switch that gives sluice its signing key, as it runs every other switch.
- The person is handed a switch only where they alone can run it, and is told so in plain words with one line to paste.
- A check holds that the edit the skill names is one the Mac's flake takes.

**Non-Goals:**
- A signing key made at the Mac's first setup. A Mac needs one only once a repository's sluice policy is to count its runs (Decision 1).
- The repository's side: its policy's `[signers]` and `trust`, and the landing that adds the Mac's line. These stay sluice's peers profile's.
- How every `darwin-rebuild` and `nix` is named. Full paths are the unit `the-setup-names-darwin-rebuild-by-its-full-path`'s, in this bolt. This change uses the full paths the skill already gives and adds no bare one.
- The names the setup asks for, which are `the-setup-asks-only-for-names-the-person-knows`'s.
- Any change to crew's command, its modules or the template's own file.

## Decisions

**1. Sluice's signing key is a change the skill keeps the flake through, not a step of the first setup.** *Keeping the flake* gains an entry, "Give sluice this Mac's signing key". The person or the drive's agents ask for it when a drive repository's sluice policy is to count this Mac's runs, as Amy's repositories' were. The skill's frontmatter names it among the asks it answers. Not taken: making a key at every setup. It would put a signer on Macs whose results no branch trusts, and the policy's line is a landing in each repository, which the setup does not make.

**2. sluice owns the key and the policy; crew's skill owns the Mac's flake and the switch.** The entry cites sluice's peers profile for the key and for the allowed-signers line. It says how its step 2 is done on this Mac: `services.sluice.settings.signing` in the flake's system module, beside `services.boomdrive-crew`, never `~/.config/sluice/config.toml` by hand, which sluice's module links (the skill's *Never*). The signer is the name the repository's policy gives this Mac's kind of host, read from its `.config/sluice.toml`. Where the policy names none yet, it is `sessions`, sluice's name for the hosts agents work on. The key stays at `~/.config/sluice/signing`, outside the store. That key is the one file the entry has made outside the flake: it is a secret, and sluice's own guide makes it. This follows CLAUDE.md's *The family*, one owner that the other cites, and `roles.5`: crew builds no mechanism sluice holds. Not taken: copying sluice's commands into crew's skill as its own, which would drift from sluice's guide. Also not taken: a `signer` choice in the template's `let`. A Mac started from an earlier template lacks that entry. It would also make sluice's setting look like crew's, and change the template and its pinned evaluation for a setting few Macs take.

**3. The agent runs that switch, as every switch, through macOS's dialog.** The entry ends with step 9's later switch, run by the agent with the helper, so the person types their password into macOS's dialog and runs nothing. This is `briefs.6` and the skill's *Never*: the agent never asks the person to do what it can do itself. sluice's "have the user add it there" is read on this Mac as the flake's own way, which the agent keeps.

**4. A switch is the person's only where they alone can run it, and the skill names those cases.** They are three:
- `SSH_CONNECTION` is set: macOS's dialog shows on the Mac's screen, not to the person over ssh, and nix-darwin's app update needs Full Disk Access there.
- The helper fails at once: no dialog can show from the agent's session.
- A switch the agent ran ended with nix-darwin's `permission denied when trying to update apps`: macOS will not let the app the agent runs in update the Mac's apps.

In the third case the step handed over is the switch, run in Terminal, macOS's own terminal, which asks once to manage apps. Not taken: asking the person to grant App Management to the agent's app and having the agent run the switch again. That grant lasts beyond the setup and may need the app reopened, which ends the agent's session, as Amy feared ("am I gonna lose all the context").

**5. A handed switch is said plainly, in one shape.** *The password* tells the agent to say, in its own short words:
- that this step is the person's, and why, one of Decision 4's cases;
- what the switch does, such as "so sluice signs this Mac's results with its new key";
- the one command whole, with the host filled in, ready to paste into a terminal on the Mac: plain `sudo` and the full path the skill gives that switch;
- where macOS asks to let Terminal manage apps, allow it and run the line again;
- to say when it has ended.

Before handing over, the agent reads `/run/current-system`. Once the person says the switch ended, it reads it again, then what the switch was to change, and says what it read. Where the generation did not move, or the change does not hold, it says which and asks for the switch's last lines, guessing nothing (`read.1`). Not taken: polling for the switch's end. The person's word is the signal, and a read after it costs nothing (`roles.6`).

**6. One case in the flake's tests holds the edit the skill names.** `nix/tests/template.nix` gains "The template with sluice's signing key". It extends the template's `host-a` with `extendModules`, setting `services.sluice.settings.signing` to the signer `sessions` and the key `~/.config/sluice/signing`. It expects the system to evaluate with no failed assertion, `services.sluice.text` to hold the `[signing]` table with both keys, and crew's teams file to stay `nix/tests/files/developer.json` byte for byte. It evaluates offline and builds nothing (`flake.3`). README's paragraph on the flake's checks names it. Not taken: a case that reads the skill's words. No check reads Markdown (Boom: `no-task-reads-markdown`), and the host-setup spec has no check read the skill's words or form.

**7. Departures from `openspec/config.yaml`.**
- Its spec rule asks that every scenario be proven by a check. The scenarios of the first three added requirements describe the skill's steps, which no check reads (Decision 6), as the earlier setup changes' scenarios did. A person's next setup or signing key proves them on their own Mac.
- Its tasks rule asks a last task to run `tests/suite --affected`. No task does: CLAUDE.md, on the user's word of 2026-12-03, has no agent run it by hand, and the verify stage runs the repository's whole checks once.
- This change edits no page of `docs/architecture/` or `docs/adr/`, which are the design agent's (`docs.7`).
- The skill names no fleet (`code.12`).

## Risks / Trade-offs

- [The repository's policy names a signer for this Mac other than `sessions`, and the agent misses it.] → The entry has the agent read the signer from the repository's `.config/sluice.toml` first. A wrong signer shows in `sluice overview` and in sluice's refusal to count the Mac's runs, which sluice's guide says how to read. It is one value in the flake to change.
- [Terminal is also refused App Management.] → macOS asks once. The handed words say to allow it and run the line again, which nix-darwin's own words also say.
- [`the-setup-names-darwin-rebuild-by-its-full-path` lands first and rewrites the lines this change edits.] → Both edit one file in one bolt, and whichever lands second takes the first's words (proposal 376). This change adds no bare `darwin-rebuild`.

## Migration Plan

None. A Mac set up before this change keeps its flake. Its agent follows the new entry the next time a repository's policy is to count the Mac's runs.

## After deploy

None: the template case is held by the nix project's test. The skill's steps are an agent's instructions, which no check reads, and are proved by the next person's run on their own Mac.

## Open Questions

- sluice's peers profile, step 2, says "where a tool manages the host's configuration, have the user add it there". That line sent the switch to Amy. Reworded as "add it there by that tool's own way", it would say what Decision 3 says. The rewording is sluice's, and this change does not depend on it. The design agent carries it to sluice.

## Task notes

**1.1** `nix/tests/template.nix`: a case "The template with sluice's signing key". Let `signed = host.extendModules { modules = [ { services.sluice.settings.signing = { signer = "sessions"; key = "~/.config/sluice/signing"; }; } ]; }`, guarded by `host != null` as the other cases are. Expect:
- `(builtins.tryEval signed.system.drvPath).success`, and `t.failures signed == [ ]`;
- `signed.config.services.sluice.text` to hold the lines `[signing]`, `key = "~/.config/sluice/signing"` and `signer = "sessions"`, checked with `lib.hasInfix` on each line, each failure message naming the text;
- `render signed.config.services.crew.settings == builtins.readFile ./files/developer.json`.

Add the case to the file's header comment. In README's paragraph on the flake's checks (the line beginning "The flake's checks are the moon project `nix`"), "the template evaluated as written to the same file, with its inputs, its cache and its tools" gains "and with sluice's signing key in its system".

**2.1** `plugin/skills/setting-up-crew/SKILL.md`, *The password*: replace the paragraph that begins "Where no dialog can show" with Decisions 4 and 5. Name the three cases, quoting nix-darwin's words for the third, `permission denied when trying to update apps`. Give the five things the agent says, in its own short words. The one command is whole, plain `sudo` with the host filled in:
- for a first switch, `sudo /nix/var/nix/profiles/default/bin/nix run --inputs-from ~/.config/nix-darwin nix-darwin#darwin-rebuild -- switch --flake ~/.config/nix-darwin#<host>`;
- after it, `sudo /run/current-system/sw/bin/darwin-rebuild switch --flake ~/.config/nix-darwin#<host>`.

Tell the agent to read `readlink /run/current-system` before handing over and after the person's word, then the change the switch was to make. On step 9, where the agent's own switch ends with that refusal, point to *The password* rather than retrying or moving files. Keep every path the skill names today, and add no bare `darwin-rebuild` or `nix`.

**2.2** `plugin/skills/setting-up-crew/SKILL.md`, *Keeping the flake*: a new entry, "Give sluice this Mac's signing key", holding Decisions 1 to 3:
- when: a drive repository's sluice policy is to count this Mac's runs;
- the signer: read from the repository's `.config/sluice.toml`, else `sessions`;
- the key: where `~/.config/sluice/signing` does not stand, make it as sluice's `setting-up-sluice` skill, peers profile, step 1 says (`plugins/sluice/skills/setting-up-sluice/references/profiles/peers.md` in `boomdrivedev/sluice`);
- the edit: `services.sluice.settings.signing = { signer = "<signer>"; key = "~/.config/sluice/signing"; };` in the flake's system module beside `services.boomdrive-crew`, then a commit and the switch, which the agent runs (step 9);
- the check: `~/.config/sluice/config.toml` now holds `[signing]` with that signer;
- the line: the key's allowed-signers line, as sluice's step 3 gives it, for the repository's policy, whose landing is sluice's step 4.

Each part reads what stands and skips what it would make: a key that stands is kept, and a flake that already names it gets no edit and no switch. On a Mac with its own nix-darwin flake, the same edit goes in the person's flake, beside its `services.boomdrive-crew`. In the frontmatter's description, add giving sluice the Mac's signing key to the asks on a Mac this skill set up. In *Never*, keep "Write a tool's file by hand", and say that sluice's key is made by sluice's guide and is no tool's file.

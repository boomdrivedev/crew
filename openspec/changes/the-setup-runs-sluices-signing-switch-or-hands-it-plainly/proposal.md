# Proposal

## Why

On 2026-12-11, setting up the VPP drive on her Mac, Amy's agent made sluice an SSH signing key for the Mac and put it in the Mac's flake, then told her the switch that gives sluice the key was hers to run in her own terminal. She ran it there, met `darwin-rebuild: command not found`, then macOS stopped the switch from the app she ran it in. crew's setup skill says nothing of sluice's signing key, and sluice's own guide tells an agent to have the user add `[signing]` where a tool manages the host's configuration, so the agent handed over a step it could have run. The skill already runs every other switch itself, with macOS's password dialog.

## What Changes

- crew's setup skill gives sluice the Mac's signing key as one of the changes it keeps the flake through: it makes the key as sluice's peers guide says, sets `services.sluice.settings.signing` in the Mac's flake, commits, and runs the switch itself, the person typing their password only in macOS's dialog.
- The skill says when a switch is the person's alone and how it hands one over: only where no dialog can reach the person, or where macOS refuses to let the app the agent runs in update the Mac's apps. It then says plainly that the step is theirs and why, gives the one command whole, ready to paste into a terminal on the Mac, says what to do if macOS asks to let that terminal manage apps, and reads the outcome once the person says it ended.
- A case in the flake's tests holds the Mac's flake, as crew's template writes it, to taking sluice's signing key in its system and rendering it into sluice's host file, so the edit the skill makes is the one that works.
- README's account of the flake's checks names the new case.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `host-setup`: the setup runs each switch of the Mac's flake itself, the one that gives sluice its signing key among them, and hands a switch to the person only where they alone can run it, saying so plainly with the one command to paste; and the template's system takes sluice's signing key.

## Impact

- `plugin/skills/setting-up-crew/SKILL.md`: its description, *The switch*, *The password* and *Keeping the flake*.
- `nix/tests/template.nix`: one case.
- `README.md`: the flake's checks paragraph.
- No code of crew's command, module or template changes. sluice's peers guide, whose step 2 says to have the user add `[signing]` where a tool manages the host's configuration, is sluice's to reconcile (design, Open Questions).

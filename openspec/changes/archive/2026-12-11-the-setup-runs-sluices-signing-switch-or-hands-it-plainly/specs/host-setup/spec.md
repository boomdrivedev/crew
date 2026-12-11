## ADDED Requirements

### Requirement: Setup runs each switch of the Mac's flake itself
crew's setup skill SHALL run each switch of the Mac's flake itself, the person typing their password only in macOS's own dialog. It SHALL hand a switch to the person only where they alone can run it: where no dialog can reach them, or where macOS refuses to let the app the agent runs in update the Mac's apps.

#### Scenario: A switch on the Mac at hand
- **WHEN** the agent switches the Mac's flake in a session on the Mac itself, and its password helper shows macOS's dialog
- **THEN** the agent runs the switch, asks the person only to type their password in the dialog, and asks them to run nothing

### Requirement: Setup gives sluice the Mac's signing key through the flake
On a Mac it set up, crew's setup skill SHALL give sluice the Mac's signing key through the Mac's flake: the key made as sluice's peers guide makes it, `services.sluice.settings.signing` set in the flake, a commit, and a switch the agent runs itself. It SHALL write no sluice file by hand.

#### Scenario: A repository's policy is to count this Mac's runs
- **WHEN** a drive's repository's sluice policy is to count this Mac's runs as the signer `sessions`, and the Mac has no sluice signing key
- **THEN** the agent makes `~/.config/sluice/signing` as sluice's peers guide says, sets `services.sluice.settings.signing` to the signer `sessions` and the key `~/.config/sluice/signing` in the flake, commits, runs the switch itself, and gives the key's allowed-signers line for the repository's policy

#### Scenario: The Mac already has its key
- **WHEN** `~/.config/sluice/signing` stands and the flake already sets `services.sluice.settings.signing` to it
- **THEN** the agent makes no key, changes nothing in the flake and runs no switch

### Requirement: A switch only the person can run is handed over plainly
Where only the person can run a switch, crew's setup skill SHALL say plainly that the step is theirs and why, and give the one command whole, with the host filled in, ready to paste into a terminal on the Mac. Once the person says it ended, it SHALL read the switch's outcome as it would after its own run.

#### Scenario: Over ssh
- **WHEN** the agent would switch the flake of the Mac `host-a`, which has switched before, and `SSH_CONNECTION` is set
- **THEN** the agent says the step is the person's, since macOS's password dialog cannot reach them over ssh, and gives `sudo /run/current-system/sw/bin/darwin-rebuild switch --flake ~/.config/nix-darwin#host-a` whole, to run in a terminal on the Mac

#### Scenario: The password helper fails at once
- **WHEN** the password helper fails at once, before any dialog shows
- **THEN** the agent says the step is the person's, since no password dialog can show from its session, and gives the switch's one command whole, as over ssh

#### Scenario: macOS will not let the agent's app update apps
- **WHEN** a switch the agent runs ends with nix-darwin's words `permission denied when trying to update apps`
- **THEN** the agent says the step is the person's, since macOS will not let the app it runs in update the Mac's apps, gives the switch's one command whole to run in Terminal, and says to allow Terminal to manage apps where macOS asks, then run the line again

#### Scenario: The person says the switch ended
- **WHEN** the person says the switch they ran has ended
- **THEN** the agent reads whether the system's generation moved and whether what the switch was to change now holds, such as sluice's host file holding the Mac's `[signing]`, and says what it read

### Requirement: The template's system takes sluice's signing key
The template's system SHALL take sluice's signing settings, `services.sluice.settings.signing` with a signer and a key under `~/`, beside crew's own settings, and render them into sluice's host file, so the setup's one edit of the flake gives sluice the Mac's key.

#### Scenario: The template with sluice's signing key
- **WHEN** the template's system is evaluated with crew's flake as its `crew`, its system module also setting `services.sluice.settings.signing` to the signer `sessions` and the key `~/.config/sluice/signing`
- **THEN** it evaluates with no assertion failing, sluice's host file holds a `[signing]` table with that signer and key, and crew's teams file is `nix/tests/files/developer.json` byte for byte

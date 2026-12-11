# Tasks

## 1. The Mac's flake takes sluice's signing key

- [ ] 1.1 The template's system, extended with `services.sluice.settings.signing` to the signer `sessions` and the key `~/.config/sluice/signing`, evaluates with no failed assertion, renders that `[signing]` into sluice's host file and keeps crew's teams file `nix/tests/files/developer.json`, held by the case "The template with sluice's signing key" that README's paragraph on the flake's checks names (design, Decision 6; Task notes 1.1); verify `devenv shell -- moon run nix:test` prints no `nix:` failure line and `devenv shell -- nixfmt --check nix/tests/template.nix` passes.

## 2. The setup runs sluice's signing switch or hands it over plainly

- [ ] 2.1 crew's setup skill hands a switch to the person only where `SSH_CONNECTION` is set, the password helper fails at once, or nix-darwin refuses to update apps from the agent's app, and then says plainly that the step is theirs and why, gives the one command whole to paste in a terminal on the Mac, and reads the outcome after their word (design, Decisions 4 and 5; Task notes 2.1); verify `devenv shell -- moon run nix:test` prints no `nix:` failure line, its case "The package holds the skill" finding the skill's file.
- [ ] 2.2 crew's setup skill gives sluice the Mac's signing key through the flake, making the key as sluice's peers profile says, setting `services.sluice.settings.signing` beside `services.boomdrive-crew`, committing and running the switch itself, and giving the key's allowed-signers line for the repository's policy (design, Decisions 1 to 3; Task notes 2.2); verify `devenv shell -- moon run nix:test` prints no `nix:` failure line, its case "The package holds the skill" finding the skill's file.

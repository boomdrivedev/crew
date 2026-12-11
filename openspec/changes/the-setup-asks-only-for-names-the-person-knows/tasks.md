# Tasks

## 1. crew's setup asks only for the person's own choices

- [x] 1.1 The setup skill's *What you ask the person* and step 6, *The choices*, ask only for the repositories and the drive's name on a Mac with no attach, the state repository and the review links' host; the same message tells the person the name crew gives their Claude sign-in and, where the Mac is renamed, why, with its old name and its new one (design, Decisions 1, 2, 3 and 5; Task notes 1.1); verify `devenv shell -- moon run nix:test` prints no `nix:` failure line, its case "The package holds the skill" finding the skill's file.
- [x] 1.2 The setup skill's step 8, *The choices into the flake*, writes `host` as the Mac's name in crew's form, with `networking.hostName` and `networking.localHostName` set to it where it differs from `hostname -s`, and every role in `accounts` on the Claude sign-in's name (design, Decisions 2 and 4; Task notes 1.2); verify `devenv shell -- moon run nix:test` prints no `nix:` failure line, its case "The package holds the skill" finding the skill's file.
- [x] 1.3 The setup skill's *A Mac with its own nix-darwin flake* gives `services.crew.host` the same name, sets the Mac's host names in the person's flake where the name differs, changing a line that flake already sets, and tells the person as step 6 does (design, Decision 6; Task notes 1.3); verify `devenv shell -- moon run nix:test` prints no `nix:` failure line, its case "The package holds the skill" finding the skill's file.

## 2. The template says what the setup writes

- [ ] 2.1 The template's comments on `host` and `accounts` say that the Mac's name is in crew's form, set as its host names where the setup renames it, and that the account is the name crew gives the Claude sign-in, taken from the GitHub login, with no value changed (design, Decision 7; Task notes 2.1); verify `devenv shell -- nixfmt --check nix/templates/darwin/flake.nix` exits 0.

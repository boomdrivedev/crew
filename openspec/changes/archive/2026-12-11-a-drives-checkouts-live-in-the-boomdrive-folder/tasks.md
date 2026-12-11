# Tasks

## 1. The host module keeps the drive's checkouts in the Boomdrive folder

- [x] 1.1 With no root of the host's own, crew's host module sets the runner's repository root to `~/Boomdrive/<drive>`, crew's teams file is `nix/tests/files/developer.json` and `developer-cloud.json` byte for byte with every path under `/Users/alice/Boomdrive/elm`, a case pins the Mac's root and `alice/notes`'s checkout, and README's host-module paragraph names the folder (design, Decisions 1 and 4; Task notes 1.1); verify `devenv shell -- moon run nix:test` prints no `nix:` failure line.
- [x] 1.2 On NixOS the made-up developer's root, folder, console and every kept checkout are under `/home/alice/Boomdrive/elm` (design, Decision 2; Task notes 1.2); verify `devenv shell -- moon run nix:test` prints no `nix:` failure line.
- [x] 1.3 crew loads both pinned files with the drive `elm`'s folder, console and checkouts under `/Users/alice/Boomdrive/elm` (design, Decision 5; Task notes 1.3); verify `devenv shell -- moon run tests:test-files -- tests/py/test_module_file.py tests/py/test_cloud_drives.py` passes.
- [x] 1.4 The template's `drive` comment names the drive's folder as `~/Boomdrive/<drive>` (design, Decision 1; Task notes 1.4); verify `devenv shell -- moon run nix:format` passes.

## 2. The setup says where the drive's code is

- [x] 2.1 crew's setup skill ends by reading the runner's repository root from the Mac's flake and telling the person, in one line, that the drive's code is there, each repository at `<owner>/<name>`, kept current by the runner, with their own work in their own clones, naming no folder where the read fails (design, Decision 3; Task notes 2.1); verify `devenv shell -- moon run nix:test` prints no `nix:` failure line, its case "The package holds the skill" finding the skill's file.
- [x] 2.2 The change takes the bolt at its head 0127c92b (#45), so its host-setup requirement, "Setup tells the person where the drive's code is", adds to the host-setup spec after #45's four, the last of them "The template's system takes sluice's signing key", and its archive does not conflict there (sluice #44); verify `git merge-base --is-ancestor 0127c92b HEAD` exits 0, and in a scratch copy of `openspec/`, `devenv shell -- openspec archive a-drives-checkouts-live-in-the-boomdrive-folder --yes` passes, the archived host-setup spec lists the requirement after "The template's system takes sluice's signing key", and `devenv shell -- openspec validate host-setup --type spec --strict` and `devenv shell -- openspec validate crew-flake --type spec --strict` pass.

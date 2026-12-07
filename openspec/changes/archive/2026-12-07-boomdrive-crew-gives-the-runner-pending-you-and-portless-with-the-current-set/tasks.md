# Tasks

Each check runs as written from the worktree's root. `nix:typecheck` and `nix:test` are the project `nix`'s tasks, `t-docs` the `tests` project's. Submit nothing: Flume submits the place once its last stage delivers.

## 1. The companions' packages

- [x] 1.1 `flake.nix` takes `pendingyou`, `llm-agents`, `herdr-pendingyou`, `herdr-annotate` and `portless` at the sources Boomdrive v0.49.2's set took, and `flake.lock` locks each at v0.49.2's narHash (design, Decision 7; Task notes 1.1): verify `devenv shell -- moon run nix:typecheck` ends with "nix: typecheck: every case holds".
- [x] 1.2 `nix/packages/` holds Boomdrive v0.49.2's recipes of Pending You, its skill, Pending You for Herdr, Annotate and portless, and crew's marketplace `boomdrive-crew` with crew's, Pending You's and Plannotator's plugins, and the flake gives each companion, portless, the two herdr plugins and the marketplace as packages of each system (design, Decisions 7 and 8; Task notes 1.2): verify `devenv shell -- moon run nix:typecheck` ends with "nix: typecheck: every case holds".
- [x] 1.3 `nix/tests/companions.nix` and `nix/tests/portless.nix` hold the packages' cases, the versions and the marketplace's plugins among them (design, Decisions 7, 8 and 11; Task notes 1.3): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".

## 2. crew's activation steps for the runner and the companions

- [x] 2.1 `nix/modules/host-activate.sh` links the runner's file, keeps the runner's unit, writes Pending You's folder, and installs crew's marketplace with Pending You's server, uninstalling the `@boomdrive` plugins it is given, and `nix/tests/host-activate.sh` holds those steps' cases, which `nix/check.sh test` runs (design, Decisions 6 and 8; Task notes 2.1): verify `devenv shell -- sh nix/tests/host-activate.sh` prints no line and exits 0.
- [x] 2.2 `nix/modules/companions/plugin-dirs.sh` puts Pending You's wake mod first on `CLAUDE_CODE_PLUGIN_DIRS` once, only where it stands, and `nix/tests/host-activate.sh` holds its cases (design, Decision 7; Task notes 2.2): verify `devenv shell -- sh nix/tests/host-activate.sh` prints no line and exits 0.

## 3. The runner's and the companions' modules

- [x] 3.1 `nix/modules/runner/` holds Boomdrive v0.49.2's runner options, their assertions and the modules that read the accounts, drives, folders, kept repositories, crew's drives and crew's source, without `enable` or `user`, the runner's package Boomdrive's input's (design, Decisions 2, 3 and 9; Task notes 3.1): verify `devenv shell -- sh -c 'nixfmt --check nix/modules/runner/*.nix && statix check nix/modules/runner && deadnix --fail nix/modules/runner'` exits 0.
- [x] 3.2 `nix/modules/runner/darwin.nix` runs the runner as the primary user's agent `boomdrive` under the set's switch, renders its file by Boomdrive's renderer with no `inboxes`, signs its copy by Boomdrive's step and links the file (design, Decisions 2, 4, 5 and 6; Task notes 3.2): verify `devenv shell -- sh -c 'nixfmt --check nix/modules/runner/darwin.nix && statix check nix/modules/runner/darwin.nix && deadnix --fail nix/modules/runner/darwin.nix'` exits 0.
- [x] 3.3 `nix/modules/runner/nixos.nix` runs the runner as the set's user's unit `boomdrive` under the set's switch, links its file and keeps the unit in `system.userActivationScripts.boomdrive-crew`, and gives `services.crew.user` the set's user (design, Decisions 2, 4, 6 and 9; Task notes 3.3): verify `devenv shell -- sh -c 'nixfmt --check nix/modules/runner/nixos.nix && statix check nix/modules/runner/nixos.nix && deadnix --fail nix/modules/runner/nixos.nix'` exits 0.
- [x] 3.4 `nix/modules/runner/launcher.nix` gives the launcher an entry for each drive of the host where the set's switch is on (design, Decision 9; Task notes 3.4): verify `devenv shell -- sh -c 'nixfmt --check nix/modules/runner/launcher.nix && statix check nix/modules/runner/launcher.nix && deadnix --fail nix/modules/runner/launcher.nix'` exits 0.
- [x] 3.5 `nix/modules/companions/` declares the three companions' and portless's switches and packages at Boomdrive v0.49.2's paths and defaults, installs `pendingyou-signin`, adds the companions' herdr plugins after the set's, and runs the folder, wake mod and marketplace steps on each platform (design, Decisions 6, 7 and 8; Task notes 3.5): verify `devenv shell -- sh -c 'nixfmt --check nix/modules/companions/*.nix && statix check nix/modules/companions && deadnix --fail nix/modules/companions'` exits 0.

## 4. boomdrive-crew takes Boomdrive v0.50.3 with them

- [x] 4.1 `flake.nix` takes Boomdrive at `v0.50.3` with no `crew` follow, `flake.lock` locks it, and `boomdrive-crew` imports the runner's and the companions' modules of its platform, its commit carrying Decision 10's two `Host-move:` footers (design, Decisions 1, 2, 7 and 10; Task notes 4.1): verify `devenv shell -- moon run nix:typecheck` ends with "nix: typecheck: every case holds".
- [x] 4.2 `nix/tests/inputs.nix` holds Boomdrive's release in the lock, and the host module's cases check the four companions' switches, one crew in the profile and crew's NixOS user from the runner's module (design, Decisions 1 and 9; Task notes 4.2): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [x] 4.3 `nix/tests/runner-file.nix` and its fixtures under `nix/tests/files/runner/` hold the runner's file byte for byte as Boomdrive v0.49.2 rendered it, with no `inboxes`, and its refusals (design, Decisions 4 and 11; Task notes 4.3): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [x] 4.4 `nix/tests/runner-drives.nix`, `runner-crew-drives.nix` and `runner-sources.nix` hold each drive's stream to Flume, crew's drives' machine and state, and crew's source (design, Decisions 2 and 9; Task notes 4.4): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [x] 4.5 `nix/tests/runner-folders.nix` and its tables hold the runner's data, clone and view folders and crew's kept repositories (design, Decisions 2 and 9; Task notes 4.5): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [x] 4.6 `nix/tests/runner-darwin.nix`, `runner-nixos.nix` and `runner-launcher.nix` hold the runner's options as a host set them, its package, its agent and signing, its unit and keep line, crew's NixOS user, nothing with the switch off, and the launcher's entries (design, Decisions 2, 3, 5, 6 and 9; Task notes 4.6): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [x] 4.7 `nix/tests/companions.nix` and `nix/tests/portless.nix` hold the companions' and portless's switches, the sign-in, the folder on each platform, the herdr plugins and the marketplace's installs (design, Decisions 7 and 8; Task notes 4.7): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [x] 4.8 README's The flake names Boomdrive at `v0.50.3`, the runner's module, the companions, portless, crew's marketplace and their cases (design, Decisions 1 to 9 and 11; Task notes 4.8): verify `tests/suite t-docs` ends with "0 failed".
- [x] 4.9 `nix/tests/runner-file.nix` and `nix/tests/runner-launcher.nix` bind nothing they leave unused, `evaluated` and `lib` gone, so deadnix passes them (verify.md, nix:lint): verify `devenv shell -- moon run nix:lint` exits 0.

## 5. The release notes name each host's move and the Boomdrive release

- [x] 5.1 `cliff.toml` and `release.sh notes` end the notes with `### Moving a host` from the release's `Host-move` footers, release a commit with one whatever its type, and end with `### Boomdrive` naming the release `flake.lock` locks, refusing where it names none (design, Decision 10; Task notes 5.1): passes `tests/contract/test_release.py`, run as `devenv shell -- moon run tests:test-files -- tests/contract/test_release.py`.
- [x] 5.2 README's release paragraph names the notes' `Moving a host` and `Boomdrive` sections (design, Decision 10; Task notes 5.2): verify `tests/suite t-docs` ends with "0 failed".

## 6. The move note

- [x] 6.1 The next release's notes name each host's move off Boomdrive's module and Boomdrive `v0.50.3` (design, Decision 10; Task notes 6.1): verify `devenv shell -- release-preview` prints both `Host-move` footers of 4.1's commit under `### Moving a host` and `v0.50.3` under `### Boomdrive`.

## Workflow follow-up

- The verify stage runs crew's checks once, after every task is done, `tests/suite --affected` among them.

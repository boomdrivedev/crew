# Tasks

## 1. Boomdrive's flake is an input, and its crew is this flake

- [x] 1.1 `nix/inputs.nix` resolves an input that follows the root flake to the `self` its caller gives, and `nix/tests/lib.nix` gives it the flake under check (design, Decision 2; Task notes 1.1): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [x] 1.2 `flake.nix` takes Boomdrive's flake at `v0.42.3` as `boomdrive`, its `crew` following this flake and this flake's `nixpkgs` and `nix-darwin` following Boomdrive's, and `flake.lock` locks it so (design, Decision 2; Task notes 1.2): verify `devenv shell -- moon run nix:typecheck` ends with "nix: typecheck: every case holds".

## 2. The revive script

- [ ] 2.1 `nix/modules/revive.sh` waits, within its bound, for each session it is given to restore its layout, then runs `crew revive` once, and `nix/tests/revive.sh` holds its cases, which `nix/check.sh test` runs (design, Decision 8; Task notes 2.1): verify `devenv shell -- sh nix/tests/revive.sh` prints no line and exits 0.

## 3. The host module and its cases

- [ ] 3.1 `nix/modules/host-options.nix` declares `services.boomdrive-crew`'s `enable`, `drive`, `repositories`, `state`, `accounts` and `link_host`, none with a default (design, Decision 3; Task notes 3.1): verify `devenv shell -- sh -c 'nixfmt --check nix/modules/host-options.nix && statix check nix/modules/host-options.nix && deadnix --fail nix/modules/host-options.nix'` exits 0.
- [ ] 3.2 `nix/modules/host.nix` turns on the runner with the drive's account, Pending You, portless and crew's module, installs recutils and crit, writes the drive's keys, host, console, `link_host` and the runner's repository root at `mkDefault`, and asserts one account for each session (design, Decisions 4 to 6; Task notes 3.2): verify `devenv shell -- sh -c 'nixfmt --check nix/modules/host.nix && statix check nix/modules/host.nix && deadnix --fail nix/modules/host.nix'` exits 0.
- [ ] 3.3 `nix/modules/host-darwin.nix` and `nix/modules/host-nixos.nix` run crew's follower and revive as the user's launchd agents or systemd user services (design, Decision 7; Task notes 3.3): verify `devenv shell -- sh -c 'nixfmt --check nix/modules/host-darwin.nix nix/modules/host-nixos.nix && statix check nix/modules/host-darwin.nix && statix check nix/modules/host-nixos.nix && deadnix --fail nix/modules/host-darwin.nix nix/modules/host-nixos.nix'` exits 0.
- [ ] 3.4 `flake.nix` gives `darwinModules.boomdrive-crew` and `nixosModules.boomdrive-crew`, keyed, and `nix/tests/typecheck.nix` evaluates each for the made-up developer in a system of its platform (design, Decisions 1 and 9; Task notes 3.4): verify `devenv shell -- moon run nix:typecheck` ends with "nix: typecheck: every case holds".
- [ ] 3.5 `nix/tests/host-darwin.nix` holds the spec's nix-darwin cases of the host module, the made-up developer's teams file pinned byte for byte as `nix/tests/files/developer.json` (design, Decision 9; Task notes 3.5): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [ ] 3.6 `nix/tests/host-nixos.nix` holds the spec's NixOS cases of the host module (design, Decision 9; Task notes 3.6): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [ ] 3.7 crew loads `nix/tests/files/developer.json` as its teams file, its one drive `elm`, its console and its kept repositories as the file names them (design, Decision 9; Task notes 3.7): passes `tests/py/test_module_file.py`, run as `devenv shell -- sh -c 'moon run tests:venv && tests/.venv/bin/python -m pytest -q -p no:cacheprovider tests/py/test_module_file.py'`.
- [ ] 3.8 README's The flake section names Boomdrive's input, the host module, its settings, what it turns on and installs, the drive's keys it writes, its two services and its cases (design, Decisions 1 to 9; Task notes 3.8): verify `tests/run t-docs` ends with "0 failed".

## Workflow follow-up

- The verify stage runs crew's checks once, after every task is done, `tests/suite --affected` among them.

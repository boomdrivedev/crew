# Tasks

Each check runs as written from the worktree's root. `nix:format`, `nix:lint`, `nix:typecheck` and `nix:test` are the project `nix`'s tasks, `t-docs` and `t-specs` the `tests` project's. Submit nothing: Flume submits the place once its last stage delivers.

## 1. crew's flake takes Boomdrive v0.59.2

- [ ] 1.1 `flake.nix` takes Boomdrive at `v0.59.2` and `flake.lock` locks it at `801f25b7`, moving the `boomdrive`, `flume` and `sluice` nodes and no other (design, Decision 1; Task notes 1.1): verify `devenv shell -- moon run nix:typecheck` ends with "nix: typecheck: every case holds".
- [ ] 1.2 `nix/tests/inputs.nix` holds the lock's `boomdrive` input at the tag `v0.59.2` (design, Decisions 1 and 2; Task notes 1.2): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [ ] 1.3 The runner's and the companions' modules, and the runner's case beside millpond, name v0.59.2's set (design, Decision 4; Task notes 1.3): verify `devenv shell -- moon run nix:format nix:lint` exits 0.
- [ ] 1.4 README's The flake names Boomdrive at `v0.59.2` (design, Decision 4; Task notes 1.4): verify `tests/suite t-docs` ends with "0 failed".
- [ ] 1.5 The bump's commit names each of the three steps in a `Host-move:` footer (design, Decision 5; Task notes 1.5): verify `devenv shell -- release-preview` lists three lines under `### Moving a host` and names Boomdrive v0.59.2 under `### Boomdrive`.

## 2. boomdrive-crew gives the set its release tag

- [ ] 2.1 `hostModuleOf` gives `services.boomdrive.version` the tag crew's lock pins Boomdrive at, at `mkDefault` (design, Decision 3; Task notes 2.1): verify `devenv shell -- moon run nix:typecheck` ends with "nix: typecheck: every case holds".
- [ ] 2.2 `nix/tests/set-version.nix` holds the lock's tag on both platforms, Flume's `set.version`, the host module on, and a host's own tag winning (design, Decision 3; Task notes 2.2): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [ ] 2.3 README's The flake says the host module gives the set its tag (design, Decision 4; Task notes 2.3): verify `tests/suite t-docs` ends with "0 failed".

## 3. The change's checks

- [ ] 3.1 The tests the change affects pass, the flake's four tasks, `t-docs` and `t-specs` (design, Decisions 1 to 5): verify `tests/suite nix:format nix:lint nix:typecheck nix:test t-docs t-specs` ends with "0 failed".

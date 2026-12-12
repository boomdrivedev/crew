# Tasks

Each check runs as written from the worktree's root. `nix:format`, `nix:lint`, `nix:typecheck` and `nix:test` are the project `nix`'s tasks, `t-docs` and `t-specs` the `tests` project's. Submit nothing: Flume submits the place once its last stage delivers.

## 1. crew's flake takes Boomdrive v0.55.11

- [x] 1.1 `flake.nix` takes Boomdrive at `v0.55.11` and `flake.lock` locks it at `97c5cc1c`, moving the `boomdrive`, `flume` and `sluice` nodes and no other (design, Decision 1; Task notes 1.1): verify `devenv shell -- moon run nix:typecheck` ends with "nix: typecheck: every case holds".
- [x] 1.2 `nix/tests/inputs.nix` holds the lock's `boomdrive` input at the tag `v0.55.11` (design, Decisions 1 and 2; Task notes 1.2): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [x] 1.3 The runner's and the companions' modules, and the runner's case beside millpond, name v0.55.11's set (design, Decision 3; Task notes 1.3): verify `devenv shell -- moon run nix:format nix:lint` exits 0.
- [x] 1.4 README's The flake names Boomdrive at `v0.55.11` (design, Decision 3; Task notes 1.4): verify `tests/suite t-docs` ends with "0 failed".
- [x] 1.5 The fix's commit carries no `Host-move:` footer and says the boot failed (design, Decisions 4 and 5; Task notes 1.5): verify `devenv shell -- release-preview` lists no step under `### Moving a host` and names Boomdrive v0.55.11 under `### Boomdrive`.
- [x] 1.6 The tests the change affects pass, the flake's four tasks, `t-docs` and `t-specs` (design, Decisions 1 to 4): verify `tests/suite nix:format nix:lint nix:typecheck nix:test t-docs t-specs` ends with "0 failed".

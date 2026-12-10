# Tasks

Each check runs as written from the worktree's root. `nix:format`, `nix:lint`, `nix:typecheck` and `nix:test` are the project `nix`'s tasks, `t-docs` and `t-specs` the `tests` project's. Submit nothing: Flume submits the place once its last stage delivers.

## 1. crew's flake takes Boomdrive v0.55.3

- [x] 1.1 `flake.nix` takes Boomdrive at `v0.55.3` and `flake.lock` locks it at `f6d9e0e6`, moving the `boomdrive`, `boom`, `millpond` and `timber` nodes and no other (design, Decision 1; Task notes 1.1): verify `devenv shell -- moon run nix:typecheck` ends with "nix: typecheck: every case holds".
- [x] 1.2 `nix/tests/inputs.nix` holds the lock's `boomdrive` input at the tag `v0.55.3` (design, Decisions 1 and 2; Task notes 1.2): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [x] 1.3 The runner's file holds no `inboxes` in a system whose millpond module names two drives to tick (design, Decision 3; Task notes 1.3): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [x] 1.4 The runner's and the companions' modules name v0.55.3's set, and the runner's say the set's job ticks each drive's inbox (design, Decisions 3 and 4; Task notes 1.4): verify `devenv shell -- moon run nix:format nix:lint` exits 0.
- [x] 1.5 README's The flake names Boomdrive at `v0.55.3` and says the runner's own tick of an inbox is refused (design, Decisions 1 and 4; Task notes 1.5): verify `tests/suite t-docs` ends with "0 failed".
- [x] 1.6 The tests the change affects pass, the flake's four tasks, `t-docs` and `t-specs` (design, Decisions 1 to 5): verify `tests/suite nix:format nix:lint nix:typecheck nix:test t-docs t-specs` ends with "0 failed".

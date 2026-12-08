# Tasks

Each check runs as written from the worktree's root. `nix:format`, `nix:lint`, `nix:typecheck` and `nix:test` are the project `nix`'s tasks, `t-docs` and `t-specs` the `tests` project's. Submit nothing: Flume submits the place once its last stage delivers.

## 1. crew's flake takes Boomdrive v0.52.0

- [x] 1.1 `flake.nix` takes Boomdrive at `v0.52.0` and `flake.lock` locks it at `cc9b50d3`, moving no other node, its commit carrying the host's step in a `Host-move:` footer (design, Decisions 1 and 4; Task notes 1.1): verify `devenv shell -- moon run nix:typecheck` ends with "nix: typecheck: every case holds".
- [x] 1.2 `nix/tests/inputs.nix` holds the lock's `boomdrive` input at the tag `v0.52.0` (design, Decisions 1 and 2; Task notes 1.2): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [x] 1.3 The runner's and the companions' modules name v0.52.0's set, and the `cloud_id` option says what v0.52.0's runner does for a drive that gives none (design, Decision 3; Task notes 1.3): verify `devenv shell -- moon run nix:format nix:lint` exits 0.
- [x] 1.4 README's The flake names Boomdrive at `v0.52.0` (design, Decision 1; Task notes 1.4): verify `tests/suite t-docs` ends with "0 failed".
- [x] 1.5 The tests the change affects pass, the flake's four tasks, `t-docs` and `t-specs` (design, Decisions 1 to 4): verify `tests/suite nix:format nix:lint nix:typecheck nix:test t-docs t-specs` ends with "0 failed".

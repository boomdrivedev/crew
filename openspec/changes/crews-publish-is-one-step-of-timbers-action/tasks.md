# Tasks

Each check runs as written from the worktree's root. `t-release` is the `tests` project's end-to-end test of crew's versioning. The verify stage runs the bolt's checks once, after the last task. Submit nothing: Flume submits the place once its last stage delivers.

## 1. The publish job is one step of timber's action

- [x] 1.1 `.github/workflows/release.yml` holds one job, `publish`, whose one step is `boomdrivedev/timber-action@v1` with `registry` and `drive` from `TIMBER_REGISTRY` and `TIMBER_DRIVE`, and which keeps its trigger, grants and concurrency group. `tests/t-release.sh` holds that job, its trigger and its registry's inputs, and no longer holds the conventional, login, printed-answer and moon cases (design, Decisions 1 and 2; Task notes 1.1): verify `tests/suite t-release` ends with "0 failed".
- [x] 1.2 `tests/t-release.sh`'s `onestep` finds no break in the tree's workflow, and names each break in a copy with a `run:` step added, a second `uses:` step, or the action at `@main` (design, Decisions 1 and 4; Task notes 1.2): verify `tests/suite t-release` ends with "0 failed".
- [x] 1.3 `tests/t-release.sh`'s `setups` finds no Nix, cache, devenv, setup action, proto or moon in the tree's workflow, and names each in a copy with `cachix/install-nix-action`, `moonrepo/setup-toolchain` or `proto install moon` added (design, Decisions 3 and 4; Task notes 1.3): verify `tests/suite t-release` ends with "0 failed".

## 2. The prose follows

- [ ] 2.1 README's paragraph on how timber versions crew says that the workflow's one job is the action's one step and that the commit-msg hook holds commits to Conventional Commits, and `devenv.nix`'s comment on the hook's script names git-cliff alone (design, Decision 5; Task notes 2.1): verify `devenv shell -- release-preview` exits 0.

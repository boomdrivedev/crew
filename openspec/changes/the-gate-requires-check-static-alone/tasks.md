# Tasks

Submit nothing, and never run `wt submit --help`.

## 1. The gate requires check-static alone

- [x] 1.1 `nix/moon.yml` tags `format`, `lint` and `typecheck` `check-static` beside `check-full`, and `test` keeps `check-full` alone (design Decisions 1 and 2). Verify `tests/suite contract` ends with "0 failed".
- [x] 1.2 `.config/sluice.toml` requires `"#check-static"` alone of `bolt/*`, `main` and `teamless/deneb`, nothing else moving (design Decision 3). Verify `tests/suite t-sluice contract` ends with "0 failed".
- [x] 1.3 `tests/t-sluice.sh` reads every branch's required checks, and `tests/contract/test_toolchain.py` pins the `check-static` tasks and the policy's requirement (merge-gate "crew's policy", "The static checks are the flake's format, lint and typecheck"). Verify `tests/suite t-sluice contract` ends with "0 failed".
- [x] 1.4 CLAUDE.md, README and the comments of `tests/suite`, `tests/moon-tasks` and `.moon/workspace.yml` say that sluice runs no test, and that the tests stay for agents and people to run by hand. Verify `tests/suite t-docs` ends with "0 failed".
- [x] 1.5 The tests the change affects pass. Verify `tests/suite --affected` ends with "0 failed".

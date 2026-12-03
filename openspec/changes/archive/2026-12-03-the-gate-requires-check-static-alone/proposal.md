# The gate requires check-static alone

## Why

The user's word on 2026-12-03, through afterthought-design and boomdrive-design's ruling: no test runs in any gate of any Boomdrive kit. Each kit tags exactly its format, lint and typecheck tasks with the moon tag `check-static`, the same name in every kit, and every branch policy in its `.config/sluice.toml` requires `"#check-static"` alone, for the projects a candidate affects. No test task, no cargo, nix or site build, and no `check-fast`, `check-tools`, `check-e2e` or `check-full` is in any gate. A flake evaluation stays only where it builds nothing. The tasks themselves stay, for agents and people to run by hand.

crew's policy requires `"#check-full"` of `main`, `bolt/*` and `teamless/deneb`, which runs every test of crew's on every submission.

## What Changes

- **The project `nix`'s `format`, `lint` and `typecheck` carry the tag `check-static`** beside `check-full` (`nix/moon.yml`). They are crew's only format, lint and typecheck tasks. `typecheck` evaluates the flake offline and read-only against a dummy store and builds nothing (`nix/check.sh`), so it stays in the gate. `test` keeps `check-full` alone.
- **Every branch of `.config/sluice.toml`, `bolt/*`, `main` and `teamless/deneb`, requires `"#check-static"` alone.** The executor, the signer, the trust, `flaky` and the timeout stay as they are.
- **The tests stay moon tasks tagged `check-full`.** `tests/suite` still runs them all, by name or by `--affected`, and an agent still runs `--affected` once before its merge. Only what sluice requires changes.
- `tests/t-sluice.sh` reads every branch's required checks. A contract case in `tests/contract/test_toolchain.py` pins the three `check-static` tasks and the policy's requirement.
- CLAUDE.md, README and the comments in `tests/suite`, `tests/moon-tasks` and `.moon/workspace.yml` say that sluice runs no test.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `merge-gate`: crew's own policy gates every branch on its static checks alone.
- `test-suite`: sluice runs none of the suite, and the flake's `format`, `lint` and `typecheck` are tagged `check-static`.

## Impact

- `.config/sluice.toml`, `nix/moon.yml`.
- `tests/t-sluice.sh`, `tests/contract/test_toolchain.py`.
- `CLAUDE.md`, `README.md`, `tests/suite`, `tests/moon-tasks` and `.moon/workspace.yml`: words only.
- The rules `tests.5` ("each tagged `check-full`, which crew's policy requires") and `tests.12` ("every merge gate runs all three tiers") no longer hold as written. Their pages are the design agent's alone (`docs.7`, record 0066), so this change leaves them for the design agent to amend from main's log.

# crew's plugin is a project with its own checks

## Why

crew's Python plugin, the 18 modules under `plugin/lib/` and the four hooks written in Python, is no moon project. sluice requires `#check-static` alone of every branch, and the only tasks tagged so are the project `nix`'s, whose inputs name one module of the plugin, `plugin/lib/crew.py`. So a change to any other module affects no required check: sluice lands it with nothing run, and its landing carries no `Sluice-Tested` trailer. timber's publish takes only a landing with that trailer (`.github/workflows/release.yml`). The landing of the amendment fix on 2026-12-14, `92d58eda`, changed `plugin/lib/runner.py` and `plugin/lib/plan.py`, ran no check ("no required check reads its changes"), and crew's release skipped it.

## What Changes

- `plugin/` is a moon project, `plugin`, listed in `.moon/workspace.yml` with its own `plugin/moon.yml`. Its tasks `format`, `lint` and `typecheck` are each tagged `check-full` and `check-static`, and their inputs are the plugin's Python files, so sluice runs them on every change to that Python and its landing carries the trailer timber's publish takes.
- `format` and `lint` run ruff, by `plugin/ruff.toml`; `typecheck` runs mypy at its default strictness, by `plugin/mypy.ini`. crew's devenv shell carries both, from its own nixpkgs.
- The plugin's Python passes them: the second `dashed` in `plan.py`, which no caller named and which replaced the first for the whole module, goes, so a capture's name is dashed again; three unused imports and seven f-strings with no placeholder go; thirteen module-level containers carry their type; and ruff's format lays out every file.
- The contract tier holds the shell's ruff and mypy and the project's three tasks, and the tasks tagged `check-static` are the projects `nix`'s and `plugin`'s format, lint and typecheck.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `merge-gate`: the static checks every branch requires are the flake's and the plugin's format, lint and typecheck.
- `test-suite`: the plugin's checks are the moon project `plugin`, run by the ruff and mypy crew's shell carries.

## Impact

- New: `plugin/moon.yml`, `plugin/ruff.toml`, `plugin/mypy.ini`.
- `.moon/workspace.yml`, `devenv.nix` (ruff and mypy), `tests/moon-tasks` and `tests/moon.yml` (the contract tier reads `plugin/moon.yml`).
- `plugin/lib/*.py` and the hooks `cards`, `questions`, `session-start` and `stop`: the lint's and type check's findings, and ruff's format.
- `tests/py/test_signals.py`, `tests/contract/test_toolchain.py`.
- Unchanged: `.config/sluice.toml`, which still requires `#check-static` alone; `docs/architecture/` (`docs.7`); `board.agent_views` and crew's mod (`code.8`), since nothing crew models changes.

# Tasks

Each check is a moon task run through `tests/suite`: `logic` and `contract` are the `tests` project's tiers, `t-specs` its end-to-end test of the specs, and `plugin:format`, `plugin:lint` and `plugin:typecheck` the project `plugin`'s checks. Submit nothing: Flume submits the place once its last stage delivers.

## 1. The plugin's Python is checked at every merge

- [x] 1.1 A capture's name is dashed by the one `dashed`, the second definition that replaced it gone (design Decision 3; Task notes 1.1). Verify `tests/suite logic` ends with "0 failed".
- [x] 1.2 The plugin's Python passes ruff's lint and mypy's type check by the settings beside it, run by the ruff and mypy crew's shell carries (design Decisions 2 and 3; Task notes 1.2). Verify `tests/suite plugin:lint plugin:typecheck` ends with "0 failed".
- [x] 1.3 The moon project `plugin` gives `format`, `lint` and `typecheck`, each tagged `check-full` and `check-static`, and they are the tasks tagged `check-static` beside the flake's (design Decision 1; Task notes 1.3). Verify `tests/suite contract` ends with "0 failed".
- [x] 1.4 The plugin's Python is laid out by ruff's format, in a commit of its own that `.git-blame-ignore-revs` names (design Decision 4; Task notes 1.4). Verify `tests/suite plugin:format logic` ends with "0 failed".
- [x] 1.5 The merge-gate and test-suite specs, with this change's deltas applied by its archive, hold to `openspec validate --specs --strict` (Task notes 1.5). Verify `tests/suite t-specs` ends with "0 failed".

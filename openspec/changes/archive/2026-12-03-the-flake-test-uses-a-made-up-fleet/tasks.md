# Tasks

Submit nothing, and never run `wt submit --help`.

## 1. The flake test uses a made-up fleet

- [x] 1.1 `nix/tests/settings.nix` is the made-up fleet, `nix/tests/files/deneb.json` is gone, `fleet.json` and `runner.json` hold the made-up fleet's files, and `file.nix`, `darwin.nix`, `nixos.nix` and `lib.nix` read them (design, Decisions 1 to 3). Verify `devenv shell -- moon run nix:format nix:lint nix:typecheck nix:test` prints "nix: test: every case holds".
- [x] 1.2 `tests/py/test_module_file.py` and `tests/py/test_drive_set.py` load `fleet.json` and `runner.json` (design, Decision 1). Verify `tests/suite logic` ends with "0 failed".
- [x] 1.3 README, `docs/architecture/flake.md` and record 0058 name `fleet.json`, and nothing outside `openspec/changes/archive/` names `deneb.json` (design, Decisions 4 and 5). Verify `tests/suite t-docs` ends with "0 failed".
- [x] 1.4 The tests the change affects pass. Verify `tests/suite --affected` ends with "0 failed".

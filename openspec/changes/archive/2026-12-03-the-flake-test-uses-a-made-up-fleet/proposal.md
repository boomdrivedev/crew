# The flake test uses a made-up fleet

## Why

crew's public main holds `nix/tests/files/deneb.json`, deneb's teams file as read on 2026-11-07. It names six WilldanGroup repositories, the host chuck-herdr-alpha and the user's home folders, and has been public since 9 November. `nix/tests/files/runner.json` holds the same drives with the runner's folders under the user's home. afterthought-design's punch list, item 1, decided it: the file comes off main, and the repository's history stays as it is.

## What Changes

- `nix/tests/files/deneb.json` is removed. The flake test's settings (`nix/tests/settings.nix`) are a made-up fleet with the same shape: two invented hosts, `host-a` (darwin) and `host-b` (nixos); four invented drives, `alder`, `birch`, `cedar` and `dogwood`, with invented repositories and accounts; and home folders under the invented user `alice`. `nix/tests/files/fleet.json` holds its file and `runner.json` its kept repositories, byte for byte.
- `nix/tests/file.nix`, `darwin.nix`, `nixos.nix` and `lib.nix` read the made-up fleet. The NixOS system is `host-b`. The module's example for `services.crew.host` is `host-a`.
- `tests/py/test_module_file.py` and `tests/py/test_drive_set.py` load the new files.
- The crew-flake and drive-setup scenarios that named deneb's drives, hosts, repositories and file name the made-up fleet's.
- README, `docs/architecture/flake.md` (`flake.2`'s source) and record 0058 (point 7) name `fleet.json` and no longer name `deneb.json`.
- No history is rewritten.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-flake`: the scenarios hold the module to a made-up fleet's file, not deneb's.
- `drive-setup`: the pinned files `crew drive set` writes again byte for byte are the made-up fleet's.

## Impact

- `nix/tests/`, `nix/modules/options.nix` (an example only), `tests/py/test_module_file.py`, `tests/py/test_drive_set.py`.
- `README.md`, `docs/architecture/flake.md`, `docs/adr/0058-*.md`: words only.
- Nothing crew reads or writes changes: the module, `crew.load` and `crew drive set` are unchanged.

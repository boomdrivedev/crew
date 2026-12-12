## Why

crew's module declares crew's Flume source on every host where it is on (`nix/modules/runner/sources.nix`), but crew keeps the roles file and kinds folder that source names only where it keeps a main level. On swancloud's mac-studio, a runner host where crew keeps no main level and runs no follower, Flume 0.51.1's status faults the source `cannot_read` and `roles_cannot_read`, and the runner cannot launch a bolt's base place of `crew/bolt@1`, which Flume refuses where the host has not locked that kind (crew v0.73.11, afterthought-design, 2026-12-11). `teams.25` and record 0057, as amended 2026-12-11, now ask for both on every host crew's module runs on.

## What Changes

- crew keeps its roles file, `~/.local/state/crew/flume/roles.toml`, on every host where it keeps it at all, with no entry on a host that is no drive's machine, making it where none is.
- crew keeps its kinds folder, `~/.local/share/flume/kinds/crew`, with each of its kind packages, `bolt@1/kind.toml` today, wherever it keeps the roles file, with or without an entry.
- A new hidden command, `crew _source`, keeps the roles file and the kinds folder on this host from its teams file. It runs no `flume` command and locks no kind, and a teams file crew refuses leaves both as they are, named.
- `services.crew`'s activation runs `crew _source` of `services.crew.package` as the user who runs crew, after it links the teams file. So every host the module runs on keeps the source at each activation, with or without a follower or a main level. A failure stops nothing else of the system's activation.
- The follower and each main-level start still keep the file and the folder, as they do now.
- README, `plugin/skills/crew/SKILL.md` and `plugin/bin/crew`'s usage name `crew _source`, and README's account of crew as Flume's source says the folder holds crew's kind packages on every host.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `flume-source`: a host with no main level keeps the roles file with no entry, making it where none is, and the kinds folder with crew's packages; `crew _source` keeps both on this host from the teams file.
- `crew-flake`: `services.crew`'s activation runs `crew _source` after its link, and the module's "no other tool's file" requirement names that step as the only other thing its activation runs.

## Impact

- `plugin/lib/source.py` (`keep`), `plugin/lib/crew.py` (`keep_roles`, `main`, the usage docstring), `plugin/bin/crew` (the dispatch and usage header).
- `nix/modules/darwin.nix` and `nix/modules/nixos.nix` (the activation line), with their cases in `nix/tests/darwin.nix` and `nix/tests/nixos.nix`.
- `tests/py/test_source.py`, `tests/t-flume-source.sh`, `tests/py/test_help.py`, `tests/t-help.sh`.
- README, `plugin/skills/crew/SKILL.md`.
- Hosts: once a host's crew pin reaches this release and its system is activated, Flume's status reads crew's source there, and the host can lock `crew/bolt@1` from the kinds folder. Locking it stays the host's.

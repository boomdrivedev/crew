# Verify: crews-flume-source-reads-on-every-host-its-module-runs-on

Read on `change/crews-flume-source-reads-on-every-host-its-module-runs-on` at 1b26ebf5, cut from
`bolt/crew-sets-flume-up-on-every-machine` at 7396d701, on 2026-12-11.

**Outcome: archived.** crew's static checks pass, OpenSpec validates the change with every task done, and the work
meets every requirement and scenario of its specs.

## The whole checks

crew's checks are the three tasks tagged `check-static` that sluice requires of every branch (`.config/sluice.toml`,
`nix/moon.yml`), run once, afresh, through crew's devenv shell:
`devenv shell -- moon run nix:format nix:lint nix:typecheck --force`.

| Task | Outcome |
|---|---|
| `nix:format` | passed |
| `nix:lint` | passed |
| `nix:typecheck` | passed: "every case holds" |

moon: "Tasks: 3 completed", exit 0.

## The change's proof

Run once each, as the change's tasks name them.

| Proof | Outcome |
|---|---|
| `tests/suite logic t-flume-source t-help t-docs` | 4 passed (4 replayed), 0 failed |
| `devenv shell -- moon run nix:test --force` | "every case holds" |

## OpenSpec

- `openspec instructions apply --change crews-flume-source-reads-on-every-host-its-module-runs-on --json`: state
  `all_done`, 10 of 10 tasks complete.
- `openspec validate crews-flume-source-reads-on-every-host-its-module-runs-on --strict`: "Change
  'crews-flume-source-reads-on-every-host-its-module-runs-on' is valid".
- Each requirement's text above its first scenario is under 500 characters (243 to 386), so the archived specs hold to
  `openspec validate --specs --strict`.

## Requirements and scenarios

### flume-source

| Requirement | Scenario | Met by |
|---|---|---|
| A host with no main level declares nothing | A main level moved away | `source.keep` writes the roles file on every call (`plugin/lib/source.py`); `t-flume-source.sh`, the box's case; `test_source.py` `test_an_old_file_is_written_with_no_entry_and_the_package_kept` |
| | Read as Flume reads it with no entry | `test_a_host_that_is_no_drives_machine_makes_the_file_with_no_entry_and_the_folder`, `test_a_host_that_is_no_drives_machine_declares_nothing`: the file parses as `{}` |
| crew's kinds folder holds its bolt kind | The package beside the file | `t-flume-source.sh` on mac-studio; `test_written_once_with_an_entry_and_nothing_else_in_the_folder` |
| | A main level started | `t-flume-source.sh`, `crew main up wldn` on the box |
| | A host with no main level | `source.keep` makes the folder on every call; `test_a_host_that_is_no_drives_machine_makes_the_file_with_no_entry_and_the_folder` checks the folder holds `bolt@1/kind.toml` alone; `t-flume-source.sh`, the box's case |
| crew _source keeps crew's source on this host | A host with no main level and no source yet | `crew.py` `source_cmd`, dispatched by `plugin/bin/crew` before any forward (`exec python3 crew.py _source`); `t-flume-source.sh`, `crew _source` on the box: both files named, no `flume` call, teams file unchanged |
| | A main level's host | `test_a_main_levels_host_keeps_its_drives_entries` |
| | Nothing moved | `t-flume-source.sh` and `test_names_each_file_it_wrote_and_nothing_when_nothing_moved`: no output, exit 0 |
| crew _source fails naming what it could not read or write | A teams file at another version | `crew.main` loads the teams file before `source_cmd` runs; `test_a_teams_file_it_refuses_leaves_the_source_as_it_was_naming_the_file` |
| | A roles file it cannot write | `keep_roles` names `source.ROLES_FILE` and returns `None`, and `source_cmd` exits 1; `test_a_roles_file_it_cannot_write_is_named_and_exits_1` |

`crew _source --help` prints its usage line from `plugin/bin/crew`'s header and does nothing else (`code.11`);
`t-help.sh` lists it.

### crew-flake

| Requirement | Scenario | Met by |
|---|---|---|
| The module writes no other tool's file | Nothing else on the host | `nix/tests/darwin.nix` "Nothing else on the host" removes the link and `crew _source` and finds the system without crew; `nix/tests/nixos.nix` "Nothing else on the host on NixOS"; `nix:test` passes |
| The activation keeps crew's Flume source | On nix-darwin | `nix/modules/darwin.nix`: `sudo --user=<user> -- /usr/bin/env HOME=<home> PATH=<bash>/bin:/usr/bin:/bin <package>/bin/crew _source \|\| true`, the line after the link; `nix/tests/darwin.nix` "On nix-darwin" checks link and source in that order |
| | On NixOS | `nix/modules/nixos.nix`: inside the `id -un` guard, `PATH=<bash, hostname>:$PATH <package>/bin/crew _source \|\| true`, the line after the link; `nix/tests/nixos.nix` "On NixOS" |
| | A host's own crew | both modules run `${cfg.package}/bin/crew _source`; the "own" cases in both test files check the host's crew runs it and the flake's does not |

## Rules

- `teams.25` names two writers of the roles file, the follower and a main-level start. This change adds a third, the
  module's activation through `crew _source`; `design.md` names the departure, and leaves the amendment of `teams.25`
  and record 0057 to the design agent after the landing (`docs.7`).
- `flake.1` holds: the module writes with Nix only the teams file and runs no service; the roles file and the kinds
  folder are written by crew's own command as its user.
- `code.7`: `source.keep` stays the one act that writes; its entries and text are decided on plain facts.
- `code.11`: `crew _source` answers `--help` with its usage and acts on nothing.

`keep_roles` now returns the paths written, or `None` where it could not write. Its other callers, the follower
(`board.py`) and a main-level start (`crew.py`), ignore what it returns.

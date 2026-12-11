# Verify: crews-flume-source-reads-on-every-host-its-module-runs-on

Read on `change/crews-flume-source-reads-on-every-host-its-module-runs-on` at 25715f55, cut from
`bolt/crew-sets-flume-up-on-every-machine` at 7396d701, on 2026-12-11.

**Outcome: not archived.** crew's static checks fail: `nix:format` finds two of the change's test files not formatted.
The work meets every task, requirement and scenario of the change, and OpenSpec validates it. The change goes back to
its apply stage to format the two files.

## The whole checks

crew's checks are the three tasks tagged `check-static` that sluice requires of every branch (`.config/sluice.toml`,
`nix/moon.yml`), run once, afresh, through crew's devenv shell.

| Task | Outcome |
|---|---|
| `nix:format` | **failed**: `nixfmt` exit code 1 |
| `nix:lint` | passed |
| `nix:typecheck` | passed: "every case holds" (moon stopped it when `nix:format` failed, so it was run on its own) |

`nix:format`'s words:

```
nix:format | nix/tests/darwin.nix: not formatted
nix:format | nix/tests/nixos.nix: not formatted
task_runner::run_failed
  × Task nix:format failed to run.
  ╰─▶ Process nixfmt failed: exit code 1
```

`nixfmt` would reformat the lines the change added (81fd944c, 59af65b0), each an `t.expect` whose condition is too
long for one line:

- `nix/tests/darwin.nix`, case "On nix-darwin": `t.expect (lib.hasInfix (link + source) (activationOf base)) ...`.
- `nix/tests/darwin.nix`, the case of a host's own crew: `t.expect (lib.hasInfix (link + sourceOf ownPackage) (activationOf own)) ...`
  and `t.expect (!lib.hasInfix source (activationOf own)) ...`.
- `nix/tests/nixos.nix`, the case of a host's own crew: `t.expect (!lib.hasInfix source (activationOf own)) ...`.

The fix is to run `nixfmt` on both files (`devenv shell -- nixfmt nix/tests/darwin.nix nix/tests/nixos.nix`) and
commit the result. It changes no case's outcome.

## The change's proof

Run once each, as the change's tasks name them.

| Proof | Outcome |
|---|---|
| `tests/suite logic` | 1 passed (0 replayed), 0 failed |
| `tests/suite t-flume-source t-help t-docs` | 3 passed (3 replayed), 0 failed |
| `devenv shell -- moon run nix:test --force` | "every case holds" |

## OpenSpec

- `openspec instructions apply --change crews-flume-source-reads-on-every-host-its-module-runs-on --json`: state
  `all_done`, 9 of 9 tasks complete.
- `openspec validate crews-flume-source-reads-on-every-host-its-module-runs-on --strict`: "Change
  'crews-flume-source-reads-on-every-host-its-module-runs-on' is valid".
- Each requirement's text above its first scenario is under 500 characters (243 to 386), so the archived specs hold to
  `openspec validate --specs --strict`.

## Requirements and scenarios

### flume-source

| Requirement | Scenario | Met by |
|---|---|---|
| A host with no main level declares nothing | A main level moved away | `source.keep` writes the roles file on every call (`plugin/lib/source.py`); `t-flume-source.sh`, the box's case; `test_source.py` `test_an_old_file_is_written_with_no_entry_and_the_package_kept` |
| | Read as Flume reads it with no entry | `test_a_host_that_is_no_drives_machine_makes_the_file_with_no_entry_and_the_folder`: the file parses as `{}` |
| crew's kinds folder holds its bolt kind | The package beside the file | existing `t-flume-source.sh` case on mac-studio; `test_source.py` |
| | A main level started | `t-flume-source.sh`, `crew main up wldn` on the box |
| | A host with no main level | `source.keep` makes the folder on every call; `test_a_host_that_is_no_drives_machine_...` checks the folder holds `bolt@1/kind.toml` alone |
| crew _source keeps crew's source on this host | A host with no main level and no source yet | `crew.py` `source_cmd`, dispatched by `plugin/bin/crew` with no forward; `t-flume-source.sh`, `crew _source` on the box: both files named, no `flume` call, teams file unchanged |
| | A main level's host | `test_a_main_levels_host_keeps_its_drives_entries` |
| | Nothing moved | `t-flume-source.sh` and `test_names_each_file_it_wrote_and_nothing_when_nothing_moved`: no output, exit 0 |
| crew _source fails naming what it could not read or write | A teams file at another version | `test_a_teams_file_it_refuses_leaves_the_source_as_it_was_naming_the_file`: `crew.load` refuses before `source_cmd` runs |
| | A roles file it cannot write | `test_a_roles_file_it_cannot_write_is_named_and_exits_1` |

### crew-flake

| Requirement | Scenario | Met by |
|---|---|---|
| The module writes no other tool's file | Nothing else on the host | `nix/tests/darwin.nix` and `nix/tests/nixos.nix`, "Nothing else on the host"; `nix:test` passes |
| The activation keeps crew's Flume source | On nix-darwin | `nix/modules/darwin.nix`: `sudo --user=<user> -- /usr/bin/env HOME=<home> PATH=<bash>/bin:/usr/bin:/bin <package>/bin/crew _source \|\| true`, after the link; `nix/tests/darwin.nix` "On nix-darwin" |
| | On NixOS | `nix/modules/nixos.nix`: inside the `id -un` guard, `PATH=<bash, hostname>:$PATH <package>/bin/crew _source \|\| true`, after the link; `nix/tests/nixos.nix` |
| | A host's own crew | both modules run `${cfg.package}/bin/crew _source`; the "own" cases in both test files |

`keep_roles` now returns the paths written, or `None` where it could not write. Its other callers, the follower
(`board.py`) and a main-level start (`crew.py`), ignore what it returns, so the change of return type moves nothing
for them.

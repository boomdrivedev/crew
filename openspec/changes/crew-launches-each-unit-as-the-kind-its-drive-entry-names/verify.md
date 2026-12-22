# Verify: crew-launches-each-unit-as-the-kind-its-drive-entry-names

Verified at 09996fa2 on `change/crew-launches-each-unit-as-the-kind-its-drive-entry-names`, against `bolt/crew-launches-each-unit-as-its-drives-kind` at 4517de0d, on 2026-12-21.

**Outcome: one check fails, `plugin:format`, so the change is not archived and goes back to its apply stage. OpenSpec passes, and every requirement is met by the work.**

## The repository's checks

`sluice exec bolt/crew-launches-each-unit-as-its-drives-kind`, run once, with no command after it, exited 1: "Tasks: 11 completed, 1 failed", "failed: plugin:format".

| Task | Outcome |
|---|---|
| `plugin:format` | **failed**: "1 file would be reformatted, 21 files already formatted" |
| `plugin:lint` | passed: "All checks passed!" |
| `plugin:typecheck` | passed: "Success: no issues found" |
| `nix:format`, `nix:lint` | passed |
| `nix:typecheck`, `nix:test` | passed: "every case holds" |
| `tests:logic` | passed: "4353 passed" |
| `tests:t-release`, `tests:t-specs`, `tests:t-word` | passed: "1 passed, 0 failed" each |
| `tests:venv` | passed |

The failure, in its own words: "unformatted: File would be reformatted --> lib/runner.py:1635:12". It is the `return` of `runner.unkinded`, `none and (...) or None`, which the formatter wraps as:

```python
    return (
        none
        and (
            f"crew can't launch {', '.join(none)}: drive {label}'s entry in ~/.config/crew/teams.json names no 'unit_kind', "
            "the kind its units launch as, change or a kind's identity <source>/<name>@<version>: whatever writes that file "
            "must name it; nothing was written"
        )
        or None
    )
```

## OpenSpec

- `openspec instructions apply --change crew-launches-each-unit-as-the-kind-its-drive-entry-names --json`: 11 of 11 tasks done, 0 remaining.
- `openspec validate crew-launches-each-unit-as-the-kind-its-drive-entry-names --strict`: "Change 'crew-launches-each-unit-as-the-kind-its-drive-entry-names' is valid".
- Each MODIFIED requirement names a requirement of its spec under `openspec/specs/` by its exact header.

## The tasks' own checks outside the gate

- `tests/contract/test_recfix.py` (task 1.1): "28 passed".
- `tests/suite t-journey-cross t-briefs t-drive-set` (tasks 2.3, 5.1, 6.1): "3 passed (0 replayed), 0 failed".

## Requirements against the work

Each requirement was read against the diff from the bolt and its cases.

### bolt-teams

- **A start marks the bolt Flume's and launches its pieces in order** (modified): the end-to-end teams files name `unit_kind` `change`, and `t-journey-cross` proves the start. Met.
- **A bolt's launch, its pieces' and its land are checked before they are appended** (modified): `request_refusal` compares the kind's part before `@` with `crew/bolt`, and `test_runner.py` refuses `crew/bolt@1` on `unit/a` and on a bolt's own launch. Met.
- **A unit launches as the kind its drive's entry names** (added): `reach` takes the entry's `unit_kind` from `reach_places`, and a chore stays `chore`. `test_cross.py` holds the start and the unit added to a started bolt. Met.
- **A drive whose entry names no unit kind launches no new unit** (added): `reach_places` refuses on `unkinded` before it appends any request of the work. `test_cross.py` holds the refused start, the drop that launches its dependent anew as `change`, and the chore that launches. Met.

### drive-state

- **A launch's kind is one of crew's or a kind's identity** (added): `REQUESTS` takes the identity. `test_recfix.py` holds the identity passing, a kind with no version and one with a capital refused, and an older descriptor brought in step. Met.

### main-level

- **A drive's entry may name the kind its units launch as** (added): `fleet_of` checks the value with `UNIT_KIND`. `test_teams.py` loads `change`, `boomdrive-alpha/change@1` and none, and refuses each of the scenario's six values naming the drive, the key and the fix. The version stays 6. Met.

### crew-flake

- **The host module writes the drive into crew's teams file** (modified): `host.nix` writes `unit_kind` by `mkDefault`, each drive of the three pinned files holds `change`, and `test_module_file.py` loads each. Met.
- **The host module turns on the runner with one account for the drive** (modified): `host.nix` names `unit_kind` once, in crew's own drives, so no account holds it. `host-darwin.nix` asserts that for the account that keeps repositories. For the attached Mac's account it is read from the module, with no case of its own. Met.
- **A host's own value for a drive's key wins over the host module's** (modified): the case "The host's unit kind" gives `boomdrive-alpha/change@1` and reads it back. Met.

### drive-setup

- **Every key is a flag, with no default** (modified): `--unit-kind` is required, and `test_drive_set.py` and `t-drive-set` give it. Met.
- **The unit kind is given once, as crew's load takes it** (added): `drive_given` checks it with the load's own `UNIT_KIND`, from the flags alone. `test_drive_set.py` holds it left out, given twice, an identity written, and each value the scenario refuses. Met.

### The prose

README, the crew skill and `crew`'s usage name the key and the flag. The planner's brief points to plugin-openspec's `change-or-fix` skill and keeps no copy of its rule, which `t-briefs` holds.

## For the apply stage

Format `plugin/lib/runner.py` as `plugin:format` asks. Nothing else was found.

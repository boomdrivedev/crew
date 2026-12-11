# Verify: a-drives-checkouts-live-in-the-boomdrive-folder

Read on `change/a-drives-checkouts-live-in-the-boomdrive-folder` at `cbfe832d`, 2026-12-11. **The change does not hold: the logic tier fails, so nothing is archived.**

## The whole checks

Run once, through crew's shell, with no replay:
`devenv shell -- moon run --force nix:format nix:lint nix:typecheck nix:test tests:logic`.
The first three are `#check-static`, which sluice requires of every branch; `nix:test` and `tests:logic` are the change's proof as its tasks name them.

| Task | Outcome |
|---|---|
| `nix:format` | passed |
| `nix:lint` | passed |
| `nix:typecheck` | passed |
| `nix:test` | passed: "nix: test: every case holds" |
| `tests:logic` | **failed: 4 failed, 4203 passed** |

The four failures are all in `tests/py/test_cloud_drives.py`:

- `test_a_cloud_drive_loads_with_its_registered_repositories`: `'/Users/alice/Boomdrive/elm' != '/Users/alice/Code/elm'` (line 187).
- `test_the_main_levels_checkout` (line 282).
- `test_a_kit_of_the_cloud_drive`: `{'main': '/Users/alice/Boomdrive/elm/alice/app'} != {'main': '/Users/alice/Code/elm/alice/app'}` (line 291).
- `test_an_entry_of_repositories_wins`: `'/Users/alice/Boomdrive/elm/alice/app' != '/Users/alice/Code/elm/alice/app'` (line 306).

The cause: this file loads the pinned `nix/tests/files/developer-cloud.json`, which the change moved to `/Users/alice/Boomdrive/elm`, but its constant `VIEWS` (line 150) still says `/Users/alice/Code/elm`. The change's Impact lists `tests/py/test_module_file.py` as the one Python file that loads the pinned files; `test_cloud_drives.py` loads `developer-cloud.json` too and was not changed. Task 1.3 was verified on `test_module_file.py` alone, so this was not seen.

## OpenSpec

- `openspec instructions apply --change a-drives-checkouts-live-in-the-boomdrive-folder --json`: state `all_done`, 5 of 5 tasks complete.
- `openspec validate a-drives-checkouts-live-in-the-boomdrive-folder --strict`: "Change 'a-drives-checkouts-live-in-the-boomdrive-folder' is valid".

## The specs against the work

`crew-flake`

- *The host module keeps the drive's checkouts in the Boomdrive folder.* `nix/modules/host.nix` sets `repository_root` to `mkDefault "${home}/Boomdrive/${drive}"`. *On a Mac*: `nix/tests/host-darwin.nix`'s case of the requirement's name pins the root, the folder, the console and `alice/notes`'s checkout under `/Users/alice/Boomdrive/elm`; it passes. *On NixOS*: `nix/tests/host-nixos.nix` pins `/home/alice/Boomdrive/elm`; it passes.
- *The host module writes the drive into crew's teams file.* *A made-up developer's Mac*: `developer.json` names `/Users/alice/Boomdrive/elm` and the byte-for-byte case passes in `nix:test`. *crew reads the file the host module writes*: `tests/py/test_module_file.py` passes.
- *An attached Mac's host module names its cloud drive to the runner and to crew.* *A made-up developer's attached Mac*: `developer-cloud.json` gives `views` `/Users/alice/Boomdrive/elm` and the byte-for-byte case passes. *crew reads the file the attached Mac's module writes*: **not met as proved.** crew loads the file with the checkout `/Users/alice/Boomdrive/elm/alice/notes`, as the scenario says, but the logic tier's cases of this load in `tests/py/test_cloud_drives.py` still expect `/Users/alice/Code/elm` and fail.

`host-setup`

- *Setup tells the person where the drive's code is.* Step 12 of `plugin/skills/setting-up-crew/SKILL.md` reads `services.boomdrive.settings.repository_root` from the flake the switch used, with `nix eval --raw`, writes the home as `~`, and ends with one line naming that folder, each repository at `<owner>/<name>`, kept current by the runner, the person's own work in their own clones; where the evaluation fails, it names no folder. *A Mac set up from the template* and *A flake that gives its own repository root* are both met by the read of the flake's own evaluation. `nix:test`'s case "The package holds the skill" passes.

README's host-module paragraph and the template's `drive` comment name `~/Boomdrive/<drive>`.

`nix/tests/file.nix` still names `/Users/alice/Code/elm`. That is crew's own module given `views` explicitly, not the host module's default, so it is not in this change's scope; its cases pass.

## What the apply stage must do

Update `VIEWS` in `tests/py/test_cloud_drives.py` (line 150) to `/Users/alice/Boomdrive/elm`, and add that file to the change's Impact and to task 1.3's verification. Then `devenv shell -- moon run tests:logic` must report 0 failed.

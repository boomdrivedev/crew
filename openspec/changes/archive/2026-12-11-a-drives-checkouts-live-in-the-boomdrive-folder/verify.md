# Verify: a-drives-checkouts-live-in-the-boomdrive-folder

Read on `change/a-drives-checkouts-live-in-the-boomdrive-folder` at `7eed0dff`, 2026-12-11. **The whole checks pass, every task is done, the change is valid and the work meets every requirement and scenario of its specs. The branch holds the bolt's head, so the change is archived.**

## The bolt's head

`bolt/the-mac-setup-says-each-step-plainly` is at `0127c92b` on origin (`chore(land): #45 change/the-setup-runs-sluices-signing-switch-or-hands-it-plainly`), read by a fetch before the archive. `git merge-base --is-ancestor origin/bolt/the-mac-setup-says-each-step-plainly HEAD` exits 0: the branch took it at `916992c4`. So the archive adds "Setup tells the person where the drive's code is" to the host-setup spec after #45's four requirements, the last "The template's system takes sluice's signing key", and a merge of the archive into the bolt's head has nothing of the bolt's to meet (sluice #44).

## The whole checks

Run once, through crew's shell, with no replay:
`devenv shell -- moon run --force nix:format nix:lint nix:typecheck nix:test tests:logic`.
Sluice requires the first three, `#check-static`, of every branch. `nix:test` and `tests:logic` are the change's proof, as its tasks name them.

| Task | Outcome |
|---|---|
| `nix:format` | passed |
| `nix:lint` | passed |
| `nix:typecheck` | passed: "nix: typecheck: every case holds" |
| `nix:test` | passed: "nix: test: every case holds" |
| `tests:logic` | passed: "4207 passed in 126.25s (0:02:06)" |

moon: "Tasks: 6 completed", exit 0.

## OpenSpec

- `openspec instructions apply --change a-drives-checkouts-live-in-the-boomdrive-folder --json`: state `all_done`, 6 of 6 tasks done.
- `openspec validate a-drives-checkouts-live-in-the-boomdrive-folder --strict`: "Change 'a-drives-checkouts-live-in-the-boomdrive-folder' is valid".

## The specs against the work

`crew-flake`

- *The host module keeps the drive's checkouts in the Boomdrive folder.* `nix/modules/host.nix` sets `repository_root` to `lib.mkDefault "${home}/Boomdrive/${drive}"`.
  - *On a Mac*: the case of the requirement's name in `nix/tests/host-darwin.nix` checks the root, the drive's folder, the console and `alice/notes`'s checkout under `/Users/alice/Boomdrive/elm`. It passes in `nix:test`.
  - *On NixOS*: `nix/tests/host-nixos.nix` checks the root, folder, console and each kept checkout under `/home/alice/Boomdrive/elm`. It passes.
- *The host module writes the drive into crew's teams file.*
  - *A made-up developer's Mac*: `nix/tests/files/developer.json` names `/Users/alice/Boomdrive/elm` as the folder, as the console and as the base of each checkout, and no `/Users/alice/Code/elm` path. The byte-for-byte case passes in `nix:test`.
  - *crew reads the file the host module writes*: `tests/py/test_module_file.py::test_crew_reads_the_file_the_host_module_writes` passes.
- *An attached Mac's host module names its cloud drive to the runner and to crew.*
  - *A made-up developer's attached Mac*: `nix/tests/files/developer-cloud.json` gives `views` `/Users/alice/Boomdrive/elm`. The byte-for-byte case passes.
  - *crew reads the file the attached Mac's module writes*: `tests/py/test_module_file.py::test_crew_reads_the_file_the_attached_macs_module_writes` checks the checkout `/Users/alice/Boomdrive/elm/alice/notes`. It passes. `tests/py/test_cloud_drives.py` loads the same pinned file, with `VIEWS` `/Users/alice/Boomdrive/elm`, and its cases pass.

`host-setup`

- *Setup tells the person where the drive's code is.* Step 12 of `plugin/skills/setting-up-crew/SKILL.md` reads `services.boomdrive.settings.repository_root` with `nix eval --raw` from the flake the switch used; on a Mac with its own flake, that flake's folder. It writes the person's home as `~`. The skill ends with one line that names that folder, each repository at `<owner>/<name>` under it, kept current by the runner for the person to read, and the person's own work in their own clones. Where the evaluation fails, it names what it could not read, in Nix's words, and gives no folder.
  - *A Mac set up from the template* and *A flake that gives its own repository root*: both are met, because the line takes the folder from the flake's own evaluation. As the design says (Decision 5), no check reads the skill. `nix:test`'s case "The package holds the skill" passes.

The commit that changes the module, `cfd3174f`, carries the `Host-move:` footer of Decision 4; the runner takes a root beginning `~/` (`nix/modules/runner/view-dir.nix`), so the footer's `"~/Code/<drive>"` is one a host can set. README's host-module paragraph and the template's `drive` comment name `~/Boomdrive/<drive>`.

## Not in scope

These still name `/Users/alice/Code/elm`. Each is a value given as input, not the host module's default, so the change leaves them as they are (design, Decision 5):

- `nix/tests/file.nix`, which gives crew's own module `views` explicitly.
- `openspec/specs/cloud-drives/spec.md`.
- The crew-flake requirement "A drive may name its cloud drive and the runner's folders".
- The case in `tests/py/test_cloud_drives.py` that refuses a relative `Code/elm`.

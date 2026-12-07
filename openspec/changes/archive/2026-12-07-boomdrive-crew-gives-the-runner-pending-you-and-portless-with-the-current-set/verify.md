# Verify: boomdrive-crew-gives-the-runner-pending-you-and-portless-with-the-current-set

Verified on `change/boomdrive-crew-gives-the-runner-pending-you-and-portless-with-the-current-set` at `c18ae3b2`, 2026-12-07.

**Verdict: archived.** Crew's checks pass, OpenSpec's checks pass, and the work meets every requirement and scenario of the four deltas.

## Crew's checks

Run once, as `tests/suite nix:format nix:lint nix:typecheck nix:test logic contract t-docs`, from the worktree's root:

| Task | Outcome |
|---|---|
| `nix:format` | ok |
| `nix:lint` | ok (replayed) |
| `nix:typecheck` | ok |
| `nix:test` | ok |
| `tests:logic` | ok (replayed) |
| `tests:contract` (holds `tests/contract/test_release.py`) | ok (replayed) |
| `tests:t-docs` | ok (replayed) |

Summary line: `7 passed (4 replayed), 0 failed`. A replayed task is one whose inputs are identical to a run that passed on this host (`tests.9`).

What I ran:

- the gate's `check-static` tasks: `nix:format`, `nix:lint` and `nix:typecheck`
- the flake's `nix:test`
- the logic tier
- the contract tier
- `t-docs`, the one end-to-end test the tasks name

The tasks file's follow-up asks for `tests/suite --affected`. CLAUDE.md forbids running it by hand (the user's word of 2026-12-03), so I left it out.

## OpenSpec

- `openspec instructions apply --change boomdrive-crew-gives-the-runner-pending-you-and-portless-with-the-current-set --json`: state `all_done`, 22 of 22 tasks ticked.
- `openspec validate boomdrive-crew-gives-the-runner-pending-you-and-portless-with-the-current-set --strict`: "Change 'boomdrive-crew-gives-the-runner-pending-you-and-portless-with-the-current-set' is valid".

Every tick holds. Task 4.9 removes `evaluated` from `nix/tests/runner-file.nix` and `lib` from `nix/tests/runner-launcher.nix`, and `nix:lint` passes, so the statix and deadnix claims of tasks 3.1 and 4.3 to 4.6 hold too.

## Requirements and scenarios

Each scenario of the four deltas has a case, and every case passed in the run above.

- **crew-flake**:
  - "A developer's Mac" and "A developer's NixOS machine" are in `nix/tests/host-darwin.nix` and `host-nixos.nix`.
  - "Imported twice" is "The host module imported twice".
  - "Boomdrive's release" is in `nix/tests/inputs.nix`.
  - "One crew" is "One crew on nix-darwin" and "One crew on NixOS".
  - "The runner's account" is its own case.
  - "Crew's companions" is a case on each platform and covers Flume and sluice.
  - The follower's two scenarios are "crew's follower on nix-darwin" and "crew's follower on NixOS".
  - "The set's user" and "The host's own user" are in `runner-nixos.nix`.
- **crew-release**: "Two steps", "No step", "A chore with a step", "The flake's Boomdrive" and "No Boomdrive in the lock" are in `tests/contract/test_release.py`. `devenv shell -- release-preview` prints both `Host-move` footers of `0f957df3` under `### Moving a host`, and `v0.50.3` under `### Boomdrive` (task 6.1).
- **host-runner**:
  - The options, the package, the agent and the signing are in `runner-darwin.nix`.
  - The unit is in `runner-nixos.nix`.
  - The keep and link steps are in `nix/tests/host-activate.sh`: "Not running", "A new file", "Nothing changed", "Another user's activation", "An empty home", "A person's own file", "A file moved aside before" and "A link to another file".
  - The file byte for byte, "No inboxes" and the refusals are in `runner-file.nix`.
  - The streams are in `runner-drives.nix`.
  - The crew table is in `runner-file.nix`.
  - Crew's drives are in `runner-crew-drives.nix`.
  - The folders and kept repositories are in `runner-folders.nix`.
  - Crew's source is in `runner-sources.nix`.
  - The launcher is in `runner-launcher.nix`.
  - "Imported with the switch off" is in `runner-darwin.nix`.
- **host-companions**:
  - The switches, the versions, the sign-in, the folder on each platform, the stop check, the herdr plugins and the marketplace's installs are in `nix/tests/companions.nix`.
  - portless's switch is in `nix/tests/portless.nix`.
  - The folder's steps, the wake mod's four scenarios, the move off `@boomdrive` and Pending You's server are in `nix/tests/host-activate.sh`.

## Rules

- The change touches nothing under `docs/architecture/` or `docs/adr/` (`docs.7`).
- It changes nothing crew models (`code.8`).
- Every commit since the proposal is a Conventional Commit (`code.6`).

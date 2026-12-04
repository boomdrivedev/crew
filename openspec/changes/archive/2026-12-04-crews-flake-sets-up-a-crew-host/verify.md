# Verify: crews-flake-sets-up-a-crew-host

Verified on `change/crews-flake-sets-up-a-crew-host` at `d73f27a4`, cut from `bolt/a-developer-runs-crew-on-their-own-mac` (at origin/main `9e5390e9`), on 2026-12-04.

**Outcome: the work holds.** The whole checks pass, every task is done, the change validates strictly, and every requirement and scenario of its spec has a case that checks it.

## The whole checks

`tests/suite --affected`, run once, as CLAUDE.md names it for a change that is done:

```
ok    contract
ok    logic
ok    nix:format
ok    nix:lint
ok    nix:test   (replayed)
ok    nix:typecheck
ok    t-word
7 passed (1 replayed), 0 failed
```

The run includes `nix:format`, `nix:lint` and `nix:typecheck`, the `check-static` tasks that sluice requires. `nix:test` was replayed from a pass on an identical tree. No other end-to-end test takes an input that the change touches.

## OpenSpec

- `devenv shell -- openspec instructions apply --change crews-flake-sets-up-a-crew-host --json`: `state` `all_done`, all 11 tasks done.
- `devenv shell -- openspec validate crews-flake-sets-up-a-crew-host --strict`: `Change 'crews-flake-sets-up-a-crew-host' is valid`.
- Task 3.8 names `tests/run t-docs` as its own check. The suite did not run that test, because none of its inputs changed. A run of it on its own: `1 passed, 0 failed`. t-docs reads no Markdown. The README's flake section was read and names Boomdrive's input, the host module, its settings, what it turns on and installs, the drive's keys it writes, its two jobs and its cases.

## Requirements and scenarios

| Requirement | Scenario | Where it is held |
|---|---|---|
| The flake gives a crew host's module for nix-darwin and NixOS | A developer's Mac | `nix/tests/host-darwin.nix` "A developer's Mac"; `typecheck.nix` "The nix-darwin host module" |
| | A developer's NixOS machine | `host-nixos.nix` "A developer's NixOS machine"; `typecheck.nix` "The NixOS host module" |
| | Imported twice | `host-darwin.nix` "The host module imported twice" (one declaration of `enable`) |
| The set's crew is the flake's own crew | One crew | "One crew on nix-darwin" and "One crew on NixOS": `services.crew.package`, Boomdrive's crew and the profile's only crew are the same derivation. `flake.nix` has `boomdrive.inputs.crew.follows = ""` at `v0.42.3` |
| The host module's settings are the host's choices, with no default | No state repository; No link host | "Each setting left out": the system does not evaluate, and the option is undefined (Nix's error for this names the option) |
| | No repository; A repository with no owner; An account left out | "A setting of another form" |
| The host module turns nothing on while it is off | Imported and off | "Imported and off" |
| The host module turns on the runner with one account for the drive | The runner's account | "The runner's account" |
| | Crew's companions | "Crew's companions on nix-darwin" and "Crew's companions on NixOS" (Pending You, portless, Flume, sluice) |
| The host module installs recutils and crit | The profile | "The profile on nix-darwin" and "The profile on NixOS" |
| The host module writes the drive into crew's teams file | A made-up developer's Mac | "A made-up developer's Mac": the file is byte for byte `nix/tests/files/developer.json`, linked by the activation |
| | crew reads the file the host module writes | `tests/py/test_module_file.py::test_crew_reads_the_file_the_host_module_writes` (logic tier) |
| A host's own value for a drive's key wins over the host module's | The host's batch setting | "The host's batch setting" |
| | The host's repository root | "The host's repository root" |
| Roles in one herdr session run under one account | Two accounts in one session | "Two accounts in one session" (the failure names both roles with `alice-review` and the session option) |
| | Two accounts in two sessions | "Two accounts in two sessions" (revive is given `elm` and `elm-review`) |
| crew's follower runs as the user's service | On nix-darwin | "crew's follower on nix-darwin" |
| | On NixOS | "crew's follower on NixOS" |
| crew's agents are brought back once after a restart | On nix-darwin | "crew's revive on nix-darwin" |
| | On NixOS | "crew's revive on NixOS" (oneshot, no timer) |
| Revive waits for each session's layout, within a bound | Every session restored; A session never restored; A crew without revive | `nix/tests/revive.sh`, which `nix/check.sh test` runs |

## Notes

- The design names two departures and amends no rule. First, `flake.1` says the module runs no service, and the host module is a third output that runs two jobs; `docs.7` leaves `flake.1`'s wording for the design agent to amend after the landing. Second, `code.5` lists what the teams file holds, and the file now has the added key `link_host`, which crew does not read yet. The change does not touch `docs/architecture/` or `docs/adr/`, as its proposal says.
- The proposal's Impact says that `devenv.nix` gives Boomdrive's inputs in `CREW_FLAKE_INPUTS`. `devenv.nix` is unchanged: `nix/inputs.nix` gives the path of every node in the lock, so Boomdrive's inputs are already in `CREW_FLAKE_INPUTS`. No task asks for a change to it.

# A crew host's crit is the one crew's reviews are tested against

## Why

Batch 63's reviewer read that `crew-names-no-host` was built and tested against crit 0.23.3, while the host module of `crews-flake-sets-up-a-crew-host`, in the same bolt, installs crit 0.23.2, from the numtide/llm-agents.nix that Boomdrive's lock holds. Nothing shows that crit 0.23.2 prints the same start and finish lines or reviews a range the same way, so on a new Mac a card's reading could fail to open until crit is updated. A crew host's module installs the crit that crew's reviews are built and tested against.

## What Changes

- crew's flake takes crit from crit's own flake at its release tag `v0.23.3`, its nixpkgs following Boomdrive's, and the host module installs that crit in place of the llm-agents one.
- `nix:test`'s profile cases on both platforms hold the profile's crit to the version `tests/stubs/crit` says it behaves as, so the flake's crit and the stub move together.
- README's host module section names where crit comes from.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-flake`: the host module's crit is the version crew's reviews are built and tested against, the one `tests/stubs/crit` behaves as.

## Impact

- `flake.nix`, `flake.lock`: the input `crit`, at `github:tomasz-tomczyk/crit/v0.23.3`, its `nixpkgs` following `boomdrive/nixpkgs`; `crit` for a system read from it.
- `nix/modules/host.nix`: its comment on crit.
- `nix/tests/lib.nix`, `nix/tests/host-darwin.nix`, `nix/tests/host-nixos.nix`, `nix/moon.yml`: the tested version, the profile cases, and `tests/stubs/crit` among `nix:test`'s inputs.
- `README.md`: The host module's crit.
- Unchanged: `tests/stubs/crit`, which already behaves as crit 0.23.3; `docs/architecture/` (`docs.7`); crew's command, plugin, views and mod (`code.8`), since nothing crew models changes.

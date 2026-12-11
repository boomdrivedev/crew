# Proposal

## Why

crew opens each reading in crit (record 0071, decision 3), so it runs no Plannotator, yet crew's flake still builds Plannotator, plannotator-tui and Annotate, and its host module installs them with Plannotator's Claude Code plugin on every crew host. That breaks `code.12`: crew's word check (`tests/t-word.sh`) fails on `flake.nix`, `nix/modules/` and `nix/packages/`. It also leaves the flake giving more than Boom's accepted decision `a-host-that-runs-crew-takes-the-boomdrive-crew-flake` names: crew, recutils, the runner, crit, portless, Pending You and crew's services.

## What Changes

- **BREAKING** crew's flake gives no `plannotator`, `plannotator-tui` or `plannotator-herdr-plugin` package, and its lock takes no `llm-agents` or `herdr-annotate` input.
- **BREAKING** The host module, `boomdrive-crew`, declares no `services.boomdrive.plannotator` or `services.boomdrive.plannotator-tui` option. Its companions' module installs Pending You alone, with portless beside it. A host that sets either option removes it. The release says so in a `Host-move:` line.
- herdr's plugins from crew hold Pending You for Herdr alone, with no Annotate.
- crew's Claude Code marketplace, `boomdrive-crew`, lists crew's plugin and Pending You's alone. Each activation uninstalls from a Claude Code home every plugin of `boomdrive-crew` the home holds that the marketplace no longer lists, so a home drops `plannotator@boomdrive-crew`. The move off Boomdrive's marketplace names only the plugins crew's marketplace lists.
- A host that wants Plannotator, plannotator-tui, Annotate or Plannotator's Claude Code plugin takes them from its own configuration. crew's module gets in the way of none of them.
- crew's word check reads `flake.nix`, `nix/modules/` and `nix/packages/` as a case of their own, which passes with no file skipped and no use of the words allowed.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-flake`: the host module turns on Pending You and portless alone; a new requirement that the flake and its modules give no tool crew does not run, and a host takes such a tool from its own configuration.
- `host-companions`: Pending You is the one companion with a switch, at its version beside portless's; herdr's plugins hold Pending You for Herdr alone; the marketplace lists crew's and Pending You's plugins and uninstalls any plugin of its own name it no longer lists; the move off Boomdrive's marketplace names the plugins crew's marketplace lists.
- `host-configuration`: the word check proves crew's flake and module, and crew's command and plugin, as two cases.

## Impact

- `flake.nix`, `flake.lock`: two inputs and three packages go, along with the lock nodes only `llm-agents` took.
- `nix/modules/companions/` (`options.nix`, `herdr.nix`, `claude.nix`), `nix/modules/host.nix`, `nix/modules/host-options.nix`, `nix/modules/host-activate.sh`, `nix/packages/claude-plugins.nix`. `nix/packages/plannotator-herdr-plugin.nix` is removed.
- `nix/tests/`: `typecheck.nix`, `companions.nix`, `host-darwin.nix`, `host-nixos.nix`, `inputs.nix`, `host-activate.sh`.
- `tests/t-word.sh`, `README.md` (The flake).
- Hosts: a configuration that sets `services.boomdrive.plannotator.*` or `services.boomdrive.plannotator-tui.*` fails evaluation at this release until it removes them. swancloud sets both packages to `null` in `modules/boomdrive-set.nix` and installs Plannotator itself, so its bump to this release drops those two lines. A host whose herdr plugins were crew's default loses Annotate. A home's `plannotator@boomdrive-crew` is uninstalled at the next activation.
- Not here: the `swancloud` word in `plugin/lib/cards.py`'s docstring, which the bolt's chore `cards-docstring-names-no-fleets-kit` removes. Until it lands on the bolt, `t-word`'s case for crew's command and plugin fails on that line alone.

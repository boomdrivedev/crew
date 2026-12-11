# Design

## Context

crew's flake still carries what Boomdrive v0.49.2's set gave a crew host: Plannotator 0.28.61 and plannotator-tui 0.9.9 through numtide/llm-agents.nix (input `llm-agents`), Annotate built from plannotator/herdr-annotate (input `herdr-annotate`, `nix/packages/plannotator-herdr-plugin.nix`), and Plannotator's Claude Code plugin, copied into crew's marketplace `boomdrive-crew` (`nix/packages/claude-plugins.nix`). The companions' module (`nix/modules/companions/`) declares `services.boomdrive.plannotator` and `services.boomdrive.plannotator-tui`, each switched on with the set and crew. The host module (`nix/modules/host.nix`) turns both on, and herdr's plugins take Annotate.

crew opens each reading in crit (record 0071, decision 3), so none of this is crew's. The family agrees on who owns it:

- Boom's accepted decision `a-host-that-runs-crew-takes-the-boomdrive-crew-flake` names what the flake adds: crew, recutils, the runner, crit, portless, Pending You and crew's services. Plannotator is not among them.
- Boomdrive v0.55.5's set declares none of the companions.
- swancloud, the one fleet, installs Plannotator and plannotator-tui through its own modules. It sets crew's two packages to `null` (`modules/boomdrive-set.nix`).

So the one owner of Plannotator on a host is that host's own configuration. crew's flake gives nothing of it.

Rules this design relies on:

- `code.12`: crew names no fleet and no tool it does not run. This is what `tests/t-word.sh` checks.
- `flake.1`: the module writes crew's teams file, and the host module adds what a crew host needs.
- `flake.3`: the flake's checks are the `nix` project's four tasks, which evaluate offline against no store.
- `roles.5`: crew builds no mechanism that another tool holds.
- `code.6`: commits.
- `tests.10`: a test's `# Reads:` line.
- `docs.7`: a unit's change edits no rule page.

This change touches the areas of `flake.md` (`flake.nix`, `flake.lock`, `nix/`), `tests.md` (`tests/t-word.sh`) and `docs.md` (README, `openspec/`). It departs from no rule. `code.12`'s text still lists Plannotator's address among what a host's fleet may name. That clause names no part of crew's flake, and amending it is the design agent's work, not this change's (`docs.7`).

## Goals / Non-Goals

**Goals:**

- `flake.nix`, `nix/modules/` and `nix/packages/` hold no `plannotator`, in any case. The word check passes on them with no file skipped and no use allowed.
- A host that ran crew's Plannotator keeps a working system once it drops its two settings, and its Claude Code homes drop the plugin crew no longer ships.

**Non-Goals:**

- `plugin/lib/cards.py`'s `swancloud` docstring. The bolt's chore `cards-docstring-names-no-fleets-kit` owns it.
- `tests/stubs/plannotator` and `tests.1`'s list of stubs that `tests/run` requires. They are tests, which `code.12` leaves out.
- Pending You, portless, crit and the runner, which stay as they are.
- The host-companions spec's Purpose line, which still names Plannotator and plannotator-tui. A delta carries requirements only, and CLAUDE.md forbids editing a spec file directly.

## Decisions

**1. Remove the options, not default them off.** The companions' module declares `services.boomdrive.pendingyou` alone, beside portless's. The flake gives no `plannotator`, `plannotator-tui` or `plannotator-herdr-plugin` package, and drops both inputs.

Alternatives:

- Keep the options with their switches off by default. crew would still build and lock llm-agents.nix and still name the tool, so the word check would fail.
- Keep the old paths as `lib.mkRemovedOptionModule`. The error would be friendlier, but the module would name the tool and fail the word check.

A host that still sets either option gets nixpkgs' own "option does not exist" error, which names the option. The release notes' `### Moving a host` lines carry what to do (Migration plan).

**2. The activation uninstalls every plugin of crew's marketplace that the marketplace no longer lists.** In `host-activate.sh`'s `claude` step, each home's `held` plugins of `<name>` are read already. Each one that `offered`, the marketplace's own list, does not name is uninstalled as `<plugin>@<name>`. That is what drops `plannotator@boomdrive-crew` from a home. The step names no plugin. It reaches only plugins under crew's marketplace name, so Plannotator's plugin installed from its own marketplace by a host's own configuration is never touched.

Alternatives:

- Name `plannotator` in the module's removal list. The word check fails.
- Leave it in each home. Each session would go on loading a plugin crew no longer ships, whose hooks call a command the host may no longer install.

**3. The move off Boomdrive's marketplace names the plugins crew's marketplace lists.** `claude.nix` gives `--old` the marketplace's own plugin names, today `pendingyou` and `crew`, in place of a fixed `crew pendingyou plannotator`. The move exists so that no plugin loads twice, and only a plugin crew's marketplace lists can be loaded twice.

A home that still holds `plannotator@boomdrive` keeps it. Every activation since crew's marketplace came in has already uninstalled it, so only a home that never ran one could still hold it. That plugin is Boomdrive's marketplace's, not crew's.

**4. herdr's plugins add Pending You for Herdr alone.** `herdr.nix` keeps its priority, `mkOptionDefault` with `mkAfter`, so its one plugin joins the set's default list. A host's plain list still replaces both. A host that wants Annotate writes its own list: the set's plugins, Pending You for Herdr, and Annotate from its own build.

**5. The lock is pruned by `nix flake lock`.** With the two inputs gone from `flake.nix`, `nix flake lock` removes exactly six nodes: `llm-agents`, `bun2nix`, `flake-parts`, `systems_2`, `treefmt-nix` and `herdr-annotate`. It changes no other node. This was probed on 2026-12-11 against the lock at f80e91fc. `nix/tests/inputs.nix` gains a case: the root takes no `llm-agents` or `herdr-annotate` input, and every node is reached from the root, so a hand-pruned lock that left an orphan fails. crew's devenv shell fetches the lock's nodes generically (`nix/inputs.nix`), so it needs no change.

**6. The word check reads crew's flake and module as a case of their own, first.** `tests/t-word.sh`'s last case, which reads `plugin nix/modules nix/packages flake.nix` in one pass, becomes two cases:

- crew's flake and module, `flake.nix nix/modules nix/packages`, run first.
- crew's command and plugin, `plugin`, with `plugin/tests` skipped as now.

Neither case skips a file or allows a word. The flake's case passes on its own whatever the plugin's case finds. The paths the test reads are unchanged, so its `# Reads:` line and `tests/moon.yml` stay as they are (`tests.10`).

**7. A host's own Plannotator is proven against the host module.** `nix/tests/host-darwin.nix` and `nix/tests/host-nixos.nix` each gain two cases:

- The enabled host module declares no `plannotator` or `plannotator-tui` under `services.boomdrive`.
- The host module evaluates with a host's own package named `plannotator` in `environment.systemPackages`, and the profile holds it.

## Risks / Trade-offs

- [A host configuration that sets `services.boomdrive.plannotator*` fails evaluation at this release.] → The commit that removes the options carries `Host-move:` footers, so the release notes tell each host what to do. swancloud's bump drops its two `null` lines (After deploy).
- [A host that ran crew's Plannotator, plannotator-tui or Annotate loses them on its next switch.] → The same footer tells it to take them from its own configuration.
- [`flake.lock` meets main's move to Boomdrive v0.55.8 at the bolt's landing.] → The two diffs touch different nodes. Main moves `boomdrive` and `sluice`, and this change removes six others and two of the root's inputs. If a conflict comes, the fix keeps main's `boomdrive` and `sluice` nodes and runs `nix flake lock` again, which removes the same six.
- [`t-word` fails at the bolt's head until the chore `cards-docstring-names-no-fleets-kit` lands there.] → Decision 6 makes the flake's case pass and print on its own, so this change's proof is readable before the chore lands. The chore makes the plugin's case pass.

## Migration plan

The commit that removes `services.boomdrive.plannotator` and `services.boomdrive.plannotator-tui` carries these footers (README, the release's `### Moving a host`):

```
Host-move: On a crew host whose configuration sets services.boomdrive.plannotator or services.boomdrive.plannotator-tui, remove those settings: crew's flake gives no Plannotator, plannotator-tui, Annotate or Plannotator's Claude Code plugin, and evaluation fails while either is set. A host that wants one of them installs it from its own configuration, and Annotate by its own services.boomdrive.herdr.plugins list.
Host-move: Each Claude Code home loses plannotator@boomdrive-crew at the host's next activation; a host that wants Plannotator's Claude Code plugin installs it from Plannotator's own marketplace.
```

Rollback is the previous release's pin.

## After deploy

- swancloud's bump of its crew pin to the release that carries this change removes `plannotator.package = null;` and `plannotator-tui.package = null;` from `modules/boomdrive-set.nix`. Without that, the bump fails evaluation. The doer is whoever bumps swancloud's pin, afterthought's ops, and it is done when the bump is made. No check of crew's can do it, because the file is swancloud's. Its environment is every swancloud host.

## Task notes

**1.1** These files change:

- `nix/modules/companions/options.nix`: the `plannotator` and `plannotator-tui` options and their `installing` entries go. The comment says the module gives Pending You alone.
- `nix/modules/companions/herdr.nix`: `annotate` and its line in the list go, and so does the comment's Annotate.
- `nix/modules/companions/claude.nix`: `pluginsOf`'s `on` keeps `crew` and `pendingyou`. `argumentsOf`'s `--old` is `map (plugin: plugin.name) market.plugins`, not the fixed list. The comment says `--old` is the marketplace's plugins.
- `nix/modules/companions/darwin.nix` and `nixos.nix`: their comments, where they name the companions.
- `nix/modules/host.nix`: the two `mkDefault true` lines and the header's list.
- `nix/modules/host-options.nix`: `enable`'s description.
- `nix/packages/claude-plugins.nix`: `copied` keeps crew alone, the `plannotator` argument goes, and the comment and the marketplace's description name crew's and Pending You's plugins.
- `flake.nix`: the call to `claude-plugins.nix` passes `pendingyou` alone.

The cases change in these test files:

- `nix/tests/companions.nix`, the module's cases:
  - "The companions with the set's switch and crew", "No companions without crew", "A companion turned on without the set's switch" (now Pending You's switch alone) and "Each companion's default package is the flake's": no Plannotator or plannotator-tui.
  - "A host's own Plannotator" becomes "A host's own Pending You", with `ownOf pkgs "pendingyou"`.
  - "The companions' plugins" ends at Pending You for Herdr, and "Annotate holds the profile's plannotator-tui" is removed.
  - "Every plugin with the set's switch and crew" installs `pendingyou` and `crew`, and `old` is `pendingyou` and `crew`.
  - "A companion turned off" turns Pending You off, so it installs `crew` and removes `pendingyou`.
  - The marketplace's cases: "The marketplace's plugins" lists `pendingyou` and `crew`, and "Plannotator's plugin from its command's source" is removed.
- `nix/tests/host-darwin.nix` and `nix/tests/host-nixos.nix`: the two `plannotator*.enable` expectations go. The cases of Decision 7 come in: `!(options.services.boomdrive ? plannotator)` and the same for `plannotator-tui`, and a host's own package built with `pkgs.writeShellScriptBin "plannotator" ""` found in `environment.systemPackages`.

The commit carries the Migration plan's footers.

**1.2** `nix/modules/host-activate.sh`: in `inHome`, after the `$removing` loop, each `<plugin>` of `held` that `offered` does not name is uninstalled with `ask plugin uninstall "<plugin>@$name" --json || true`. The header comment says so. `nix/tests/host-activate.sh`:

- `freshClaude`'s marketplace lists `pendingyou` and `crew`.
- The `runClaude` calls drop `plannotator`.
- New cases: "A plugin the marketplace no longer lists" (a home holds `crew@boomdrive-crew`, `pendingyou@boomdrive-crew` and `plannotator@boomdrive-crew`, and gets `claude plugin uninstall plannotator@boomdrive-crew --json` alone after the first two calls) and "A plugin of another marketplace" (a home holds `plannotator@plannotator`, and no call names it).
- The existing "A home of an earlier set" keeps its check that `flume@boomdrive` is never named.

**2.1** These files change:

- `flake.nix`: the inputs `llm-agents` and `herdr-annotate` go, and so do `companions`' Plannotator and plannotator-tui and the `plannotator-herdr-plugin` package. The header's and the inputs' comments name what the flake carries: the runner's module, Pending You and portless.
- `nix/packages/plannotator-herdr-plugin.nix` is removed with `git rm`.
- `flake.lock` is pruned by `devenv shell -- nix flake lock`. Its diff removes the six nodes of Decision 5 and the root's two inputs, and nothing else.
- `nix/tests/typecheck.nix`: `expected` loses the three packages, and its comment changes to match.
- `nix/tests/companions.nix`: the package cases "Plannotator and plannotator-tui through llm-agents.nix", "Plannotator other than its tag", "Annotate holds its runtime and the flake's plannotator-tui" and "Annotate other than the flake's plannotator-tui" go, with their helpers `releases`, `releaseHeld` and `annotateHeld`, and "The versions"' two entries. Its header names Pending You and crew's marketplace.
- `nix/tests/inputs.nix`: the case "The lock takes no input crew does not run". The root's inputs hold neither `llm-agents` nor `herdr-annotate`, and every node of `nodes` but the root is reached from the root by following `inputs`, a `follows` list resolved from the root.

**2.2** `nixfmt`, `statix` and `deadnix` over the flake's files. A binding or argument that 1.1, 1.2 and 2.1 left unused goes.

**2.3** `tests/t-word.sh`, Decision 6:

- The opening comment says the flake and module are read as their own case.
- The last case becomes two, in this order:
  - `out=$(fleet flake.nix nix/modules nix/packages)`, ok `crew's flake and module, $n files, name no swancloud, devurl or plannotator`, its failure naming record 0071 and `code.12`.
  - `out=$(fleet plugin)`, ok `crew's command and plugin, $n files, name no swancloud, devurl or plannotator`.
- `fleet` keeps `SKIPPED=plugin/tests`.

**2.4** README's The flake:

- The first paragraph says the runner's module, Pending You and portless are this flake's.
- The packages item drops `plannotator`, `plannotator-tui` and `plannotator-herdr-plugin` and their sources, and the marketplace holds crew's and Pending You's plugins.
- The host module's item turns on Pending You, portless and crew's module.
- The companions' item declares `pendingyou` alone, and herdr's plugins add Pending You for Herdr alone.
- The activation uninstalls from each home any plugin of `boomdrive-crew` the marketplace no longer lists, and moves off Boomdrive's marketplace each plugin crew's lists.
- A sentence says a host that wants Plannotator, plannotator-tui, Annotate or Plannotator's Claude Code plugin takes them from its own configuration.

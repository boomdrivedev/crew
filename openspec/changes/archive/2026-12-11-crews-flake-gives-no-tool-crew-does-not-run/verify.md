# Verify: crews-flake-gives-no-tool-crew-does-not-run

Read on `change/crews-flake-gives-no-tool-crew-does-not-run` at `f6e9ab4a`, 2026-12-11. **The whole checks pass, the change is valid, every task is done, and the work meets every requirement and scenario of its specs. The change is archived with this report.**

The branch holds the head of `bolt/crew-ships-only-the-tools-it-runs`, `be565b15`, after a fetch: `git log HEAD..origin/bolt/crew-ships-only-the-tools-it-runs` lists nothing. So it holds the bolt's chore `cards-docstring-names-no-fleets-kit`, whose docstring in `plugin/lib/cards.py` names no `swancloud`.

## The whole checks

Each check ran once, through crew's shell, on the branch as it stands:

- `CREW_TEST_SHOW=1 tests/suite logic t-word t-docs nix:test`: the logic tier, and the end-to-end tests and flake cases the change's tasks name.
- `devenv shell -- sh nix/tests/host-activate.sh`: task 1.2's activation cases.
- `devenv shell -- moon run nix:format nix:lint nix:typecheck`: the `#check-static` tasks that sluice requires of every branch.

| Check | Outcome |
|---|---|
| `nix:format` | passed |
| `nix:lint` | passed |
| `nix:typecheck` | passed: "nix: typecheck: every case holds" |
| `nix:test` | passed, replayed by moon from a run with identical inputs that passed on this host: "nix: test: every case holds" |
| `tests:logic` | passed: "4207 passed in 111.09s" |
| `t-docs` | passed: "1 passed, 0 failed" |
| `t-word` | passed: "ok: crew's flake and module, 38 files, name no swancloud, devurl or plannotator", then "ok: crew's command and plugin, 33 files, name no swancloud, devurl or plannotator", and "1 passed, 0 failed" |
| `nix/tests/host-activate.sh` | passed: exit 0, no line starting `nix:` |

The suite's summary: "4 passed (1 replayed), 0 failed", exit 0. moon: "Tasks: 3 completed", exit 0.

## OpenSpec

- `openspec instructions apply --change crews-flake-gives-no-tool-crew-does-not-run --json`: 7 of 7 tasks complete, 0 remaining, state `all_done`.
- `openspec validate crews-flake-gives-no-tool-crew-does-not-run --strict`: "Change 'crews-flake-gives-no-tool-crew-does-not-run' is valid".

## The specs against the work

`crew-flake`

- *The flake gives no tool crew does not run.* `flake.nix` gives no `plannotator`, `plannotator-tui` or `plannotator-herdr-plugin` package and takes no `llm-agents` or `herdr-annotate` input. `nix/packages/` holds `claude-plugins.nix`, `crew.nix`, `pendingyou.nix`, `pendingyou-herdr-plugin.nix`, `pendingyou-skill.md` and `portless.nix`, and no Plannotator recipe. Apart from `nix/tests/`, no file under `flake.nix` or `nix/` names Plannotator, Annotate or llm-agents.
  - *The flake's packages*: in `nix/tests/typecheck.nix`, `expected` is exactly `boomdrive-crew-claude-plugins`, `crew`, `default`, `pendingyou`, `pendingyou-herdr-plugin` and `portless`. It passes in `nix:typecheck`.
  - *The lock*: the root of `flake.lock` takes `boomdrive`, `crit`, `herdr-pendingyou`, `nix-darwin`, `nixpkgs`, `pendingyou` and `portless`. A reachability read of the lock finds no node that its root does not reach. The case "The lock takes no input crew does not run" in `nix/tests/inputs.nix` checks both conditions, and two made-up locks prove that it fails each one. It passes in `nix:test`.
  - *No option of theirs*: the cases "No option of Plannotator's on nix-darwin" and "on NixOS" pass.
  - *A host's own Plannotator*: the cases "A host's own Plannotator on nix-darwin" and "on NixOS" pass. In each, a system with its own `plannotator` evaluates with no failing assertion, and its profile holds that one package.
- *The host module turns on the runner with one account for the drive.* `nix/modules/host.nix` sets `pendingyou.enable` and `portless.enable` at `mkDefault true` and no Plannotator switch. The scenarios for the runner's account and the attached Mac pass. *Crew's companions*: "Crew's companions on nix-darwin" and "on NixOS" check Pending You, portless, Flume and sluice. Both pass.

`host-companions`

- *Pending You has a switch of its own, on with the set and crew.* `nix/modules/companions/options.nix` declares `pendingyou.enable` and `.package` alone. The switch defaults to `cfg.enable && config.services.crew.enable`, and `pendingyou-signin` is installed beside a non-null package. In `nix/tests/companions.nix`, the cases "The companions with the set's switch and crew", "No companions without crew", "A companion turned on without the set's switch", a host's own package and `null` pass in `nix:test`.
- *herdr's plugins hold Pending You for Herdr.* `nix/modules/companions/herdr.nix` adds only `pendingyou-herdr-plugin`, at `mkOptionDefault (mkAfter …)`. The case "The companions' plugins" checks the set's own plugins, then Pending You for Herdr alone. It passes.
- *The companions are at the versions Boomdrive's set gave.* The case "The versions" checks Pending You 0.41.0 and portless 0.17.0, and "Each companion's default package is the flake's" checks the default packages. Both pass.
- *crew's marketplace installs its plugins into Claude Code.* `nix/packages/claude-plugins.nix` lists `pendingyou` and `crew` alone. `nix/modules/companions/claude.nix` installs and removes by `crew` and `pendingyou`. `nix/modules/host-activate.sh` then uninstalls each plugin of `boomdrive-crew` that the home holds and that `.claude-plugin/marketplace.json` does not list. Where that list cannot be read, it uninstalls none (`read.1`).
  - *Every plugin with the set's switch and crew*: the case "The marketplace's plugins" passes.
  - *A companion turned off*: the case of the same name passes.
  - *A plugin the marketplace no longer lists*: the case of the same name in `nix/tests/host-activate.sh` expects `plannotator@boomdrive-crew` alone to be uninstalled. It passes.
  - *A plugin of another marketplace*: the case of the same name expects no command to name `plannotator@plannotator`. It passes.
  - The case "A marketplace whose list cannot be read" also passes: nothing is uninstalled.
- *A home's plugins from Boomdrive's marketplace move to crew's.* `--old` names only the plugins of crew's marketplace, `crew` and `pendingyou`.
  - *A home of an earlier set*: the case uninstalls `crew@boomdrive` and `pendingyou@boomdrive` and installs both from `boomdrive-crew`.
  - *A home with none*: the case finds no uninstall from `@boomdrive`.
  - *Boomdrive's own plugins*: `flume@boomdrive` is in that home's listing and no command names it.
  - All three cases pass.
- *Removed: Each companion has a switch of its own; herdr's plugins hold the companions'.* No option or code for Plannotator or plannotator-tui is left in `nix/modules/`.

`host-configuration`

- *crew's code names no fleet and no tool it does not run.* `tests/t-word.sh` reads `flake.nix`, `nix/modules` and `nix/packages` as one case. It reads `plugin`, but for `plugin/tests/`, as a second case, after the first. Each case fails if it reads no file or finds any line.
  - *The check finds the words*: the scratch-file case passes.
  - *crew's own code*: the flake-and-module case reads 38 files and names no line. The command-and-plugin case reads 33 files and names no line.

The breaking commits carry the design's `Host-move:` footers: `1866c4c3` for the removed options and Annotate, and `c7021172` for `plannotator@boomdrive-crew`. README's "The flake" says that the flake gives Pending You and portless and no Plannotator, plannotator-tui, Annotate or Plannotator's Claude Code plugin. It says that a host takes those from its own configuration, and that each home drops a plugin that crew's marketplace no longer lists. `t-docs` passes.

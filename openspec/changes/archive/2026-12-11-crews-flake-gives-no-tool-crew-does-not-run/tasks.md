# Tasks

Each check runs as written from the worktree's root. `nix:format`, `nix:lint`, `nix:typecheck` and `nix:test` are the project `nix`'s tasks, and `t-word` and `t-docs` are the `tests` project's. Submit nothing: Flume submits the place once its last stage delivers.

## 1. crew's module and marketplace give no Plannotator

- [x] 1.1 The companions' module declares and installs Pending You alone, herdr's plugins add Pending You for Herdr alone, the host module turns on Pending You and portless, and crew's marketplace lists crew's and Pending You's plugins and moves off Boomdrive's marketplace the plugins it lists, committed with the Migration plan's `Host-move:` footers (design, Decisions 1, 3, 4 and 7; Task notes 1.1): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [x] 1.2 The activation uninstalls from each Claude Code home every plugin of `boomdrive-crew` the home holds that the marketplace does not list, and names no plugin of another marketplace (design, Decision 2; Task notes 1.2): verify `devenv shell -- sh nix/tests/host-activate.sh` exits 0 and prints no line starting with `nix:`.

## 2. crew's flake builds and locks no Plannotator

- [x] 2.1 The flake gives no `plannotator`, `plannotator-tui` or `plannotator-herdr-plugin` package, and its lock takes no `llm-agents` or `herdr-annotate` input and holds no node its root does not reach (design, Decisions 1 and 5; Task notes 2.1): verify `devenv shell -- moon run nix:typecheck nix:test` exits 0, printing "nix: typecheck: every case holds" and "nix: test: every case holds".
- [x] 2.2 The flake's files are formatted and lint-clean, with no binding or argument left unused (design, Decision 1; Task notes 2.2): verify `devenv shell -- moon run nix:format nix:lint` exits 0.
- [x] 2.3 The word check reads crew's flake and module as a case of their own, before crew's command and plugin, and that case names no line (design, Decision 6; Task notes 2.3): verify `CREW_TEST_SHOW=1 tests/run t-word` prints "ok: crew's flake and module, <n> files, name no swancloud, devurl or plannotator" and ends with "0 failed" once the bolt holds the chore `cards-docstring-names-no-fleets-kit`, its one failure before then being `plugin/lib/cards.py`'s docstring line, which that chore removes.
- [x] 2.4 README's The flake says the flake gives Pending You and portless with no Plannotator, plannotator-tui, Annotate or Plannotator's Claude Code plugin, that a host takes those from its own configuration, and that each home drops a plugin crew's marketplace no longer lists (design, Decisions 1 to 4; Task notes 2.4): verify `tests/suite t-docs` ends with "0 failed".
- [x] 2.5 The change holds the bolt's chore `cards-docstring-names-no-fleets-kit` (`be565b15`), merged from `bolt/crew-ships-only-the-tools-it-runs`, so `plugin/lib/cards.py` names no swancloud and the word check passes whole (verify's finding at 88782006): verify `CREW_TEST_SHOW=1 tests/run t-word` prints "ok: crew's command and plugin, <n> files, name no swancloud, devurl or plannotator" and ends with "0 failed".

# Tasks

## 1. A repository's declaration

- [x] 1.1 `boom_declared` reads a `.config/boom.toml` text as a repository's name, no file, or why it can't be read (design Decisions 1 and 3; Task notes 1.1); passes `devenv shell -- moon run tests:test-files -- tests/py/test_boom_repositories.py`.
- [x] 1.2 A kit's declaration is read in its checkout on the main-level host at a revision, fresh after the fetch a decision makes or as last fetched for a view (design Decision 2; Task notes 1.2); passes `devenv shell -- moon run tests:test-files -- tests/contract/test_git.py -k boom_declaration`.

## 2. crew record refuses a Boom repository

- [x] 2.1 `record_read` refuses a kit whose main declares it keeps its decisions in Boom, naming Boom, `boom propose` and `crew claims`, before it lists `docs/adr/` (design Decision 9; Task notes 2.1); passes `devenv shell -- moon run tests:test-files -- tests/py/test_boom_repositories.py -k record`.
- [x] 2.2 `crew record <kit> 12 --proposed` and `--accepted` for a declared kit are refused and record no entry and raise or close no card (Task notes 2.2); verify `tests/run t-cards` ends with "0 failed".
- [x] 2.3 The usage header, README and the crew skill say that `crew record` refuses a kit that keeps its decisions in Boom (`docs.2`; Task notes 2.3); verify `tests/run t-docs` ends with "0 failed".

## 3. A unit queued in a Boom repository rests on an accepted claim

- [x] 3.1 `queued_claims_refusal` refuses a unit of a declared kit that names no claim at a version, names a record of the kit, or names a version Boom does not hold accepted (design Decision 10; Task notes 3.1); passes `devenv shell -- moon run tests:test-files -- tests/py/test_boom_repositories.py -k queued`.
- [x] 3.2 A direct `crew unit add` in a declared kit asks Boom each claim it names and is refused in 3.1's words before any write, while a chore and a proposal's `Do` ask nothing (design Decision 10; Task notes 3.2); verify `tests/run t-journey-plan` ends with "0 failed".
- [x] 3.3 The usage header, README and the crew skill say that a direct `crew unit add` in such a kit names an accepted claim (`docs.2`; Task notes 3.3); verify `tests/run t-docs` ends with "0 failed".

## 4. The claims card

- [x] 4.1 `claims_grouped` groups Boom's waiting batches by the repositories they bind in Boom's order, a batch naming none under the whole system, and refuses a format other than `boom-waiting/1` (design Decision 7; Task notes 4.1); passes `devenv shell -- moon run tests:test-files -- tests/py/test_boom_repositories.py -k grouped`.
- [x] 4.2 `cards.claims_card` builds one `fyi` notice keyed `claims/waiting` that gives each batch's command or Boom's refusal, grouped, and says that only the person's key accepts and that `boom page` shows each batch (design Decision 5; Task notes 4.2); passes `devenv shell -- moon run tests:test-files -- tests/py/test_cards.py -k claims_card`.
- [x] 4.3 `crew claims` reads `boom accept --waiting --json` under the drive's `BOOM_DRIVE` on the drive's machine and posts, changes in place or closes the design agent's one claims card (design Decisions 5 and 6; Task notes 4.3); verify `tests/run t-cards` ends with "0 failed".
- [x] 4.4 The usage header, README and the crew skill give `crew claims [--label L]` (`docs.2`; Task notes 4.4); verify `tests/run t-docs` ends with "0 failed".

## 5. The rail and the bands

- [x] 5.1 `claims` is a crew key kind that `crew rail` lists apart and that its sweep never closes as a card whose row is gone (design Decision 8; Task notes 5.1); passes `devenv shell -- moon run tests:test-files -- tests/py/test_rail.py -k claims`.
- [x] 5.2 `card_refusal` refuses an agent's post, change or close under `claims/waiting` (design Decision 8; Task notes 5.2); passes `devenv shell -- moon run tests:test-files -- tests/py/test_cards.py -k claims_key`.
- [x] 5.3 The rail's sweep closes an open record card whose kit's main now declares it keeps its decisions in Boom (design Decision 11; Task notes 5.3); passes `devenv shell -- moon run tests:test-files -- tests/py/test_rail.py -k boom_kit`.
- [x] 5.4 An agent's band names its claims card as its card of Boom's waiting batches (design Decision 8, `code.8`; Task notes 5.4); passes `devenv shell -- moon run tests:test-files -- tests/py/test_board.py -k claims_card`.

## 6. The design agent's brief

- [x] 6.1 The design brief's `BOOM_KITS` token names each kept kit that keeps its decisions in Boom, each whose declaration can't be read with why, or none yet, and only the design role's brief reads it (design Decision 4; Task notes 6.1); passes `devenv shell -- moon run tests:test-files -- tests/py/test_boom_repositories.py -k brief`.
- [x] 6.2 `plugin/roles/design.md` tells the design agent to propose a Boom kit's decisions, rules and amendments to Boom, run `crew claims`, queue only from accepted claims and move a repository by `boom import adr`, `boom import rules`, the person's one accept and then one chore (design Decision 4; Task notes 6.2); verify `tests/run t-briefs` ends with "0 failed".

## 7. The plugin's format

- [x] 7.1 The lines the change adds to `plugin/lib/cards.py` and `plugin/lib/plan.py` are laid out by ruff's format (the verify stage's report, `verify.md`); passes `devenv shell -- moon run plugin:format`.

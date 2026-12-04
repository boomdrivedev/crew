# Tasks

Each check is a moon task run through `tests/suite`: `logic` and `contract` are the `tests` project's tiers, `t-<name>` its end-to-end tests, and `nix:<task>` the flake's. A task naming a test file runs the tier that holds it. Submit nothing, and never run `wt submit --help`.

## 1. The host's values in the teams file

- [x] 1.1 crew reads `link_host` and `deployers` from the teams file, each optional and checked before use, a malformed one refused naming the file and its writer, and a file with neither loads as before (design Decision 1; Task notes 1.1). Passes `tests/py/test_host_settings.py` (`tests/suite logic`).
- [x] 1.2 `services.crew.settings` declares `link_host` and `deployers` with no default, failing evaluation for a URL or an address with no owner and leaving each out of the file where unset, and the pinned `runner.json` carries both (design Decision 1; Task notes 1.2). Verify `tests/suite nix:format nix:lint nix:test` ends with "0 failed", and passes `tests/py/test_module_file.py` (`tests/suite logic`).
- [x] 1.3 `crew drive set` keeps `link_host` and `deployers` as the file holds them (design Decision 1; Task notes 1.3). Passes `tests/py/test_drive_set.py` (`tests/suite logic`).

## 2. A card's reading is a crit review

- [x] 2.1 A reading's link and listen flags come from the host's link host, `localhost` opening on `http://localhost:<port>` and never refused, and a host naming none starting no reading and saying why (design Decision 2; Task notes 2.1). Passes `tests/py/test_cards.py` (`tests/suite logic`).
- [x] 2.2 A batch's and a long proposal's reading start as one crit review of their files on the first free port of crew's range, recorded once crit gives its link, refused in crit's words when it does not (design Decision 2; Task notes 2.2). Passes `tests/py/test_card_commands.py` (`tests/suite logic`).
- [x] 2.3 A landing's reading is one crit review of the bolt's range from where it last met main to its head, with no diff file, part or page written (design Decision 2; Task notes 2.3). Passes `tests/py/test_landing.py` (`tests/suite logic`).
- [x] 2.4 A reading's decision is read from its crit review's end, approved, annotated with its comments as notes, or dismissed, and the follower sees a reading decided (design Decision 2; Task notes 2.4). Passes `tests/py/test_cards.py` and `tests/py/test_card_commands.py` (`tests/suite logic`), and `tests/contract/test_gather.py` (`tests/suite contract`).
- [x] 2.5 crew ends a card's crit reading by the pids it recorded at its start, the command and crit's review, each with its process group, whatever crit lists, so no review outlives its card, and leaves alone a pid no longer its own (design Decision 2; Task notes 2.5). Passes `tests/py/test_cards.py`, `tests/py/test_card_commands.py` and `tests/py/test_rail.py` (`tests/suite logic`).
- [x] 2.6 A card raised without its reading says it "could not be opened" and why, naming no tailnet (design Decision 2; Task notes 2.6). Passes `tests/py/test_cards.py`, `tests/py/test_proposal_card.py` and `tests/py/test_batches.py` (`tests/suite logic`).
- [x] 2.7 The rail's open command and `crew plan proposed <n> --open` open in crit, refused naming the file where crit is not on the path, and the usage, README and skill say so (design Decision 2; Task notes 2.7). Passes `tests/py/test_crew_on.py` and `tests/py/test_cards.py` (`tests/suite logic`), and verify `tests/suite t-help` ends with "0 failed".
- [x] 2.8 `tests/stubs/crit` and `tests/stubs/flume` replace the Plannotator stubs, behaving as crit 0.23.3 and flume 0.41.0 do, `tests/run` refuses unless they shadow the real ones, and a test's crit readings end with it (design Decisions 2 and 3; Task notes 2.8). Verify `tests/suite t-suite t-slot` ends with "0 failed".
- [x] 2.9 `tests/t-cards.sh` raises its cards' readings on crit's stub on a Tailscale link host and on `localhost`, and with no link host raises the card without its reading (Task notes 2.9). Verify `tests/suite t-cards` ends with "0 failed".
- [x] 2.10 `tests/t-journey-review.sh` and `tests/t-journey-board.sh` run their readings on crit's stub (Task notes 2.10). Verify `tests/suite t-journey-review t-journey-board` ends with "0 failed".
- [x] 2.11 A card's reading runs crit with none of the caller's `CRIT_HOST`, `CRIT_PUBLIC_URL`, `CRIT_ALLOW_UNAUTHENTICATED_NETWORK` and `CRIT_PORT`, so a `localhost` reading is never refused for them and a named host's link is crew's (design Decision 2; Task notes 2.11). Passes `tests/py/test_card_commands.py` and `tests/py/test_cards.py` (`tests/suite logic`), and verify `tests/suite t-cards` ends with "0 failed".

## 3. Briefs and the host's instructions

- [x] 3.1 `crew.host_instructions` picks the host's Flume instructions for `crew-<role>`, its kind's over its drive's stream's over every agent's, from `flume status --json`'s values, refusing an answer it cannot read (design Decision 3; Task notes 3.1). Passes `tests/py/test_host_instructions.py` (`tests/suite logic`).
- [x] 3.2 A standing role starts with its brief and then the host's instructions, gets both again at a session's return, is refused where Flume's configuration cannot be read, and its due restart is judged on its brief alone (design Decision 3; Task notes 3.2). Passes `tests/py/test_teams.py` and `tests/py/test_hold.py` (`tests/suite logic`), and verify `tests/suite t-roles t-session-hook` ends with "0 failed".
- [x] 3.3 No brief's token names a fleet's checkout, folder, fetch or the drives that keep one, `SHOWING` names no fleet's domain, and the operator's *Changing the drives* follows the host's instructions (design Decision 4; Task notes 3.3). Passes `tests/py/test_teams.py` (`tests/suite logic`), and verify `tests/suite t-briefs` ends with "0 failed".

## 4. A worktree's names are portless's

- [x] 4.1 crew runs no `devurl`, gives no worktree a fleet's URL, and keeps reading the host's portless routes (design Decision 5; Task notes 4.1). Passes `tests/py/test_page.py` (`tests/suite logic`) and `tests/contract/test_gather.py` (`tests/suite contract`), and verify `tests/suite t-journey-board` ends with "0 failed".

## 5. A deploy offer needs its kit's deployer named

- [x] 5.1 `crew ops offer` is refused, recording and raising nothing, for a kit the teams file's `deployers` does not list and for a commit no kept checkout holds (design Decision 6; Task notes 5.1). Passes `tests/py/test_ops.py` (`tests/suite logic`), and verify `tests/suite t-journey-ops` ends with "0 failed".

## 6. crew says no fleet's words

- [x] 6.1 A landing's close says each host's folder follows as that host updates it, naming no fleet's timer (design Decision 7; Task notes 6.1). Passes `tests/py/test_landing.py` (`tests/suite logic`).
- [x] 6.2 The follower's, board's, page's and usage's words name a job of the host's and the host's configuration, and no fleet (design Decision 7; Task notes 6.2). Passes `tests/py/test_board.py` (`tests/suite logic`).
- [x] 6.3 crew's command, plugin code and module hold no `swancloud`, `devurl` or `plannotator` in any case, and `tests/t-word.sh` refuses them, proved first on a scratch file (design Decision 7; Task notes 6.3). Verify `tests/suite t-word` ends with "0 failed".
- [x] 6.4 README, `plugin/bin/crew`'s header and `plugin/skills/crew/SKILL.md` name the host's `link_host` and `deployers`, crit for readings, and the tools crew needs, with no devurl and no Plannotator (`docs.2`; Task notes 6.4). Verify `tests/suite t-docs` ends with "0 failed".
- [x] 6.5 The bolt's base at 45eefbbb, which brings the host module `boomdrive-crew`, is merged in: `tests/py/test_module_file.py` loads `developer.json` beside `runner.json`'s link host and deployers, the host module's `revive.sh` names no fleet, and README says crew reads the `link_host` the host module writes (design Decision 7). Passes `tests/py/test_module_file.py` (`tests/suite logic`), and verify `tests/suite t-word nix:test` ends with "0 failed".

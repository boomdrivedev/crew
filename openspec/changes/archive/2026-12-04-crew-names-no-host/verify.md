# Verify: crew-names-no-host

Verified on `change/crew-names-no-host` at d418285f on 2026-12-04. The branch was cut from `bolt/a-developer-runs-crew-on-their-own-mac` and takes in its base at 45eefbbb.

**Verdict: the checks pass, OpenSpec passes, and the work meets every requirement and scenario of the change's specs. The change is archived.**

## The checks

The proof is the one main's CLAUDE.md names (the user's word of 2026-12-03): the logic tier and the end-to-end tests that name what the change touched, never `tests/suite --affected` or the whole suite. This branch's CLAUDE.md is older and still names `--affected`. To these the run adds `contract` and `nix:test`, which `tasks.md` names, and the `#check-static` tasks sluice's merge gate requires (`.config/sluice.toml`): `nix:format`, `nix:lint` and `nix:typecheck`.

The run, once, from the worktree's root:

```
tests/suite logic contract t-help t-suite t-slot t-cards t-journey-review t-journey-board t-roles t-session-hook \
  t-briefs t-journey-ops t-word t-docs nix:format nix:lint nix:typecheck nix:test
```

Result: **18 passed (6 replayed), 0 failed**, exit 0. A replay is moon's archive of a pass on identical inputs on this host (`tests.10`); `logic` and `t-cards` replayed the code stage's runs at d418285f's inputs, and the flake's four tasks a run whose inputs this change has not moved since.

## OpenSpec

Run in crew's devenv shell, openspec 1.14.3:

- `openspec instructions apply --change crew-names-no-host --json`: state `all_done`, 24 of 24 tasks complete, none remaining.
- `openspec validate crew-names-no-host --strict`: `Change 'crew-names-no-host' is valid`.

## Requirements against the work

One row per capability in the change. Each requirement and scenario was read against the code and the cases that pin it.

| Capability | Requirements | Verdict | Where |
|---|---|---|---|
| host-configuration | 6 added | met | `crew.py` `link_host_of`, `deployers_of`, `fleet_of`; `host_instructions` (kind, then stream, then every agent's), `flume_values_of`, `flume_values` (refuses on Flume's words), `standing_text`, `HOST_SAID`; `launch_shell`, whose digest takes the brief alone; no `swancloud`, `devurl` or `plannotator` in `plugin/bin`, `plugin/lib`, `plugin/hooks`, `nix` or `flake.nix`; `t-word` |
| card-sessions | 5 added, 14 modified, 1 renamed, 5 removed | met | `plan.py` `reading_link`, `reading_listen`, `NO_LINK_HOST`, `CARD_PORTS` 19432–19451, `card_port`, `session_open`, `session_env` with `CRIT_PLACED`, `crit_decision`, `card_result`, `end_reading`, `landing_write` / `range_review`, `land_facts` (merge-base of the bolt and main) |
| crew-flake | 2 added | met | `nix/modules/options.nix` `link_host` (`[A-Za-z0-9.-]+`), `deployers` (`listOf repository`), both unset by default; `host.nix` sets `link_host` at `mkDefault` from `services.boomdrive-crew.link_host`; `runner.json` and `developer.json` loaded by `test_module_file.py`; `nix:test` |
| main-level | 1 added, 2 removed | met | `ops.py` `offer_refusal`, `kit_holding`; `tests/py/test_ops.py`; `t-journey-ops` |
| operator-agent | 2 modified, 1 removed | met | `plugin/roles/operator.md`; `SHOWING` in `crew.py` |
| crew-sites | 1 modified, 1 removed | met | `sites.py` `FLUME_PLACES`; no `devurl` or `url_of` in `plugin/` |
| crew-rail | 2 modified | met for this change (note 4) | `plan.py` `opener` gives `crit <path>` on the rail's host |
| plan-proposals | 1 added, 1 modified, 1 removed | met | `plan_proposed --open` runs crit, refusing and naming the file when crit is not on the path |
| review-batches | 1 modified | met | `cards.py` batch card, one crit reading link |
| rail-cards | 2 modified | met | the landing's close words name no fleet's timer |
| bolt-teams | 1 modified | met | as rail-cards |
| crew-board | 1 modified | met | `gather.readings_stamp` |
| test-suite | 1 modified | met | `tests/run` refuses unless the crit and flume stubs shadow the real ones |

### card-sessions, "A reading's link names the host's link host"

- The requirement: crew SHALL start a reading listening where the teams file's `link_host` names, "A reading on `localhost` SHALL never be refused for its link, and no variable of the environment crew runs in SHALL move where a reading listens, the link it gives or its port."
- `plan.session_env` (`plugin/lib/plan.py` 13576) carries everything of the caller's but `NOT_CARRIED` and `CRIT_PLACED`: `CRIT_HOST`, `CRIT_PUBLIC_URL`, `CRIT_ALLOW_UNAUTHENTICATED_NETWORK` and `CRIT_PORT`, the variables crit 0.23.3 reads for where it listens, the link it gives and its port (`crit --help`, Environment). It leaves the caller's environ unchanged.
- Both places crew runs crit for a reading take it: `session_open`'s start (13639) and the crit call at 13142. The proposal's opener (8388) runs crit on the rail's host for the user, not as a reading.
- With none of the four set, crit 0.23.3 on this host started with `session_open`'s arguments listens on 127.0.0.1 and gives `http://localhost:<port>` (probed at 32b1d905); `reading_listen` gives `--host <link_host>` for a named host, and `-p` crew's port.
- Scenario "An environment naming crit's listen host, link or port": `tests/py/test_card_commands.py` `test_an_environment_naming_crits_place_reaches_crit_with_none_of_it`, the four dropped, `CRIT_AUTH_TOKEN` carried, the caller's environ unchanged, and the port 19432. `tests/py/test_cards.py` `TestSessions`: a conductor's `CRIT_PORT` does not reach crit.
- Scenario "An environment naming a port" agrees: the reading starts on the first free port of crew's range, which `-p` gives.

### Notes

None of these alone would stop the archive.

1. **Two card-sessions scenarios are carried out by the code but pinned by no case.**
   - "Ended unfinished … the next session is a new one": `session_open` sets the old reading aside, and `set_aside` removes crit's `reviews/`. No case starts a second reading after an unfinished one.
   - "Main moved since the bolt was cut": `land_facts` takes the base as the merge-base of the bolt and main. `tests/py/test_landing.py` passes the base in directly.
2. **Around a reading's start:**
   - A start crit never acknowledges is ended by `card_stop` and `crit stop`, not by a recorded process group.
   - `reading_processes` checks that a pid leads a session, not the session it was started as.
   - `CRIT_STARTED` does not match crit's "Restarted crit daemon at …" line.
3. **Stale wording in the card-sessions delta.** "A landing's card raised without its reading names how its conductor starts it" still names "the bolt's conductor" and "the merge's wait". The code names main-level ops, and there is no merge wait. The main spec said the same before this change.
4. **The rail draws no row for a unit in review**, before or after this change. crew-rail's "A unit in review is a row…" was unbuilt before it.
5. **Two docstrings still say "the fleet's timer"**: `plan.py` 13739 and `gather.py` 543. Neither reaches output, and `t-word` passes.
6. **Rules the design departs from.** `briefs.9` (a Plannotator session) and `tests.1` (the runner shadows `plannotator`) still say so in `docs/architecture/`. The design agent amends them after the landing (`docs.7`).

## Archive

Archived with `openspec archive crew-names-no-host --yes`, its specs applied to `openspec/specs/`, in the commit after this report's.

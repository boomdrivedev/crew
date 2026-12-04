# Verify: crew-names-no-host

Verified on `change/crew-names-no-host` at 2575af52 on 2026-12-04. The branch was cut from `bolt/a-developer-runs-crew-on-their-own-mac` and takes in its base at 45eefbbb.

**Verdict: the checks pass and OpenSpec passes, but the work falls short of one card-sessions requirement. The change is not archived. It goes back to its code stage.**

## The checks

The proof follows design's ruling of 2026-12-04, as boomdrive-planner relayed it: the logic tier and the end-to-end tests that name what the change touched, never `tests/suite --affected` or the whole suite. This branch's CLAUDE.md is older and still names `--affected`. A `--affected` run was started first and stopped on the ruling before it reported anything.

The run, from the worktree's root:

```
tests/suite logic contract t-help t-suite t-slot t-cards t-journey-review t-journey-board t-roles t-session-hook \
  t-briefs t-journey-ops t-word t-docs nix:format nix:lint nix:typecheck nix:test
```

Result: **18 passed (17 replayed), 0 failed**, exit 0.

- The end-to-end tests, `contract` and `nix:test` are the ones `tasks.md` names.
- `nix:format`, `nix:lint` and `nix:typecheck` are the `#check-static` tasks sluice's merge gate requires (`.config/sluice.toml`).
- A replay is moon's archive of a pass on identical inputs on this host (`tests.10`). `contract` ran fresh.

## OpenSpec

Run in crew's devenv shell, openspec 1.14.3:

- `openspec instructions apply --change crew-names-no-host --json`: state `all_done`, 23 of 23 tasks complete, none remaining.
- `openspec validate crew-names-no-host --strict`: `Change 'crew-names-no-host' is valid`.

## The shortfall

**card-sessions, "A reading's link names the host's link host", is not met when the caller's environment names crit's listen host or public URL.**

- The requirement: crew SHALL start a reading "listening where the teams file's `link_host` names: on loopback for `localhost` … A reading on `localhost` SHALL never be refused for its link."
- `plan.session_env` (`plugin/lib/plan.py` 13568) passes every caller variable to crit except `NOT_CARRIED`. That includes `CRIT_HOST`, `CRIT_PUBLIC_URL` and `CRIT_ALLOW_UNAUTHENTICATED_NETWORK`, which crit 0.23.3 reads (`crit --help`, Environment).
- For `localhost`, `reading_listen` gives crit no `--host`. Nothing then overrides a caller's `CRIT_HOST`, and nothing ever overrides `CRIT_PUBLIC_URL`.
- Probed on this host with crit 0.23.3, using the arguments `session_open` gives crit (`<file> --no-open -p <port> -o <dir>`), on ports outside crew's range:
  - `CRIT_PUBLIC_URL=http://elsewhere.example:9`: crit refuses, `refusing unauthenticated network exposure (public URL "http://elsewhere.example:9").`
  - `CRIT_HOST=0.0.0.0`: crit refuses, `refusing unauthenticated network exposure (listen host "0.0.0.0").`
  - Neither set: `Started crit daemon at http://localhost:<port>`, listening on 127.0.0.1.
- So on a `localhost` host whose caller sets either variable, every reading is refused: `crit ended before <key>'s session was ready`. If `CRIT_ALLOW_UNAUTHENTICATED_NETWORK` is also set, crit listens off loopback instead.
- On a host whose link host is a name, a caller's `CRIT_PUBLIC_URL` changes the link crit gives. crew then refuses the reading with "crit gave … the link …, not …", which breaks the scenario "A host on the tailnet".
- `session_env`'s docstring says "no variable of the caller's moves them". The code does not hold to that.
- This change is in the bolt `a-developer-runs-crew-on-their-own-mac`, where crit is the developer's own tool and their shell may well set these variables. No `CRIT_` variable is set on deneb today.
- **The fix** is in `session_env`: drop crit's variables that move where a reading listens or what link it gives (`CRIT_HOST`, `CRIT_PUBLIC_URL`, `CRIT_ALLOW_UNAUTHENTICATED_NETWORK`, and `CRIT_PORT` too, since `-p` already decides the port). Add a logic case next to `test_an_environment_naming_a_port_moves_nothing` in `tests/py/test_card_commands.py`, which today asserts that `CRIT_PORT` passes through (`tests.4`).

## Requirements against the work

One row per capability in the change. Each requirement and scenario was read against the code and the cases that pin it. `plugin/` has not changed since this change's last verify at 710bb9aa. Since then the bolt's base has been merged in (the host module `boomdrive-crew`), `nix/modules/revive.sh` names no fleet, README says crew reads the `link_host` the host module writes, and `tests/py/test_module_file.py` loads `developer.json`.

| Capability | Requirements | Verdict | Where |
|---|---|---|---|
| host-configuration | 6 added | met | `crew.py` `link_host_of`, `deployers_of`, `fleet_of`; `host_instructions` (kind, then stream, then every agent's), `flume_values_of`, `flume_values` (refuses on Flume's words), `standing_text`, `HOST_SAID`; `launch_shell`, whose digest takes the brief alone; no `swancloud`, `devurl` or `plannotator` in `plugin/bin`, `plugin/lib`, `plugin/hooks`, `nix` or `flake.nix`; `t-word` |
| card-sessions | 5 added, 14 modified, 1 renamed, 5 removed | **not met**: "A reading's link names the host's link host" (above); the rest met | `plan.py` `reading_link`, `reading_listen`, `NO_LINK_HOST`, `CARD_PORTS` 19432–19451, `card_port`, `session_open`, `session_env`, `crit_decision`, `card_result`, `end_reading`, `landing_write` / `range_review`, `land_facts` (merge-base of the bolt and main) |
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
5. **Two docstrings still say "the fleet's timer"**: `plan.py` 13730 and `gather.py` 543. Neither reaches output, and `t-word` passes.
6. **Rules the design departs from.** `briefs.9` (a Plannotator session) and `tests.1` (the runner shadows `plannotator`) still say so in `docs/architecture/`. The design agent amends them after the landing (`docs.7`).

## Archive

Not archived, because of the shortfall above.

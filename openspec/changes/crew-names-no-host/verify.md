# Verify: crew-names-no-host

Verified on `change/crew-names-no-host` at 710bb9aa, cut from `bolt/a-developer-runs-crew-on-their-own-mac` (merge-base 9e5390e9, 20 commits), on 2026-12-04.

**Verdict: the checks pass and the work holds. The change is archived.**

## The checks

The proof is the logic tier plus the end-to-end tests that prove what the change touched, run by name. That is boomdrive-design's ruling of about 20:50Z on 2026-12-04, relayed by boomdrive-ops. It replaces `tests/suite --affected` for a change that touches crew's command core, as this one does. A `--affected` run was started first and stopped on that ruling before it finished. Its logic tier had passed by then, 4051 cases.

The run, from the worktree's root:

```
tests/suite logic contract t-help t-suite t-slot t-cards t-journey-review t-journey-board t-roles t-session-hook \
  t-briefs t-journey-ops t-word t-docs nix:format nix:lint nix:typecheck nix:test
```

Result: **18 passed (17 replayed), 0 failed**, exit 0.

- The end-to-end tests are the ones `tasks.md` names.
- `nix:format`, `nix:lint` and `nix:typecheck` are the `#check-static` tasks sluice's merge gate requires (`.config/sluice.toml`).
- `mod` was not run. `plugin/hooks/status.js` changed only in its first comment, and `plugin/tests/` did not change.
- A replay is moon's archive of a pass on identical inputs on this host (`tests.10`). `contract` ran fresh.

## OpenSpec

Run in crew's devenv shell, openspec 1.14.3:

- `openspec instructions apply --change crew-names-no-host --json`: state `all_done`, 22 of 22 tasks complete, none remaining.
- `openspec validate crew-names-no-host --strict`: `Change 'crew-names-no-host' is valid`.
- Every MODIFIED and REMOVED requirement name is in its main spec under `openspec/specs/`. In card-sessions, one requirement goes through `RENAMED` (from "…a link only its host can open" to "…a host with no link host") and is then modified under its new name.

## Requirements against the work

One row per capability in the change. Each requirement and scenario was read against the code and the cases that pin it.

| Capability | Requirements | Verdict | Where |
|---|---|---|---|
| host-configuration | 6 added | met | `crew.py` `link_host_of`, `deployers_of`, `fleet_of`; `host_instructions`, `flume_values_of`, `flume_values`, `standing_text`, `HOST_SAID`; `launch_shell` (the digest takes the brief alone); `brief_back` for a session's return; `main_tokens` has no `SWANCLOUD_` or `TEAMS_DOORS` token; `tests/t-word.sh` fleet check; `tests/py/test_host_settings.py`, `test_host_instructions.py` |
| card-sessions | 5 added, 14 modified, 1 renamed, 5 removed | met (notes 1–3 below) | `plan.py` `reading_link`, `reading_listen`, `NO_LINK_HOST`, `CARD_PORTS` 19432–19451, `card_port`, `session_open` (`crit … --no-open -p -o`, `--host … --allow-unauthenticated-network` off loopback), `crit_decision`, `card_result`, `crit_comments`, `reading_processes`, `end_reading` (`READING_GRACE` 5 s, SIGTERM then SIGKILL to each process group), `landing_write` / `range_review` (the bolt's range in a repository of its own that reads the kit's objects through alternates), `unopened`, `card_built`; no Plannotator, `PLANNOTATOR_PORT` or `diff_parts` left in `plugin/` |
| crew-flake | 2 added | met | `nix/modules/options.nix` `link_host` (`[A-Za-z0-9.-]+`), `deployers` (`listOf repository`), both unset by default; `nix/tests/files/runner.json` carries both; `nix:test` passes |
| main-level | 1 added, 2 removed | met | `ops.py` `offer_refusal` (checked before anything is recorded), `kit_holding`; `tests/py/test_ops.py`; `t-journey-ops` names its kits in `deployers` |
| operator-agent | 2 modified, 1 removed | met | `plugin/roles/operator.md` *Changing the drives* and *Showing what is running*; `SHOWING` in `crew.py` (a box "opens no page" and gives the URL `crew sites` shows) |
| crew-sites | 1 modified, 1 removed | met | `sites.py` `FLUME_PLACES`; no `devurl` or `url_of` in `plugin/`; only `tests/stubs-sites/portless` left |
| crew-rail | 2 modified | met for this change (note 4) | `plan.py` `opener` gives `crit <path>` on the rail's host and nothing elsewhere; the proposal row's `--open` |
| plan-proposals | 1 added, 1 modified, 1 removed | met | `plan_proposed --open` runs crit in the caller's terminal; when crit is not on the host's path it refuses, naming the file it wrote; the long proposal's card says "Read it all in one crit reading" |
| review-batches | 1 modified | met | `cards.py` batch card, one crit reading link |
| rail-cards | 2 modified | met | `plan.landed_words` and the landings close: "each host's folder follows as that host updates it"; a record card's close ends no reading |
| bolt-teams | 1 modified | met | as rail-cards, the landing's close words |
| crew-board | 1 modified | met | `gather.readings_stamp` stamps the readings folder, which crit's ending writes into |
| test-suite | 1 modified | met | `tests/run` refuses unless the crit and flume stubs shadow the real ones; `tests/lib.sh` and `tests/slot` end a test's crit reading once the test's shell ends |

### Notes

None of these stops the archive. Each one is either pre-existing or a gap in testing, not a requirement the work fails.

1. **Two card-sessions scenarios are done by the code but pinned by no case.**
   - "Ended unfinished … the next session is a new one": `session_open` sets the old reading aside, and `set_aside` removes crit's `reviews/` under `-o`. No case starts a second reading after an unfinished one.
   - "Main moved since the bolt was cut": the range's base is `land_facts`' merge-base. `tests/py/test_landing.py` passes the base in directly, so no case shows it is the merge-base. Task note 2.3 asked for that case.
2. **`session_env` passes the caller's `CRIT_HOST` and `CRIT_PORT` through to crit.**
   - Its docstring says no variable of the caller's moves the port or the listen host. `-p` does override `CRIT_PORT`. But for a `localhost` link host crew passes no `--host`, so a caller's `CRIT_HOST` would move crit off loopback, and crew would then refuse the reading on the link mismatch.
   - Neither variable is set on deneb. Dropping both in `session_env` fixes it.
   - Also around the start:
     - A start that crit never acknowledges is ended by `card_stop` and `crit stop` rather than by a recorded process group.
     - `reading_processes` checks that a pid leads a session, not the session it was started as.
     - `CRIT_STARTED` does not match crit's "Restarted crit daemon at …" line.
3. **Stale wording in the card-sessions delta.** The requirement "A landing's card raised without its reading names how its conductor starts it" keeps the main spec's "the bolt's conductor" and "the merge's wait". The code says "main-level ops starts it with crew card session land/<bolt>", and there is no merge wait (`crew card wait` is refused). The code was the same before this change. The delta changed only "plannotator" to "crit" and dropped "on the tailnet". The design agent can fix the wording when it reconciles the spec.
4. **The rail draws no row for a unit in review**, at this change's base or after it, since on `teamless/deneb` a bolt's work runs in Flume's places. crew-rail's "A unit in review is a row…" was unbuilt before this change. The delta only moves its open command to crit, which `opener` gives.
5. **Three docstrings still say "the fleet's timer"**: `plan.py` 5362 (the landing's close), `plan.py` 13730 and `gather.py` 543. They hold no `swancloud`, `devurl` or `plannotator`, so `t-word` passes, and none reaches output.
6. **Rules the design departs from.** The design names `briefs.9` (a Plannotator session) and `tests.1` (the runner shadows `plannotator`) as rules it departs from on record 0071. Both still say so in `docs/architecture/`, for the design agent to amend after the landing (`docs.7`).

## Archive

`openspec archive crew-names-no-host --yes` applies the change's specs, `host-configuration` new among them. The archive is committed on `change/crew-names-no-host` with this report.

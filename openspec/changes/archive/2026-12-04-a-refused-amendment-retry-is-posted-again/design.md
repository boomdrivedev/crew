# Design

## Context

**What happened.** boomdrive's proposal 165, approved on 2026-12-04, amended `the-quick-start-is-one-line-for-an-agent` while its place was in code. The approval appended request 2598, a retry of construct with the amendment's words (`plan.amend_place`). deneb's runner answered it at 23:22:46Z: `Outcome: refused`, with Flume's words "… of the stage code is live and has begun, and a retry never ends a working session; end it first with flume stop …, then retry". Nothing in crew reads a refused retry, so the place's stages ran through to verify with the old words. At 23:28:14Z the runner carried the place with every stage delivered, waiting on a submission hold that main-level ops had put by hand "until the planner's next retry carries the new words". That retry could come only from a new amendment the user approves again (read on `boomdrive/main` and `boomdrive/runner/deneb` of afterthought/crew-state, 2026-12-04).

**When Flume takes a retry.** flume's `retry_answering` (crates/flume-core/src/acts.rs, read at boomdrivedev/flume main 9670ba64) refuses a retry while the place's live agent runs a stage that is `Started` or `Begun` (`working`; clauses 49 and 50). Otherwise it ends that agent first, and refuses only if the agent is not quiet and the retry is not forced (`end_agent_at`, "is not quiet; ask again forced to end it"; clause 31). It refuses a place whose work is over, and a stage the kind lacks, for good. Flume's status gives each stage's state. `StageState::running` is `starting`, `started`, `begun` and `stuck` (crates/flume-seams/src/held.rs). A place whose stages have all delivered, that stopped short, is held, lost its agent or waits for room runs no stage, so a retry then ends no working session. A retry naming construct starts construct afresh with its words, the later stages then running again, and ends a hold on the submission (clauses 49 and 130).

**How crew already asks again.** `runner.base_drop_due` asks a base place's refused drop again once nothing on its branch is live, once for each refusal. The rail's read posts holds by one plan write in ops's name (`sweep_waits`, `holds_post`), judged again at its tip. This change follows both.

**Area pages this change touches:** `plan.md` (`plan.6`, `plan.15`), `core.md` (`state.1`, `read.1`, `read.2`, `code.7`, `code.8`, `roles.5`, `roles.6`), `tests.md` (`tests.4`, `tests.6`, `tests.11`), `docs.md` (`docs.6`, `docs.7`). No rule page is edited (`docs.7`). `plan.15` already asks for what this change builds: the approval's act reaches the place, and nothing waits on anyone remembering.

## Goals / Non-Goals

**Goals:**
- An approved amendment reaches its place once no stage of the place runs, after Flume refused its retry while one did, with no word of the user's asked again.
- Each refusal leads to at most one retry asked again.

**Non-Goals:**
- Stopping a working agent so the retry can land at once. crew talks to the runner only through its requests, and has no stop act. Ending a working session is the operator's word (Flume's clause 31).
- Holding the place's submission while the retry is owed. The runner takes a hold only of a bolt's base place. A place whose stages run through to landing with no carry between them takes no amendment, as a merged unit takes none (`plan.6`).
- Asking again any retry but an amendment's.

## Decisions

### 1. An amendment's retry is known by crew's own words

`plan.again_words` gives every amendment's retry its closing words, which begin with `runner.AMENDED`, " This unit's intent was amended by ". A retry of construct whose words hold them is an amendment's (`runner.amendment_retry`). The words are crew's own, made in one place and read in one place. Not taken: a field on the retry request, which would change `requests.rec`'s descriptor that the runner writes against (Boomdrive's `crates/boomdrive-crew`); a run-record field linking the approval's entry to its request, which a pure decision over the requests and the runner's reads would then have to read too; asking again every retry refused while a stage ran, which would start a stage again with an answer the place no longer waits on, since `crew answer` asks only of a place that stopped short or waits.

### 2. Due once its refusal was for the live agent alone and the place now runs no stage

`runner.amendment_retries_due(requests, reads)`, a decision of facts (`code.7`), returns a retry for each standing launch of a unit whose newest amendment's retry meets three tests:

- The runner that took the launch answered it refused in words naming the live agent alone (`LIVE_REFUSALS`: Flume's "a retry never ends a working session" and "is not quiet; ask again forced").
- Flume's status of the place was carried after that refusal: the place record's `At` is later than the answer's.
- The status reads the place live with no stage in a running state: `flume_facts` gains `running`, the stages whose state is in `RUNNING`, None where the status lists no stages.

The retry asked again names the same launch, the same stage and the same words. The newest amendment carries the plan's newest intent. A retry asked again and not yet answered becomes the newest amendment's retry, so it asks none. A retry refused again is asked again only after a later carry shows no stage running. Anything crew can't read asks nothing (`read.1`, `read.2`): an unread runner, a status that is no JSON or lists no stages, an `At` crew can't read, or a place being made or over. Not taken: the current stage's state alone, which a status naming the current stage beside a running one would misread; `stage_of`'s words (needs, waits, queued, submitted), which leave out a place whose stages have all delivered and whose submission is held, which was proposal 165's case.

### 3. The rail's read asks it, by one plan write in the planner's name

`sweep_retries` runs in `rail_read`'s sweep after `sweep_waits`, on the drive's main machine alone, as the holds do. It asks again only when the read's requests and runners give a retry due. `retries_post` makes one plan write in `<label>-planner`'s name. Its change, `retries_change`, judges again at the tip it is applied to (`plan.1`, `state.1`), so a retry another read appended since is the newest and asks none. Each retry is one `unit.retry` entry on the unit and its bolt, naming its `Request` and none of its words (`record.3`). The rail's text names what the sweep did (`retries_said`). The planner's name, because amendments are the planner's (crew-board, the planner's band). Not taken: main-level ops's name, which the holds and lands take because a landing is ops's (`plan.16`); a plan write of any kind asking it, as `base_drops` does, which on a quiet drive could wait for hours, while the host's follower reads every time the runner carries a place.

### Departures

None.

## Risks / Trade-offs

- **A place that runs through to landing takes no amendment.** If no carry shows the place with no stage running before its submission lands, the retry is never asked again and the merged unit is not amended (`plan.6`). With the submission held, as proposal 165's was, the carry shows it waiting and the retry is asked. Holding a place's submission while an amendment is owed would need the runner to take a hold of a unit's place.
- **A retry can still find a stage started.** Between the carry and the runner's carry of the retry, Flume may start the next stage. The retry is then refused again with the same words and asked again at the next carry with no stage running. The runner carries a place on each change of its status, so this costs one more refusal, not a loop.

## After deploy

None: the decision, the write and the sweep are proved by the logic tier on Flume's own status shapes, and the brief by `t-briefs`.

## Task notes

**1.1** `plugin/lib/runner.py`: `AMENDED`, `LIVE_REFUSALS`, `RUNNING`, `amendment_retry`, `instant` and `amendment_retries_due` after `amending`; `flume_facts` gives `running`. `plugin/lib/plan.py`: `again_words` builds both forms of its words from `runner.AMENDED`. `tests/py/test_refused_amendment.py` holds `TestDue`, on flume 0.3.6's `code`, `sent-back`, `submitted`, `stopped-short`, `on-hold`, `stalled`, `queued`, `landed` and `dropped`. It also holds `TestTheAmendmentReachesItsPlace`, the regression whole: an approval of proposal 4 amending `a` in code, its retry answered refused in proposal 165's words, nothing asked while code runs, and the same retry asked again in the planner's name once every stage has delivered.

**1.2** `plugin/lib/plan.py`: `retries_change`, `retries_post`, `CardActs.post_retries`, `sweep_retries` and `retries_said`; `rail_read` sets `read["retries"]` after `read["waits"]`; the rail's text adds `retries_said`'s lines after the holds'; `labels_of` narrows `retries`. `tests/py/test_refused_amendment.py`'s `TestRetriesWrite` and `TestSweepRetries` cover them.

**1.3** `plugin/roles/planner.md`'s amendment paragraph says crew asks a retry Flume refused while the place's stage was live again itself once no stage of the place runs, so the planner retries nothing by hand. `tests/t-briefs.sh` pins the phrase (`tests.6`). README's plan-writes sentence says the same.

**1.4** The specs, with this change's deltas applied by its archive, hold to `openspec validate --specs --strict` (`t-specs`).

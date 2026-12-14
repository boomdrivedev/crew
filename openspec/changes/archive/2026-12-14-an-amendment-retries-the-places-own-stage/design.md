# Design

## Context

**What happened.** On Amy's drive, vpp's planner amended two running units by proposals the user approved. Each approval appended a retry, requests 43 and 44, that named the stage `construct` (`plan.amend_place`, crew main cfc002da). The runner carried each retry to `flume retry --stage construct`. Flume refused both, because the place of a change of Flume's current kind has no stage `construct`. The units then submitted the builds made for their old intents (signal 2026-12-14-vpp-ops-0ecad714/01, recorded by vpp ops and sent on by boomdrive-design).

**What a place's stages are called.** Flume owns a kind's stages and their names, and crew reads them only from Flume's status, as the runner carries it (`read.2`). Flume 0.3.6's change kind ran `construct`, `code` and `verify` (tests/py/flume-0.3.6/). Flume 0.52.0's change kind is a statechart whose stages are sessions, `main.propose#1/1`, `main.apply#1/1` and `main.verify#1/1`, read on mac-studio on 2026-12-14 (tests/py/flume-0.52.0/). The status lists the stages in the kind's order, and in 0.52.0 lists each one only once the place reaches it. Its `current` names the stage the place is at, which is not always one that runs: a change whose propose delivered and whose apply is on hold has `current` `main.propose#1/1`.

**How Flume takes a retry.** `flume retry` takes `--stage` by a name its status lists (crates/flume-core/src/acts.rs `retry_answering`, read at boomdrivedev/flume main 4cce1b21d). With no stage named, it starts the place's current stage, or its first where none is current (`Retry::Current`, `held.current.unwrap_or(0)`; its help: "the current one where none is named"). It refuses a name the kind lacks: "the place … has no stage …". It takes a statechart stage by its path, `main.apply`, only to end a hold on that stage, and refuses it otherwise, naming the stage's sessions (crates/flume-core/src/chart.rs `retry_chart_stage`). The runner passes a retry request's `Stage` to `flume retry --stage` as it is, and passes none where the request names none (Boomdrive crates/boomdrive-crew/src/read.rs, read at boomdrivedev/boomdrive main e3dc5a9d).

**One owner.** Flume owns which stages a kind has and what each is called. The runner owns carrying the request. crew only chooses which of the place's own stages an amendment runs again. It reads that choice from Flume's status, and it names no stage of its own.

**Area pages this change touches:** `plan.md` (`plan.6`, `plan.15`), `core.md` (`read.1`, `read.2`, `code.7`, `code.8`, `roles.5`), `tests.md` (`tests.4`, `tests.11`, `tests.12`), `docs.md` (`docs.2`, `docs.6`, `docs.7`). No rule page is edited (`docs.7`): `plan.15` already asks for what this change builds, an amendment that reaches its place by the approval's own act.

## Goals / Non-Goals

**Goals:**
- An approved amendment of a launched unit reaches its place, whatever stages the place's kind has.
- crew names no stage of a place but one Flume's status gives.

**Non-Goals:**
- Changing which units an amendment reaches, or when its refused retry is asked again (a-refused-amendment-retry-is-posted-again).
- The kits path's `Amended` mark and its stages (`plan.amended`, `CONSTRUCTED`), which read a kit and not a Flume place.

## Decisions

### 1. The retry names the stage that runs, else the kind's first

`runner.retried_stage(place)`, a decision of facts (`code.7`), takes the runner's record of the place and returns the stage that the retry names:

- While a stage runs (`RUNNING`), it returns the place's current stage. Where the current stage is not one that runs, it returns the stage that runs.
- Where no stage runs, it returns the kind's first stage, which is the first stage the status lists. An amendment changes the intent, so the change is written again from its first stage.
- Where the runner has carried no status of the place, or the status lists no stage crew can read, it returns None. The retry then names no stage, and Flume starts its current stage, or its first where none is current.

`flume_facts` gains `stages`: each stage the status lists, by name, in order. It is None where the status gives no list, or where an entry of the list names no stage, so no first stage is guessed (`read.1`, `read.2`).

Not taken:
- Naming no stage always. Flume's current stage is the stage that the place last ran, even when none runs. A place with every stage delivered and its submission held would run verify alone, and its change would not be written again.
- A statechart stage's path, `main.propose`, which Flume takes only to end a hold.
- A table of crew's own from a kind to its first stage, which is a fixed name in another form that a kind's next version breaks.
- Refusing the approval while no status is carried. The approval would then fail for a window of seconds after a launch is answered, and the user would have to approve it again.

### 2. An amendment's retry is known by its words alone

`runner.amendment_retry` reads a retry as an amendment's where its words carry `runner.AMENDED` and it does not name the submission. It no longer tests that the retry names `construct`. A retry asked again keeps the stage it was asked with, or none (bolt-teams: "the same retry again, with its stage and words"), so the re-ask is the same request the approval made.

Not taken: working out the stage again at the re-ask. That would make the re-ask a different request from the approval's. It would also move an amendment that was asked while apply ran back to propose, against Decision 1's choice of the stage that runs.

### Departures

None.

## Risks / Trade-offs

- **An amendment asked while a later stage runs revises the change from that stage.** A retry of apply carries the words "revise the existing change to it", and the apply agent revises the change's artifacts and its code. It does not write the proposal again from propose. Decision 1 takes the stage that runs, as the fix asked.
- **A statechart's first session can be one that has ended.** A change that was sent back to propose has the sessions `main.propose#1/1`, `main.propose#2/1` and later ones, and the retry names the first of them. Flume starts that session again with the amendment's words, and its statechart then goes on as it does after any propose.

## After deploy

None. The decision and the write are proved by the logic tier on Flume 0.3.6's and Flume 0.52.0's own status shapes, and the wiring by `t-journey-plan`.

## Task notes

**1.1** `plugin/lib/runner.py`: `flume_facts` gives `stages`; `retried_stage` follows `amending`, whose docstring names it. `tests/py/test_amend.py`'s `TestRetriedStage` holds each Flume 0.3.6 fixture's stage (`code`, `sent-back`, `construct`, `on-hold`, `submitted`, `held`), each Flume 0.52.0 fixture's (`apply`, `verify`, `apply-on-hold`), a running stage that is not the current one, and None for no carry, an unread carry, a status of another place, no stage list, an empty list and an entry that names no stage. `tests/py/flume-0.52.0/` holds three places recorded from Flume 0.52.0 on mac-studio and trimmed as its README says.

**1.2** `plugin/lib/plan.py`: `amend_place` asks `Stage=runner.retried_stage(place)`. `tests/py/test_amend.py`'s `TestCrossed` holds a unit in code retried at `code`, the vpp regression on the Flume 0.52.0 fixtures retried at `main.apply#1/1`, `main.verify#1/1` and `main.propose#1/1`, a kind whose first stage is `construct` retried at `construct` where nothing else runs, and a place whose status is not yet carried retried with no stage. `tests/py/test_refused_amendment.py`'s regression expects `code`.

**1.3** `plugin/lib/runner.py`: `amendment_retry` reads the words and refuses a retry of the submission. `tests/py/test_refused_amendment.py` asks again a retry of `code`, of `main.apply#1/1` and of no stage, each with its own stage, and reads a retry of the submission as no amendment's.

**1.4** `plugin/lib/plan.py`'s `amendment_lines` says "Flume runs its place's own stage again with the new intent, the one it runs or, where none runs, its kind's first"; the docstrings of `op_unit_amend`, `amend_place`, `amendment_lines` and `again_words`, and the `crew unit amend` usage line, name the place's own stage. `tests/py/test_proposal_life.py` pins the page's words. `tests/t-journey-plan.sh` gives its places stages Flume holds running (`begun`) and expects the approval's retries to name `code` and `verify`, and the user's own to name `verify`.

**1.5** `README.md`, `plugin/roles/planner.md` and `plugin/skills/crew/SKILL.md` say the place's own stage runs again (`docs.2`).

**1.6** The bolt-teams, bolt-plan and plan-proposals specs, with this change's deltas applied by its archive, hold to `openspec validate --specs --strict`.

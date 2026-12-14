# An amendment retries the place's own stage

## Why

On 2026-12-14 vpp ops recorded signal 2026-12-14-vpp-ops-0ecad714/01 on Amy's drive: an approved amendment of a running unit never reached its place. `plan.amend_place` asks the runner for a retry that always names the stage `construct` (crew main cfc002da, v0.77.2, unchanged since 0.73.10). A unit of Flume's change kind now runs the stages `main.propose#1/1`, `main.apply#1/1` and `main.verify#1/1`, so Flume refused each retry: "the place … has no stage construct". In vpp, requests 43 and 44 went this way, and both units submitted the builds made for their old intents. `plan.15` asks that an approved amendment reach the place by the approval's own act. A stage name fixed in crew reaches only a kind that has that stage.

## What Changes

- An amendment's retry names the place's own stage, by the name the runner's carry of Flume's status gives it. It names the stage that runs, or the kind's first stage where none runs. While the runner has carried no status of the place, it names no stage, and Flume starts the place's current stage.
- crew knows an amendment's retry by its words alone, whichever stage it names or none. A retry of the submission is never an amendment's. A refused amendment's retry is asked again with the stage it was asked with, as before.
- The proposal's page, the usage, README, the planner's brief and the skill say that the place's own stage runs again, not construct.
- The plan-proposals requirement for an amendment's page says what the page shows: the unit's bolt and stage, and, on approval, either the place's own stage run again or a launch that Flume has not started dropped and launched again.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `bolt-teams`: an approved amendment of a launched unit is a retry of the place's own stage; an amendment's refused retry is asked again whichever stage it names.
- `bolt-plan`: a unit with a place is amended by its place's own stage run again.
- `plan-proposals`: an amendment's page says that Flume runs the place's own stage again on approval.

## Impact

- `plugin/lib/runner.py`: `flume_facts` gives `stages`; `retried_stage`, new; `amendment_retry` reads the words alone; `amending`'s docstring.
- `plugin/lib/plan.py`: `amend_place` names `runner.retried_stage`'s stage; `amendment_lines`' approval text; the docstrings of `op_unit_amend`, `amend_place`, `amendment_lines` and `again_words`; the `crew unit amend` usage line.
- `tests/py/flume-0.52.0/`, new fixtures recorded from Flume 0.52.0; `tests/py/test_amend.py`, `tests/py/test_refused_amendment.py`, `tests/py/test_proposal_life.py`; `tests/t-journey-plan.sh`.
- `README.md`, `plugin/roles/planner.md`, `plugin/skills/crew/SKILL.md`.
- Unchanged: `requests.rec`'s descriptor and the runner, which passes a retry's `Stage` to `flume retry --stage` as it is, or none (Boomdrive `crates/boomdrive-crew/src/read.rs`); `docs/architecture/` (`docs.7`); `board.agent_views` and crew's mod (`code.8`), since no stage, object or field the views draw changes.

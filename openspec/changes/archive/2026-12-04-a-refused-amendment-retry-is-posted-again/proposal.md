# A refused amendment's retry is asked again

## Why

On 2026-12-04 the user approved boomdrive's proposal 165, amending `the-quick-start-is-one-line-for-an-agent` while its place was in code. crew appended the retry of its construct with the amendment's words, request 2598, and deneb's runner carried it at 23:22:46Z, but Flume refused it: "the agent flume:4665e7dad81e:change--the-quick-start-is-one-line-for-an-agent:code:1 of the stage code is live and has begun, and a retry never ends a working session". crew recorded the refusal and asked for nothing more, so the place went on with the old words. Main-level ops held its submission by hand, and the amendment could reach the place only if the user approved it again. `plan.15` says an approved amendment launches the unit again by the approval's own act, with nothing waiting on anyone remembering. A retry Flume refuses only because a stage is running must reach the place once no stage runs.

## What Changes

- crew knows an amendment's retry by the words `plan.again_words` gives it, and reads the runner's answer to the newest one for each standing launch of a unit.
- When the runner answered it refused for the place's live agent alone, and Flume's status of the place, carried after the refusal, shows it live with no stage running, the rail's read on the drive's main level's host asks the same retry again. The retry names the same launch, stage and words. It is posted by one plan write in the planner's name, and the user is asked nothing again.
- A retry is asked again once for each refusal. If it is refused again while a stage runs, it is asked again once no stage runs.
- Each retry asked again is one `unit.retry` entry naming its request. The rail's text names each retry asked again and each drive whose write was refused.
- The planner's brief and README say crew asks the retry again by itself.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `bolt-teams`: an amendment's retry refused while its place's stage is live is asked again once it is not, by the rail's read in the planner's name.
- `run-record`: an amendment's retry crew asks again is one `unit.retry` entry naming its request.

## Impact

- `plugin/lib/runner.py`: `AMENDED`, `LIVE_REFUSALS`, `RUNNING`, `amendment_retry`, `instant`, `amendment_retries_due`; `flume_facts` gains `running`.
- `plugin/lib/plan.py`: `again_words` builds its words from `runner.AMENDED`; `retries_change`, `retries_post`, `CardActs.post_retries`, `sweep_retries`, `retries_said`; `rail_read` runs the sweep after its holds; the rail's text and `labels_of` carry it.
- `plugin/roles/planner.md`, `tests/t-briefs.sh`, `README.md`.
- `tests/py/test_refused_amendment.py`, new.
- Unchanged: `requests.rec`'s descriptor and the runner's interface, since a retry asked again is a retry as the runner already takes it; `docs/architecture/` (`docs.7`); `board.agent_views` and crew's mod (`code.8`), since no stage, object or field the views draw changes.

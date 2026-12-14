# A sent row survives a later main fix

## Why

On 2026-12-14 the user sent boomdrive's landings card twice with a fix of main ticked: `main--sluices-range-holds-the-sets-sluice` (card req_91f5868d) and then `main--the-set-takes-flume-v0-55-0` (req_937d28fc). Each time ops had launched another fix of boomdrive's main after the card was posted. Each time, `crew card read land/boomdrive` answered "<fix> left the plan since the card was posted, so it is no bolt to land". Ops took the send as dropped and ran `flume retry --submission` by hand. crew's own `main--an-amendment-retries-the-places-own-stage` (req_c9fbd3c1) read the same way, and it landed later with no hand (boomdrive-ops and boomdrive-planner).

The send was never dropped. crew's raise posted each land at once (requests 4759 and 4779, `fix.merge` marked asked, in boomdrive/main's `runs/deneb/2026-12-14.rec`). The read judged each ticked row against the plan's bolts, and the plan never holds a fix of main. So every sent fix of main read "left the plan", and the read never named the land crew had posted. The read of an earlier send left the fix out the same way, saying nothing of it.

## What Changes

- The read of a kit's landings card judges a fix of main's row by the runner's report and the drive's requests, never by the plan's bolts. The fix stands while its launch stands, whatever was launched since. It is gone only once Flume reports it landed, or once its launch is dropped or Flume reports it dropped.
- A fix that stands is named with the land crew posted for it and that land's request, as a bolt is. A dropped fix is said to be no fix to land.
- The read of an earlier send names a fix of main it still lands, at the head Flume's status names its place at, compared by prefix as the raise compares it. Where crew can't read that head, the read says so.
- The raise is unchanged. A case now proves that a send made after a later fix of main was launched posts one land of the sent fix, and keeps its row.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `rail-cards`: the landings card's read names a sent fix of main's land while the fix stands, and says it is gone only once it landed or was dropped.
- `main-level`: a fix of main's send is carried to the runner when another fix of the kit's main was launched after the card was posted.

## Impact

- `plugin/lib/plan.py`: `fixes_now` and `fixes_read`, new; `ticked_gone` takes the fixes; `card_read` and `landings_earlier` read them; `landing_lines` says a gone fix is no fix to land.
- `tests/py/test_card_commands.py`, `tests/py/test_landings.py`.
- Unchanged: the raise (`landings_raised`, `landings_step`, `runner.lands_due`), `requests.rec`'s descriptor, the runner, `board.agent_views` and crew's mod (`code.8`), since no stage, object or field the views draw changes, and `docs/architecture/` (`docs.7`).

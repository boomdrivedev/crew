# A proven bolt asks to land at once

## Why

A bolt due to land on proof waits until someone reads the rail on the main level's host. crew posts its land only at a raise of the kit's landings card, and only the first read of the rail makes that raise. No follower runs on deneb. On deneb on 2026-12-03, green bolts waited 9, 11 and 17 minutes before their land was asked: timber, headwater and boom. A fourth, the Boom-switch bolt, waited 1 h 25 min, also held by a review batch. The user chose on Pending You (req_89619c01fd3c4712930b) to fix it in crew's code: "Fix it in crew's code".

Nothing in the family ran crew's code when the runner reported. The runner reports only by a commit to `<label>/runner/<host>`. Flume hands a place's end only to an agent's pane or an on-demand role's run. boomdrive-design chose the way on, the Boom decision `the-crew-control-plane-runs-crews-command-after-a-report@e613a0eca928`, which rests on the accepted `a-landing-is-never-a-persons-act` and `a-land-is-flumes-retry-of-the-places-submission`. After the runner's crew control plane commits a report whose places changed, it runs `crew _reported <drive>`. That command asks for the landing of each proven bolt that is not held, once for each bolt, and does nothing else.

## What Changes

- **`crew _reported <drive>`**, the runner's call after each report. It reads the drive's plan, `requests.rec`, its runners' branches and its run record. From those alone it decides which kits hold a bolt the report reads proven, not marked to stay, not left, with no hold on its kit or drive and no land of it posted at its head (`plan.reported_due`). It raises only those kits' landings cards on the drive's main machine. That raise forecasts each bolt against main and posts the land on proof, as a raise always has.
- A run after the land is posted finds nothing due and raises nothing. A run whose raise fails, or that can't read a started bolt's stage, is refused naming each, so the runner runs it again after its next report.
- README, the crew skill and main-level ops's brief say the runner's report posts the land, the rail's read still doing so where it comes first.

The runner's half is boomdrive-ops' main fix in boomdrive, with its spec change. Nothing changes on a host until both have landed.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `rail-cards`: the runner's report raises a kit whose proven bolt is due a land on proof.

## Impact

- `plugin/lib/plan.py`: `reported_due`, the decision, and `reported`, the command's act; `_reported` in the parser.
- `plugin/bin/crew`: `_reported` dispatched, and named in the usage.
- `tests/py/test_reported.py`: the logic cases. `tests/t-journey-land.sh`: the regression case, a bolt's proof recorded by the runner posting its land with no rail read. `tests/t-help.sh`: its usage.
- `README.md`, `plugin/skills/crew/SKILL.md`, `plugin/roles/main-ops.md`.

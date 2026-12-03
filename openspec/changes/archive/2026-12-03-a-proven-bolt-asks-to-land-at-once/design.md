# Design

## Context

A proven bolt not marked to stay lands on proof (record 0067, `plan.16`). Only a raise of its kit's landings card posts that land, because the raise is where the bolt is forecast against GitHub's main (Decision 1 of a-proven-bolt-lands-on-proof; `plan.8`). Events hand the raise to the main level's host (`land_hand`), and the rail's read raises each kit holding a bolt due a land on proof (`sweep_moved`, `landings_proven`). No act of crew's makes a bolt proven: the runner reports it. So the rail's read was the first act that could see a proof. Where no one reads the rail, and no follower runs, the land waits.

boomdrive-design's Boom decision `the-crew-control-plane-runs-crews-command-after-a-report@e613a0eca928` fills the gap:
1. After the runner's crew control plane commits a report whose places changed, it runs `crew _reported <drive>`. This is the crew control plane's own way of reporting, not a general hook, and a cloud control plane runs no command.
2. `crew _reported <drive>` asks for the landing of each proven bolt that is not held, once for each bolt, keyed so a second run asks nothing again, and does nothing else. It is an act, not a view.
3. The runner bounds the run as it bounds every child, and the run delays no report, no launch and no other drive. A failed run is logged once for each cause and run again after the next report until it succeeds.

Not taken there: a one-minute follower on deneb, the idle load the family removes and a view that may not act (`state.4`); a land posted at the first crew act that reads the report, which waits on an act no one plans.

This change builds crew's half. The runner's half is boomdrive's.

**Rules this change relies on:** `state.4`, `roles.2`, `roles.5`, `read.1`, `read.3`, `code.2`, `code.3`, `code.7`, `code.9`, `code.11`, `plan.8`, `plan.16`, `plan.21`, `tests.4`, `tests.11`, `tests.12`, `docs.2`, `docs.6`, `docs.7`. No rule changes, so no page under `docs/architecture/` is edited (`docs.7`).

## Goals / Non-Goals

**Goals:**

- A proven bolt's land on proof is posted once the runner reports its proof, with no rail read and no clock.
- A land still waits on everything it waits on now: a mark to stay, a leave, a batch the user has not answered, a forecast conflict and a hold.
- A run that finds nothing due costs a read of the drive's branches and nothing else.

**Non-Goals:**

- A review batch falling due. The decision has `crew _reported` do nothing else. A batch is still reckoned at the rail's sweep, and a land waiting on an unanswered batch waits for the next raise after the user answers it.
- The runner's call itself, which is boomdrive's.
- A send's lands for bolts marked to stay. The raise `crew _reported` makes posts those due as any raise does, but no bolt is raised for a send alone.

## Decisions

### 1. The decision reads the runner's report alone, and the raise decides the land

`plan.reported_due(plan, requests, reads, entries)` is a decision of facts alone (`code.7`). A started bolt is a candidate when the runner reports:
- its base place live;
- every unit and chore of it merged into it, and not every one landed;
- no fix of it in flight, its base place's live landing fix among them (`runner.fixes_in_flight`).

It is due where `proof_due`, the rail's own rule, holds of it at its head: not marked to stay, not left, no land of it posted at that head, and no hold on its kit or drive. The head is the one Flume read the base place at (Flume's status `head`: "The branch's head the facts below were read at"). Where Flume's status gives no head, the bolt is due while it is not marked to stay, no hold stands and no land of it is asked, submitted or waiting as the runner reports it (`runner.landing_outcome`).

`reported_due` reads no kit, so it cannot see a bolt's verification, its batches or its forecast. It only chooses which kits to raise. The raise of each chosen kit's landings card checks all of that before posting the land, as it always has, and `runner.lands_due` bars a second land at a head. So the one owner of posting a land on proof stays the raise (Decision 1 of a-proven-bolt-lands-on-proof).

Not taken:
- **Posting the land from `reported_due`'s facts, with no raise.** It makes no forecast against GitHub's main, so it could land a bolt that conflicts with what main has since landed (`plan.8`).
- **Raising every kit with a started bolt at every report.** Each raise reads every started bolt's row on its host and the card in Pending You. Choosing the kits from the report keeps a report that changes nothing near free.
- **Reckoning the bolt's batches in `reported_due`.** A unit's change counts only once its kit holds it archived, which the decision cannot read without a kit read. A filter stricter than the raise could hold back a land the raise would post. So a bolt waiting on a batch is raised at each report until the user answers, and the raise posts nothing for it.

### 2. `crew _reported` raises where ops's cards are, and says what stopped it

`plan.reported(fleet, a)` reads the plan, `requests.rec`, the runners' branches and the run record, with one fetch of the drive's branch (`plan.12`). For each kit `reported_due` names, it raises the kit's landings card:
- in its own process where this host is the drive's main machine;
- else through `crew _land-card <label> <kit>` there (`code.3`).

It prints each kit it raised and the bolts it raised it for, and says so when none is due. A raise that fails, and a started bolt whose stage it cannot read, are each named in one refusal (`code.2`, `read.1`). Every other kit is still raised (`read.3`). The runner then logs the refusal and runs `crew _reported` again after its next report. `-h` and `--help` print its usage and act on nothing (`code.11`).

It runs no sweep, reckons no batch and posts no hold. What the raise does with the kit's card beyond the land, changing it as the bolts stand, is what every raise of that card does.

## Risks / Trade-offs

- **A bolt waiting on a batch, or forecast as no land at its head, is raised at each report until it changes.** Each such raise posts nothing. The cost is a read of the kit's rows and its card, bounded by the runner's own bound on the call.
- **Flume's head and the head the raise reads can differ for a moment**, as when the kit's folder has not fetched the bolt's newest landing. `reported_due` then raises once more, and the raise posts nothing new, since `lands_due` keys the land on the head it reads.
- **Until the runner's half lands, nothing calls `crew _reported`.** Lands on proof still wait for the rail's read, as before.

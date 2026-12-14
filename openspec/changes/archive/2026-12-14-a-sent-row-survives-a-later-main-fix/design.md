# Design

## Context

**What happened.** boomdrive's run record for 2026-12-14 on deneb (afterthought/crew-state, `boomdrive/main`, `runs/deneb/2026-12-14.rec`) holds each step:

| At (Z) | Entry |
|---|---|
| 16:29 | `fix.start` of `main--sluices-range-holds-the-sets-sluice`, launch 4714 |
| 16:56 | `fix.start` of `main--the-set-takes-flume-v0-55-0`, launch 4723 |
| 17:33 | `card.post` req_91f5868d, `Heads: main--sluices-range-holds-the-sets-sluice@075976f` |
| 17:35 | `card.answer` approved; `fix.merge` asked, land 4759, posted by the read's raise |
| 17:52 | GitHub's main lands the fix (aa31c5b), after ops's `flume retry --submission` by hand |
| 18:02 | `fix.start` of `main--the-publish-job-prints-timbers-refusal`, launch 4762 |
| 18:07 | req_91f5868d closed landed; req_937d28fc posted for `main--the-set-takes-flume-v0-55-0` |
| 18:08 | `card.answer` approved; `fix.merge` asked, land 4779 |
| 18:11 | GitHub's main lands the fix (2bfcf15), after ops's hand retry |

So crew carried both sends to the runner. The read that ops ran said otherwise: `card_read` computed `ticked_gone(ticked, <the plan's bolts of the kit>, landed_since(...))`. A fix of main is never a bolt of the plan, so every ticked fix row read "left the plan". `landing_lines` then left the fix out of what lands and named no land for it. `landings_earlier`, which reads a send whose card has closed, left a fix out with no word, because its `in_plan` set was the plan's bolts too. The later fix of main that ops launched each time did not cause this. The read said the same of any fix of main sent.

**What the runner did.** deneb's runner (Boomdrive 0.55.12) wrote its branch at 17:07, 17:32, 18:04 and 18:37. Each pull acted on the requests it read at its start and answered them at the next write. Land 4738, crew's own fix, posted at 17:14, was answered done at 18:04, and the fix landed with no hand. Lands 4759 and 4779 were still unanswered when ops retried by hand, 17 and 3 minutes after they were posted. How long the runner takes to carry a land is the runner's (`roles.5`). It changes nothing here. crew's read must say the land is posted, so nobody acts on a send twice.

**One owner.** The raise decides which lands a send makes due, by `runner.lands_due` over the fix rows `fix_rows` gives. It never judged a fix by the plan. The read alone did. This change makes the read take the fix's state from where the raise takes it, the runner's report and the drive's requests, with no second rule of its own.

**Area pages:** `core.md` (`read.1`, `read.2`, `code.7`, `roles.5`, `state.2`), `plan.md` (`plan.16`), `tests.md` (`tests.4`, `tests.11`), `docs.md` (`docs.6`, `docs.7`). No rule page is edited (`docs.7`).

## Goals / Non-Goals

**Goals:**
- A read of a sent landings card names each fix of main the send still lands, with the land crew posted for it.
- "Left the plan" is never said of a fix of main. A fix is gone only once it landed or was dropped.

**Non-Goals:**
- The raise's judgment of fix rows (`landings_step`, `fix_rows`), which stands.
- How soon the runner carries a land.

## Decisions

### 1. A fix of main is judged by the runner's report, not the plan

`fixes_now(kit, rows, requests, reads)` is a decision of facts (`code.7`). For each row named `main--<name>`, it reads the launch of `fix/main/<kit>/<name>` that stands (`runner.launch_of`) and its landing as the runner reports it (`runner.landing_of`). It returns `{row: (gone, head)}`:
- `gone` is `landed` where Flume's status, as the runner carried it, has the place over and landed.
- `gone` is `was dropped` where no launch stands, a drop request naming it, or where Flume has the place over and dropped.
- Otherwise `gone` is None and the fix stands, with `head` the head Flume's status names its place at (`runner.base_facts`), or None where crew can't read one.

A landing crew can't read, or a runner crew can't read, is no landing: the fix stands (`read.1`). `fixes_read` gives `fixes_now` the drive's requests and runners (`runner_facts`), and reads them only when a row is a fix of main.

`ticked_gone` takes these fixes. A bolt is judged as before. A fix is gone only as `fixes_now` reads it. A fix that `fixes_now` was not given stands, so no fix reads gone for want of a reading.

Not taken:
- A fix stands while its launch stands in `requests.rec`, read alone. A fix that Flume reports landed would then still read as one to land.
- `runner.main_fixes_waiting`, the raise's list. It leaves off a fix whose runner crew can't read while no land of it stands, so a ticked fix would read gone for want of a reading (`read.1`).
- "Landed" only once GitHub's main holds Flume's commit, as the raise closes a card. The read already says a bolt sluice landed is no bolt to land before crew closes it. A fix Flume reports landed has no land due either, and the raise's close says where main holds it.

### 2. An earlier send's fix of main is read at its place's head

`landings_earlier` adds the fixes that stand to the work it judges, with the head Flume's status names each place at. `sent_left` then compares the send's head with that head by prefix, as `runner.lands_due` compares a fix row's head. A fix is not given to `bolt_work`, which reads a bolt's branch. Where crew can't read a fix's head, `sent_left` names it among what crew can't tell, saying why.

### 3. The read says a dropped fix is no fix to land

`landing_lines` says "<fix> was dropped since the card was posted, so it is no fix to land", and "landed … so it is no fix to land" for a fix that landed. A bolt keeps its words.

## Risks / Trade-offs

- [The read reads the drive's runners] → Only when a ticked or sent row is a fix of main. The raise that the read runs first has already read them in the same command (`runners`, kept by the tips it read).

# Design

## Context

Read 2026-12-03 on deneb at this branch's base, `43a3911a` (crew's main), against boomdrive/main of afterthought/crew-state.

**What happened on 2026-11-19.** boomdrive's run record on deneb holds `fix.merge` on `fix/main/timber/sluice-policy-names-its-signers`, `Outcome: asked`, `Request: 2227`, then at 02:34:53Z a `card.close` of `kit/timber` with `Outcome: Landed or left the plan: main--sluice-policy-names-its-signers.` The runner's line, `boomdrive/2227: land of boomdrive/2178 at …/fix--main--sluice-policy-names-its-signers: done`, is its answer to the land, not a landing. Boomdrive's runner answers an act it carried `done` (`boomdrive-crew` `write.rs`, `Outcome enum held done refused` for acts). The same record holds weir's and boomdrive's cards for `main--format-hashes-only-tracked-files`, closed "Landed or left the plan" at 16:56Z and 17:02Z, while the boomdrivedev App's allowance was spent (signal `2026-11-19-boomdrive-ops-8a7ab8ab/01`).

**What Flume holds after such a refusal.** Flume's `submitted` counts the submit and keeps sluice's refusal as the verdict: `submits += 1`, `verdict: {refused: {reason}}`, `waiting: "the merge queue refused the submission: <reason>"` (flume `crates/flume-core/src/submit.rs` `submitted`, `refuse`). For a place that is not a base place, `waiting_on` is `{act: retry, stage: null, why: submission}` (`status.rs` `waiting_on`). Its submission is no longer held for the caller's send. `runner.landing_outcome` already reads it as `stopped` by Flume, in those words. Nothing read it, because the fix had already left the card.

**Why the fix left the card.** `runner.main_fixes_waiting` listed a fix of main only while its stage read `waits` or `stalled` with its submission held. `landings_raised` built the card's rows and its `in_plan` from that list. `landings_step` reads a ticked row missing from `in_plan` as gone, and closes the card naming each one gone as "Landed or left the plan". So the raise after the land closed the card as soon as Flume released the hold, before Flume had even submitted. Every later raise had no row to show.

**A bolt's close.** `landing_read` and `started_land` record a bolt landed and close it once `runner.landing_of` reads its base place over landed. `Stages.landing` returns that outcome to the views and to the rows. None of them reads whether GitHub's main holds Flume's commit. Flume sets a place over landed only on sluice's verdict landed (`submit.rs`), so Flume's word is right today, but crew checks it nowhere.

**The family.** One tool owns each part, and crew reconciles nothing of its own:

- **sluice** is the merge queue: it lands a submission on GitHub's main or refuses it, in its words.
- **Flume** owns the place and its end. A place is over landed only on sluice's verdict landed. A refusal leaves it waiting on its caller (flume 49, 112, 130).
- **Boomdrive's runner** carries crew's acts to Flume and answers each `done`, `held` or `refused`. `done` says the act was carried, never how it ended.
- **GitHub's main** is the one record every tool shares of what landed, the one crew already reads for a bolt whose work is on main (`plan.21`, record 0062's stopgap as amended 2026-11-12).

crew keeps reading Flume's report of the place, through the runner, and takes a landing as landed only once GitHub's main confirms it. It adds no mechanism of its own (`roles.5`): no wait, no retry, no record of sluice's. A retry is the user's next send, carried to the runner as any land.

**Rules this change relies on:**

- `core.md`: `state.2` (nothing records by hand how far work has got: a fix's state is read from the runner and from main), `state.3` (a kit's main moves only through sluice, and a fix of main lands only on the user's send), `read.1` (what crew cannot read is unknown, never another outcome, and removes nothing), `read.2` (Flume's fields guarded), `roles.2` (a landing runs only on the user's word: a stopped land is posted again only on a new send), `roles.5`, `code.7` (`landed_held` and `fix_rows` are decisions on plain facts; `forge_holds` and `fix_held` are the thin reads beside them), `code.8`.
- `plan.md`: `plan.16`, `plan.18` (main read from GitHub's main in crew's cache, never a host's checkout), `plan.21` (a bolt landed on main is recorded by the first act that reads it). This change departs from its words "as the runner's report reads it": the report alone no longer records a bolt landed, only the report together with GitHub's main holding Flume's commit, or main holding the bolt's work as the rule's stopgap has it. Why: on 2026-11-19 crew took a land's departure from the card as done, and the brief asks that nothing be marked landed until the forge holds it. The rule's page is the design agent's to amend (`docs.7`).
- `tests.md`: `tests.4` (the reproducing cases in the logic tier), `tests.6` (the brief's new words pinned), `tests.11`, `tests.12`.
- `docs.md`: `docs.2`, `docs.4`, `docs.6`, `docs.7`.

## Goals / Non-Goals

**Goals:**

- No bolt or fix of main is marked landed, closed, or taken off its kit's card unless GitHub's main holds its work at the commit it records.
- A land the runner or sluice refused, withdrew or could not submit always comes back on its kit's landings card, in their words.

**Non-Goals:**

- Why the boomdrivedev App spends its allowance. That is sluice's, in signals `2026-11-18-boomdrive-ops-e03d0585/01` and `2026-11-19-boomdrive-ops-7794cbae/01`.
- Recording a fix of main's landing or stop in the run record as a bolt's is. A fix's card reads the runner's report and GitHub's main each time, which is enough to hold and close it.
- Retrying a stopped land without the user's send (`roles.2`).

## Decisions

### Decision 1: a landing Flume reports is landed only once GitHub's main holds its commit

`runner.landed_held(l, held, why)` takes a landing read landed by the runner's report. It returns that landing as is when git answers that GitHub's main holds Flume's commit. Otherwise it returns `unknown`, naming the commit and why. `plan.forge_holds(repo, commit)` asks crew's cache of the kit's repository at main's tip (`main_tip`, `main_holds`), as `Stages.main_landing` already does, and reaches no host (`read.5`). `landing_held` applies it in `Stages.landing`, in `landing_read` and in `started_land`, the three places that turn Flume's word into a close. A landing read on main (`by: main`) is main's own commit and passes. Where Flume's commit is missing, the bolt falls back to the existing reading of its work on main.

*Not taken:* checking only in `landing_read`. `crew bolt land` and the views would then still take Flume's word, and a bolt shown landed with no row would never close.

### Decision 2: a fix of main is carried on its card from its land to its landing on main

`main_fixes_waiting` keeps a fix whose submission waits held, as before. It now also keeps a fix that crew posted a land of, with that land's landing read by `landing_of`, until the runner reports it dropped. It keeps such a fix even when crew can't read its runner: its landing then reads unknown, so a ticked fix is never read as gone for want of a read (`read.1`).

`fix_rows` turns that list into what the card takes:

- **A row, as before,** for a fix waiting held.
- **A row with its box** for a fix whose land was stopped, its facts carrying `stopped`, its head and the runner's or Flume's words. `landings_step` then reads its send as spent and closes the answered card naming the stop. The card that follows has the row ticked as crew proposes.
- **A held row with no box,** in Flume's words, for a fix Flume's verdict refused. Flume runs its fix round, and the fix's next delivery brings back its box.
- **No row, but a name in `landing`,** for a fix in flight: asked, submitted, unknown, or reported landed at a commit main does not hold. The raise adds these names to `in_plan`, so the answered card is left while it lands. No land is posted for it, since `lands_due` skips those outcomes.
- **An entry in `landed`,** with Flume's commit, for a fix reported landed whose commit GitHub's main holds. The raise adds it to the bolts read landed, so the close says `Landed on GitHub's main: main--<name> at <commit>`.

*Not taken:* a row with its box for a fix in flight. A row needs Flume's head, which an unread runner does not give. Without a head, `fix_row` holds the row, and the card would close as held while the fix lands.

### Decision 3: main is read only for the fixes the card carries

A drive keeps every fix of main's launch for as long as it stands. afterthought's requests hold 42 of swancloud's. So `landings_raised` reads GitHub's main only for the fixes that Flume reports landed and that the card shows, or that a standing send ticks. A fix no card carries has nothing to close, and `fix_rows` leaves it out. The rail's line leaves out a fix Flume reports landed, since a view closes nothing.

*Not taken:* reading main for every fix Flume reports landed. That costs two git calls a fix at every raise, growing with the drive's history.

### Decision 4: a stopped fix's spent send holds nothing

`landings_sent` gives the sends a closed card kept, less those the run record holds spent by a recorded stop (`send_spent`). The rail's read uses the same to tell whether a send still holds a row (`unoffered`). A fix's stop is read, not recorded, so its send would still count as standing in two places:

- **The raise.** `rows_unsent` would take the stopped fix off the card that follows, and no card would ask for it. So the raise leaves out of the standing sends each fix whose row reads stopped. Its newest land spent the send that posted it at its head, and `lands_due` already posts no land on that send again.
- **The rail's read.** Nothing would raise the kit's card after the stop: a bolt's stop is recorded by the read that finds it, which raises the card, and a fix has no such read. So the rail's line of a fix carries `stopped`, and `landings_unoffered` counts a stopped fix as spent: on the answered card that ticked it, and on a closed card's kept send. The read then names the fix unoffered and raises the card, whose raise closes it naming the stop.

*Not taken:* recording a fix's stop in the run record as a bolt's is, so `send_spent` would read it. That needs a read of every fix's landing at the follower's sweep, with its own write, for a fact the runner's report already gives each read.

### Decision 5: a fix's own words in the close

The close says a fix's stop is "nothing of the fix's", where a bolt's is "nothing of the bolt's". A held fix keeps no send in the close. A bolt's held send promises that it lands once a take-main fix moves its head, which is not how a fix comes back: the close says instead that a card asks for it again once it can land. `cards.fix_said` and `stopped_said` give a stopped fix's row the same words.

## Risks / Trade-offs

- [The follower's tip of main lags a landing by up to its clock's minute] → In that minute, the views read a just-landed bolt unknown, naming Flume's commit. A command fetches main itself, so the next raise or sweep closes it.
- [A fix re-held after a fix round keeps an old land in `requests.rec`] → While it waits held, its row comes from that wait, as before. Only a stop the runner answered for its newest land marks it stopped.
- [The runner's second land for a stopped fix] → Posted only on a new send, as for a stopped bolt. How Flume answers a retry of a fix place is Flume's, and the runner carries it as any land.

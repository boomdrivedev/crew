# A landing is done only once main holds it

## Why

On 2026-11-19, the user sent timber's fix of main `sluice-policy-names-its-signers` on boomdrive's landings card. crew posted its land, request 2227, at 02:34:53Z, and in the same minute closed the card: "Landed or left the plan: main--sluice-policy-names-its-signers." The runner answered the land `done`, which means it handed the land to Flume. Flume then submitted the place, and the merge queue refused it: the boomdrivedev App's GitHub allowance was spent. The place waited on its caller to retry. Its work was on no main, it had no card, and nothing would ever retry it (signal `2026-11-19-boomdrive-ops-ef02bb34/01` on boomdrive/main of afterthought/crew-state). The same day, crew closed weir's and boomdrive's cards the same way for `main--format-hashes-only-tracked-files`, while the allowance ran out again (signal `2026-11-19-boomdrive-ops-8a7ab8ab/01`). afterthought-design put it first among the hand-offs on its punch list.

A fix of main is a row of its kit's landings card only while its submission waits held (`runner.main_fixes_waiting`). When the runner carries the land, Flume releases the hold. The fix drops out of the rows and out of the card's `in_plan`. The raise then reads the ticked fix as gone and closes the card naming it as landed or left the plan. Nothing reads the land's outcome after that. A refusal at submit, a withdrawal or a stop by the runner therefore never brings it back.

A bolt's close has the same gap, with less at stake: crew records a bolt landed and closes it on Flume's word alone. It never reads whether GitHub's main holds the commit Flume names.

## What Changes

- **A fix of main stays on its kit's card until GitHub's main holds it.** A fix whose land crew posted is read from its landing (`runner.landing_of`) until the runner reports it dropped. While its land is in flight, it has no row, but it holds the answered card open. A land that the runner or Flume stopped gives the fix its row back, with its box, saying what stopped it in their words. A refusal at submit is one such stop. The send that ticked it is spent, the card closes naming the stop, and the card that follows asks for the fix again. A land that Flume's verdict refused holds the row with no box, in Flume's words.
- **A fix of main leaves its card as landed only once GitHub's main holds the commit Flume reports.** crew reads crew's own cache of the kit's repository for this, only for the fixes the card shows or a standing send ticks. The close then says `Landed on GitHub's main: main--<name> at <commit>`.
- **A bolt is recorded landed and closed only once GitHub's main holds Flume's commit.** Until then, its landing reads unknown, naming the commit and why. Its landing's read records nothing, `crew bolt land` refuses, and the views say why. Its work being on main ("A bolt whose work is on its kit's main reads landed") still closes it as before.
- The rail's line for a fix of main says how its landing stands once its submission no longer waits held: in flight after its request, stopped in the runner's or Flume's words, or refused. A stopped fix counts as a spent send in the rail's read, so the read raises its kit's card after the stop.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `bolt-teams`: a landing is landed only once GitHub's main holds it.
- `rail-cards`: a fix of main's land that did not land comes back on its kit's card.
- `crew-rail`: a fix of main stays on its kit's row until GitHub's main holds it.

## Impact

- `plugin/lib/runner.py`: `landed_held`, and `main_fixes_waiting`, which now carries each fix whose land crew posted, with its landing.
- `plugin/lib/plan.py`: `forge_holds`, `landing_held`, `kit_repository` (out of `main_repository`), `fix_rows`, `fix_held`; `Stages.landing`, `landing_read` and `started_land` take Flume's word only once main holds its commit; `landings_raised` holds a fix in flight and reads a landed one on main; `landings_step` gives a fix's stop and hold their own words; `main_fix_line` and `rail_rows` carry a fix's stop, which `landings_unoffered` counts as spent.
- `plugin/lib/cards.py`: `fix_said` and `stopped_said` say what stopped a fix's last landing.
- `plugin/roles/main-ops.md`, `README.md`: when a fix of main's row leaves, and what a stopped land does.
- `tests/py/`: logic cases, and two Flume fixtures of a land refused at submit. `tests/t-briefs.sh`: a pin on the brief's new words.
- No command's usage changes (`docs.2`). The board's ledger reads a bolt's landing through `Stages.landing`, so a landing Flume reports at a commit main lacks reads unknown there, an outcome `board.agent_views` and `plugin/hooks/status.js` already draw. No shape they read changes (`code.8`). `docs/architecture/` and `docs/adr/` are not edited (`docs.7`).

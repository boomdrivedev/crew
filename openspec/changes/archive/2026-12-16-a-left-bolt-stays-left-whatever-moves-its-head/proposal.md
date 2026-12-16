# Proposal

## Why

On 2026-12-16 main-level ops recorded the person's words in its pane leaving bolt `agents-reach-vendors-through-the-drives-gateway` at its head c5e01ff (`bolt.leave`, 20261216T174405Z, deneb's run record of boomdrive/main). Flume's landing fix `agents-reach-vendors-through-the-drives-gateway-3` then took main into the bolt and moved its head to 0f2efb6. crew's sweep posted a land on proof in boomdrive-ops' name (`bolt.submit`, 20261216T180922Z, request 5489), and the bolt landed on boomdrive-cloud's main as #720, against the person's word. `sluice-runs-a-pool-by-its-own-action`'s leave at eca5d82 lapsed the same way when two fixes moved its head.

`plan.left_now` and `plan.left_of` keep a leave only while the bolt stands at the head it was recorded at (`at_head`), and the specs say so: rail-cards "A bolt the user left stays left until they tick it" ends a leave "until its head moves", and main-level "A stop is recorded holding none of the user's words" ends a stop "when its head moves". Once the head moved, `lands_by` read the bolt as not left and the raise posted its land on proof. While the fix ran, the rail even promised it: "crew asks the runner once none is".

boomdrive-design ruled on 2026-12-16 that a bolt the plan keeps off its base is a manual bolt, which lands only at the head an approval names (`a-bolts-landing-policy-is-auto-or-manual-and-its-approval-is-signed@0d07577fe5e1`, `a-landing-is-never-a-persons-act@8915e4e81ed3`); a leave keyed to one head is a weaker way to say "manual".

## What Changes

- A bolt the user left, by `crew bolt leave` or by clearing its row on a send, stays left across every move of its head, a fix, a take of main or Flume's landing fix, until it lands. No land of it is posted on proof: the raise reads it left, and the plan write re-checks the leave at the tip.
- A left bolt lands only on the user's send of its row on its kit's landings card, and only at the head that send named, read when crew carries the land. A send for an earlier head approves no later one, its own work unchanged or not: no land is posted, and the card that follows asks for it again, saying what changed. The user's tick lifts no leave.
- The rail's land line, `crew bolts` and the landings card say the bolt is left and lands only on the user's send at its head now. The rail drops "crew asks the runner once none is" for a left bolt.
- A bolt not left lands as now: on proof, or on a send that stands for its own work.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `rail-cards`: a left bolt stays left whatever moves its head; a send lands it only at the head it named; a send standing for a bolt's own work is for a bolt not left; a left row's consequence once ticked.
- `main-level`: a stop ends only at the bolt's landing.
- `crew-rail`: a left bolt's land line says it lands only on the user's send at its head now.
- `bolt-teams`: `crew bolts` says a bolt the user left lands only on their send at its head now.

## Impact

- `plugin/lib/plan.py`: `left_marks`, `left_now`, `left_of`, the new `left_work` and `left_line`, `landings_raised`, `lands_change`, `send_stands`, `work_said`, `card_stand`, `lands_by`'s words, the rail's land line, `landings_earlier`, `bolts_data`, `bolts_text`, `bolt_leave`'s output.
- `plugin/lib/runner.py`: `send_stood`.
- `plugin/lib/cards.py`: the landings card's words for a left row.
- `plugin/roles/main-ops.md`, README, `plugin/skills/crew/SKILL.md`, `plugin/bin/crew`'s usage.
- No other tool changes: Flume, sluice and the runner carry crew's land as before. Rollway's signed `BoltApproved` is the family's end state for a manual bolt; crew's left bolt is its stand-in until crew's drives move to Rollway.

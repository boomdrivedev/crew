# Proposal

## Why

boomdrive-cloud's bolt `each-accounts-ledger-is-one-object` landed on main as #422 while batch 219 still waited on the user. Batch 219 held the bolt's last change, `a-hosts-removal-is-signed-by-the-member-who-removes-it`. The rule is that a bolt lands only once each change of it has been in a batch the user has answered (briefs.12). crew applies that rule in its own rows, but nothing of it was on the bolt's base place.

The run record of boomdrive/main shows the sequence. crew's land on proof of the bolt, request 4480, was refused in conflict with main at 21:14Z on 2026-12-13. Flume ran its three landing fixes, and the base place waited on its caller. More units then landed on the bolt, the last of them in batch 219. crew's rail read the bolt as waiting on the user's answer to batch 219. But its hold of the base place (`runner.hold_due`) counted the refused land as a land that still stands, so crew posted no hold. After a take of main landed on the bolt (sluice #421), ops ran `flume retry <bolt place> --submission`, and the bolt landed.

## What Changes

- A land that the merge queue refused no longer holds back crew's hold of the bolt's base place. After the refusal the place waits on its caller again, as after a stop, so a bolt whose change waits on a batch is held under the batch's words. Flume's status says what the place waits on. Once the user answers the batch, the wait ends, and crew ends its hold as it does today.
- `crew answer` naming a bolt's base place is refused while a review batch holding a change of the bolt's units waits on the user's answer. The refusal names each batch and how the user answers it.
- README says that a bolt's place is retried only through crew, and that a direct `flume retry` of the place skips the batch's guard.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `bolt-teams`: a refused land holds back no hold of a waiting bolt ("A waiting bolt's hold is posted once for its words, and again as its bound nears"), and an answer to a bolt's base place is refused while a batch of its work waits.

## Impact

- `plugin/lib/runner.py` (`hold_due`), `plugin/lib/plan.py` (`answer_place`, and the decisions `batches_waiting` and `batch_retry_refusal`).
- README (the paragraph on waiting holds and the one on `crew answer`) and `plugin/skills/crew/SKILL.md` (the row for `crew answer`).
- No other tool changes. Flume's hold of a submission is lifted by any retry that names it (flume 47, 49, 203), and Boomdrive's runner carries crew's hold only as a hold of the waiting move. So a direct `flume retry` stays possible, as boomdrive-design ruled on 2026-12-14.

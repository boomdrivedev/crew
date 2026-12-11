# Design

## Context

A card crew posts under a row's key goes to Pending You with an idempotency key, `<key>@<label>` for its first card and `<key>@<label>:<n>` after (`cards.post_key`). Pending You gives a key's card back as long as it keeps it, so each new card takes the key's next revision. `post_key` counted that revision, each time, from the cards posted under the key in `cards.host_entries`, this host's run record of the last `cards.DAYS` (30) days. Since bafb266 it also counted each post Pending You gave back.

That count is a window, not a record. The proposal's replay of deneb's record shows the count fall by 7 at 2026-12-10's midnight and by 6 at 2026-12-11's, the posts of `land/swancloud` on 2026-11-09 and 2026-11-10. From 2026-11-08 on, the host's whole record holds 122 distinct cards of the key in afterthought-ops's name, as many as the revision its newest, `req_695ad171`, was posted under; the window's count fell as low as 112.

Rules relied on: `read.1` (crew never takes a revision it cannot tell is free: it reads further, or moves past what it knows), `code.7` (each decision a function of facts: `key_revision`, `spent_revision` and `revision_of` read entries alone; `Acts.spent` is the read), `record.1` and `record.4` (a post's entry is appended after the act and never rewritten; the field is one more on it), `record.3` (the revision is a number of crew's own), `state.4` (the revision is read from the run record, no state beside it), `tests.4` and `tests.11` (the cases in the logic tier, the descriptor's in the contract tier). Area pages touched: `plan.md` (`plugin/lib/plan.py`), `record.md` (`plugin/lib/record.py`), `tests.md` (`tests/`), `docs.md` (this change).

## Decisions

### 1. Each post keeps the revision it asked, and the newest carries the key's revision forward

`card_posted` records `Revision: <n>` on the `card.post` of a card it posted, and on each post Pending You gave back. `key_revision` asks the revision after the highest the entries show spent (`spent_revision`): each post's `Revision`, the revision a given back's words name (`given_said` has named the key asked since bafb266), and, for posts recorded before either, the count of the key's cards and of given backs with no revision. A card still open under the key keeps its own revision where its post recorded one, so a second post gives it back.

Since each ask is past the newest recorded revision, the newest post in the thirty days always holds the key's highest. The window stays thirty days: it is what a card's reader keeps (`cards.DAYS`), and the key's revision no longer depends on how much of the key's history it holds.

Considered: widening `cards.DAYS`. That moves the cliff, a key's cards still leave at some midnight, and every card read pays for the wider window.

Considered: a file of each key's revision beside the run record. It would be state the record does not hold (`state.4`), with a second writer to keep in step with the record.

### 2. A key with no post in the thirty days is read from the host's whole record

A key whose post the thirty days hold none of, new or idle past them, could still have spent revisions older than the window. `card_posted` asks `acts.spent` for those before its first ask. `Acts.spent` reads `record.key_entries`: every day's file of this host, searched for the key's `Key:` line before any record is parsed, as `record.acts_in` finds an act's. On deneb that reads `land/swancloud`'s 568 entries from 24 MB in 0.16 s, and finds 122 spent.

Considered: reading the whole record of the key on every post. It would make the newest post's `Revision` unnecessary, but every card's post would pay a read that grows with the record, where the window already holds the answer for any key posted in the last thirty days.

### 3. A given back moves past every revision crew knows spent, in one step

When Pending You answers a post with no new card (`cards.given_back`), crew records the post refused with its revision, then asks past every revision it knows spent: the entries in hand, the given back among them, and the host's whole record of the key, read once for the act where it was not read before the first ask. So a key whose posts in the window were recorded before `Revision` and fall behind, as `land/swancloud`'s do on deneb until they leave the window, is given back once and lands its card on the next ask. Before, each given back moved the ask one revision on, up to three per raise.

A revision Pending You spent that no record of this host holds, a card posted from another host in the owner's name or an entry that was never written (`record.2`), can still be given back once per raise for each such revision; crew records each and goes past it.

## After deploy

None: every outcome is proved in the logic and contract tiers on the stand-ins for Pending You and on run record files. On deneb, `land/swancloud`'s open card `req_695ad171` keeps its key, `:122` (replayed on deneb's record on 2026-12-11), and the next card after it is posted under `:123`.

## Task notes

**1.1** `plugin/lib/cards.py`: `post_key`, `sent_key`, `key_revision`, `spent_revision`, `posts_under`, `revision_of`, `given_said`. `plugin/lib/plan.py`: `card_posted` records `Revision`. `plugin/lib/record.py`: `Revision` in the descriptor and `EXTRA`. `tests/py/test_card_commands.py`: `post_key`'s cases with recorded revisions and a given back's words. `tests/py/test_writes_never_pile_up.py`: the descriptor's last field. `tests/contract/test_record.py`: an older day's file takes `Revision`.

**1.2** `plugin/lib/cards.py`: `key_posted`. `plugin/lib/record.py`: `key_entries`. `plugin/lib/plan.py`: `Acts.spent` and `card_posted`'s read of it before the first ask and on a given back. `tests/py/test_card_commands.py`: a key whose stored revision is behind several spent ones lands a new card on the first ask after one refusal; a key with no post in the days is asked past its whole record. `tests/py/test_record.py`: `key_entries`. The stand-ins of `test_batches.py`, `test_cards.py`, `test_landings.py`, `test_made.py` and `test_proposal_card.py` gain `spent`.

**1.3** The rail-cards and run-record deltas, applied by the archive.

# A card's key never asks under a spent revision

## Why

crew asks Pending You for a card under a key revision it has already spent, and loses a card for each one. On deneb, afterthought-ops's raise of `land/swancloud` was given back an ended card at `land/swancloud@afterthought:113`, `:114` and `:115` at 01:40Z on 2026-12-10, at `:116` to `:118` at 04:54Z, and again at `:116` to `:121` from 01:02Z on 2026-12-11. Each was recorded "Refused: Pending You gave back req_…, ended already, for land/swancloud@afterthought:<n>: it is no new card, so crew asks under the key's next revision". `deploy/swancloud-srv` was given back at `:36` and `:37` on 2026-12-09. The user had no card to send fix `main--boomdrive-stream-runs-eight-agents` from until a later raise went through as `req_695ad171`, at `:122`.

crew stores no revision. `cards.post_key` counts it, each time, from the cards posted under the key in this host's run record of the last thirty days (`cards.DAYS`, read by `cards.host_entries`). So at each UTC midnight a day leaves the window, and its cards leave the count. Replayed on deneb's record: at 20:02Z on 2026-12-09 the count, from 2026-11-09, asked `:120`. At 01:40Z on 2026-12-10, from 2026-11-10, it asked `:113`: 2026-11-09's seven posts of the key had left. At 01:02Z on 2026-12-11, from 2026-11-11, it asked `:116`: 2026-11-10's six had left. The count was not lost, not rewound with `afterthought/crew-state`, not written by two processes at once, and each refused raise was saved: it fell back as the window moved. Each given back then cost a refused round trip and moved the ask one revision on, three per raise (`plan.GIVEN_BACK`).

## What Changes

- Every `card.post` crew records of a card it posted, or of a post Pending You gave back, keeps the revision of the key it asked, `Revision`. The run record's descriptor allows it.
- A key's next revision is past every revision the run record shows spent under it: the newest post's `Revision`, a given back's words where it was recorded before `Revision` was, and the count of its cards where neither is. The newest post carries the revision forward however many of the key's cards have left the thirty days.
- Where those days hold no post of the key, new or idle past them, crew reads the host's whole run record of the key before its first ask.
- A post Pending You gives back records its revision spent and moves past every revision crew knows spent, the host's whole record of the key read once, in one step rather than one revision per raise.
- The given back's words say crew asks past every revision of the key it knows spent.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `rail-cards`: "A card posted under a key whose last card closed takes the key's revision" asks past every revision crew knows spent, and moves past them in one step on a given back.
- `run-record`: a new requirement, a card's post keeps the revision of its key it asked.

## Impact

- `plugin/lib/cards.py`: `post_key`, `sent_key`, `key_revision`, `spent_revision`, `posts_under`, `key_posted`, `revision_of`, and `given_said`'s words.
- `plugin/lib/plan.py`: `card_posted` and `Acts.spent`.
- `plugin/lib/record.py`: the descriptor's `Revision` and `key_entries`.
- `tests/py/test_card_commands.py`, `tests/py/test_record.py`, `tests/contract/test_record.py`: the reproducing cases. The other card stand-ins gain `spent`.
- Unchanged: `board.agent_views` and crew's mod (`code.8`), since nothing the views draw changes; README, the crew skill and `crew`'s usage (`docs.2`), since no command's behaviour they describe changes; and `docs/architecture/` and `docs/adr/` (`docs.7`).

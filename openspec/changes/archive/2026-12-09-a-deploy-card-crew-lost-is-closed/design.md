# Design

## Context

crew closes a row's card at the event that ends it, through `row_card_close` → `card_closed`. It finds the card as the one its owner holds under the row's key (`cards.card_under`): the newest post under the key that no later close closes. `row_card_change` changes a card in place while it waits. Once the user has answered, it acks the card and posts the next version following it. Pending You refuses any change or close of a card whose thread holds a question its owner asked the person, in words asking for a new card with follows (`cards.follow_asked`). On such a refusal, `row_card_change` posts the new card following the refused one and leaves the refused card open, read once (`followed_closed`).

So a card refused that way, once followed, is no longer the key's card. No event closes it. The rail drops it from its open cards as an older copy (`record_reading_of`). The card hook still keys it by its post (`posted`) and refuses its owner's close as crew's. That is how `req_f55311fa240a4bee810b` stood open for three weeks (proposal).

Pending You's thread for that card holds afterthought-ops's reply to the user's note, ending `I'll come back with a single "go?"`. `proposal/673`'s and `batch/124`'s cards were refused in the same words. Each closed after a later message from its owner that asked nothing (read with `get_request` on deneb 2026-12-09). Pending You's refusal looks at the owner's latest message in the thread.

Rules relied on: `read.1` (a close Pending You refuses is said and recorded, never guessed), `code.7` (each decision a function of facts), `roles.5` (crew builds no mechanism Pending You holds; it uses Pending You's own `reply_in_thread`), `state.4`, `record.3` (nothing written on a card enters the run record), `tests.4`, `tests.11`, `docs.2`. Area pages touched: `plan.md` (`plugin/lib/plan.py`), `briefs.md` (`plugin/skills/crew/SKILL.md`), `teams.md` (`plugin/bin/crew`'s usage), `tests.md` (`tests/`), `docs.md` (README, this change).

Departs from `briefs.11`, which has crew refuse a crew agent's close "under a row's key" (Decision 3). A card a newer card took the place of is under a row's key but is no row's card. The rail names the newer one the row's card and the older as lost (README). No event of crew's closes it. The brief this fix answers asks that such a card be closed by crew, or its ack let through. The design agent amends `briefs.11` for it (`docs.7`).

## Decisions

### 1. A close refused for a question in the thread is sent again after a reply that asks nothing

`close_sent(py, got, card, owner, words, reason, here)` sends the close `cards.close_call` picks. When Pending You refuses it in `follow_asked`'s words, crew replies in the thread with `reply_in_thread`, in the owner's name, with `cards.ASKS_NOTHING`: "Nothing on this card waits on you any more, so it closes now." It holds no question mark. Then crew reads the card again for its version and sends the close once more. It replies only when the owner's latest message in the thread is not that reply already (`cards.reply_due`). A close refused after the reply is recorded refused in Pending You's words, as before, and the thread never fills with replies at each retry. `card_closed` uses it for every event's close. `row_card_change` uses it for the ack before a follow-on, so an answered card is closed rather than left behind when Pending You lets it.

The reply's words are fixed and say why the card closes. The close's outcome, sent after, says what was done. A reply made of the outcome itself would put the same line in the thread twice.

Considered: withdrawing the card with `cancel_request` instead of acking it. Pending You refuses both in the same words. A card the user answered is closed, never withdrawn (rail-cards).

### 2. The sweep closes a card a newer card took the place of, by its own id

`superseded_cards(l, entries, here)` finds, from the drive's run record, each card under a row's or a record's key (`cards.row_object`) that was posted on this host and that no close closes, while its owner's card under the key is another or none. `sweep_judgments` hands them to `sweep_judged`. It puts each in `gone` with `superseded_said`'s words, except two: one whose last close was refused in the last ten minutes (`refused_lately`), and a kit's landings card whose send still waits to land, which the sweep leaves as it leaves any (`send_waits`). The sweep asks Pending You after them as after any gone card. It records an answer or an end Pending You reports. It closes each through `card_closed(..., card=<its id>)`, which closes that card if the run record holds it open in its owner's name under the key. It ends no reading session and puts no preview away, since those belong to the key's card now.

`superseded_said` names, for `deploy/<env>`, the newest head whose deploy of the environment ended `done` or `ok` since the card was posted, and the head the card last asked about (its post's or change's `Head`). Otherwise it says a newer card took its place. Each says nothing waits on the user and asks nothing.

Considered: keeping the older card among the rail's open cards (`record_reading_of`). The older copy is dropped there for a reason: a card posted again on another host leaves one this host can't reach. The rail, the board and the views would all start showing it. The sweep reads the record itself, for cards posted here alone.

Considered: closing an approved deploy card when its environment reads at a commit the approved head is an ancestor of. That needs a read of the kit's history, and it would not have closed this card: the user never approved 28fe95c, and every word since was spent by an end the deployer recorded with its start. `ops.spends` stands as it is.

### 3. The card hook lets a close pass for a card crew no longer holds

The hook's `card_key` gives, beside the key, whether crew holds the card as its key's card (`held`, from `cards.held_as` on this host's record of the last thirty days). It reads this only for a close (`ack_answer`, `cancel_request`). `held_as` is false for a card a newer card of its owner's took the place of, and for one the record holds closed. A card the record holds no post of is held, so nothing changes for it. `plan.card_refusal` lets a close pass when it is not held. A post or change under crew's key is still refused, and so is a close of the key's card. The PostToolUse half records the close as `card.close` under the key, so the card leaves the record's open cards.

This covers what the sweep can't: a card the record holds closed, lost or ended, while Pending You still holds it open. Its owner is woken by its answer and can close it with words of its own.

## After deploy

None: every outcome is proved in the logic tier on the stand-ins for Pending You. `req_f55311fa240a4bee810b` is closed by the first rail read on deneb after the host loads this change, the follower's or `crew rail`, which `superseded_cards` finds on deneb's record today and no step of anyone's needs to start.

## Task notes

**1.1** `plugin/lib/cards.py`: `ASKS_NOTHING`, `reply_due`. `plugin/lib/plan.py`: `close_sent`, used by `card_closed` and by `row_card_change`'s follow branch. `tests/py/test_card_commands.py`: a close refused for a question goes through once crew replies; a reply never sent twice; `reply_due`'s cases. `tests/py/test_landings.py`: the landings close refused twice.

**1.2** `plugin/lib/plan.py`: `superseded_cards`, `superseded_said`, `card_closed`'s `card`, `sweep_judged`'s `superseded`, `sweep_judgments`, and `sweep_cards`' close of a gone card that carries `superseded`. `tests/py/test_rail.py` `TestSweep`: the deploy card `req_f553` with deneb's entries, closed by its id after a reply, saying chuck-herdr-alpha has deployed 0547ac6 since it asked about 28fe95c; left while its close was refused lately; which cards are found; and the words.

**1.3** `plugin/lib/cards.py`: `held_as`. `plugin/hooks/cards`: `card_key`, `held`, `entries_of`, `CLOSES`. `plugin/lib/plan.py`: `card_refusal`'s `held`. `tests/py/test_cards.py`: an owner's close of a card crew no longer holds passes, its change and the key's card's close refused; `held_as`'s cases.

**1.4** README's cards paragraph, the crew skill's `crew rail` row, and `crew`'s usage header for `crew rail`.

**1.5** The rail-cards delta, applied by the archive.

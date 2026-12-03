# Design

## Context

**What was read on deneb, 3 December.** These are the refusals in crew's run records for its drives (`~/.local/state/crew/<label>/runs/*/2026-1[12]-*.rec`), by Pending You's words:

- 60 × "Pending You refused the close of the card the user answered: You asked your person something in this thread; put it on a new card with follows instead of closing this one." These are `row_card_change`'s ack of an answered card before its follow-on, recorded as `card.update` refused.
- 15 × "Pending You refused the close: …" in the same words, from `row_card_close`.
- Every one is afterthought's, from 16 November to 3 December. The most are `deploy/chuck-herdr-alpha`'s card `req_f55311fa240a4bee810b`, refused on each offer from 27 November on, and `proposal/673`'s card `req_9c54c1e984c44b7e9796`, refused from 2 December.
- The same thread condition had earlier words, which crew's case `test_a_close_refused_on_a_card_the_user_answered_posts_nothing…` held to posting nothing: "Your latest message asks them something."
- Other refusals of changes are not about a thread:
  - "Nothing changed: send only the fields that are different." (77)
  - "Recommend from: …" (4)
  - "Keep each step's words under 300 characters." (1)
  - "They just answered this; call get_request in a few seconds, then reply_in_thread if something changed." (5)
  - "This request changed since you last read it …" (2)

**crew as it stands** (`plugin/lib/plan.py`):

- `row_card_change` fails on any refusal of the close or update it sends. It records `card.update` refused and returns None, so a follow-on it meant to post is never posted.
- `card_closed` records `card.close` refused and returns False. `landings_step`'s follow and close steps then post no card that follows (`closed and …`, `if not closed …`). So a landings card whose close Pending You refuses is raised again only by a close that Pending You goes on refusing.
- `card_posted` reads the card a post follows only while the entries it is handed hold that card open (`followed_open`). `row_card_change` hands it entries with the old card closed, for the key's next revision (`post_key`) and the opening (`answered_before`).

**The family.** Pending You holds the cards (`roles.5`), and its refusal says what it takes instead, a new card with follows. crew is the one tool of the family that posts, changes or closes Pending You cards for a role's row. Flume, sluice, Boomdrive, timber, weir and boom send none, so there is no second owner to reconcile. Pending You is unchanged.

Rules this relies on:

- `roles.5`: crew wraps Pending You and builds nothing it holds.
- `read.1`: nothing recorded on a guess. A card is closed in the record only when Pending You reports it ended.
- `read.2`: Pending You's words read as the run records hold them.
- `code.7`: the judgment of the words and the record is a decision in `cards.py`.
- `code.2`: a refusal raised through `fail()`.
- `tests.4`: the fake run record behaves as `record.emit` does.
- `docs.7`: no edit of `docs/architecture/` or `docs/adr/`.

Pages whose area the change touches: `plan.md`, for `plugin/lib/plan.py`, whose rules here are `state.1` and `plan.2`, unchanged, since every record is written through `record.emit`; and `tests.md`.

## Goals / Non-Goals

**Goals:**

- A change Pending You refuses for a question in its card's thread puts the card crew built before the user, following the refused one.
- crew's record of the refused card follows what Pending You holds, never what crew asked.
- A landings card whose close is refused so is raised again, its follow-on posted.
- Every other refusal is an error naming the card and Pending You's words.

**Non-Goals:**

- Answering or reading the owner's question in the thread. That is the owner's, through its own tools.
- A new card for a close no card follows (Decision 5).
- Any change of Pending You's.

## Decisions

### 1. Pending You's words decide whether a refused change follows

A refusal follows only when Pending You's words ask for it (`cards.follow_asked`): they name "new card with follows", or the thread condition in either wording Pending You has given, "asked your person something" or "asks them something". Any other refusal is the error it was. It is recorded refused, and now named with the card in what the command says.

Considered: following on every refusal of a change. Not taken, because the other refusals read above would not be served by a new card:
- "Nothing changed" would post a duplicate.
- "Recommend from", and a step's words too long, would be refused again on the post.
- "They just answered this" and a changed version are races, and the next read settles them.

### 2. The refused card stays as Pending You holds it, read once its follow-on is posted

`row_card_change` hands `card_posted` the entries with the refused card closed, as it does for a card it closed. Those entries are used for the key's next revision, so the post is not given back as the refused card under its own idempotency key, and for the follow-on's opening with the user's answer. They are never written.

`card_posted`'s new `followed` reads the card it follows against the run record as written, where it is open. So the read after the post (`followed_read`, `followed_closed`) records it closed only when Pending You reports it ended, picked up by the card that follows it or ended there. While Pending You reports it waiting or answered, it stays open. The rail then names it apart as an older card under the row's key (rail-cards "A row's card is the one open in its owner's name, others named apart"), and the sweep records its end when Pending You ends it.

Considered: recording the refused card closed at the post, as crew does for a card it closed. Not taken: that is crew's record of what it asked, which Pending You refused.

### 3. The refused act is recorded as the act it was

A refused close or withdrawal is a `card.close` refused, and a refused update a `card.update` refused. Each names the card and key, in Pending You's words prefixed as the error would have said them.

So the rail's line for an open card whose row is gone reads the refusal (`last_close_refusal`). The sweep leaves the card for ten minutes (`refused_lately`), as it does any refused close.

A refusal in other words keeps today's record, `card.update` refused for any refusal inside `row_card_change`.

### 4. A card built to follow the held card whose close was refused so follows it with no close sent again

`landings_step` closes a landings card and then raises the card that follows it through `row_card_change`, its facts' `follows` naming the closed card. When the close was refused asking for a card with follows, `follow_owed` gives the card left open, read from the run record (`cards.follow_refused`), as the card to follow.

In `row_card_change`, a card built to follow the very card held under its key, whose last close or change was refused so, follows it:
- It reads Pending You for the card's state and the user's answer.
- It sends no close again.
- It posts the follow-on as Decision 2 has it.

`follow_refused` reads the record because Pending You's answer was given moments before, in the same raise.

A card Pending You has ended since still takes the ended path. A card it no longer finds still takes the lost path.

### 5. A close no card follows stays an error

A close with no card after it, such as a proposal's at its approval or a deploy's at the deploy that spent its word, is refused so and said with the card and Pending You's words. The card stays open, and Pending You holds the owner's question there for the user. Then:
- The sweep tries its close again ten minutes on, as it does any refused close, and the close goes through once the thread no longer holds the question.
- A later event raising a card under the same key follows it by Decision 1, as a deploy's next offer does.

Considered: a one-tap notice posted following the refused card, carrying the close's outcome, as Pending You's words ask. Not taken:
- Such a notice cards no row, so the next rail read would withdraw it as a card whose row is gone.
- Keeping it would need a lifecycle of its own in the sweep, a change to crew's model of cards that this fix does not need.
The brief allows either ending: a new card that follows, or an error naming the card and Pending You's words.

### 6. A followed landings card's close keeps the user's send

`followed_closed` builds its close's Answer, and for a kit's landings card its Heads, through `close_kept`, as every other close of a landings card does (rail-cards "A kit's landings card's close keeps the user's send"). A landings card picked up by the card that follows it therefore keeps the user's send, and `landings_sent` reads it for the card after. Before this, a followed card was always one crew had closed with its Heads, so the gap never showed. For any other card the Answer is the same as before.

## Risks / Trade-offs

- **A refused card that Pending You never ends stays open in the run record.** It does so beside its follow-on, named apart on the row, until the sweep reads it ended. That is what Pending You holds.
- **The fake run record in `test_landings.py` now writes a refusal as `Refused`, as `record.emit` does.** Before, the fake held a refused close as if it had gone through. Every landings case passes under the change.

## After deploy

None. Every behaviour is in crew's code and proved by the logic tier and `t-cards`, and no step of a host's or the user's is needed.

## Task notes

**1.1** `plugin/lib/cards.py`, after `revision`:
- `FOLLOW_ASKED`, and `follow_asked(words)` on it.
- `follow_refused(entries, card)`: the last `card.close` or `card.update` of the card, its `Refused` when `follow_asked` holds of it, else None.

Cases in `tests/py/test_card_commands.py`:
- `test_a_refusal_asks_for_a_card_that_follows_only_in_the_words_pending_you_gives_a_question_in_its_thread`
- `test_a_cards_close_owes_a_card_that_follows_it_while_its_last_close_or_change_was_refused_so`

**1.2** `plugin/lib/plan.py`:
- `row_card_change` keeps get_request's reply apart from update_request's (`changed`).
- On a refusal `follow_asked` holds of, it emits the act refused (Decision 3), and posts the built card following the card through `card_posted(…, followed=True)`. The entries it hands `card_posted` hold the card closed, its State `closed` for an answered card or `withdrawn`, and its Answer. When the card was answered and `anew` was given, the card is built with `anew`.
- Its error line reads `card <key>: <card> not changed: <words>`.
- `card_posted` takes `followed`, reading the card it follows against `acts.entries(label)`.

Cases:
- `test_an_update_pending_you_refuses_for_a_question_in_its_thread_posts_a_card_following_it`: the regression of the brief.
- `test_a_close_pending_you_refuses_for_a_question_in_its_thread_posts_the_new_version_following_it`
- `test_a_refused_card_pending_you_resolves_once_its_follow_on_is_posted_is_recorded_closed_as_picked_up`
- `test_a_close_refused_in_other_words_on_a_card_the_user_answered_posts_nothing_and_names_the_card_and_pending_yous_words`, in place of the case that held a thread's question to posting nothing.

**1.3** `plugin/lib/plan.py`:
- `follow_owed(acts, label, owner, key)`.
- In `row_card_change`, `refused = cards.follow_refused(entries, card)` when the built card's `follows` is the held card. Then a reply that is neither lost nor ended takes the follow-on with no close sent.
- `landings_step`'s follow step uses `row_card_close(…) or follow_owed(…)`. Its close step returns as it did when nothing follows, and otherwise follows `closed or follow_owed(…)`.
- `followed_closed` builds its fields with `close_kept`.
- `card_closed`'s error line reads `card <key>: <card> not closed: <words>`.

Cases:
- `test_a_card_built_to_follow_the_card_whose_close_was_refused_for_a_question_follows_it_with_no_close_sent_again` and `test_a_card_whose_close_went_through_or_was_refused_in_other_words_is_followed_by_nothing_owed`, in `test_card_commands.py`.
- `test_a_send_whose_close_pending_you_refuses_for_a_question_in_its_thread_still_raises_the_card_that_follows`, in `tests/py/test_landings.py`, whose `LandActs.emit` holds a refusal as `Refused`.

**1.4** `tests/t-cards.sh`: the batch 6 close refused "Too many requests." is said `card batch/6: $c6 not closed: …`.

**1.5** `README.md`: the paragraph on the sweep and refusals says a change refused for a question in its card's thread ends in a card that follows it, and that any other refusal names the card.

# A deploy card crew lost is closed

## Why

afterthought's deploy card for chuck-herdr-alpha, `req_f55311fa240a4bee810b` ("Deploy main 28fe95c to chuck-herdr-alpha", raised on deneb 2026-11-16), has stood open in Pending You before the user for three weeks. crew refuses afterthought-ops's own ack of it as a deploy card's, and no act of crew's closes it. The run record on deneb and Pending You's reply to `get_request`, read 2026-12-09, show why:

- The user answered it on 2026-11-16 at 22:04Z with a note, not an approval: no `ops.approve` of 28fe95c was ever recorded. At 22:05:29Z afterthought-ops replied in the card's thread, ending: `When the switch is ready, I'll come back with a single "go?"`.
- From 22:07Z on, Pending You refused every change and close crew sent the card: "You asked your person something in this thread; put it on a new card with follows instead of closing this one." It refused 890 of them up to 2026-12-04, the deploy ends of a4935dc (2026-11-27) and 73aefd1 (2026-12-03) among them.
- On 2026-12-04 at 15:57:42Z crew followed Pending You's words: `row_card_change` posted `req_e75bad1d53b2437fb752` under `deploy/chuck-herdr-alpha`, following the refused card, and read the refused card once. Pending You still held it answered, so crew left it open "for the event that ends it to close".
- From then on no event could reach it. Every act of crew's closes the card its owner holds under the key (`cards.card_under`), which was `req_e75bad1d…` and, once that closed, none. The rail's open cards drop the older card under a key as "the older copy, lost to it" (`record_reading_of`), so the sweep never saw it either. The card hook still found its post under `deploy/chuck-herdr-alpha` and refused afterthought-ops's ack as crew's.

The environment's deploys do reach crew. Since 2026-12-08 the box deploys itself after deneb, and swancloud's deployer records each start, step and end with `crew ops record`: 9f18805, 6fe46dd, 4421877, bdfa2de and 0547ac6. Nothing in the host's configuration needs to change. Every word given since 2026-11-16 was spent by a recorded end, so no word stands that would keep the card open. The card was lost to crew's tracking, not to the deploys.

Two other cards were refused the same way: afterthought-planner's `proposal/673` and boomdrive-planner's `batch/124`. Each closed once a message that asked nothing followed the one that asked, so Pending You lets a card close once its owner's latest message in the thread asks nothing.

## What Changes

- A close Pending You refuses for a question in the card's thread is sent again once crew has replied in the thread, in the owner's name, in words that ask nothing. It is never replied to twice.
- The rail's sweep closes, by its own id, each card of crew's own that a newer card of its owner's took the place of under its key. It says what moved past it: for a deploy's card, the head its environment has deployed since and the head it asked about. On deneb's record today that is `req_f55311fa…` alone: "chuck-herdr-alpha has deployed 0547ac6 since this card asked about 28fe95c, so nothing waits on you here."
- The card hook lets an owner's close pass for a card crew no longer holds as its key's card: one a newer card took the place of, or one the run record holds closed while Pending You holds it open. Its change is still refused.
- README, the crew skill and `crew`'s usage header say so (`docs.2`).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `rail-cards`: "A change Pending You refuses for a question in its card's thread ends in a card that follows it" sends a close again after a reply first. "A card whose change was refused so stays as Pending You holds it" now ends at the sweep's close. Three new requirements: a close is sent again after a reply that asks nothing; the sweep closes a card a newer card took the place of; and the card hook lets a close of a card crew no longer holds pass.

## Impact

- `plugin/lib/cards.py`: `ASKS_NOTHING`, `reply_due` and `held_as`, decisions of facts.
- `plugin/lib/plan.py`: `close_sent`, used by `card_closed` and `row_card_change`; `card_closed`'s `card`; `superseded_cards` and `superseded_said`; `sweep_judged`, `sweep_judgments` and `sweep_cards`; `card_refusal`'s `held`.
- `plugin/hooks/cards`: `card_key` gives whether crew holds the card (`held`, `entries_of`).
- `tests/py/test_card_commands.py`, `tests/py/test_cards.py`, `tests/py/test_rail.py` and `tests/py/test_landings.py`: the reproducing cases, the deploy card among them.
- `README.md`, `plugin/skills/crew/SKILL.md`, `plugin/bin/crew` (usage header).
- Unchanged: the run record's acts and fields, since the sweep's close is a `card.close` and the reply is recorded nowhere but in Pending You's thread (`record.3`). Also `board.agent_views` and crew's mod (`code.8`), since nothing the views draw changes, and `docs/architecture/` and `docs/adr/` (`docs.7`).

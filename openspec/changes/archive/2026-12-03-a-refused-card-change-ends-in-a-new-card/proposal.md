# A refused card change ends in a new card

## Why

When a card's thread holds a question its owner asked the person, Pending You refuses crew's change to that card: "You asked your person something in this thread; put it on a new card with follows instead of closing this one." crew recorded the refusal and stopped there, so nothing it meant to put before the user reached them:

- afterthought's replaced proposal 673 got no card (2 December);
- the `deploy/chuck-herdr-alpha` card the user answered with a note blocked every later offer to that host (27 November to 3 December);
- an ended landings card was never raised again (3 December).

Pending You refused 75 of crew's card closes on deneb in those words from 16 November to 3 December, 56 of them on 2 and 3 December (afterthought-design's punch list, handed off as a fix to make first).

## What Changes

- **A change Pending You refuses for a question in its card's thread ends in a card that follows the refused one.** This covers an update, and the ack or withdrawal before a follow-on. crew records the refused act in Pending You's words, naming the card. It then posts the card it built, following the refused card, under its key's next revision.
- **The refused card stays as Pending You holds it.** crew reads it once the new card is posted. It records the card closed only when Pending You reports it ended, and never because crew asked to close it.
- **A landings card's close refused so is followed by the card its raise posts after the close.** The close is not sent again. Once Pending You picks the refused card up, its close keeps the user's send, as every close of a landings card does.
- **A refusal in any other words, and a close with no card after it, end in an error.** The error names the card and Pending You's words. Nothing is posted, the card stays open and the event stands.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `rail-cards`: a change Pending You refuses for a question in its card's thread ends in a card that follows it. The refused card stays as Pending You holds it. A landings card's close refused so is followed by its raise's next card. Any other refusal is an error naming the card and Pending You's words.

## Impact

- `plugin/lib/cards.py`: `follow_asked` and `follow_refused`, decisions on Pending You's words and the run record (`code.7`).
- `plugin/lib/plan.py`:
  - `row_card_change` posts the follow-on of a refused change, and `card_posted` reads the card it follows (`followed`).
  - `followed_closed` keeps a landings card's send (`close_kept`), and `follow_owed` and `landings_step` follow a landings card whose close was refused.
  - The error lines of a refused change or close name the card.
- `tests/py/test_card_commands.py`, `tests/py/test_landings.py`: the cases. `LandActs` holds a refusal as `record.emit` writes it, `Refused` (`tests.4`).
- `tests/t-cards.sh`: its refused close's line names the card.
- `README.md`: the rail's paragraph on refusals.
- No view, band or mod changes (`code.8`): crew models no new object, and the run record's acts and fields are those it had. No command, usage or brief changes (`docs.2`). `docs/architecture/` and `docs/adr/` are not edited (`docs.7`).

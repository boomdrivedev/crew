# Tasks

Submit nothing, and never run `wt submit --help`.

## 1. A refused card change ends in a new card

- [x] 1.1 `cards.follow_asked` tells Pending You's words asking for a card with follows from every other refusal, and `cards.follow_refused` gives a card's last close or change refused so (design Decision 1; Task notes 1.1). Verify `tests/suite logic` ends with "0 failed".
- [x] 1.2 A change or the close before a follow-on that Pending You refuses for a question in its card's thread is recorded refused, and the card built is posted following it under its key's next revision. The refused card is read after the post and recorded closed only once Pending You ends it, and a refusal in other words names the card (design Decisions 2 and 3; Task notes 1.2). Verify `tests/suite logic` ends with "0 failed".
- [x] 1.3 A landings card whose close Pending You refused so is followed by the card its raise posts after the close, with no close sent again, and a followed landings card's close keeps the user's send (design Decisions 4 and 6; Task notes 1.3). Verify `tests/suite logic` ends with "0 failed".
- [x] 1.4 A refused close's line names the card (design Decision 3; Task notes 1.4). Verify `tests/suite t-cards` ends with "0 failed".
- [x] 1.5 README says how a refused card change ends (design Decisions 1 and 5; Task notes 1.5). Verify `tests/suite t-docs` ends with "0 failed".
- [x] 1.6 The tests the change affects pass. Verify `tests/suite --affected` ends with "0 failed".

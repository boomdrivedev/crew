## MODIFIED Requirements

### Requirement: A change Pending You refuses for a question in its card's thread ends in a card that follows it
Pending You may refuse crew's update of its own card, or the ack or withdrawal before the card's follow-on, in words asking that it go on a new card with follows. It does so for any change to a card whose thread holds a question its owner asked the person. crew SHALL then record the act refused in Pending You's words, naming the card, a close once sent again as it requires. It SHALL post the card it built, following the refused one, under its key's next revision.

#### Scenario: Pending You refuses the change of a card whose thread holds a question
- **WHEN** `land/b1`'s card `req_c1` waits on the user, its head moves, and Pending You refuses the change "You asked your person something in this thread; put it on a new card with follows instead of closing this one."
- **THEN** the run record has a `card.update` of `req_c1` refused in those words, and a `card.post` of a new card under `land/b1`, posted as `land/b1@wldn:2` following `req_c1`, and the command names `req_c1` and those words

#### Scenario: A replaced proposal's card and an offer after an answered deploy card
- **WHEN** the user answered `land/b1`'s card `req_c1`, its head moved since, and Pending You refuses the ack of `req_c1` in those words, and again after crew's reply in its thread
- **THEN** the run record has a `card.close` of `req_c1` refused in those words, and the new card follows `req_c1` under `land/b1@wldn:2`, opening with the user's answer

### Requirement: A card whose change was refused so stays as Pending You holds it
A card whose change Pending You refused asking for a card with follows SHALL stay open in the run record until Pending You ends it or crew closes it. crew SHALL read it once the card that follows it is posted. It SHALL record it closed when Pending You reports it ended, and leave it open while Pending You reports it waiting or answered, for the rail's sweep to close as a card a newer card took the place of.

#### Scenario: The refused card still waits
- **WHEN** Pending You refused the change of `req_c1`, crew posted `req_c2` following it, and Pending You still reports `req_c1` pending
- **THEN** the run record holds `req_c2` as the card under `land/b1`, and `req_c1` open beside it

#### Scenario: The card it follows, once Pending You ends it
- **WHEN** Pending You refused the ack of `req_c1`, the user having approved it, and reports `req_c1` resolved once `req_c2` is posted following it
- **THEN** the run record has `req_c1` closed, picked up in Pending You by the card that follows it, with the user's answer, approved

## ADDED Requirements

### Requirement: A close Pending You refuses for a question in its thread is sent again after a reply that asks nothing
When Pending You refuses crew's close of its own card in words asking for a card with follows, crew SHALL reply in the card's thread, in its owner's name, "Nothing on this card waits on you any more, so it closes now.", read the card again, and send the close once more. It SHALL not reply when that reply is already the owner's latest message there. A close refused again SHALL be recorded refused, as before.

#### Scenario: The close goes through after the reply
- **WHEN** the user answered `land/b1`'s card `req_c1`, its head moved, and Pending You refuses the ack of `req_c1` for a question in its thread until crew replies, then takes it at version 5
- **THEN** crew replies in `req_c1`'s thread with those words, acks it at version 5 with the change note, records it closed, and posts the new card following it

#### Scenario: No second reply
- **WHEN** the owner's latest message in `req_c1`'s thread is crew's reply already, and Pending You refuses the close again
- **THEN** crew sends the close once, replies nothing, and records the close refused in Pending You's words

### Requirement: A card a newer card of its owner's took the place of is closed by the rail's sweep
The rail's sweep SHALL close, by its own id, each card of crew's own posted on its host that the run record holds open while its owner's card under its key is another or none. A deploy's card SHALL close naming the head its environment has deployed since and the head it asked about; any other, that a newer card took its place. The sweep SHALL leave one whose close was refused in the last ten minutes, and a landings card whose send still waits to land.

#### Scenario: A deploy card left open behind its follow-on
- **WHEN** `deploy/chuck-herdr-alpha`'s card `req_f553` asked about 28fe95c, every close of it was refused for a question in its thread, `req_e75b` was posted following it and closed, chuck-herdr-alpha has deployed 0547ac6 since, and the rail's sweep runs on the host that posted it
- **THEN** the sweep replies in `req_f553`'s thread and acks it with "chuck-herdr-alpha has deployed 0547ac6 since this card asked about 28fe95c, so nothing waits on you here.", recording it closed, and closes no other card under the key

#### Scenario: Its close refused lately
- **WHEN** crew's last close of `req_f553` was refused two minutes ago
- **THEN** the sweep leaves it for a later read

### Requirement: The card hook lets a close of a card crew no longer holds pass
crew's card hook SHALL let a crew agent's close of a card under crew's own key pass when this host's run record no longer holds it as that key's card: a newer card of its owner's took its place, or its close is recorded. Its post or change there SHALL still be refused, and so SHALL a close of the key's card.

#### Scenario: An owner closes a deploy card crew lost
- **WHEN** afterthought-ops acks `req_f55311fa240a4bee810b`, whose post this host's record holds under `deploy/chuck-herdr-alpha` with a newer card of afterthought-ops's under that key since
- **THEN** the call goes through and is recorded as its `card.close` under that key, while its `update_request` is refused, saying a deploy's card is crew's

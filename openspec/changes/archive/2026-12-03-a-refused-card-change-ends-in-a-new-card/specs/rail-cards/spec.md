## ADDED Requirements

### Requirement: A change Pending You refuses for a question in its card's thread ends in a card that follows it
Pending You may refuse crew's update of its own card, or the ack or withdrawal before the card's follow-on, in words asking that it go on a new card with follows. It does so for any change to a card whose thread holds a question its owner asked the person. crew SHALL then record the act refused in Pending You's words, naming the card. It SHALL post the card it built, following the refused one, under its key's next revision.

#### Scenario: Pending You refuses the change of a card whose thread holds a question
- **WHEN** `land/b1`'s card `req_c1` waits on the user, its head moves, and Pending You refuses the change "You asked your person something in this thread; put it on a new card with follows instead of closing this one."
- **THEN** the run record has a `card.update` of `req_c1` refused in those words, and a `card.post` of a new card under `land/b1`, posted as `land/b1@wldn:2` following `req_c1`, and the command names `req_c1` and those words

#### Scenario: A replaced proposal's card and an offer after an answered deploy card
- **WHEN** the user answered `land/b1`'s card `req_c1`, its head moved since, and Pending You refuses the ack of `req_c1` in those words
- **THEN** the run record has a `card.close` of `req_c1` refused in those words, and the new card follows `req_c1` under `land/b1@wldn:2`, opening with the user's answer

### Requirement: A card whose change was refused so stays as Pending You holds it
A card whose change Pending You refused asking for a card with follows SHALL stay open in the run record until Pending You ends it. crew SHALL read it once the card that follows it is posted. It SHALL record it closed only when Pending You reports it ended, and leave it open while Pending You reports it waiting or answered.

#### Scenario: The refused card still waits
- **WHEN** Pending You refused the change of `req_c1`, crew posted `req_c2` following it, and Pending You still reports `req_c1` pending
- **THEN** the run record holds `req_c2` as the card under `land/b1`, and `req_c1` open beside it

#### Scenario: The card it follows, once Pending You ends it
- **WHEN** Pending You refused the ack of `req_c1`, the user having approved it, and reports `req_c1` resolved once `req_c2` is posted following it
- **THEN** the run record has `req_c1` closed, picked up in Pending You by the card that follows it, with the user's answer, approved

### Requirement: A landings card's close refused for a question is followed by its raise's next card
When Pending You refuses the close of a kit's landings card in words asking for a card with follows, the card the raise posts after that close SHALL follow the card left open, under its key's next revision, with no close sent again. Once Pending You reports the card left open ended, its close SHALL keep the user's send, as every close of a landings card does.

#### Scenario: A landings card's close refused for a question in its thread
- **WHEN** the user sent `land/crew` ticking b1 to b5 while b6, b7 and b8 had no box, and Pending You refuses the card's close "You asked your person something in this thread; put it on a new card with follows instead of closing this one."
- **THEN** the run record has the close refused in those words, and the card that follows is posted as `land/crew@swancloud:2`, following the card left open and asking for b6, b7 and b8
- **AND** once Pending You reports the card left open resolved, its close is recorded closed, picked up by the card that follows it, its Heads the five bolts the user ticked

### Requirement: A refusal in other words is an error naming the card
A change or close of crew's own card that Pending You refuses in any other words SHALL post nothing and be recorded refused. So SHALL a close refused for a question in its thread with no card to follow it. The command SHALL name the card and Pending You's words. The card SHALL stay open, and the event SHALL stand.

#### Scenario: A close refused while the card changed
- **WHEN** the user answered `land/b1`'s card `req_c1`, its head moved, and Pending You refuses the ack "This request changed since you last read it (it’s at version 4 now). Call get_request, then try again."
- **THEN** nothing is posted, the run record has a `card.update` of `req_c1` refused in those words, and the command says `card land/b1: req_c1 not changed:` with them

#### Scenario: A batch's close refused
- **WHEN** the planner reads batch 6 while Pending You refuses its card's close "Too many requests."
- **THEN** the command says `card batch/6: <its card> not closed: Pending You refused the close: Too many requests.`, the card stays open, and crew records the batch read

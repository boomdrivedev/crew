## ADDED Requirements

### Requirement: A card's post keeps the revision of its key it asked
Each `card.post` crew records of a card it posted, or of a post Pending You gave back with no new card, SHALL carry the revision of the key it asked as `Revision`, so the key's next revision is read from its newest post. The descriptor SHALL allow `Revision`, and a day's file begun under one without it SHALL take it all the same.

#### Scenario: A post given back and the post after it
- **WHEN** crew posts `land/b1`'s card under `land/b1@wldn:3`, Pending You gives back `req_3`, ended, and crew posts under `land/b1@wldn:6`, which gives a new card
- **THEN** the run record holds a `card.post` of `req_3` given back with `Revision: 3`, and one of the new card with `Revision: 6`

#### Scenario: A day's file an older crew began
- **WHEN** the host's day file was begun under a descriptor that allows no `Revision`, and crew records a `card.post` with `Revision: 122` in it
- **THEN** `recsel` reads `Revision: 122` from the file, and the day's file pushed to the branch carries the descriptor that allows it and passes `recfix --check`

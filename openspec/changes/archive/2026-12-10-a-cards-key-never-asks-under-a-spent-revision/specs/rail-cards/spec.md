## MODIFIED Requirements

### Requirement: A card posted under a key whose last card closed takes the key's revision
Every card crew posts under a row's key after a card of the owner's under that key has closed SHALL take the key with its revision, `<key>:<n>`, as its idempotency key, so Pending You never gives the closed card back. The revision SHALL be past every revision crew knows spent under the key, however long ago: each it posted a card under, and each Pending You gave a card back for. A post given back SHALL move past them all in one step.

#### Scenario: A card raised again after its last card closed
- **WHEN** crew raises b1's landing card after the user declined the last one under `land/b1`, or follows an answered one with its new version
- **THEN** it is posted under `land/b1:2` as a new card

#### Scenario: A key whose earlier cards are older than the days crew reads a card's record from
- **WHEN** crew raises `land/swancloud`'s card after its card posted under `land/swancloud@afterthought:121` closed, the cards that spent `:1` to `:116` being older than the thirty days of its run record a card's raise reads
- **THEN** it is posted under `land/swancloud@afterthought:122` as a new card, and asks no revision before it

#### Scenario: A key whose record is behind several spent revisions
- **WHEN** the run record's last thirty days show `land/b1`'s cards up to `land/b1@wldn:2`, the host's older record holds the cards that spent `:3` to `:5`, and Pending You gives back `req_3`, ended, for `land/b1@wldn:3`
- **THEN** crew records that post given back with its revision, asks `land/b1@wldn:6` in the same raise, and that new card is the row's card

#### Scenario: A key with no post in the days crew reads
- **WHEN** crew raises `land/b1`'s card after none in the last thirty days, the host's older record holding the cards that spent `land/b1@wldn` to `:3`
- **THEN** it is posted under `land/b1@wldn:4` as a new card, with no post given back

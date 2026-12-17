## MODIFIED Requirements

### Requirement: A stop is recorded holding none of the user's words
A stop SHALL be recorded on each bolt as a `bolt.leave` entry naming its head, the caller, its session, the transcript record the words were read from and the words' length, and holding none of the words (`record.3`), and crew SHALL raise the bolt's kit's landings card. A stop SHALL end only when the bolt lands, on the user's send of its row at the head that send named; no move of its head ends it.

#### Scenario: Stopped in the pane
- **WHEN** ops runs `crew bolt leave builds-reach-the-phone --excerpt "Hold the phone bolt, don't land it yet"` on the user's words typed in its pane
- **THEN** a `bolt.leave` entry on `bolt/builds-reach-the-phone` is recorded with its head, the transcript record and the words' length, and none of the words, and `land/swancloud` is raised showing it unticked as left

#### Scenario: Asked in the pane after a stop
- **WHEN** the user later tells ops in its pane to land `builds-reach-the-phone`
- **THEN** nothing lands on those words, and the bolt stays left until the user's send of `land/swancloud` lands it

#### Scenario: Ticked on a later send
- **WHEN** the user later sends `land/swancloud` with `builds-reach-the-phone` ticked at its head now
- **THEN** crew posts its land on that send at that head, and the bolt is left until it lands

#### Scenario: A landing fix moves its head
- **WHEN** Flume's landing fix takes main into `builds-reach-the-phone` after the stop, moving its head
- **THEN** the stop stands, and no land of it is posted on proof

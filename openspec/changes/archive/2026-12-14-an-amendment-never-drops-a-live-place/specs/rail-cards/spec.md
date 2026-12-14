## ADDED Requirements

### Requirement: A proposal's drop of a place that stands has one cancel card, carried on the user's answer
Each work marked `Cancel` SHALL have one card, `cancel/<name>`, raised by the rail's sweep in the planner's name: a choice of cancelling its place or keeping it. On the drive's main machine the sweep SHALL carry the user's answer by one plan write in the planner's name, judged at the tip: cancel removes the work and drops its place, keep lifts the mark, a place merged since is kept. The card SHALL then close saying which.

#### Scenario: The card is raised
- **WHEN** the rail's sweep on wldn's main machine reads unit `a` marked `Cancel: proposal/4` with no card
- **THEN** it posts `cancel/a`'s card in `wldn-planner`'s name, titled "Cancel unit a's place?", offering cancel and keep

#### Scenario: The user cancels
- **WHEN** the user picks cancel on `cancel/a`'s card
- **THEN** one plan write in `wldn-planner`'s name removes `a` and drops its launch, recording `unit.cancel`, and the card closes saying its place was dropped on their word

#### Scenario: The user keeps it
- **WHEN** the user picks keep on `cancel/a`'s card
- **THEN** one plan write lifts `a`'s mark, recording `unit.keep`, nothing is dropped, and the card closes saying it was kept

#### Scenario: Its place merged before the answer
- **WHEN** the user picks cancel after `a`'s place merged into its bolt
- **THEN** `a` is kept, its mark lifted, and nothing of it is dropped

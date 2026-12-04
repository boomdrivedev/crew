# Spec Delta

## MODIFIED Requirements

### Requirement: A batch card's face says what the batch is and where notes go
A batch card's title SHALL say what the batch is about, from its units' subjects, with the batch's number after. Its summary SHALL open "N changes to read, nothing to approve", and its words SHALL say that notes go in the reading session or in the card's own note naming the change. It SHALL carry each unit's name, team and opening paragraph as inline Markdown on its face, and one link to one crit reading holding the summary whole and every change.

#### Scenario: The user drills in
- **WHEN** the user opens a batch card holding three units
- **THEN** the card says what it is, that there is nothing to answer and where notes go, shows each unit's paragraph as prose, and has one link, which opens the summary and the three changes as one review

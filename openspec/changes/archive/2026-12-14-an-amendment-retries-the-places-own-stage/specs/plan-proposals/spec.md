## MODIFIED Requirements

### Requirement: An amendment is read as before and after
For a `unit amend` command, `crew plan proposed <n>` SHALL show the unit's intent as it stands and as it would be, the unit's bolt and stage, and what approval sets in motion: for a unit whose place is launched, that Flume runs the place's own stage again, the one it runs or its kind's first where none runs, and the unit goes on from there with no approval asked, its revised change due for the next batch; for one whose launch Flume has not started, that it is dropped and launched again.

#### Scenario: An amendment to a unit in code
- **WHEN** proposal N amends the intent of a unit in code in a started bolt, its place launched
- **THEN** its page shows both intents, that the unit is in code in the started bolt, and that on approval Flume runs its place's own stage again with the new intent and the unit goes on from there, its revised change in the next batch

#### Scenario: A launch Flume has not started
- **WHEN** proposal N amends the intent of a unit whose launch the runner holds or has not answered
- **THEN** its page says that on approval its launch is dropped and launched again carrying the new intent

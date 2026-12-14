## MODIFIED Requirements

### Requirement: A fix of main's land is carried to the runner on the user's send of its row
Once a fix of main's code has delivered and its submission waits held, the kit's landings row SHALL carry it, and the user's send of that row SHALL be the one word that lands it: crew SHALL carry the send to the runner as a land of the fix's launch, by its own act and in ops's name, with no agent running anything, and the runner submits the fix's place (record 0056 decision 6).

#### Scenario: The user's send
- **WHEN** the runner's record shows `main--a-test-reads-its-fixture`'s code delivered and its submission held, and the user sends crew's landings card with it ticked
- **THEN** crew's next raise of the card appends one land of the fix's launch to `requests.rec`, ahead of the lands of the bolts the same send ticked, and a raise after it appends none

#### Scenario: Sent after a later fix of the kit's main was launched
- **WHEN** crew's landings card was posted with `main--red`, ops then launched `main--blue`, a fix of crew's main, and the user sends the card with `main--red` ticked
- **THEN** crew's next raise appends one land of `main--red`'s launch and leaves the card while it lands, or, with `main--blue`'s code delivered too, closes it keeping the send of `main--red` and posts the card that follows for `main--blue` alone; no raise after it appends another land of `main--red`

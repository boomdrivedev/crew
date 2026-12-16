## ADDED Requirements

### Requirement: crew bolts says a bolt the user left waits for their send at its head now
`crew bolts` SHALL say under a bolt the user left, as the drive's run record holds its leave, that it is left by the user and lands only on their send of its kit's landings card at its head now, whatever has moved its head, and SHALL give `left` in its JSON.

#### Scenario: Left at an older head
- **WHEN** `y` of `switchboard-kit` was left by `crew bolt leave` at an older head and its head is now `ddddddd`
- **THEN** `crew bolts` shows under `y` "landing: left by you: lands only on your send of land/switchboard-kit at ddddddd, its head now", and its JSON gives `left` true

#### Scenario: Not left
- **WHEN** the run record holds no leave of `y`
- **THEN** no such line is shown, and its JSON gives `left` false

## MODIFIED Requirements

### Requirement: A left bolt's land line says it would take main first once ticked
A bolt the user left on its kit's landings card, or stopped in their words to main-level ops, whose forecast against main the run record holds in conflict at its present head, SHALL be said on the kit's land row to be left by the user and to take main first once ticked, naming the files, and SHALL be none of the bolts that can land. Once a send names its head now, it SHALL take main first as any ticked bolt.

#### Scenario: Left and forecast to conflict
- **WHEN** `z` is left on `land/crew`, reads proven, and the run record holds `z` forecast to conflict with main on `README.md` at its present head
- **THEN** crew's row under land says `z` was left by the user and takes main first once ticked, forecast to conflict with main on `README.md`, and `z` is none of the bolts that can land

#### Scenario: Ticked
- **WHEN** the user ticks `z` on `land/crew` showing it at its head now
- **THEN** `z`'s line says it takes main first, until a fix taking main in moves its head

#### Scenario: Ticked at an earlier head
- **WHEN** the user ticked `z` on `land/crew` showing it at an earlier head
- **THEN** `z`'s line says it was left by the user and takes main first once ticked

## ADDED Requirements

### Requirement: A left bolt's land line says it waits for the user's send at its head now
A bolt the user left that can land SHALL be said on its kit's land row to be left by the user and to land only on their send of `land/<kit>` at its head now, whatever has moved its head and whether or not it is marked to stay. Its line SHALL say nothing of crew asking the runner to land it, and its card SHALL be read as holding it only where a send named its head now.

#### Scenario: Left at an older head
- **WHEN** `apex-zones`, not marked to stay, was left at an older head and reads proven at `d185a87`
- **THEN** its line says `left by you: lands only on your send of land/<kit> at d185a87, its head now`, and not that it lands on proof

#### Scenario: A place live on its branch
- **WHEN** the same holds while Flume names `fix--y-notes` live on `bolt/apex-zones`
- **THEN** its line also says no land of it is asked while `fix--y-notes` is live on `bolt/apex-zones`, and nothing of crew asking the runner once none is

#### Scenario: A send for an earlier head
- **WHEN** the answered card ticked it at `abc1234` and its head is now `def5678`
- **THEN** its card's stand says the card that follows carries it, not that the send holds it

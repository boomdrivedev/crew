## RENAMED Requirements

- FROM: `### Requirement: A bolt the user left stays left until they tick it`
- TO: `### Requirement: A bolt the user left stays left whatever moves its head`

## MODIFIED Requirements

### Requirement: A bolt the user left stays left whatever moves its head
A bolt SHALL be left when the user cleared it on their send of its kit's landings card, or when main-level ops recorded the user's words in its pane stopping its landing. It SHALL stay left at whatever head a fix, a take of main or Flume's landing fix moves it to, until it lands, shown unticked on each card while no send names its head. crew SHALL post no land of a left bolt on proof, and SHALL start no take-main fix for it while it is left.

#### Scenario: Cleared on a send
- **WHEN** the user sends `land/swancloud` with `x` ticked and `builds-reach-the-phone` cleared
- **THEN** `builds-reach-the-phone` is left, and the card that follows shows it unticked

#### Scenario: Left again
- **WHEN** the user sends the card that follows with `builds-reach-the-phone` cleared again
- **THEN** it stays left, unticked on the next card

#### Scenario: Main moves under it many times
- **WHEN** main moves five times while `builds-reach-the-phone` is left, each move conflicting with it
- **THEN** no take-main fix is started for it, its head stays where it was, and it stays left on the card, asked for no more than any other row

#### Scenario: Its head moves
- **WHEN** Flume's landing fix takes main into `y`, not marked to stay and left at `abc1234`, and `y` reads proven at `def5678`
- **THEN** no land of `y` is posted on proof, its leave is recorded at `def5678`, and the card asks for `y` unticked at `def5678`

#### Scenario: A fix makes it no row for a while
- **WHEN** a fix builds on `z`, left, so that `z` is no row of its kit's landings card while the fix runs
- **THEN** `z`'s leave is kept as recorded, and `z` is left again once it reads proven

### Requirement: A bolt stopped in ops's pane is shown as left
A bolt whose landing main-level ops recorded the user's words stopping SHALL be shown on its kit's landings card unticked, as a bolt the user left, at its head now, and SHALL be treated as left until it lands, whatever moves its head.

#### Scenario: Stopped, then the card is raised
- **WHEN** ops records the user's words stopping `z`'s landing, and `land/crew` is raised
- **THEN** `z`'s row is unticked, the card's note says `z` was stopped on the user's words, and no take-main fix is started for it

#### Scenario: Ticked after a stop
- **WHEN** the user then ticks `z` on a send of `land/crew` showing `z` at its head now
- **THEN** `z` lands on that send at that head, or takes main first as any ticked bolt, and stays left until it lands

### Requirement: A ticked bolt's approval stands while its own work is unchanged
The user's send on a kit's landings card SHALL stand for each bolt they ticked and had not left, at any later head whose own work is the same as at the head they ticked. A bolt's own work SHALL be the non-merge commits its head holds that GitHub's main does not. A bolt whose send stands SHALL be no row of any later landings card, and crew SHALL post its land on that send once it reads proven at its new head, with no card asking for it.

#### Scenario: A refused bolt takes main in
- **WHEN** the user sent `land/crew` with `z` ticked at `abc1234`, Flume refused `z`'s landing in conflict with main, and `z`'s take-main fix, resolving the conflict in its merge, merged into `z`, which reads proven at `def5678`
- **THEN** no landings card asks for `z`, crew posts `z`'s land at `def5678` on that send, and `crew card read land/crew` names `z` among the bolts the user's earlier send lands, with that land's request

#### Scenario: The head moves by taking main in before the landing
- **WHEN** the user sent `land/crew` with `y` and `z` ticked, `y` is landing, and a take-main fix moves `z`'s head before crew posts its land
- **THEN** the card is left as it is, and once `z` reads proven at its new head crew posts its land on the same send

#### Scenario: The host's copy is brought level
- **WHEN** the user ticked `z` at the host copy's head `abc1234`, and the copy is brought level with GitHub's `def5678`, whose merges bring in only main's commits
- **THEN** the send stands for `z` at `def5678`

#### Scenario: Two take-main fixes in a row
- **WHEN** the user ticked `z` at `abc1234`, and two take-main fixes later `z` reads proven at `0a1b2c3`, holding the same commits of its own as at `abc1234`
- **THEN** the send stands for `z` at `0a1b2c3`

### Requirement: A row the user left keeps its box and says whether it would take main first
Each row of a bolt the user left SHALL be forecast against main whenever the card is raised, as every row is, and SHALL keep its box. When its forecast against main finds a conflict, the row SHALL say it would take main first if ticked, on which files and at which revision of main, and that once ticked it takes main in first and is then asked for again; otherwise it SHALL say it lands clean.

#### Scenario: Left and clean
- **WHEN** `z` is left and its forecast against main finds no conflict
- **THEN** its row says no conflict is forecast

#### Scenario: Left and in conflict
- **WHEN** `z` is left and its forecast finds a conflict with main on `README.md` at `e4f5a6b`
- **THEN** its row says it would take main first if ticked, forecast to conflict with main on `README.md` at `e4f5a6b`, and that, ticked, it takes main in first, then is asked again

## ADDED Requirements

### Requirement: A send lands a bolt the user left only at the head it named
The user's send SHALL land a bolt they left only at the head the send named, and only when that is the bolt's head when crew carries the land to the runner. A send for an earlier head SHALL approve no later one, whatever moved it and its own work unchanged or not: crew SHALL post no land of it on that send, and the card that follows SHALL ask for it again, saying what changed.

#### Scenario: A send naming its head now
- **WHEN** `y`, left at `abc1234`, reads proven at `def5678`, and the user sends `land/crew` showing `y` at `def5678` with `y` ticked
- **THEN** crew posts one land of `y` on that send at `def5678`

#### Scenario: A send naming an earlier head
- **WHEN** the user ticked `y`, left, on `land/crew` showing it at `abc1234`, and before crew carried the land Flume's landing fix took main into `y`, its own work unchanged, and `y` reads proven at `def5678`
- **THEN** no land of `y` is posted, the card closes saying `y`'s head is now `def5678`, its own work unchanged since the send at `abc1234`, but a send lands it only at the head it names, and the card that follows asks for `y` unticked at `def5678`

#### Scenario: A bolt not left
- **WHEN** the same holds of `z`, marked to stay and not left
- **THEN** crew posts `z`'s land on that send at `def5678`

### Requirement: The write that posts lands on proof re-checks each leave at the tip
The plan write that posts lands on proof SHALL read the bolts the user left from the run record at the tip it is applied to, and SHALL post no land on proof of any of them, at whatever head its leave was recorded.

#### Scenario: A leave recorded after the raise read
- **WHEN** the run record at the tip holds `crew bolt leave`'s stop of `y` at `abc1234`, and the raise asks the write to land `y` on proof at `def5678`
- **THEN** the write posts no land of `y`

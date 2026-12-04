## ADDED Requirements

### Requirement: A fix of main's land that did not land comes back on its kit's card
A fix of main whose land crew posted SHALL stay on its kit's landings card until GitHub's main holds the commit Flume reports it landed at, or the runner reports it dropped. In flight, it SHALL hold the answered card open with no row. A land the runner or Flume stopped, a refusal at submit among them, SHALL give it its row back with its box in their words, its send spent; one Flume's verdict refused SHALL be held with no box.

#### Scenario: Sluice refuses the fix's land at submit
- **WHEN** the user sent `land/crew` with `main--red` ticked at `bf67379`, crew posted its land, the runner answered it done, and Flume's status of the fix's place carries the merge queue's refusal at submit, `the merge queue refused the submission: sluice submit: GitHub's allowance of calls for app 5719968 is spent until 15:56`
- **THEN** the card is closed saying `main--red`'s landing at `bf67379` was stopped, nothing of the fix's, in those words, its send spent, never that it landed or left the plan, and the card that follows has `main--red` as a row with its box

#### Scenario: The rail's read raises the card after the stop
- **WHEN** the user's send on `land/crew` ticked `main--red`, its land was stopped, and no act of crew's has raised the card since
- **THEN** the rail's next read names `main--red` as a row the card does not offer as it stands, and raises the card, which closes naming the stop; while the land is in flight, the read raises nothing for it

#### Scenario: Asked again on a new send
- **WHEN** `main--red`'s land on `req_k1`'s send was stopped at `bf67379`, and the user sends the card that follows with `main--red` ticked
- **THEN** one land of `main--red` is posted on that send, and none on `req_k1`'s

#### Scenario: In flight
- **WHEN** the user sent `land/crew` with `main--red` ticked, its land is posted, and Flume's status has its submission `#413` under test
- **THEN** `land/crew` is left as it is, with no row for `main--red` and no land posted

#### Scenario: Flume reports it landed and main does not hold it
- **WHEN** Flume's status has `main--red`'s place over, landed at `d185a87`, and GitHub's main, as crew last fetched it, does not hold `d185a87`
- **THEN** `land/crew` is left as it is

#### Scenario: Landed on main
- **WHEN** Flume's status has `main--red`'s place over, landed at `d185a87`, and GitHub's main holds `d185a87`
- **THEN** the card is closed saying `Landed on GitHub's main: main--red at d185a87`

#### Scenario: Landed long ago
- **WHEN** Flume's status has a fix of crew's main over, landed, and no card of crew's shows it or keeps a send of it
- **THEN** it is no row, and crew reads nothing of main for it

## ADDED Requirements

### Requirement: A fix of main stays on its kit's row until GitHub's main holds it
A fix of main whose land crew posted SHALL stay a line of its kit's landings row until the runner reports it landed or dropped. Its line SHALL say how its landing stands: in flight, after its land's request; stopped, at its head in the runner's or Flume's words, landing again on the user's send of the kit's card; refused, in Flume's words.

#### Scenario: A fix whose land the merge queue refused at submit
- **WHEN** crew posted `main--red`'s land, and Flume's status of its place carries the merge queue's refusal at submit, `the merge queue refused the submission: sluice submit: GitHub's allowance of calls for app 5719968 is spent until 15:56`
- **THEN** crew's landings row has a line for `main--red` saying its landing at `bf67379` was stopped, nothing of the fix's, in those words, and that it lands again on your send of `land/crew`

#### Scenario: A fix in flight
- **WHEN** `main--red`'s land is request 61, and Flume's status has its submission `#413` under test
- **THEN** its line says it was sent on the user's word, request 61, and `landing #413 under test`

## MODIFIED Requirements

### Requirement: The landings card's read prints the lands crew posted
`crew card read land/<kit>`, once the user has sent the card, SHALL print the rows the send lands in the card's order, those an earlier send still lands first, each with the land crew posted for it and its request, or why none is posted: it takes main first, its land was stopped, or it landed or left the plan since, a fix of main only once landed or dropped. A send ticking no row SHALL print that nothing lands. The read SHALL print no command for any agent to run (record 0056 point 5).

#### Scenario: Two bolts sent
- **WHEN** the user sent `land/crew` with `a` and `c` ticked and `b` cleared, and crew's raise posted `a`'s land as request 57 and `c`'s as request 58
- **THEN** `crew card read land/crew` prints `a` then `c`, each with its request, and no `crew bolt submit` or other command

#### Scenario: A ticked bolt taking main first
- **WHEN** the user ticked `z` on `land/crew`, and the run record holds `z` forecast to conflict with main at the head the card showed
- **THEN** the read says `z` takes main first and the user's send stands for it, and names no land of `z`

#### Scenario: Nothing ticked
- **WHEN** the user sent `land/crew` with no box ticked
- **THEN** the read says nothing lands, and no land is posted

#### Scenario: A fix of main sent after a later fix was launched
- **WHEN** the user sent `land/crew` with `main--red` ticked, ops having launched `main--blue`, a fix of crew's main, after the card was posted, and crew's raise posted `main--red`'s land as request 7
- **THEN** the read names `main--red` to land, with request 7, and never says that it left the plan

#### Scenario: A fix of main dropped since the send
- **WHEN** the user sent `land/crew` with `main--red` ticked, and `requests.rec` now holds a drop of its launch
- **THEN** the read says `main--red` was dropped and is no fix to land

#### Scenario: A fix of main an earlier send lands
- **WHEN** the user's send of `land/crew` ticked `main--red`, crew posted its land as request 7, and the card that followed waits on the user
- **THEN** the read names `main--red` among what an earlier send lands, with request 7, at the head Flume's status names its place at; where crew can't read that head, it says it can't tell, and why

## ADDED Requirements

### Requirement: Crew calls never pile up
A crew call's cost SHALL grow neither with the size of the drive's records nor with the other calls in flight. A host's writes to one drive's branch SHALL be taken one at a time, each on the tip the one before pushed, a write waiting 60 seconds at most for its turn, then refused naming the command whose turn it is, nothing written. An act's own entry SHALL wait for no turn. A read SHALL take no turn and check each blob once per host. No `recfix --check` SHALL run past 30 seconds.

#### Scenario: Many calls at once on one host
- **WHEN** twelve crew commands on one host, its cache of the state repository not yet made, each push a run-record entry to a branch whose day file for that host holds three thousand entries
- **THEN** each ends within two minutes, every entry lands as a commit of its own, no push of theirs is refused, and recfix is given no more than the entries each write added, never the day

#### Scenario: A delivered tell with entries the host kept
- **WHEN** `crew tell` delivers its message on a host holding forty entries its branch lacks, kept from pushes refused before, beside a day of three thousand
- **THEN** the tell ends in moments, its entry and the forty pushed as a chain of commits checked in one recfix, never one a commit or a replay

#### Scenario: A delivered tell whose turn another command holds
- **WHEN** `crew tell` delivers its message while another command of the host holds the branch's turn
- **THEN** the tell ends without waiting, running no recfix and no git, its entry in the host's file, and that command pushes the entry once its turn ends

#### Scenario: A write that waited its turn
- **WHEN** a command holding the branch's tip from before another write of the host pushed takes its turn
- **THEN** its write is made on the commit that write pushed, and its push is not refused

#### Scenario: A write behind one that does not end
- **WHEN** another command on the host holds the branch's turn longer than a write waits
- **THEN** the write is refused once its wait is spent, naming that command's process, its command's first words and since when it writes, nothing is made or pushed, and once the holder ends the next write lands

#### Scenario: A read while a write holds its turn
- **WHEN** a command fetches the drive's branch and reads its plan while another command on the host holds the branch's turn
- **THEN** the read answers without waiting

#### Scenario: A blob read on the host is checked once
- **WHEN** eight commands of the host read the drive's plan at once, at a tip none of them has read
- **THEN** recfix checks that plan once, for the first reader, the others reading its verdict; a read of a later tip checks only the records it changed; and a read of the earlier tip checks nothing

#### Scenario: A runner's file read again
- **WHEN** crew reads a runner's `places.rec` whose text passed on the host before, and again with one record added
- **THEN** the first read runs no recfix, and the second gives recfix that record under the file's descriptor alone; a record added that breaks the descriptor is refused naming its line in the file

#### Scenario: A check that does not end
- **WHEN** a `recfix --check` crew runs is still running after 30 seconds
- **THEN** it is ended, and the file is refused as one crew could not check, naming it

## MODIFIED Requirements

### Requirement: The state is written only through crew, one commit a write
Every write to a drive's branch SHALL be made by a crew command. It SHALL fetch the branch over https into crew's bare cache, apply itself to the tip, check each record it adds or changes, commit touching no working tree, and push without force. A push rejected because the branch moved SHALL have the write applied again to the new tip, up to six times, after a growing wait before each replay's fetch, 23.5 seconds in all at most. A write that changes several files SHALL be one commit.

#### Scenario: Two hosts write at once
- **WHEN** a write from the box and a write from mac-studio reach the same drive's branch together
- **THEN** both land, one after the other, and nothing is merged

#### Scenario: Each replay waits longer
- **WHEN** a write's push is refused for the nth time and a replay follows
- **THEN** it waits between half and all of the nth of 0.5, 1, 2, 4, 8 and 8 seconds, drawn afresh, before it fetches the branch again, so writers refused at one moment replay apart

#### Scenario: A busy branch is outwaited
- **WHEN** another writer moves the branch before each of a write's first three pushes
- **THEN** the write waits before each fresh fetch, each wait longer than the one before, and lands on its fourth push on top of the other writer's last commit

#### Scenario: A branch that will not take the write
- **WHEN** the branch moves before every one of a write's pushes
- **THEN** the write is applied seven times, waits before each fresh fetch but the last, no more than 23.5 seconds in all, and is refused saying the branch kept moving, how many times the write was applied and how long it waited

#### Scenario: A write of two files
- **WHEN** a command changes the plan and appends a move
- **THEN** one commit holds both, and no reader sees the plan change without the move

#### Scenario: A file that fails its check
- **WHEN** a record a write adds or changes fails `recfix --check` under its file's descriptors, repeats a key its record set holds, or the write breaks crew's rules
- **THEN** nothing is pushed, and the command says which file and why, naming the record's line in the file

#### Scenario: A record added to a file of thousands
- **WHEN** a write appends one request to a `requests.rec` of thousands, or one entry to a day of the run record
- **THEN** recfix is given that record under the file's descriptors and nothing else of the file

#### Scenario: A descriptor that allows a field more
- **WHEN** a write brings a file's descriptor in step with crew's, allowing a field the branch's did not
- **THEN** the records the file held are not checked again, and a descriptor that asks a field more, or narrows a type, has every record of the file checked, in parts of 200 records

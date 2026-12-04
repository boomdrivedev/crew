## ADDED Requirements

### Requirement: A refresh whose sources have not moved reads no file
When the drive's branch and each of its runners' branches stand at the commits the host's follower last read, its refresh SHALL read no file of the state repository and check nothing, serving the plan, the run record, the runners' readings and what it worked out from them as it read them.

#### Scenario: Nothing moved since the last refresh
- **WHEN** the follower refreshes, wldn's branch and its runner's branch on deneb at the commits its last refresh read
- **THEN** it lists no commit, reads no blob, opens no file, runs no recfix and parses no record, and serves wldn's run record and runner's reading as the last refresh gave them

### Requirement: A refresh after a change parses and checks only the records that changed
After a runner's report or a write to the drive's branch, the host's follower SHALL read only the blobs that moved and parse only the records they add or change. It SHALL check those records alone against the text that last passed on the host, which it holds and does not read again. It SHALL work out again only what rests on what moved.

#### Scenario: A runner's report changes one place
- **WHEN** deneb's runner reports one place moved, its `places.rec` of 19 MB otherwise unchanged, and wldn's branch has not moved
- **THEN** the follower's next refresh reads that file's new blob alone, gives recfix that place's record under the file's descriptor, parses that record and decodes its status alone, and reads wldn's run record not again

#### Scenario: A place that fails its check
- **WHEN** a runner's report brings a `places.rec` whose changed place fails recfix's check
- **THEN** the runner reads as one crew can't read, naming the file, and the next report is checked against the text that last passed

#### Scenario: The drive's branch gains an entry
- **WHEN** wldn's branch moves by one entry appended to the day's run record file
- **THEN** the follower's next refresh reads that file's new blob alone, parses that entry alone, and checks no plan whose blob did not move

#### Scenario: This host's own run record grows
- **WHEN** a command on this host appends an entry to its day file of the run record, and the follower's sweep reads this host's record
- **THEN** it reads the bytes after the file's last whole record and parses that entry alone, and a day file that did not move is not opened

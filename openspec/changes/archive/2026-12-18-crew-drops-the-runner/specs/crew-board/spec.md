# Spec Delta

## MODIFIED Requirements

### Requirement: With nothing moved, the follower starts nothing and writes its frames again from its last read
When nothing has moved, the follower SHALL start no read and no process, and at a tick of its clock none beyond its fetches and a carry pass of each drive of its host that holds work to carry (request-carry), and SHALL write each drive's rail frame, board frame and agents' views again from its last read, as of the check.

#### Scenario: An idle host
- **WHEN** the host's follower on mac-studio ticks, every card it acts on answered at an earlier ask, nothing it read has moved since its last refresh, and no drive of mac-studio holds work to carry
- **THEN** it fetches each repository once and starts no other process: no git besides, no gather, no ssh, no sluice, no Pending You bridge, no herdr and no portless; it asks the box nothing, and writes wldn's frames again from its last read, each saying the time of this refresh

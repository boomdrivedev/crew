## REMOVED Requirements

### Requirement: An amendment's retry crew asks again is one entry naming its request
**Reason**: crew asks no amendment retry again (`bolt-teams`), so no `unit.retry` entry is written.
**Migration**: An older `unit.retry` entry stays in the record and is read as written. The carry of a cancel card's answer is `run-record` "A held drop and the carry of its card are entries of the work".

## ADDED Requirements

### Requirement: A held drop and the carry of its card are entries of the work
A proposal's drop held for its card SHALL be recorded as its `unit.drop` or `chore.drop` with `State: held` and a `Note` saying nothing is dropped and its card asks. The carry of the user's answer SHALL be one `<kind>.cancel` or `<kind>.keep` on the work and its bolt, with the card's `Key` and the answer in crew's words, a cancel's `Note` saying Flume keeps its branch, and none of the user's own words (`record.3`).

#### Scenario: Held, then cancelled
- **WHEN** proposal 4 drops `a` while its place stands, and the user then picks cancel on its card
- **THEN** the run record holds `unit.drop` on `unit/a` with `State: held`, then `unit.cancel` on `unit/a` and `bolt/x` with `Key: cancel/a` and `Answer: picked cancel`

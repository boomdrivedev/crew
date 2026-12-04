## ADDED Requirements

### Requirement: An amendment's retry crew asks again is one entry naming its request
Each amendment's retry crew asks again SHALL be recorded as one `unit.retry` on `unit/<unit>` and its bolt, carrying the retry's number in `requests.rec` as `Request` and none of its words, which hold the user's amendment (`record.3`).

#### Scenario: One retry asked again
- **WHEN** the rail's read asks `a`'s refused retry again as request 3
- **THEN** the run record holds a `unit.retry` on `unit/a` and `bolt/x` with `Request: 3`, and no word of the retry's

#### Scenario: Two in one write
- **WHEN** one rail read asks the retries of `a` and `b` again
- **THEN** the run record holds one `unit.retry` for each, both written by that one plan write

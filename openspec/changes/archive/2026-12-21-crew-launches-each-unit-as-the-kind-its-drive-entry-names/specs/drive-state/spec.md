## ADDED Requirements

### Requirement: A launch's kind is one of crew's or a kind's identity
A launch's `Kind` in `requests.rec` SHALL be `change`, `chore`, `fix`, `crew/bolt`, or a kind's identity, `<source>/<name>@<version>`: its source and its name each lowercase words with dashes, and its version a whole number. `recfix --check` SHALL refuse any other, by the file's descriptor, which a write brings in step on a branch whose file holds an older one.

#### Scenario: A launch of boomdrive-alpha's change kind
- **WHEN** a write appends a launch of `unit/a` naming `Kind: boomdrive-alpha/change@1`
- **THEN** `requests.rec` passes `recfix --check`

#### Scenario: A kind named by its source with no version
- **WHEN** `requests.rec` holds a launch naming `Kind: boomdrive-alpha/change` or `Kind: flume/bolt`
- **THEN** `recfix --check` refuses it

#### Scenario: A branch whose descriptor takes no identity
- **WHEN** a branch's `requests.rec` holds the descriptor whose `Kind` takes `change`, `chore`, `fix` and `crew/bolt` alone, and a write appends a launch naming `Kind: boomdrive-alpha/change@1`
- **THEN** the write brings the descriptor in step with crew's, and the file passes `recfix --check`

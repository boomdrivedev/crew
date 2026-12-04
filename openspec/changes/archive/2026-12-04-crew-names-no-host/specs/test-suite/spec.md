# Spec Delta

## MODIFIED Requirements

### Requirement: What a test leaves running ends with it
What a test leaves running in its process group SHALL be ended once the test ends, passed or failed: sent SIGTERM, and SIGKILL when it is still there five seconds later. The runner SHALL exit as the test did. A signal that stops the runner SHALL end the test and what it left, and a runner killed outright SHALL take them with it. A card's crit reading, which crew starts in a session of its own, SHALL end once the test's shell has.

#### Scenario: A process left running
- **WHEN** a test starts a process in the background and exits 3 without ending it
- **THEN** the process is ended and the runner exits 3

#### Scenario: A process that ignores SIGTERM
- **WHEN** a process a test left running ignores SIGTERM
- **THEN** it is sent SIGKILL and ends

#### Scenario: A stopped runner
- **WHEN** the runner of a test that is still running is sent SIGTERM
- **THEN** the test and what it started end, the runner exits 143, and the slot is free

#### Scenario: A killed runner
- **WHEN** the runner of a test that is still running is killed with SIGKILL
- **THEN** the slot is free for the next test, and the test and what it started end

#### Scenario: A card's session
- **WHEN** a test that started a card's crit reading, in a session of its own, ends while the reading waits on no decision
- **THEN** the reading ends, writing no decision

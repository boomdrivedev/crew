## MODIFIED Requirements

### Requirement: The host module installs recutils and crit
With `services.boomdrive-crew` enabled, the system profile SHALL hold recutils and crit, beside crew. Its crit SHALL be the version crew's reviews are built and tested against, the one `tests/stubs/crit` says it behaves as, from crit's own flake at that release tag.

#### Scenario: The profile
- **WHEN** a system of either platform enables `services.boomdrive-crew`
- **THEN** its system profile holds recutils's `recsel` and crit's `crit`, and its one crit is at the version `tests/stubs/crit` says it behaves as

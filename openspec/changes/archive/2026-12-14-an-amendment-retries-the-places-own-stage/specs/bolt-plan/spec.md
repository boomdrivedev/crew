## RENAMED Requirements

- FROM: `### Requirement: A unit's intent is amended through crew, its construct run again`
- TO: `### Requirement: A unit's intent is amended through crew, its place's stage run again`

## MODIFIED Requirements

### Requirement: A unit's intent is amended through crew, its place's stage run again
`crew unit amend <unit> "<new intent>"` SHALL replace the unit's intent. A unit with a place SHALL also be marked amended, its place's own stage run again with the new intent as the bolt's work is started, never handed to a team's host or told to a conductor. The command, direct or by an approval, SHALL answer once its write is made and wait on no agent (`code.9`). A unit merged into its bolt or landed SHALL be refused; run by the planner it SHALL be refused outside a proposal.

#### Scenario: A queued unit
- **WHEN** an amendment to a queued unit's intent is applied
- **THEN** the unit's intent is the new one, and nothing else changes

#### Scenario: A unit in code
- **WHEN** an amendment to a unit in code is applied
- **THEN** the unit's intent is the new one, the unit is marked amended, and the command answers once its write is made, naming no team, host or conductor

#### Scenario: A merged unit
- **WHEN** `crew unit amend` names a unit that has merged into its bolt
- **THEN** it is refused; what is needed is a fix or a new unit

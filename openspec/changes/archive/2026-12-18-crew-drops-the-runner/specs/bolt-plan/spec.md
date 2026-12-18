# Spec Delta

## MODIFIED Requirements

### Requirement: A start's launches name no host or stream, and a start reads no host
Each launch `crew bolt start <bolt>` requests SHALL be in the bolt's repository and name no host or stream, for crew's carry on the drive's machine to take. `crew bolt start` SHALL start no agent, make no branch and read no host.

#### Scenario: A start reads no host
- **WHEN** `crew bolt start console-pages` runs for wldn, where any read of a host fails the run
- **THEN** it requests the launch of `bolt/console-pages`'s base place, naming the bolt's repository, and reads no host

### Requirement: A fix names its bolt, and a fix of main its kit alone
`crew fix <bolt> <name> "<words>"` SHALL request a fix place on `bolt/<bolt>`, and `crew main fix <kit> <name> "<words>"` one on the kit's main, each in the kit's repository and naming no host or stream, for crew's carry on the drive's machine to take, in the stream that host maps it to. Neither SHALL take a team; `--drop` SHALL drop either's launch, and `crew fix` SHALL take no `--merge`, `--wait` or `--bolt`. A fix of main where no runner answers for the drive SHALL be refused, naming it.

#### Scenario: A fix on a bolt
- **WHEN** wldn-planner runs `crew fix b zone-check "the zone check fails on tenants with no region"`
- **THEN** a launch request of a fix on `bolt/b` names its kit's repository and the words and no host or stream, and no slot or agent of crew's is involved

#### Scenario: A team's name where the bolt goes
- **WHEN** an agent runs `crew fix swb-1 zone-check "<words>"` and no bolt is named `swb-1`
- **THEN** it is refused, naming no bolt `swb-1`, and nothing is requested

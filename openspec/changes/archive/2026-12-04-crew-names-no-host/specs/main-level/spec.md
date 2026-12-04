# Spec Delta

## ADDED Requirements

### Requirement: A deploy offer comes only from a deployer the host names
`crew ops offer` SHALL be refused, recording and raising nothing, for a kit whose repository the teams file's `deployers` does not list on the drive's main level's host, naming the repository and `deployers`, and for an offer whose commit no kept checkout there holds, naming why. A kit with no deployer named SHALL get no deploy offer.

#### Scenario: A kit whose deployer is named
- **WHEN** the main level's host's teams file gives `deployers` `["pat/site"]` and `pat/site`'s deployer runs `crew ops offer prod --label pat --to abc1234 --from none`, `abc1234` on `pat/site`'s main
- **THEN** `deploy/prod` is a row, its card raised as before

#### Scenario: A kit with no deployer named
- **WHEN** the teams file gives no `deployers`, and `crew ops offer prod --label pat --to abc1234 --from none` runs for a commit on `pat/site`'s main
- **THEN** it is refused, naming `pat/site` and `deployers`, no `ops.offer` entry is written, and no card is raised

#### Scenario: A commit no kit holds
- **WHEN** the teams file gives `deployers` `["pat/site"]` and the offer names a commit no kept checkout on the main level's host holds
- **THEN** it is refused, saying no kit there holds the commit, and nothing is recorded

## REMOVED Requirements

### Requirement: The operator's brief names where its host keeps swancloud, or says it keeps none
**Reason**: crew names no fleet's checkout (record 0071, `code.12`): how this host's configuration changes is the host's own instructions, which the operator gets after its brief.
**Migration**: A host whose drives are changed in a fleet's repository says how in Flume's `[kinds.crew-operator.agents] instructions`.

### Requirement: The operator's brief fetches swancloud first unless its checkout is the runner's clone
**Reason**: crew names no fleet's checkout and fetches none for the operator (record 0071, `code.12`).
**Migration**: The host's Flume instructions for `crew-operator` say where its configuration is changed and how, fetches among it.

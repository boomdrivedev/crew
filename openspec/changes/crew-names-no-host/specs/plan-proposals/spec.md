# Spec Delta

## ADDED Requirements

### Requirement: A proposal opens in crit as crew plan proposed prints it
`crew plan proposed <n> [--label L] --open` SHALL write the proposal, exactly as `crew plan proposed <n>` prints it, to a file on the host it runs on, and open that file in crit in the caller's terminal for the user to read and comment on, refusing, with the file's path, where crit is not on the host's path. It SHALL read only the drive's branch, so it works from any host. It SHALL write nothing to the branch or the run record.

#### Scenario: Opened from the rail's shell
- **WHEN** the user runs `crew plan proposed 3 --label wldn --open` in a herdr pane
- **THEN** crit opens a review of a file holding the same text `crew plan proposed 3 --label wldn` prints

#### Scenario: No crit on the host
- **WHEN** crit is not on the host's path and the user runs `crew plan proposed 3 --label wldn --open`
- **THEN** it is refused, naming crit and the file the proposal was written to

## MODIFIED Requirements

### Requirement: A proposal with no new unit, or more than fifteen, has a hold-to-approve card
When proposal n makes no unit or chore new to a bolt or the queue, whether it drops, amends, moves or orders units or makes or orders bolts, alone or in any mix, or when it makes more than fifteen new, its card SHALL be a hold-to-approve of low risk, reversible, with no boxes and its change drawn on its face, its picture and its text. The card of more than fifteen SHALL say it links the proposal's crit reading.

#### Scenario: No new unit
- **WHEN** the proposal only orders a unit first
- **THEN** the card is a hold-to-approve with no boxes, and approving it applies it whole

#### Scenario: Sixteen new units
- **WHEN** the proposal adds sixteen units
- **THEN** the card is a hold-to-approve with no boxes, and says it links the proposal's crit reading

## REMOVED Requirements

### Requirement: A proposal opens in plannotator as crew plan proposed prints it
**Reason**: crew runs no Plannotator; a proposal opens in crit (record 0071).
**Migration**: "A proposal opens in crit as crew plan proposed prints it": the same command opens it in crit.

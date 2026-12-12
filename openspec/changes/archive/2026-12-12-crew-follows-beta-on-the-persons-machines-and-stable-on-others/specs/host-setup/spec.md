# Spec Delta

## ADDED Requirements

### Requirement: Setup pins crew at crew's stable
crew's setup skill SHALL start a Mac's flake from crew's template at the tag of GitHub's latest release of crew, which follows crew's stable. It SHALL take a later release of crew only at the tag of GitHub's latest release, and never at main, a branch, or a tag that GitHub's latest release is not.

#### Scenario: A new Mac
- **WHEN** GitHub's latest release of crew is `v0.71.0`, and crew's tags also hold `v0.72.0`, a version that only crew's beta has held
- **THEN** the skill starts the Mac's flake from `github:boomdrivedev/crew/v0.71.0#darwin`, and the flake's crew input names `v0.71.0`

#### Scenario: Taking a new release
- **WHEN** the person asks the skill to take a new release of crew, the Mac runs `v0.71.0`, GitHub's latest release is `v0.73.0`, and crew's tags hold `v0.74.0` too
- **THEN** the skill sets the crew input's tag to `v0.73.0`, updates the input, commits and switches

#### Scenario: Already on crew's stable
- **WHEN** the person asks the skill to take a new release of crew, and GitHub's latest release is the release the Mac runs
- **THEN** the skill says the Mac runs crew's stable, and changes nothing

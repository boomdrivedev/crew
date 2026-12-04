# Spec Delta

## MODIFIED Requirements

### Requirement: Sites are listed by bolt, with no server for a started bolt's work
`crew sites [<label>] [--json]` SHALL list, for each of the drive's hosts, its main level's and each its runners answer on, each bolt in flight there, as the runner that took its work reported. A started bolt SHALL be listed with no place and no dev server, saying its work runs in Flume's places, whose servers crew does not show yet, until the runner reports a place's addresses. A host that does not answer SHALL be named, with its bolts from the plan.

#### Scenario: A started bolt's work shows no server
- **WHEN** `an-installs-apex-is-its-own-zone` is a unit of started bolt `apex-zones`, and a dev server runs through portless in a worktree of its kit on the box
- **THEN** `crew sites wldn` lists `apex-zones` under the box saying its work runs in Flume's places, whose servers crew does not show yet, with no URL, and crew ran no `devurl`

#### Scenario: A host that does not answer
- **WHEN** the box does not answer
- **THEN** `crew sites wldn` names the box as not answering, with `apex-zones` from the plan, and lists every other host's bolts

## REMOVED Requirements

### Requirement: The URL is the one to open from where crew runs
**Reason**: crew shows no URL for a started bolt's work, which runs in Flume's places, and names no fleet's domain (record 0071, `code.12`); a place's address is its portless name, once the runner reports it.
**Migration**: `crew sites` lists the bolts on each host; the place's portless name opens it on its host.

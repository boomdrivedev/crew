# crew-sites Specification

## Purpose
Lists every host's bolts, units and running dev servers in one place, with the URL to open each from where you are, so the user and the operator agent never hunt for a port or a worktree.

## Requirements

### Requirement: A host that does not answer is named
When a host cannot be reached, `crew sites` SHALL list its bolts from the plan with no worktrees or URLs, and name the host as unreachable.

#### Scenario: The box is stopped
- **WHEN** the box is down
- **THEN** its bolts are listed from the plan, marked unreachable, and every other host's sites are listed as usual

### Requirement: Sites are listed by bolt, with no server for a started bolt's work
`crew sites [<label>] [--json]` SHALL list, for each of the drive's hosts, its main level's and each its runners answer on, each bolt in flight there, as the runner that took its work reported. A started bolt SHALL be listed with no place and no dev server, saying its work runs in Flume's places, whose servers crew does not show yet, until the runner reports a place's addresses. A host that does not answer SHALL be named, with its bolts from the plan.

#### Scenario: A started bolt's work shows no server
- **WHEN** `an-installs-apex-is-its-own-zone` is a unit of started bolt `apex-zones`, and a dev server runs through portless in a worktree of its kit on the box
- **THEN** `crew sites wldn` lists `apex-zones` under the box saying its work runs in Flume's places, whose servers crew does not show yet, with no URL, and crew ran no `devurl`

#### Scenario: A host that does not answer
- **WHEN** the box does not answer
- **THEN** `crew sites wldn` names the box as not answering, with `apex-zones` from the plan, and lists every other host's bolts

## MODIFIED Requirements

### Requirement: A start marks the bolt Flume's and launches its pieces in order
`crew bolt start`'s write SHALL set `Path: flume` on the bolt, and no `Team`, and append the bolt's own launch ("A start launches the bolt's base place before its pieces"), then a launch for each of its units and chores in the file's order, cut from `bolt/<bolt>`, in the kit's repository and naming no host or stream, for a runner whose configuration names the repository to take. `crew bolt start` SHALL start, restart and greet no agent.

#### Scenario: A bolt of three
- **WHEN** `crew bolt start x` runs, `x` holding units `a` and `b`, `b` after `a`, and chore `c`, madswan's entry in the teams file names `unit_kind` `change`, and a runner answers for madswan
- **THEN** the plan marks `x` `Path: flume` with no `Team`, `requests.rec` holds a launch of `crew/bolt` for `bolt/x` and after it three launches of `change`, `change` and `chore` on `bolt/x`, each in crew's repository and naming no host or stream, and no agent starts

### Requirement: A bolt's launch, its pieces' and its land are checked before they are appended
crew SHALL refuse, naming the field, a launch of `bolt/<bolt>` that names a kind but `crew/bolt`, a base but `main`, a `Brief` or an `After`. It SHALL refuse a launch of other work that names crew's bolt kind, `crew/bolt` at any version. It SHALL refuse a `land` whose `Of` names no launch of a bolt or a fix of main, or whose `Work` is not that launch's.

#### Scenario: A fix on a bolt started before bolts were base places
- **WHEN** a fix's launch on `Base: bolt/y` is to be appended and `requests.rec` holds no launch of `bolt/y`
- **THEN** it is appended

#### Scenario: A bolt's launch with a brief
- **WHEN** a launch of `bolt/y` names a `Brief`
- **THEN** it is refused, naming `Brief`, and nothing is appended

#### Scenario: A unit's launch of crew's bolt kind at a version
- **WHEN** a launch of `unit/a` names `Kind: crew/bolt@1`
- **THEN** it is refused, saying crew's bolt kind is a bolt's base place's alone, and nothing is appended

#### Scenario: A land of a unit's launch
- **WHEN** a land whose `Of` names a unit's launch is to be appended
- **THEN** it is refused, naming the launch, and nothing is appended

#### Scenario: The requests file holds a bolt's launch and its land
- **WHEN** `requests.rec` holds a launch of `Kind: crew/bolt` and a land of it
- **THEN** `recfix --check` passes on it

## ADDED Requirements

### Requirement: A unit launches as the kind its drive's entry names
Each launch of a started bolt's unit that is not a chore SHALL name as its kind the `unit_kind` that its drive's entry in the teams file names, and each launch of a chore SHALL name `chore`, whatever `unit_kind` names. crew SHALL name no other kind for a unit.

#### Scenario: A drive whose units are boomdrive-alpha's change kind
- **WHEN** madswan's entry names `unit_kind` `boomdrive-alpha/change@1`, and `crew bolt start x` runs, `x` holding unit `a` and chore `c`
- **THEN** `requests.rec` gains a launch of `crew/bolt` for `bolt/x`, then a launch of `unit/a` naming `Kind: boomdrive-alpha/change@1` and a launch of `chore/c` naming `Kind: chore`

#### Scenario: A unit added to a started bolt
- **WHEN** madswan's entry names `unit_kind` `boomdrive-alpha/change@1`, and unit `d` is added to started bolt `x`
- **THEN** `d`'s launch names `Kind: boomdrive-alpha/change@1`

### Requirement: A drive whose entry names no unit kind launches no new unit
A plan write that would launch a unit that is not a chore, with no launch of it standing, for a drive whose entry in the teams file names no `unit_kind`, SHALL be refused, naming the drive and `unit_kind`, with nothing written. A unit such a write launches anew, as a dependent on a drop, SHALL name the kind its standing launch named. A drop, the carry of a cancel card's answer, a chore's launch and a fix's SHALL go on as before.

#### Scenario: A start with no unit kind
- **WHEN** madswan's entry names no `unit_kind`, and `crew bolt start x` runs, `x` holding unit `a`
- **THEN** the start is refused, naming madswan and `unit_kind`, and the plan and `requests.rec` are unchanged

#### Scenario: A drop with no unit kind
- **WHEN** madswan's entry names no `unit_kind`, started bolt `x` holds unit `a` and unit `b` after it, each launched of the kind `change`, and the user drops `a`
- **THEN** `requests.rec` gains a drop of `a`'s launch and of `b`'s, then a launch of `b` naming `Kind: change` and no After, in the drop's commit

#### Scenario: A chore added with no unit kind
- **WHEN** madswan's entry names no `unit_kind`, and chore `c` is added to started bolt `x`
- **THEN** `c`'s launch names `Kind: chore`

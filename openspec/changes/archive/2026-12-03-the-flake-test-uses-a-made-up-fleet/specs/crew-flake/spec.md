## MODIFIED Requirements

### Requirement: A kept repository is named by its address with its folder and checkout
The module SHALL declare `services.crew.settings.repositories` as an attribute set keyed by each repository's address, `<owner>/<name>`, each giving exactly `dir` and `checkout`, each an absolute path, with no default for either. It SHALL fail evaluation for a key that is no `<owner>/<name>`, an entry that lacks `dir` or `checkout` or gives another key, and a path that is not absolute. Where a host gives no `repositories`, the file SHALL have no such key.

#### Scenario: An entry with no checkout
- **WHEN** `services.crew.settings.repositories."birch/tool"` gives `dir` alone
- **THEN** evaluation fails

#### Scenario: A relative folder
- **WHEN** an entry's `dir` is `repositories/birch/tool`
- **THEN** evaluation fails

#### Scenario: A repository named with no owner
- **WHEN** `services.crew.settings.repositories` names `tool`
- **THEN** evaluation fails

#### Scenario: A key crew has no place for
- **WHEN** an entry gives `view` beside its `dir` and `checkout`
- **THEN** evaluation fails

### Requirement: Every drive is named once, by its label
The module SHALL take the drives under `services.crew.settings.drives` alone, as an attribute set keyed by each drive's label, and SHALL take a drive's `label` from its name, which no host SHALL set. It SHALL fail evaluation for a drive's name that is not a name crew accepts, a `label` the host sets, drives given as a list, and drives under `partitions` with no `drives`, and SHALL fail evaluation, naming `services.crew.settings.drives`, where it names no drive.

#### Scenario: A label the host sets
- **WHEN** the host's settings give the drive `cedar` the `label` `cedar`
- **THEN** evaluation fails

#### Scenario: A name crew does not accept
- **WHEN** `services.crew.settings.drives` names a drive `Cedar`
- **THEN** evaluation fails

#### Scenario: Drives as a list
- **WHEN** `services.crew.settings.drives` is a list of the made-up fleet's drives, each with its `label`
- **THEN** evaluation fails

#### Scenario: Drives under `partitions`
- **WHEN** `services.crew.settings` lists the drives under `partitions` and gives no `drives`
- **THEN** evaluation fails

#### Scenario: No drive
- **WHEN** `services.crew.settings.drives` names no drive
- **THEN** evaluation fails, naming `services.crew.settings.drives`

### Requirement: The module names the hosts crew reaches, each by its ssh name and kind
The module SHALL declare `services.crew.settings.hosts` as an attribute set keyed by each host's name, a name crew accepts, each giving exactly `ssh`, a name that is not empty, and `kind`, `darwin` or `nixos`, with no default for `hosts` or for either key. It SHALL fail evaluation for settings that give no `hosts`, a host's name crew does not accept, an entry that lacks `ssh` or `kind` or gives another key, and a `kind` that is neither.

#### Scenario: No hosts
- **WHEN** `services.crew.settings` gives the made-up fleet's drives and no `hosts`
- **THEN** evaluation fails

#### Scenario: A kind crew does not read
- **WHEN** `services.crew.settings.hosts.host-a.kind` is `macos`
- **THEN** evaluation fails

#### Scenario: A key crew has no place for
- **WHEN** `services.crew.settings.hosts.host-a` gives `home` beside its `ssh` and `kind`
- **THEN** evaluation fails

### Requirement: The module names the consoles of the host
The module SHALL declare `services.crew.settings.consoles` as an attribute set keyed by a drive's label, each an absolute path, with no default for an entry. It SHALL fail evaluation for a path that is not absolute. Where a host gives no `consoles`, the file SHALL have no such key.

#### Scenario: A relative console folder
- **WHEN** `services.crew.settings.consoles.dogwood` is `Code/clients/dogwood`
- **THEN** evaluation fails

#### Scenario: No consoles
- **WHEN** a host gives no `services.crew.settings.consoles`
- **THEN** the module's file has no `consoles` key

### Requirement: The module's file is the settings as JSON at the version crew reads
The module SHALL set `version`, which no host SHALL set, to the version `plugin/lib/crew.py` reads. The file SHALL be the settings as JSON with every unset key left out, so that for the same drives, listed in the order of their labels, and the same hosts, consoles and repositories it holds the same bytes the fleet's writer gives.

#### Scenario: crew reads the file the module writes
- **WHEN** crew loads `nix/tests/files/fleet.json` as its teams file on host-a, with no hosts file
- **THEN** it loads four drives, alder, birch, cedar and dogwood, dogwood's planner and reviewer in `dogwood-1` on account alice-review and its other roles on alice-work, every role of every drive standing, and the consoles of the four drives on host-a

#### Scenario: crew reads the kept repositories the module writes
- **WHEN** crew loads `nix/tests/files/runner.json` as its teams file on host-a, with no hosts file
- **THEN** it loads the four drives, and names birch/tool's and alder/site's folder and checkout on host-a as the file's `dir` and `checkout`

#### Scenario: The version is crew's
- **WHEN** a host's settings set `version`
- **THEN** evaluation fails, and the version the module writes is the one `plugin/lib/crew.py` reads

### Requirement: A drive's key crew cannot read, or a teams key, fails evaluation
The module SHALL fail evaluation for a `folder` that is not an absolute path, a `repos` entry that is no `<owner>/<name>`, an `accounts` that leaves out one of the five main-level roles, names another, or gives an account that is no name crew accepts, and SHALL fail evaluation, saying so, for a `teams` key, which the version crew reads has no place for.

#### Scenario: A relative folder
- **WHEN** a drive's `folder` is `work/cedar`
- **THEN** evaluation fails

#### Scenario: An account left out
- **WHEN** a drive's `accounts` gives `design`, `planner`, `ops` and `operator`, and no `reviewer`
- **THEN** evaluation fails

#### Scenario: Teams
- **WHEN** `services.crew.settings` gives `teams`
- **THEN** evaluation fails, saying the teams file crew reads has no place for teams

## ADDED Requirements

### Requirement: A drive's machine and state repository are written once, by the host or another module
A drive's `machine` and `state` SHALL each be written once: by the host's own settings, or by another module that gives them under the drive's label in `services.crew.settings.drives`, the drive's other keys staying in the host's settings under that label. Where either is written more than once at the same priority, the values equal or not, evaluation SHALL fail.

#### Scenario: A made-up fleet's drives from two modules
- **WHEN** one module gives each of the made-up fleet's four drives its `machine` and its `state`, and the host's settings give each drive its `blueprints`, `session`, `folder`, `repos`, `accounts`, `review` and `runs`, and dogwood its `roles`, and give `hosts` and `consoles`, and neither gives a key the other gives
- **THEN** the module's file holds, byte for byte, `nix/tests/files/fleet.json`, and no assertion fails

#### Scenario: A machine written twice
- **WHEN** another module gives birch its `machine` `host-a`, and the host's settings also give birch the `machine` `host-a`
- **THEN** evaluation fails

#### Scenario: A state repository written twice
- **WHEN** another module gives birch its `state` `alder/crew-state`, and the host's settings also give birch the `state` `alder/crew-state`
- **THEN** evaluation fails

### Requirement: The module writes each key of crew's teams file from its setting
With `services.crew.enable`, the module SHALL write crew's teams file from `services.crew.settings`, each key named as the file names it: `drives`, given as an attribute set keyed by each drive's label and written as the file's list of drives in the order of their labels, each with its `label`; `hosts`; `consoles`, where the host gives the consoles it opens; `repositories`, where the host gives its kept repositories; and `version`.

#### Scenario: A made-up fleet's drives
- **WHEN** `services.crew.settings.drives` names alder, birch and cedar on host-a and dogwood on host-b, with its planner in `dogwood-1`, each with a folder under the made-up user alice's home, its repositories and its accounts, `runs` naming every role `standing` and `review` giving `after_changes` 5 and `after_hours` 4; `hosts` names host-a, a Mac, and host-b, a NixOS box, with their ssh names and kinds; and `consoles` names the four drives with host-a's folder for each
- **THEN** the module's file holds, byte for byte, `nix/tests/files/fleet.json`, its drives listed under `drives` in the order of their labels, each with its `label`, `folder`, `repos`, `accounts`, `runs` and `review` and none naming a `partition`, a `flume`, an `every` or an `hours`, a drive that gives no `roles` having no `roles` key, and the file has `hosts` and `consoles` and no `repositories` key

#### Scenario: A runner host's kept repositories
- **WHEN** `services.crew.settings` gives the made-up fleet's drives, hosts and consoles, and `repositories` naming `birch/tool` and `alder/site`, each with its runner's container as `dir` and its runner's view as `checkout`
- **THEN** the module's file holds, byte for byte, `nix/tests/files/runner.json`

## REMOVED Requirements

### Requirement: Another module gives a drive its machine and its state repository
**Reason**: Its scenario named deneb's drives and file; the requirement stands, unchanged, as "A drive's machine and state repository are written once, by the host or another module", whose scenario names the flake test's made-up fleet.
**Migration**: None: the module, crew's reading and `crew drive set` are unchanged.

### Requirement: The module writes each key of crew's teams file from the setting of that name
**Reason**: Its scenario named deneb's drives and file; the requirement stands, unchanged, as "The module writes each key of crew's teams file from its setting", whose scenario names the flake test's made-up fleet.
**Migration**: None: the module, crew's reading and `crew drive set` are unchanged.

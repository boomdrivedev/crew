## ADDED Requirements

### Requirement: Pending You has a switch of its own, on with the set and crew
`boomdrive-crew` SHALL declare `services.boomdrive.pendingyou.enable` and `.package`, the switch on by default where `services.boomdrive.enable` and `services.crew.enable` both are, a host's own value winning. Pending You's package SHALL go in the system profile where its switch is on, and a `null` package installs none.

#### Scenario: The companions with the set's switch and crew
- **WHEN** a system of either platform imports `boomdrive-crew` and turns on `services.boomdrive` and `services.crew`
- **THEN** its system profile holds Pending You and `pendingyou-signin`

#### Scenario: No companions without crew
- **WHEN** the system turns on `services.boomdrive` and leaves `services.crew` off
- **THEN** its system profile holds no Pending You and no `pendingyou-signin`

#### Scenario: A companion turned on without the set's switch
- **WHEN** a system leaves `services.boomdrive` off and turns on `services.boomdrive.pendingyou.enable`
- **THEN** its system profile holds Pending You and `pendingyou-signin`

#### Scenario: A host's own Pending You
- **WHEN** a host gives its own `services.boomdrive.pendingyou.package`
- **THEN** its system profile holds that package and not the flake's

#### Scenario: No package
- **WHEN** a host gives `services.boomdrive.pendingyou.package` `null`
- **THEN** its system profile holds no Pending You and no `pendingyou-signin`, and its activation writes no Pending You folder

### Requirement: herdr's plugins hold Pending You for Herdr
Where Pending You's switch is on, herdr's plugins SHALL hold Pending You for Herdr, which runs the folder's hook launcher, after the set's own plugins, a host's own list winning.

#### Scenario: The companions' plugins
- **WHEN** a system turns on the set's switch and crew and gives no `services.boomdrive.herdr.plugins`
- **THEN** `services.boomdrive.herdr.plugins` holds the set's own plugins, then Pending You for Herdr, and no plugin after it

## MODIFIED Requirements

### Requirement: The companions are at the versions Boomdrive's set gave
Each companion's default package SHALL be the flake's `packages.<system>.<companion>`, at the version Boomdrive v0.49.2's set gave: Pending You 0.41.0 from its npm package on Node.js 24, and portless 0.17.0 built from its source on Node.js 24.

#### Scenario: The versions
- **WHEN** the flake's packages for each system are read
- **THEN** `pendingyou` is 0.41.0 and `portless` 0.17.0, and each companion's default package is the flake's

### Requirement: crew's marketplace installs its plugins into Claude Code
With the set's switch and Flume on, the activation SHALL install crew's marketplace, `boomdrive-crew`, into each Claude Code home of Flume's accounts and the default home by Claude Code's own commands, with crew's plugin where `services.crew` is installed and Pending You's where its switch is on, uninstalling each of them that is not, and each plugin of `boomdrive-crew` the home holds that the marketplace does not list.

#### Scenario: Every plugin with the set's switch and crew
- **WHEN** a system turns on the set's switch, Flume and crew
- **THEN** its activation installs `crew@boomdrive-crew` and `pendingyou@boomdrive-crew` from crew's marketplace, which lists no other plugin

#### Scenario: A companion turned off
- **WHEN** the system turns `services.boomdrive.pendingyou.enable` off
- **THEN** its activation uninstalls `pendingyou@boomdrive-crew` and installs `crew@boomdrive-crew`

#### Scenario: A plugin the marketplace no longer lists
- **WHEN** a home holds `crew@boomdrive-crew`, `pendingyou@boomdrive-crew` and `plannotator@boomdrive-crew`, and crew's marketplace lists `crew` and `pendingyou`
- **THEN** the activation uninstalls `plannotator@boomdrive-crew` from that home and keeps the other two

#### Scenario: A plugin of another marketplace
- **WHEN** a home holds `plannotator@plannotator`, from a marketplace the host's own configuration added
- **THEN** the activation names it in no command

### Requirement: A home's plugins from Boomdrive's marketplace move to crew's
The activation SHALL uninstall `<plugin>@boomdrive` from each Claude Code home that holds it, by Claude Code's own commands, for each plugin crew's marketplace lists, `crew` and `pendingyou`, so no home loads one of them twice.

#### Scenario: A home of an earlier set
- **WHEN** a home holds `crew@boomdrive` and `pendingyou@boomdrive`
- **THEN** the activation uninstalls both, and the home holds `crew@boomdrive-crew` and `pendingyou@boomdrive-crew`

#### Scenario: A home with none
- **WHEN** a home holds none of them
- **THEN** the activation uninstalls nothing from Boomdrive's marketplace

#### Scenario: Boomdrive's own plugins
- **WHEN** a home holds `flume@boomdrive`, a plugin crew's marketplace does not list
- **THEN** the activation names it in no command

## REMOVED Requirements

### Requirement: Each companion has a switch of its own, on with the set and crew
**Reason**: crew's flake gives no Plannotator or plannotator-tui, since crew opens each reading in crit (record 0071, decision 3), so Pending You is the one companion with a switch.
**Migration**: A host that sets `services.boomdrive.plannotator` or `services.boomdrive.plannotator-tui` removes those settings and installs what it wants from its own configuration. Pending You's switch is the requirement "Pending You has a switch of its own, on with the set and crew".

### Requirement: herdr's plugins hold the companions'
**Reason**: crew's flake gives no Annotate, so herdr's plugins from crew hold Pending You for Herdr alone.
**Migration**: A host that wants Annotate gives its own `services.boomdrive.herdr.plugins` list holding it. Pending You for Herdr is the requirement "herdr's plugins hold Pending You for Herdr".

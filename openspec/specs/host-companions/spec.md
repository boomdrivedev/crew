# host-companions Specification

## Purpose
What crew's host module, `boomdrive-crew`, gives a crew host of Pending You, Plannotator, plannotator-tui and portless since Boomdrive's set holds none of them (Boom: `a-host-that-runs-crew-takes-the-boomdrive-crew-flake`): their switches and packages at the paths Boomdrive v0.49.2 declared, Pending You's folder, sign-in, server and wake mod, their herdr plugins, and the Claude Code plugins of crew's marketplace.

## Requirements

### Requirement: portless has a switch of its own, on with the set
`boomdrive-crew` SHALL declare `services.boomdrive.portless.enable`, on by default where `services.boomdrive.enable` is, and `services.boomdrive.portless.package`. portless's package SHALL go in the system profile where its switch is on; the module SHALL start no proxy of portless's and trust no certificate of its.

#### Scenario: portless with the set's switch
- **WHEN** a system imports `boomdrive-crew` and turns on `services.boomdrive`
- **THEN** its system profile holds portless, and it declares no launchd agent or systemd unit of portless's

#### Scenario: No portless without the switch
- **WHEN** the system leaves `services.boomdrive` and `services.boomdrive.portless.enable` off
- **THEN** its system profile holds no portless

### Requirement: The companions are at the versions Boomdrive's set gave
Each companion's default package SHALL be the flake's `packages.<system>.<companion>`, at the version Boomdrive v0.49.2's set gave: Pending You 0.41.0 from its npm package on Node.js 24, and portless 0.17.0 built from its source on Node.js 24.

#### Scenario: The versions
- **WHEN** the flake's packages for each system are read
- **THEN** `pendingyou` is 0.41.0 and `portless` 0.17.0, and each companion's default package is the flake's

### Requirement: Pending You's sign-in signs Claude Code and herdr in
Beside a Pending You, the profile SHALL hold `pendingyou-signin`, which runs Pending You's login for Claude Code with Pending You's folder's own Claude folder, `~/.config/pendingyou/signin`, and then its login for herdr with the same arguments but `--force`.

#### Scenario: The sign-in's two commands
- **WHEN** `pendingyou-signin --force` is read
- **THEN** it runs `pendingyou login --app claude-code --force` with `CLAUDE_CONFIG_DIR` the folder's `signin`, then `pendingyou app login herdr` with no `--force`

### Requirement: The activation writes Pending You's folder
Where Pending You's switch is on with a package, the activation SHALL write `~/.config/pendingyou` as the user who runs crew, mode 0700: the hook and headers launchers, which run the package's command; its Claude Code manifest; its sign-in folder naming Pending You's server with the headers launcher; and its wake mod, each file written only where it differs.

#### Scenario: The folder written on nix-darwin
- **WHEN** a nix-darwin system whose primary user is alice turns on the set's switch and crew
- **THEN** its activation writes `/Users/alice/.config/pendingyou` from the module's folder, as alice

#### Scenario: The folder written on NixOS
- **WHEN** a NixOS system whose set's user is alice turns on the set's switch and crew
- **THEN** its user activation writes `/home/alice/.config/pendingyou` from the module's folder, as alice

#### Scenario: A fresh home
- **WHEN** the folder step runs in a home with no `~/.config/pendingyou`
- **THEN** the folder holds the launchers, the manifest, the sign-in folder and the wake mod, the folder at mode 0700

#### Scenario: Nothing differs
- **WHEN** the folder step runs again with the same folder
- **THEN** it writes no file

#### Scenario: A crew session's stop check
- **WHEN** the hook launcher runs `stopcheck` with `CREW_AGENT` set
- **THEN** the check's verdict goes to no session

### Requirement: Each login finds Pending You's wake mod
Where Pending You is installed, each login's environment SHALL put `~/.config/pendingyou/mod` first on `CLAUDE_CODE_PLUGIN_DIRS`, once and only where that folder stands, keeping the person's own value after it.

#### Scenario: A fresh environment
- **WHEN** the lines run with the folder standing and no `CLAUDE_CODE_PLUGIN_DIRS`
- **THEN** `CLAUDE_CODE_PLUGIN_DIRS` is the folder

#### Scenario: A person's own value
- **WHEN** `CLAUDE_CODE_PLUGIN_DIRS` is `/p`
- **THEN** it is the folder, then `/p`

#### Scenario: Run twice
- **WHEN** the lines run twice
- **THEN** the folder is on `CLAUDE_CODE_PLUGIN_DIRS` once

#### Scenario: No folder
- **WHEN** `~/.config/pendingyou/mod` does not stand
- **THEN** `CLAUDE_CODE_PLUGIN_DIRS` is unchanged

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

### Requirement: Each Claude Code home names Pending You's server
Where Pending You's folder is written, the activation SHALL add Pending You's MCP server, at user scope with the folder's headers launcher, to each Claude Code home of Flume's accounts and the default home that names no `pendingyou` server, and SHALL leave a home that names one.

#### Scenario: A home with no server
- **WHEN** a home names no `pendingyou` server
- **THEN** the activation adds it with `claude mcp add-json --scope user pendingyou`

#### Scenario: A home that names one
- **WHEN** a home names a `pendingyou` server
- **THEN** the activation adds none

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

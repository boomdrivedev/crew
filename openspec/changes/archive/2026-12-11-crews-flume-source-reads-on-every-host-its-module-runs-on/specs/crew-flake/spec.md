## MODIFIED Requirements

### Requirement: The module writes no other tool's file
The module SHALL write crew's teams file alone, and run no service: it SHALL add no file under `/etc`, no launchd agent or daemon, and no systemd unit, and its activation SHALL link only `~/.config/crew/teams.json` and run only `crew _source`, which writes crew's own roles file and kinds folder (record 0057).

#### Scenario: Nothing else on the host
- **WHEN** a system of either platform enables `services.crew`, beside the same system with it not enabled
- **THEN** both have the same files under `environment.etc`, the same launchd agents and daemons or the same systemd units, and the same users, and the enabled system's activation adds only crew's link and its `crew _source`

## ADDED Requirements

### Requirement: The activation keeps crew's Flume source
After its link, the module's activation SHALL run `crew _source` of `services.crew.package` as the user who runs crew, with that user's home and a PATH giving it bash and `hostname`, so every host the module runs on keeps crew's roles file and kinds folder at each activation, with or without a follower or a main level (`teams.25`). Whatever it exits, the activation SHALL go on.

#### Scenario: On nix-darwin
- **WHEN** a nix-darwin system whose primary user is alice, at `/Users/alice`, enables `services.crew`
- **THEN** its activation runs the crew package's `bin/crew _source` as alice with `HOME=/Users/alice`, after crew's link, and goes on whatever it exits

#### Scenario: On NixOS
- **WHEN** a NixOS system whose normal users are alice and bob enables `services.crew` with `user = "alice"`
- **THEN** its user activation runs the crew package's `bin/crew _source` only when the user running it is alice, after crew's link, with bash and `hostname` on its PATH, and goes on whatever it exits

#### Scenario: A host's own crew
- **WHEN** a system gives `services.crew.package` a crew of its own
- **THEN** its activation runs that crew's `bin/crew _source`, and no other crew's

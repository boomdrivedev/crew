## ADDED Requirements

### Requirement: The flake gives no tool crew does not run
crew's flake SHALL give no package of Plannotator, plannotator-tui or Annotate, and its lock SHALL take no input for them. The host module SHALL declare no option for them and SHALL install none of them, nor Plannotator's Claude Code plugin. A host that wants one of them takes it from its own configuration.

#### Scenario: The flake's packages
- **WHEN** the flake's packages for each system are read
- **THEN** they are `crew`, `default`, `pendingyou`, `pendingyou-herdr-plugin`, `portless` and `boomdrive-crew-claude-plugins`, and no other

#### Scenario: The lock
- **WHEN** `flake.lock` is read
- **THEN** its root takes no `llm-agents` or `herdr-annotate` input, and each of its nodes is reached from its root

#### Scenario: No option of theirs
- **WHEN** a system of either platform imports `boomdrive-crew` and enables `services.boomdrive-crew`
- **THEN** `services.boomdrive` declares no `plannotator` or `plannotator-tui` option

#### Scenario: A host's own Plannotator
- **WHEN** a system of either platform enables `services.boomdrive-crew`, and its own configuration adds a package named `plannotator` to `environment.systemPackages`
- **THEN** the system evaluates with no assertion failing, and its system profile holds that package

## MODIFIED Requirements

### Requirement: The host module turns on the runner with one account for the drive
With `services.boomdrive-crew` enabled, the module SHALL turn on the runner, and SHALL give it one account named by `drive`, whose control plane is crew and whose state repository is `state`. The account SHALL hold one drive named by `drive` that keeps each of `repositories`, written by owner in the order given, or, in the cloud form, takes `cloud_id` and keeps none. It SHALL turn on Pending You and portless.

#### Scenario: The runner's account
- **WHEN** a system enables `services.boomdrive-crew` with `drive` `elm`, `repositories` `alice/notes` and `alice/app`, and `state` `alice/crew-state`
- **THEN** `services.boomdrive.enable` is true, and `services.boomdrive.accounts` names `elm` alone, with `control_plane` `crew`, `state_repository` `alice/crew-state`, and one drive `elm` whose repositories are `alice` with `notes` and `app`

#### Scenario: The runner's account on an attached Mac
- **WHEN** a system enables `services.boomdrive-crew` with `drive` `elm`, `cloud_id` `drv-a`, `blueprints` `alice/notes` and `state` `alice/crew-state`
- **THEN** `services.boomdrive.accounts` names `elm` alone, with one drive `elm` whose `cloud_id` is `drv-a` and which keeps no repository

#### Scenario: Crew's companions
- **WHEN** a system of either platform enables `services.boomdrive-crew`
- **THEN** `services.boomdrive.pendingyou.enable` and `services.boomdrive.portless.enable` are true, and so are Flume's and sluice's modules

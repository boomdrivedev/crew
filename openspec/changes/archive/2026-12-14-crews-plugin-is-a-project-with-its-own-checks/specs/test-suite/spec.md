## ADDED Requirements

### Requirement: The plugin's checks are the moon project plugin
crew's plugin SHALL be the moon project `plugin`, whose tasks `format`, `lint` and `typecheck` are each tagged `check-full` and `check-static`, and whose inputs are the plugin's Python, the modules under `plugin/lib/` and the hooks written in Python, with the settings of the tool each runs, so every change to that Python affects the checks sluice requires.

#### Scenario: The plugin's three checks
- **WHEN** moon lists crew's projects and their tasks in crew's checkout
- **THEN** the project `plugin` gives `format`, `lint` and `typecheck`, and each is tagged `check-full` and `check-static`

### Requirement: crew's shell carries the plugin's ruff and mypy
crew's devenv shell SHALL carry ruff and mypy, from its own nixpkgs, which the project `plugin`'s format and lint, and its type check, run.

#### Scenario: The plugin's tools
- **WHEN** a contract case runs inside crew's shell
- **THEN** `ruff` and `mypy` are on its path from the Nix store

# host-setup Specification

## Purpose
How a person's coding agent sets an Apple silicon Mac up to run a drive of crew's from one line, and keeps it (Boom: `the-quick-start-is-one-line-a-person-gives-their-agent`): crew's setup skill, which crew's plugin carries, and the host flake template the skill starts from, with what that template's system holds.

## Requirements

### Requirement: crew's plugin carries its setup skill
crew's plugin SHALL carry crew's setup skill once, at `skills/setting-up-crew/SKILL.md` under the plugin's folder, so crew's package, the plugin installed in each Claude Code home and the copy Boomdrive's site publishes from crew's tree are one file. No check SHALL read the skill's words or form.

#### Scenario: The package holds the skill
- **WHEN** each system's crew package is evaluated
- **THEN** the plugin folder its source holds has `skills/setting-up-crew/SKILL.md`, found by its path with no file read

### Requirement: The flake gives a Mac's host flake as a template
crew's flake SHALL give `templates.darwin`, an Apple silicon Mac's own flake for `nix flake init`, whose path is the folder of crew's tree that holds its one `flake.nix`, and whose description says it is a Mac's nix-darwin flake with crew's host module. The flake SHALL give no other template.

#### Scenario: The flake's templates
- **WHEN** crew's flake's outputs are evaluated
- **THEN** `templates` gives `darwin` and nothing else, its `path` the folder `nix/templates/darwin`, which holds `flake.nix`, and its `description` names nix-darwin and `boomdrive-crew`

### Requirement: The template's nix-darwin and nixpkgs are crew's
The template's flake SHALL take three inputs: `crew`, crew's flake on GitHub; `nix-darwin`, following crew's; and `nixpkgs`, following crew's, so the host's system is built from the nixpkgs whose paths the family's cache holds and its tools are run from the same lock.

#### Scenario: The template's inputs
- **WHEN** the template's `flake.nix` is imported as Nix
- **THEN** its inputs are `crew`, whose `url` is on `github:boomdrivedev/crew`, `nix-darwin`, which follows `crew/nix-darwin`, and `nixpkgs`, which follows `crew/nixpkgs`, and no other

### Requirement: The template's system runs the drive its choices name
The template SHALL give one nix-darwin system of `aarch64-darwin`, keyed by the host's name, that imports `darwinModules.boomdrive-crew`, names the primary user and their home, gives `services.crew.host`, and enables `services.boomdrive-crew` with every setting given. As written, its example choices SHALL be the made-up developer's, and its system SHALL evaluate.

#### Scenario: The template as written
- **WHEN** the template's outputs are evaluated with crew's flake as its `crew`
- **THEN** `darwinConfigurations` gives `host-a` alone, whose system evaluates with no assertion failing, its primary user `alice` at `/Users/alice`, its `services.crew.host` `host-a`, and crew's teams file is `nix/tests/files/developer.json` byte for byte

### Requirement: The template's host trusts the family's cache and reads flakes
The template's system SHALL set `nix.settings` so the host's Nix configuration, once nix-darwin writes it, keeps what Boomdrive's install wrote: `experimental-features` holding `nix-command` and `flakes`, and Boomdrive's flake's `nixConfig` substituters and keys as `extra-substituters` and `extra-trusted-public-keys`.

#### Scenario: The cache and flakes
- **WHEN** the template's system is evaluated
- **THEN** its `nix.settings.experimental-features` holds `nix-command` and `flakes`, and its `extra-substituters` and `extra-trusted-public-keys` are those of the `nixConfig` of the Boomdrive flake crew's lock holds

### Requirement: The template's host has git and GitHub's command line
The template's system SHALL install git and GitHub's command line, `gh`, from its nixpkgs, so the host keeps both once the install's profile copy of the set is taken out.

#### Scenario: The host's own tools
- **WHEN** the template's system is evaluated
- **THEN** its `environment.systemPackages` holds a package named `git` and one named `gh`

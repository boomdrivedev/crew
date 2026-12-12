## MODIFIED Requirements

### Requirement: A package built from a commit holds a release file naming it
Where the flake knows the commit it is built from, the package's `plugin/release.json` SHALL name that commit as `commit` and nothing else, and its plugin manifest SHALL name that commit as `version`. Built from a tree with no commit of its own, as one with uncommitted changes, the package SHALL hold no release file and a manifest with no `version`. The package's `release` SHALL give what its install writes, or null where it writes nothing.

#### Scenario: A build from a commit
- **WHEN** the flake's outputs are evaluated with `self.rev` `fcedc22e6df6380f1f640efac5f796416b1fb4c9`
- **THEN** each system's `crew.release` is that commit alone, its install writes it to `plugin/release.json`, and its install writes it as the `version` of `plugin/.claude-plugin/plugin.json`

#### Scenario: A build from a tree with no commit
- **WHEN** the flake's outputs are evaluated with no `self.rev`
- **THEN** each system's `crew.release` is null, and its install writes no `plugin/release.json` and no manifest `version`

## REMOVED Requirements

### Requirement: The package's version is the release file's
**Reason**: No file of the tree carries a version (`no-file-of-a-tree-carries-a-version@05cb6ae7f0ac`), so the tree has no release file to version the package by, and a build takes nothing from outside its tree (`a-build-names-its-revision-and-takes-nothing-from-outside-its-tree@07614aabced1`).
**Migration**: "The package names no version" and "withVersion gives the same plugin at a version", below. `nix/version.nix` is removed.

## ADDED Requirements

### Requirement: The package names no version
crew's flake SHALL give its package named `crew` with no version, and nothing SHALL hand the package a version: not the tree, an argument, a variable of the environment or the date of the tree's last change (`a-build-names-its-revision-and-takes-nothing-from-outside-its-tree`).

#### Scenario: The flake's own package
- **WHEN** the flake's outputs are evaluated on crew's tree
- **THEN** each system's `crew.name` is `crew`, and `crew` gives no `version`

### Requirement: withVersion gives the same plugin at a version
`packages.<system>.crew.withVersion "<x.y.z>"` SHALL give a package named `crew` at that version that holds the package's plugin, its release file naming the package's commit and the version, and a `bin/crew` that runs its own plugin's `bin/crew`. It SHALL build nothing again, and SHALL fail evaluation, naming the version, for one that is not `x.y.z`.

#### Scenario: A version
- **WHEN** `crew.withVersion "0.78.0"` is evaluated where the flake's `self.rev` is `fcedc22e6df6380f1f640efac5f796416b1fb4c9`
- **THEN** its version is `0.78.0`, its `release` is that commit with the version `0.78.0`, its install writes them to `plugin/release.json`, and its `bin/crew` names its own `plugin/bin/crew`

#### Scenario: Not a version
- **WHEN** `crew.withVersion "0.78"` is evaluated
- **THEN** evaluation fails, naming `0.78`

### Requirement: crew's marketplace lists crew's plugin at the package's commit
crew's marketplace, `boomdrive-crew-claude-plugins`, SHALL list crew's plugin at the commit the package names as its `version`, and with no `version` where the package names no commit. Its build SHALL fail where the copied plugin's manifest names another, so Claude Code's own commands install each build of crew's plugin anew.

#### Scenario: A build from a commit
- **WHEN** the flake's outputs are evaluated with `self.rev` `fcedc22e6df6380f1f640efac5f796416b1fb4c9`
- **THEN** each system's marketplace lists `crew` at the version `fcedc22e6df6380f1f640efac5f796416b1fb4c9`

#### Scenario: A build from a tree with no commit
- **WHEN** the flake's outputs are evaluated with no `self.rev`
- **THEN** each system's marketplace lists `crew` with no `version`

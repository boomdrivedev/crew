## MODIFIED Requirements

### Requirement: crew's code names no fleet and no tool it does not run
crew's command, plugin code, flake and module SHALL hold neither `swancloud` nor `devurl` nor `plannotator`, in any case. The check SHALL read crew's flake and module, `flake.nix`, `nix/modules/` and `nix/packages/`, as one case, and crew's command and plugin as another, skipping no file of either and allowing no use of the words. Markdown files and crew's tests are outside this.

#### Scenario: The check finds the words
- **WHEN** a scratch file holds `Swancloud's timer` on one line and `devurl` on another, beside a Markdown file holding `plannotator`
- **THEN** the check names both lines of the scratch file and not the Markdown file

#### Scenario: crew's own code
- **WHEN** the check reads crew's flake and module, `flake.nix`, `nix/modules/` and `nix/packages/`, and then crew's command and plugin, `plugin/` but crew's mod's own cases under `plugin/tests/`
- **THEN** each of the two cases reads at least one file and names no line

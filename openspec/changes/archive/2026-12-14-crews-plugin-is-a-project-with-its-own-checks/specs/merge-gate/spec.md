## REMOVED Requirements

### Requirement: crew's own policy gates every branch on its static checks alone
**Reason**: Its scenario named the flake's format, lint and typecheck as the only static checks; the plugin's are static checks too, and OpenSpec keeps a modified requirement's scenarios by their names.
**Migration**: The requirement below, crew's own policy gates every branch on the flake's and the plugin's static checks alone, holds its text whole and both its cases, the second naming the plugin's checks beside the flake's.

## ADDED Requirements

### Requirement: crew's own policy gates every branch on the flake's and the plugin's static checks alone
crew's `.config/sluice.toml` SHALL require `#check-static` alone of every branch it names, for the projects a submission affects, run open on the host, and SHALL accept no replayed task, so no test runs in any gate. It SHALL name one signer, `sessions`, by deneb's key, and every branch it names SHALL trust that signer alone, so its gates count the runs deneb signs and main's pull requests are taken in. The live test SHALL be no task.

#### Scenario: crew's policy
- **WHEN** crew's `.config/sluice.toml` is read
- **THEN** `[branches."bolt/*"]`, `[branches.main]` and `[branches."teamless/deneb"]` each require `#check-static` and nothing else, its executor is `open`, `[signers.sessions]` names deneb's key, and every branch it names trusts `sessions` alone

#### Scenario: The static checks are the flake's and the plugin's format, lint and typecheck
- **WHEN** moon lists every project's tasks in crew's checkout
- **THEN** the tasks tagged `check-static` are `nix:format`, `nix:lint`, `nix:typecheck`, `plugin:format`, `plugin:lint` and `plugin:typecheck`, and no other task, no test among them

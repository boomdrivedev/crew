## ADDED Requirements

### Requirement: The host module keeps the drive's checkouts in the Boomdrive folder
With `services.boomdrive-crew` enabled and no repository root of the host's own, the runner's repository root SHALL be `Boomdrive/<drive>` under the home of the user who runs crew. So each of the drive's repositories has its checkout at `~/Boomdrive/<drive>/<owner>/<name>`, apart from the person's own clones, and the drive's folder and console are that root.

#### Scenario: On a Mac
- **WHEN** the made-up developer's Mac, alice at `/Users/alice`, enables `services.boomdrive-crew` with `drive` `elm` and gives no `services.boomdrive.settings.repository_root`
- **THEN** `services.boomdrive.settings.repository_root` is `/Users/alice/Boomdrive/elm`, crew's teams file gives the drive `elm` the folder and console `/Users/alice/Boomdrive/elm`, and `alice/notes` is kept with its checkout `/Users/alice/Boomdrive/elm/alice/notes`

#### Scenario: On NixOS
- **WHEN** the made-up developer's NixOS machine, alice at `/home/alice`, enables `services.boomdrive-crew` with `drive` `elm` and gives no `services.boomdrive.settings.repository_root`
- **THEN** `services.boomdrive.settings.repository_root` is `/home/alice/Boomdrive/elm`, the drive `elm`'s folder and console are `/home/alice/Boomdrive/elm`, and each kept repository's checkout is under `/home/alice/Boomdrive/elm/`

## MODIFIED Requirements

### Requirement: The host module writes the drive into crew's teams file
With `services.boomdrive-crew` enabled, the module SHALL enable crew's module and write `drive` into crew's teams file: its blueprints repository the first of `repositories`, its `repos` all of them, where it gives `repositories`; its `accounts`, its session named `drive`, its folder and console the runner's repository root, every role standing and a batch setting of 5 changes or 4 hours; this host with its kind; and `link_host`.

#### Scenario: A made-up developer's Mac
- **WHEN** a nix-darwin system whose primary user is alice, at `/Users/alice`, with `services.crew.host` `host-a`, enables `services.boomdrive-crew` with `drive` `elm`, `repositories` `alice/notes` and `alice/app`, `state` `alice/crew-state`, every role on account `alice-work`, and `link_host` `localhost`
- **THEN** crew's teams file holds, byte for byte, `nix/tests/files/developer.json`: one drive `elm` on `host-a` in session `elm`, its folder and console `/Users/alice/Boomdrive/elm`, the host `host-a` of kind `darwin`, each repository kept with its checkout under `/Users/alice/Boomdrive/elm`, and `link_host` `localhost`

#### Scenario: crew reads the file the host module writes
- **WHEN** crew loads `nix/tests/files/developer.json` as its teams file on `host-a`, with no other file
- **THEN** it loads the drive `elm` with its blueprints repository `alice/notes`, every role standing in session `elm` on account `alice-work`, its console on `host-a`, and the folder and checkout of `alice/notes` and `alice/app` that the file names

### Requirement: An attached Mac's host module names its cloud drive to the runner and to crew
Where `services.boomdrive-crew` gives `cloud_id` and `blueprints`, the runner's drive SHALL take that `cloud_id` and keep no repository of its own. crew's teams file SHALL name the drive with that `cloud_id`, `blueprints` as its one blueprints repository, `clones` the runner's clone folder, `views` the runner's repository root, and no `repos`. Every other key SHALL be as the repositories form writes it.

#### Scenario: A made-up developer's attached Mac
- **WHEN** the made-up developer's Mac enables `services.boomdrive-crew` with `drive` `elm`, `cloud_id` `drv-a`, `blueprints` `alice/notes` and no `repositories`, and its other settings as before
- **THEN** `services.boomdrive.accounts.elm.drives.elm` gives `cloud_id` `drv-a` and no repository, and crew's teams file holds, byte for byte, `nix/tests/files/developer-cloud.json`: the drive `elm` with `cloud_id` `drv-a`, `blueprints` `alice/notes`, `clones` `/Users/alice/.local/share/boomdrive/repositories`, `views` `/Users/alice/Boomdrive/elm` and no `repos`, and no `repositories` key

#### Scenario: crew reads the file the attached Mac's module writes
- **WHEN** crew loads `nix/tests/files/developer-cloud.json` as its teams file on `host-a`, and `acct-1/host.toml` names `drv-a` and registers `alice/notes` and `alice/app` to it
- **THEN** it loads the drive `elm` with the repositories `alice/app` and `alice/notes`, its checkout `/Users/alice/Boomdrive/elm/alice/notes`

# cloud-drives Specification

## Purpose
A cloud drive is a drive whose repositories are the ones its Boomdrive Cloud account registers to it. crew reads them at each load from flume's `host.toml` files, finds where the runner keeps each one on the host, and refuses what it cannot read, so that the page holds the one list (`crews-setup-takes-an-attached-macs-repositories-from-its-drive`).

## Requirements

### Requirement: A cloud drive's repositories are the ones its host.toml files register to it
At each load, crew SHALL take the repositories of a drive that names a `cloud_id` from the `registered_repositories` of each `host.toml` in flume's accounts folder whose `drives` names that id. It SHALL take each `<owner>/<name>` once, in order of address, and SHALL pass over any entry that is not one. crew SHALL write the list nowhere and keep no copy of it between loads.

#### Scenario: One account registers the drive's repositories
- **WHEN** the teams file's drive `elm` names `cloud_id` `drv-a`, and `acct-1/host.toml` names `drv-a` and registers `alice/notes` and `alice/app` to it
- **THEN** crew loads `elm` with the repositories `alice/app` and `alice/notes`

#### Scenario: A repository picked later on the page
- **WHEN** crew has loaded `elm` with `alice/notes` alone, and `acct-1/host.toml` then also registers `alice/site` to `drv-a`
- **THEN** crew's next load gives `elm` `alice/notes` and `alice/site`, and the teams file is unchanged

#### Scenario: Two accounts name the drive
- **WHEN** `acct-1/host.toml` and `acct-2/host.toml` each name `drv-a`, the first registering `alice/notes` and the second `alice/notes` and `alice/app`
- **THEN** crew loads `elm` with `alice/app` and `alice/notes`, each once

#### Scenario: A key of a drive the file does not name
- **WHEN** `acct-1/host.toml` names `drv-a` and registers `alice/notes` to it, and its `registered_repositories` also gives `drv-x` the list `["alice/other"]`
- **THEN** crew loads `elm` with `alice/notes` alone

#### Scenario: An entry that is no address
- **WHEN** `acct-1/host.toml` registers `alice/notes` and `notes` to `drv-a`
- **THEN** crew loads `elm` with `alice/notes` alone

### Requirement: A cloud drive names the runner's folders and no repos, on the host that reads it
A drive that names a `cloud_id` SHALL give `clones` and `views`, each an absolute folder, and no `repos`, and its machine SHALL be the host that crew runs on. crew SHALL refuse a teams file that breaks any of these, naming the drive and the key.

#### Scenario: A drive that gives both
- **WHEN** the teams file's drive `elm` names `cloud_id` `drv-a` and also gives `repos`
- **THEN** crew refuses the file, naming `elm`, `repos` and `cloud_id`

#### Scenario: No folder of the runner's
- **WHEN** `elm` names `cloud_id` and gives no `clones`, or gives `views` as `Code/elm`
- **THEN** crew refuses the file, naming `elm` and that key

#### Scenario: A cloud drive of another host
- **WHEN** crew runs on `host-b`, and the teams file's drive `elm`, whose machine is `host-a`, names `cloud_id` `drv-a`
- **THEN** crew refuses the file, naming `elm` and `host-a`, and saying that crew reads a cloud drive's repositories only on its own machine

#### Scenario: A drive that gives neither
- **WHEN** the teams file's drive `elm` gives neither `repos` nor `cloud_id`
- **THEN** crew refuses the file, naming `elm` and both keys

### Requirement: A cloud drive's repositories that crew cannot read refuse the load
crew SHALL refuse the load, naming the drive, its id and what it could not read, and SHALL take no default, where any of these holds: no `host.toml` names the drive's id; none gives the id a key in `registered_repositories`; a `host.toml` in the folder does not read; or one that names the drive gives it something that is not a list of strings.

#### Scenario: A Mac not attached to the drive's account
- **WHEN** `elm` names `cloud_id` `drv-a`, and no `host.toml` in flume's accounts folder names `drv-a`
- **THEN** crew refuses the load, naming `elm`, `drv-a` and the folder it read

#### Scenario: Repositories the cloud has not sent
- **WHEN** `acct-1/host.toml` names `drv-a` and gives its `registered_repositories` no key for it
- **THEN** crew refuses the load, naming `elm`, `drv-a` and `acct-1/host.toml`, and saying that the cloud has not yet sent the drive's repositories

#### Scenario: A host.toml that does not read
- **WHEN** `acct-2/host.toml` holds `not = [toml`, and `acct-1/host.toml` names `drv-a` and registers `alice/notes` to it
- **THEN** crew refuses the load, naming `acct-2/host.toml` and why it does not read

#### Scenario: A value that is not a list
- **WHEN** `acct-1/host.toml` names `drv-a`, and its `registered_repositories` gives `drv-a` the string `"alice/notes"`
- **THEN** crew refuses the load, naming `acct-1/host.toml` and `drv-a`

#### Scenario: A drive with no cloud id reads no host.toml
- **WHEN** no drive of the teams file names a `cloud_id`, and a `host.toml` in the folder does not read
- **THEN** crew loads the file as it did before, and reads no `host.toml`

### Requirement: A cloud drive's blueprints repository is one of its registered repositories
crew SHALL refuse the load of a drive that names a `cloud_id` where the drive's first blueprints repository is not among the repositories the cloud registers to it. The refusal SHALL name the repository, the drive and its id.

#### Scenario: The blueprints repository removed on the page
- **WHEN** `elm` names `cloud_id` `drv-a` and the blueprints repository `alice/notes`, and the `host.toml` files register `alice/app` alone to `drv-a`
- **THEN** crew refuses the load, naming `alice/notes`, `elm` and `drv-a`

### Requirement: A cloud drive's repository is kept in the runner's folders
Each repository of a drive that names a `cloud_id` SHALL be kept on its machine with the folder `<clones>/<owner>/<name>` and the checkout `<views>/<owner>/<name>`, where the teams file's `repositories` does not name it. Where `repositories` names it, the entry's `dir` and `checkout` SHALL win. The drive's checkout, where its main level starts, SHALL be the checkout of its first blueprints repository.

#### Scenario: The main level's checkout
- **WHEN** crew runs on `host-a` and loads `elm`, whose `clones` is `/Users/alice/.local/share/boomdrive/repositories`, whose `views` is `/Users/alice/Code/elm`, and whose blueprints repository is `alice/notes`
- **THEN** `elm`'s checkout is `/Users/alice/Code/elm/alice/notes`, and the folder of its blueprints repository is `/Users/alice/.local/share/boomdrive/repositories/alice/notes`

#### Scenario: A kit of the cloud drive
- **WHEN** `host.toml` registers `alice/app` to `drv-a`, and the planner adds a unit to `app`
- **THEN** the unit's name is checked in `/Users/alice/Code/elm/alice/app`, the host keeping `alice/app` in the folder `/Users/alice/.local/share/boomdrive/repositories/alice/app`

# Proposal

## Why

A Mac's setup runs the agents of one drive only. Where the person's account holds several drives, the setup asks them to pick one, and where a drive has several repositories, it asks which one the drive's main level works in, in crew's own words. crew already runs several drives on one machine, as deneb runs three. A new member, who cannot say which repository is a drive's blueprints repository, meets both walls on their first run (Boom: `a-macs-setup-runs-each-drive-the-person-picks`).

## What Changes

- crew's host module, `boomdrive-crew`, takes one or more drives, `services.boomdrive-crew.drives.<label>`, each naming its repositories in one of the two forms it takes today: `repositories`, or `cloud_id` with `blueprints`. The state repository, the roles' Claude accounts and the review links' host stay one setting each, shared by every drive of the host. Each drive gets its own runner account, its own entry in crew's teams file and its own herdr session, and crew's revive brings back each drive's sessions.
- The module's one-drive form, `drive` with its repositories beside it, stays, read as `drives.<drive>`, so a Mac's flake written from an earlier template keeps evaluating. A host gives one form of drives, never both and never neither.
- **BREAKING** for a host that runs the host module with no repository root of its own: the runner's repository root becomes `~/Boomdrive`, shared by every drive of the host, where it was `~/Boomdrive/<drive>`. Each repository's checkout is then `~/Boomdrive/<owner>/<name>`, and each drive's folder and console are `~/Boomdrive`. The runner keeps one root for a host, so drives on one Mac cannot each have their own. The views kept under `~/Boomdrive/<drive>` are left where they stand, and the release's notes name the move.
- The template's `let` names `drives`, one drive as written, in place of `drive` and its repositories.
- crew's setup skill asks which of the account's drives this Mac runs, as one choice of one or more. Each drive picked with no repository takes the setup's offer of the repositories the Boomdrive App reaches, drive after drive. For each drive picked whose cloud registers several repositories, the first the person picked in this setup is the one its agents work in; where they picked none, it asks which one the drive's agents work in, as one choice among them, proposing the one named `blueprints` where one stands and else the first the cloud lists. It never names a blueprints repository as a term the person must know. It writes each drive into the flake, and starts each drive's agents.
- On a Mac the skill set up, the person adds or removes a drive by asking their agent, which edits the flake, commits and switches, as for any other change of the Mac's crew.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-flake`: the host module's settings take one or more drives; the runner gets an account for each drive; crew's teams file names each drive; the one-account check and revive cover each drive; the runner's companions stay Pending You and portless; the repository root becomes `~/Boomdrive`. The pinned files' scenarios name the new paths, and a new pinned file holds a Mac of two drives.
- `host-setup`: an attached Mac runs each drive the person picks, each drive with no repository takes the setup's offer of what the Boomdrive App reaches, and the setup asks which repository each drive's agents work in where the cloud registers several and the person picked none; the template names its drives; the setup's choices and its last words cover each drive; the person adds or removes a drive through their agent.

## Impact

- `nix/modules/host-options.nix` and `nix/modules/host.nix`: the drives option, the one-drive form read as one drive, the assertions, the runner's accounts, crew's teams file, the sessions revive is given, and the repository root.
- `nix/templates/darwin/flake.nix`: the `let` and its comments.
- `nix/tests/settings.nix`, `nix/tests/lib.nix`, `nix/tests/host-darwin.nix`, `nix/tests/host-nixos.nix`, `nix/tests/template.nix`; the pinned `nix/tests/files/developer.json` and `developer-cloud.json`, and a new `developer-drives.json`.
- `tests/py/test_module_file.py` and `tests/py/test_cloud_drives.py`, which load the pinned files.
- `plugin/skills/setting-up-crew/SKILL.md` and README's paragraphs on the host module and the template.
- Macs set up before this release: their flakes evaluate unchanged, and the runner keeps their drive's checkouts under `~/Boomdrive` from the switch that takes it.

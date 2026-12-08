# Tasks

## 1. crew's modules and the template take the cloud form

- [x] 1.1 crew's module takes a drive's `cloud_id`, `clones` and `views`, takes `repos` only where the drive names no `cloud_id`, and fails evaluation for both, neither, or a relative folder of the runner's (design, Decision 6; Task notes 1.1); verify `devenv shell -- moon run nix:test` prints no `nix:` failure line.
- [x] 1.2 `services.boomdrive-crew` takes `repositories` or `cloud_id` with `blueprints`, and its assertion fails evaluation for both forms, neither, or half of the cloud form, naming the options (design, Decision 5; Task notes 1.2); verify `devenv shell -- moon run nix:test` prints no `nix:` failure line.
- [x] 1.3 In the cloud form the runner's drive takes the `cloud_id` and keeps no repository, and crew's teams file is `nix/tests/files/developer-cloud.json` byte for byte (design, Decision 5; Task notes 1.3); verify `devenv shell -- moon run nix:test` prints no `nix:` failure line.
- [x] 1.4 The template's `let` gives `repositories`, `cloud_id` and `blueprints`, the last two `null` as written, and passes all three to `services.boomdrive-crew` (design, Decision 4; Task notes 1.4); verify `devenv shell -- moon run nix:test` prints no `nix:` failure line.
- [ ] 1.5 The crew-flake spec, with this change's deltas applied by its archive, holds to `openspec validate --specs --strict`, the requirement "The host module's settings are the host's choices, with no default" at most 500 characters above its first scenario; verify that, in a scratch copy of the branch's tree where `openspec archive crews-setup-connects-the-mac-and-takes-repositories-from-the-drive --yes` has run, `devenv shell -- openspec validate --specs --strict` passes.

## 2. crew reads a cloud drive's repositories at each load

- [x] 2.1 crew reads each `accounts/*/host.toml` in flume's configuration folder with `tomllib`, answering each file's data or why it does not read (design, Decision 7; Task notes 2.1); verify `devenv shell -- moon run tests:test-files -- tests/py/test_cloud_drives.py` passes.
- [x] 2.2 A drive's registered repositories are decided from the files that name its id, each address once in order, any other entry passed over, and what cannot be read is named (design, Decisions 7 and 8; Task notes 2.2); verify `devenv shell -- moon run tests:test-files -- tests/py/test_cloud_drives.py` passes.
- [x] 2.3 `fleet_of` loads a cloud drive with its registered repositories as its `repos`, refuses one with `repos` as well, with neither key, with a missing or relative folder of the runner's, on another machine, or whose blueprints repository is not registered, and reads no `host.toml` where no drive names a `cloud_id` (design, Decisions 6 and 8; Task notes 2.3); verify `devenv shell -- moon run tests:test-files -- tests/py/test_cloud_drives.py` passes.
- [x] 2.4 A cloud drive's repository is kept at `<clones>/<owner>/<name>` with its checkout at `<views>/<owner>/<name>`, an entry of `repositories` winning, and the drive's checkout is its blueprints repository's (design, Decision 9; Task notes 2.4); verify `devenv shell -- moon run tests:test-files -- tests/py/test_cloud_drives.py` passes.
- [x] 2.5 crew loads `nix/tests/files/developer-cloud.json` with a `host.toml` that registers `alice/notes` and `alice/app` to `drv-a`, its checkout `/Users/alice/Code/elm/alice/notes` (design, Decision 7; Task notes 2.5); verify `devenv shell -- moon run tests:test-files -- tests/py/test_module_file.py` passes.

## 3. crew drive set takes a cloud drive

- [x] 3.1 `crew drive set` takes `--cloud-id`, `--clones` and `--views` together in place of `--repos`, and refuses them apart, or with `--repos` or `--repositories`, before anything is read (design, Decision 10; Task notes 3.1); verify `devenv shell -- moon run tests:test-files -- tests/py/test_drive_set.py` passes.
- [x] 3.2 The usage header of `plugin/bin/crew`, README and `plugin/skills/crew/SKILL.md` name `crew drive set`'s three new flags, with `--repos` required only without them (design, Decision 11; Task notes 3.2); verify `tests/suite t-docs` ends with "0 failed".
- [x] 3.3 README's and `plugin/skills/crew/SKILL.md`'s paragraphs on the teams file say what a cloud drive names, where its repositories are read from and where each is kept (design, Decision 11; Task notes 3.3); verify `tests/suite t-docs` ends with "0 failed".

## 4. crew's setup attaches the Mac and takes the drive from the account

- [x] 4.1 crew's setup skill attaches the Mac with the line's code as soon as flume is installed, asks for a new code where the cloud refuses one, and on an attached Mac takes the drive and its one blueprints repository from the account, writing the cloud form into the flake and asking for neither (design, Decisions 1 to 4; Task notes 4.1); verify `devenv shell -- moon run nix:test` prints no `nix:` failure line, its case "The package holds the skill" finding the skill's file.

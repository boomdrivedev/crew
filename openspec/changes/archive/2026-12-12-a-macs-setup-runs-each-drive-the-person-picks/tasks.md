# Tasks

## 1. One Boomdrive folder for every drive

- [x] 1.1 With no root of the host's own, the host module's runner root is `~/Boomdrive`, every drive's checkouts at `~/Boomdrive/<owner>/<name>` and its folder and console that root, the pinned `developer.json` and `developer-cloud.json` and README naming it, and the commit carrying the `Host-move:` footer (design, Decision 5; Task notes 1.1): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [x] 1.2 The logic tier reads the pinned files' new folder (design, Decision 5; Task notes 1.2): verify `devenv shell -- moon run tests:test-files -- tests/py/test_module_file.py tests/py/test_cloud_drives.py` passes.

## 2. The host module runs each drive

- [x] 2.1 `services.boomdrive-crew` takes `drives`, each by its label in one of two forms, reads the one `drive` as `drives.<drive>`, refuses both, neither, a form wrong or a label crew does not accept, and gives each drive its runner account, its entry in crew's teams file, its one-account check and its revive sessions, with README's host-module bullets saying so (design, Decisions 1 to 4; Task notes 2.1): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [x] 2.2 A Mac of two drives writes `nix/tests/files/developer-drives.json` byte for byte, with a runner account, a revive session and the Boomdrive folder for each drive, and the one-account check naming only the drive it fails for (design, Decisions 3 to 5; Task notes 2.2): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [x] 2.3 crew loads `developer-drives.json` with both drives, each in its own session with its console on host-a, the cloud drive's repositories read from its `host.toml` (design, Decision 4; Task notes 2.3): verify `devenv shell -- moon run tests:test-files -- tests/py/test_module_file.py` passes.
- [x] 2.4 Every Nix file of the flake is formatted and lint-clean (Task notes 2.4): verify `devenv shell -- moon run nix:format nix:lint` passes.

## 3. The template names its drives

- [x] 3.1 The template's `let` names `drives`, the one drive `elm` with the example's repositories as written, and its comments say how a drive is added, removed or changed, README's template bullet saying so (design, Decision 6; Task notes 3.1): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".

## 4. The setup runs each drive the person picks

- [x] 4.1 crew's setup skill asks which of the account's drives the Mac runs, asks which repository each drive's agents work in where the cloud registers several, writes each into `drives`, starts each drive's agents, and adds or removes a drive on the person's ask (design, Decisions 7 and 8; Task notes 4.1): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds", whose case "The package holds the skill" finds the skill by its path, since no check reads its words (design, Decision 9).
- [x] 4.2 The change agrees with main as the bolt took it at `0fc005f5`: the host module turns on Pending You and portless as crew's companions and no Plannotator or plannotator-tui, in the crew-flake delta's *The host module turns on the runner with one account for the drive* and its scenario *Crew's companions*, the module's words and the host tests' headers; the host-setup delta, SKILL.md and README take main's offer for a drive with no repository and its first pick for a drive of several, for each drive picked (design, Decision 7; Task notes 4.2): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds", and `tests/suite t-word` prints "0 failed".

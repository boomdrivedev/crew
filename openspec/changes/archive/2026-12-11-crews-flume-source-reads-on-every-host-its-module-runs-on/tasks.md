## 1. crew keeps its source on every host it keeps it on

- [x] 1.1 `source.keep` keeps the roles file, with no entry where the host is no drive's machine, and the kinds folder with crew's packages on every call, returning the files it wrote (design, Decision 1; Task notes 1.1); verify `devenv shell -- moon run tests:test-files -- tests/py/test_source.py` passes.
- [x] 1.2 The follower on a host whose main level moved away makes a roles file with no entry and the kinds folder with its package (design, Decision 1; Task notes 1.2); verify `tests/suite t-flume-source` ends with "0 failed".

## 2. crew _source

- [x] 2.1 `crew.main(["_source"])` keeps the source on this host, naming each file written and exiting 1 naming a file it could not write (design, Decision 2; Task notes 2.1); verify `devenv shell -- moon run tests:test-files -- tests/py/test_source.py` passes.
- [x] 2.2 `crew _source` is dispatched by `plugin/bin/crew`, never forwarded, and answers `--help` with its usage lines (design, Decision 2; Task notes 2.2); verify `tests/suite t-help` ends with "0 failed".
- [x] 2.3 `crew _source` on a host with no main level makes the roles file with no entry and the kinds folder with its package, runs no flume, and says nothing when run again (design, Decision 2; Task notes 2.3); verify `tests/suite t-flume-source` ends with "0 failed".
- [x] 2.4 README and `plugin/skills/crew/SKILL.md` say crew keeps its source on every host, and name `crew _source` (design, Decision 4; Task notes 2.4); verify `tests/suite t-docs` ends with "0 failed".

## 3. The module's activation keeps the source

- [x] 3.1 nix-darwin's activation runs `services.crew.package`'s `bin/crew _source` as the primary user after crew's link, going on whatever it exits (design, Decision 3; Task notes 3.1); verify `devenv shell -- moon run nix:test` passes.
- [x] 3.2 NixOS's user activation runs `services.crew.package`'s `bin/crew _source` as `services.crew.user` after crew's link, with bash and `hostname` on its PATH, going on whatever it exits (design, Decision 3; Task notes 3.2); verify `devenv shell -- moon run nix:test` passes.
- [x] 3.3 README's module section says the activation runs `crew _source` after its link (design, Decision 4; Task notes 3.3); verify `tests/suite t-docs` ends with "0 failed".
- [x] 3.4 `nix/tests/darwin.nix` and `nix/tests/nixos.nix` are as nixfmt lays them out, the `t.expect` lines 3.1 and 3.2 added among them; verify `devenv shell -- moon run nix:format` passes.

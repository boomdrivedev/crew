# Tasks

## 1. The host flake template

- [x] 1.1 `nix/templates/darwin/flake.nix` is a Mac's nix-darwin flake whose inputs are `crew` at `github:boomdrivedev/crew` with no tag and `nix-darwin` and `nixpkgs` following crew's, `flake.nix` gives it as `templates.darwin` and no other template, and `nix/tests/template.nix`, wired into the test, holds the cases "The flake's templates" and "The template's inputs" (design, Decisions 2 and 3; Task notes 1.1): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [x] 1.2 The template's one system, `host-a`, imports `darwinModules.boomdrive-crew` with the host's choices in one `let`, as written the made-up developer's, and evaluates with crew's teams file byte for byte `nix/tests/files/developer.json`, which the case "The template as written" holds (design, Decision 2; Task notes 1.2): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [x] 1.3 The template's system turns on `nix-command` and `flakes` and trusts the substituters and keys of the Boomdrive flake's `nixConfig`, which the case "The cache and flakes" holds (design, Decision 2; Task notes 1.3): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [x] 1.4 The template's system installs git and `gh`, which the case "The host's own tools" holds (design, Decisions 2 and 5; Task notes 1.4): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [x] 1.5 The template and its case file are formatted and lint-clean (design, Decision 2; Task notes 1.5): verify `devenv shell -- sh -c 'nixfmt --check nix/templates/darwin/flake.nix nix/tests/template.nix && statix check nix/templates/darwin/flake.nix && statix check nix/tests/template.nix && deadnix --fail nix/templates/darwin/flake.nix nix/tests/template.nix'` exits 0.

## 2. The release pins the template's crew

- [x] 2.1 `set-version.sh <x.y.z>` rewrites the template's crew input to `github:boomdrivedev/crew/v<x.y.z>`, changing no other line, and refuses a template with no crew input, naming it, and `tests/t-release.sh` holds main's untagged input, the rewrite and the refusal, its `# Reads:` line and `tests/moon.yml` naming the template (design, Decision 3; Task notes 2.1): verify `tests/suite t-release` ends with "0 failed".
- [x] 2.2 The release job commits the template by path with the release file and the manifest, and `tests/t-release.sh`'s workflow case expects the three (design, Decision 3; Task notes 2.2): verify `tests/suite t-release` ends with "0 failed".

## 3. The setup skill

- [x] 3.1 `plugin/skills/setting-up-crew/SKILL.md` is crew's setup skill, self-contained, with the steps, asks and keeping of the design's Decisions 4 to 8, and `nix/tests/package.nix`'s case "The package holds the skill" finds it by its path in each system's package, `nix/moon.yml`'s `test` taking it as an input (design, Decisions 1 and 4 to 8; Task notes 3.1): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".
- [x] 3.2 README's opening says the quick start's line has the agent follow crew's setup skill, `setting-up-crew`, and The flake section names `templates.darwin`, what it gives and that a release pins its crew (design, Decisions 1 to 3; Task notes 3.1): verify `tests/run t-docs` ends with "0 failed".
- [x] 3.3 With the base's crit from its own flake merged in (sluice #10, base 7161229c), `nix/moon.yml`'s `test` takes both `plugin/skills/setting-up-crew/SKILL.md` and `tests/stubs/crit` as inputs, its comment naming both specs' cases, and the template's cases hold beside the host modules' crit case on the merged tree (Task notes 3.1): verify `devenv shell -- moon run nix:test` ends with "nix: test: every case holds".

## Workflow follow-up

- The verify stage proves the change once, after every task is done, by the logic tier and the checks that name what it changed: `tests/suite logic t-release t-docs`, and the `nix` project's `format`, `lint`, `typecheck` and `test`; never `tests/suite --affected` or the whole suite (crew's CLAUDE.md, Tests).
- After the landing, the design agent amends `code.10` to name the template's crew input among the files the release commit writes (design, Decision 3; `docs.7`).

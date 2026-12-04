# Verify: crews-setup-skill-writes-the-hosts-flake

Verified on `change/crews-setup-skill-writes-the-hosts-flake` at 87553ab2 on 2026-12-04. The branch holds `bolt/a-developer-runs-crew-on-their-own-mac` at 7161229c, which is the bolt's head on origin, merged in at 16b4f9fd with the base's crit from its own flake (sluice #8) and its `main up` fix (sluice #9).

**Verdict: the checks pass, OpenSpec passes, and the work meets every requirement and scenario of the change's specs. The change is archived.**

## The checks

The proof is the one the change's `tasks.md` names (Workflow follow-up) and crew's CLAUDE.md gives (Tests): the logic tier and the end-to-end tests that name what the change touched, never `tests/suite --affected` or the whole suite. To these the run adds the `#check-static` tasks sluice's merge gate requires (`.config/sluice.toml`), `nix:format`, `nix:lint` and `nix:typecheck`, and `nix:test`, which tasks 1.1 to 1.4, 3.1 and 3.3 name.

The run, once, from the worktree's root:

```
tests/suite logic t-release t-docs nix:format nix:lint nix:typecheck nix:test
```

Result: **7 passed (4 replayed), 0 failed**, exit 0. A replay is moon's archive of a pass on identical inputs on this host (`tests.10`). `logic`, `t-release`, `t-docs` and `nix:test` replayed passes on the merged tree's inputs, `nix:test`'s among them taking `flake.nix`, `flake.lock`, `nix/**`, the skill and `tests/stubs/crit`. `nix:format`, `nix:lint` and `nix:typecheck` ran.

## OpenSpec

Run in crew's devenv shell, openspec 1.14.3:

- `openspec instructions apply --change crews-setup-skill-writes-the-hosts-flake --json`: state `all_done`, 10 of 10 tasks complete, none remaining.
- `openspec validate crews-setup-skill-writes-the-hosts-flake --strict`: `Change 'crews-setup-skill-writes-the-hosts-flake' is valid`.
- Every requirement's text above its first scenario is under 500 characters, the three modified ones of crew-release among them (368, 376 and 383).
- `openspec/specs/crew-release` and `openspec/specs/host-setup` stand as the change's deltas expect: the merge brought a change to `crew-flake` alone, which no delta of this change touches.

## Requirements against the work

Each requirement and scenario was read against the code and the case that pins it.

### host-setup (6 added)

| Requirement | Verdict | Where |
|---|---|---|
| crew's plugin carries its setup skill | met | `plugin/skills/setting-up-crew/SKILL.md`, the one copy in the tree. `nix/tests/package.nix` "The package holds the skill": `builtins.pathExists` and the source's own filter under each system's `src`, which is `lib.fileset.toSource` of `plugin/` (`nix/packages/crew.nix`). No file is read. No check reads the skill's words: only `nix/moon.yml`'s `test` input names it, and `crew.py`'s `LOADED` names `plugin/skills` as a folder. |
| The flake gives a Mac's host flake as a template | met | `flake.nix` `templates.darwin`, its path `./nix/templates/darwin`, its description naming nix-darwin and `boomdrive-crew`, and no other template. `nix/tests/template.nix` "The flake's templates". |
| The template's nix-darwin and nixpkgs are crew's | met | The template's inputs are `crew.url = "github:boomdrivedev/crew"`, `nix-darwin.follows = "crew/nix-darwin"` and `nixpkgs.follows = "crew/nixpkgs"`, and no other. crew's flake has both inputs, so the follows resolve; the base's new `crit` input is crew's own and adds none to the template. "The template's inputs". |
| The template's system runs the drive its choices name | met | One `aarch64-darwin` system keyed by `host` (`host-a`), with `darwinModules.boomdrive-crew`, `system.primaryUser`, `users.users.<user>.home`, `services.crew.host` and `services.boomdrive-crew` with its five settings from the `let`. "The template as written": `host-a` alone, `drvPath` evaluates with the host module's crit from crit's own flake, no failed assertion, alice at `/Users/alice`, and the teams file is `nix/tests/files/developer.json` byte for byte. |
| The template's host trusts the family's cache and reads flakes | met | `nix.settings` turns on `nix-command` and `flakes` and gives `extra-substituters` and `extra-trusted-public-keys`. "The cache and flakes" compares them to the `nixConfig` of the Boomdrive flake in crew's lock. |
| The template's host has git and GitHub's command line | met | `environment.systemPackages = [ pkgs.git pkgs.gh ]`. "The host's own tools". |

### crew-release (3 modified)

| Requirement | Verdict | Where |
|---|---|---|
| Main's tree names no release | met | The template's crew input is `github:boomdrivedev/crew` with no tag. `t-release` holds it beside the two JSON files at `0.0.0`. |
| set-version.sh writes a release's version into every file that carries crew's version | met | `set-version.sh` has a third `put`, which rewrites only the template's untagged crew line to `/v<x.y.z>`. A template with no crew input is refused with "names no crew input …". In `t-release`: the rewrite changes one line, a version that is not `x.y.z` changes none of the three files, the manifest with no version is refused by name, and the template with no crew input is refused by name. Main's scenarios for this requirement are all kept. |
| A release's tag names a release commit cut from the pushed commit | met | `.github/workflows/release.yml` commits the three files by path as `chore(release): $TAG`. `t-release`'s workflow case expects that line in order with the tag, the push of the tag alone and `--verify-tag`. |

### The merge with the base (task 3.3)

`nix/moon.yml`'s `test` takes both `/plugin/skills/setting-up-crew/SKILL.md` and `/tests/stubs/crit` as inputs, and its comment names the crew-flake spec's cases, the host module's crit at the version `tests/stubs/crit` behaves as among them, and the host-setup spec's, the template as written and the package holding the skill. `nix:test` holds every case on the merged tree. The README keeps both the base's crit sentence and this change's `templates.darwin` paragraph, and `t-docs` passes.

### The skill against the design

No check reads the skill, by design. It was read against Decisions 4 to 8 and found to hold:

- It has the eleven steps in order. Each step first reads what already stands.
- It covers a Mac that runs nix-darwin already, and a Mac on Determinate's Nix.
- It has the askpass helper, with no password written. It falls back to a line the person runs where no dialog can show.
- It keeps the flake after setup: change a repository, account or link host; take a new release; undo a change.
- It lists what the agent never does.
- It names no other file of crew's tree, no fleet, host or private path (`code.12`), and no devenv wrap (`tests.7`): a search for swancloud, devenv, mac-studio, deneb, madswan and afterthought found nothing in the skill or the template. It names no crit source, so the base's move of crit to its own flake leaves it true.

The README opening names the skill. The flake section names `templates.darwin`, what it gives, and that a release pins its crew input. The release paragraph names the template's tag. `t-docs` passes.

### Notes

None of these alone would stop the archive.

1. **The skill goes past the design in two places.** Both are choices the code stage made, and neither conflicts with a spec:
   - Step 5 asks for the Mac's name, and step 7 sets `networking.hostName` and `localHostName`, where `hostname -s` is not a name crew accepts (`code.4`).
   - Step 10 installs Claude Code with its own installer where `claude` is not found.
2. **A refused template leaves the JSON files written.** `set-version.sh` writes the release file and the manifest before it reads the template. When it refuses a template with no crew input, the copy's two JSON files already hold the new version. The spec asks only that it exit non-zero and name the template, and the release job fails on that exit. So no release commit is made.
3. **The design departs from rule `code.10`.** The rule names the release file and the manifest as what the release commit writes, and the template is now a third file. The design (Decision 3) and the proposal name this departure. The design agent amends `code.10` after the landing (`docs.7`).

## Archive

Archived with `openspec archive crews-setup-skill-writes-the-hosts-flake --yes`. Its specs are applied to `openspec/specs/` in the commit after this report's.

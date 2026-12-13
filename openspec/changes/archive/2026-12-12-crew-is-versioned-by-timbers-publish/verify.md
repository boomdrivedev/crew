# Verify: crew-is-versioned-by-timbers-publish

Read on `change/crew-is-versioned-by-timbers-publish` at c289b03d, which holds `bolt/crew-is-released-by-timbers-publish`
at fb62a4f0 by a merge, on 2026-12-12.

**Outcome: archived.** sluice's checks pass, OpenSpec validates the change with every task done, the change's own
proofs pass, and the work meets every requirement and scenario of its specs.

## The checks

`sluice exec bolt/crew-is-released-by-timbers-publish`, run once, with no command after it:

```
running the checks the worktree's own changes affect since fb62a4f on bolt/crew-is-released-by-timbers-publish
passed: 3 tasks (3 replayed)
recorded already under their keys for c289b03
```

Exit 0: `nix:format`, `nix:lint` and `nix:typecheck` ("every case holds"). sluice names no conflict with the bolt.

The bolt's other unit, `crew-follows-beta-on-the-persons-machines-and-stable-on-others`, landed on the bolt as fb62a4f0,
and this place takes it by a merge, 17554c1c, as task 3.5 gives it. `.config/timber.toml` holds both units' tables:
this change's component, bump, signer and acceptance, and below them that unit's `installations.crew.github` and its
`github_release` target. The two hold no key in common. The one signer that may promote, `main`, is named by
`workflow`, which crew-channels' "No host key moves crew's stable" allows, and the policy's one installation follows
`stable`. `tests/moon-tasks` gives the contract tier `/.config/timber.toml` among its inputs and no `/release.sh`, and
`tests/moon.yml` is what it writes. The setup skill's "Take a new release of crew" takes crew's stable alone, reads the
notes timber's publish renders, and sets the crew input's tag itself; its step 4 sets the template's untagged crew
input to the release's tag after `nix flake init`.

## The change's proof

Each check its tasks name, run once:

| Task | Proof | Outcome |
|---|---|---|
| 1.1 | `devenv shell -- moon run tests:test-files -- tests/py/test_release.py` | 52 passed |
| 1.2, 3.3 | `devenv shell -- moon run tests:test-files -- tests/contract/test_release.py` | 11 passed |
| 1.3 | `tests/run session-hook` | 1 passed, 0 failed |
| 2.1, 2.2 | `devenv shell -- moon run nix:test` | passed |
| 2.3 | `nix:typecheck` | passed under sluice exec above |
| 3.1, 3.2, 3.4 | `tests/run release` | 1 passed, 0 failed |
| 3.5 | `devenv shell -- moon run tests:test-files -- tests/contract/test_release_policy.py`; `tests/run release` | 10 passed; 1 passed, 0 failed |
| 4.1 | `git grep -n -E 'set-version\|release\.sh\|0-unstable\|"version": "0\.0\.0"' -- README.md CLAUDE.md plugin/skills/setting-up-crew/SKILL.md` | prints nothing |

## OpenSpec

- `openspec instructions apply --change crew-is-versioned-by-timbers-publish --json`: state `all_done`, 12 of 12 tasks
  complete.
- `openspec validate crew-is-versioned-by-timbers-publish --strict`: "Change 'crew-is-versioned-by-timbers-publish' is
  valid".
- Each requirement's text above its first scenario, added or modified, is under 500 characters (242 to 457), so the
  archived specs hold to `openspec validate --specs --strict`.

## Requirements and scenarios

### crew-versioning (new)

| Requirement | Scenario | Met by |
|---|---|---|
| No file of crew's tree carries a version | The tree as it lands | `plugin/release.json`, `set-version.sh` gone; `plugin/.claude-plugin/plugin.json` has no `version`; `nix/templates/darwin/flake.nix` gives `crew.url = "github:boomdrivedev/crew"`; `tests/t-release.sh` |
| crew's CI makes no version, tag or release of its own | The workflow as it lands | `.github/workflows/release.yml` holds `conventional` and `publish` alone, no line tags, pushes, commits or runs `gh release`; `release.sh` gone; `tests/t-release.sh` |
| The conventional check covers the commits each push brings | The conventional job | `convco check -c .versionrc "$BEFORE..HEAD"`, `BEFORE: ${{ github.event.before }}`, no tag read; `tests/t-release.sh` |
| crew is one component of timber's policy | The component | `.config/timber.toml`'s one `[[component]]` `crew`, `outputs = []`, `prefix = "v"`, paths `plugin/**`, `flake.nix`, `flake.lock`, `nix/**`, read in the file both units' tables share; `tests/t-release.sh` |
| timber's policy keeps crew's bump | The bump | `[version]` `features_always_bump_minor = true`, `breaking_always_bump_major = false`; `cliff.toml` has no `[bump]`; `tests/t-release.sh` |
| A version of crew counts on main's provenance | The signer and the acceptance | `[signers.main]` names release.yml's workflow on `refs/heads/main`, kinds `provenance`, `promotion`; `[acceptance]` requires `provenance` by `main`; `tests/t-release.sh` |
| Main's publish job publishes and follows each landing | The publish job | `publish` reads the `Sluice-Tested` trailer, runs `timber publish "$GITHUB_SHA" --json` then `timber follow "$version"`, granted `contents: write` and `id-token: write` (the only job with an ID token), concurrency `timber-publish` with `cancel-in-progress: false`; `tests/t-release.sh`. The version read, `.value.components[].value.version`, is the field timber's publish answers (timber main 75d7c033, `crates/timber-conformance/src/core/surfaces.rs`), bare of its prefix as `timber follow [VERSION]` takes it |
| crew takes no release commit | A release's notes | `test_a_releases_notes`: headed `v0.78.0`, the fix under its group, ending with `### Moving a host`, no `### Boomdrive` |
| | No output | `cliff.toml`'s `[changelog]` names no `output`; `tests/t-release.sh` |
| The notes name each step a host takes by hand | Two steps | `test_two_steps` |
| | No step | `test_no_step` |
| | A chore with a step | `test_a_chore_with_a_step`: the `Host moves` group, which the body does not print |

### crew-release (retired)

Every requirement removed, each with its reason and migration. The archive leaves the spec with no requirement.

### crew-flake

| Requirement | Scenario | Met by |
|---|---|---|
| A package built from a commit holds a release file naming it (modified) | A build from a commit | `nix/packages/crew.nix`: `release = { commit }`, its install writes it to `plugin/release.json` and as the manifest's `version` by `jq`; `nix/tests/package.nix` |
| | A build from a tree with no commit | `release = null`, no release file, manifest unchanged with no `version`; `nix/tests/package.nix` |
| The package's version is the release file's (removed) | | `nix/version.nix`, `nix/tests/version.nix` gone; `flake.nix` passes no version |
| The package names no version (added) | The flake's own package | `name = "crew"`, no `version`; `nix/tests/package.nix` |
| withVersion gives the same plugin at a version (added) | A version | `withVersion`: `pname = "crew"`, `version`, copies the package's `plugin/`, writes commit and version to `plugin/release.json`, its own `bin/crew` running `$out/plugin/bin/crew`; `nix/tests/package.nix` |
| | Not a version | `throw "crew: withVersion takes a version x.y.z, not \"0.78\""`; `nix/tests/package.nix` |
| crew's marketplace lists crew's plugin at the package's commit (added) | A build from a commit | `nix/packages/claude-plugins.nix` lists `crew` at `crew.revision`, the build failing where the copied manifest says another; `nix/tests/companions.nix` |
| | A build from a tree with no commit | listed with no `version`, the build holding the manifest to "none"; `nix/tests/companions.nix` |

`nix/moon.yml`'s `typecheck` and `test` no longer take `plugin/release.json`.

### host-holds-and-updates

| Requirement | Scenario | Met by |
|---|---|---|
| crew knows the release it runs from (modified) | A build's release | `release_read` reads a full commit and no version; `release_version` gives `fcedc22`; `tests/t-session-hook.sh` |
| | A build given a version | `release_version("0.78.0", …)` gives `v0.78.0`; `tests/py/test_release.py` |
| | A release tag's plugin copied whole | `release_read` takes `0.56.0` with no commit as a release; `tests/py/test_release.py` |
| | A copy of main's plugin | `0.0.0` with no commit is no release: "the release file names no commit"; `tests/py/test_release.py` |
| | A build with no release | `crew_read` from `None`; `tests/t-session-hook.sh` |
| | A release file crew can't read | `COMMIT.fullmatch` refuses it: "the release file names no commit"; `tests/py/test_release.py` |
| | A start records the crew it loaded | `tests/t-session-hook.sh` |
| A checkout reads each release tag at the commit it was cut from (modified) | Main past a release; at the commit a release was cut from; a checkout of the tag; a release tagged on main's own commit; no release tag before HEAD | `git_version`, `tag_source`, `checkout_version`; the contract cases of the same names |
| | A prerelease's tag | `RELEASE_TAG.fullmatch` passes over `v0.78.1-pre.2`; `test_a_prerelease_tag_is_passed_over`, and `test_a_tag_timber_made_on_main_past_an_older_release_commit` |
| A build's version is shown as a checkout's is (removed) | | replaced by the requirement below |
| A build's version is its release's or its revision (added) | A release version; no version; an older build's untagged version; an older main's version | `release_version`: `v<x.y.z>` for `a_release`, otherwise `commit[:7]`; `tests/py/test_release.py` |

## Rules

The change departs from `code.10`, which describes the release this change removes, and says so in its design. A
unit's change never edits `docs/architecture/` (`docs.7`), so the design agent amends `code.10` after the landing.
Until then `code.10` and the `crew-versioning` spec disagree.

## Outside this change

`cliff.toml`'s commit and issue links name `github.com/afterthought/crew`, while the manifest's `repository` is
`github.com/boomdrivedev/crew`. Those lines are unchanged here and no scenario reads them; a later chore can name the
repository the manifest does.

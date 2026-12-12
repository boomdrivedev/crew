# Design

## Context

See proposal.md for why. Today these parts carry or make crew's version:

- `plugin/release.json` gives `{"version": "0.0.0"}` on `main`, and
  `plugin/.claude-plugin/plugin.json` gives `"version": "0.0.0"`.
- `.github/workflows/release.yml` has three jobs. `conventional` checks
  the commits since `release.sh newest`. `version` reckons the next
  version with `release.sh version` (git-cliff's bump under `cliff.toml`'s
  `[bump]`, a maint line taking patches alone). `release` writes the
  version with `set-version.sh` into the release file, the manifest and
  the host template's crew input, commits them off `main` as
  `chore(release): <tag>`, tags that commit, pushes the tag and publishes
  a GitHub release with `release.sh notes`.
- `release.sh notes` sets `extra.boomdrive`, read from `flake.lock`, in
  git-cliff's context, so the notes end with `### Boomdrive`.
- `flake.nix` versions the package from the release file through
  `nix/version.nix`: `x.y.z` as it is, `0.0.0` as `0-unstable-<date>`.
  `nix/packages/crew.nix` writes `{"commit", "version"}` over the release
  file where the flake knows `self.rev`.
- `nix/packages/claude-plugins.nix` lists crew's plugin at the tree
  manifest's version, and fails where the copied manifest says another.
  Each home's activation reinstalls a plugin whose listed version differs
  from the one the home holds (`nix/modules/host-activate.sh`).
- `crew.py` reads a build's release file (`release_read`), refusing one
  with a commit and no version, and shows a build's version as
  `v<x.y.z>` or `<version>+<commit7>` (`release_version`). A checkout's
  version is the newest `v<x.y.z>` tag whose source is HEAD or before it
  (`git_version`, `tag_source`). Restarts compare commits, never versions
  (`update_due`, `behind`).

Every release tag since v0.57.0 names a release commit off `main`'s
history: on 2026-12-12 `main` reaches v0.56.1 at most, and v0.77.2 is
the newest tag. timber's publish reads only the tags that the landed
revision reaches (timber `History::tags`, read at timber `794b6b38`).

The claims this design rests on: the brief's five,
`no-file-of-a-tree-carries-a-version@05cb6ae7f0ac`,
`a-versions-tag-names-the-commit-that-main-landed@ade12a012b73`,
`a-build-names-its-revision-and-takes-nothing-from-outside-its-tree@07614aabced1`,
`a-version-is-timbers-name-for-a-landing-and-beta-and-stable-share-it@d130dd4a3ec3`
and `a-release-commit-is-an-option-that-writes-only-git-cliffs-outputs@f9ee780abce3`;
and `a-versions-notes-are-rendered-by-the-version-rules-tool@69f971311f1b`,
`mains-ci-job-runs-timber-follow-after-its-publish@5271b38ab406`,
`timber-signs-in-a-ci-job-by-its-workflow-identity@e93c0bf8dc9e`,
`a-ci-job-reaches-its-drives-timber-store-by-its-forge-identity@d49745a67d91`
and `crew-follows-each-set-release-by-an-update-place@0520a989808f`.

The rules it relies on: `code.1` (devenv's tools: git-cliff and convco
stay), `code.6` (Conventional Commits, checked by convco), `code.7`
(reading a release file is a decision of facts), `code.8` (the bands'
views keep their shape), `state.3` and `state.5` (`main` moves only
through sluice; nothing pushes with force), `read.1` and `read.2` (a
release file crew cannot read is unread, field by field), `flake.1` and
`flake.3` (the package's layout; the flake's checks evaluate and build
nothing), `tests.10` and `tests.11` (tasks' inputs; the tiers). The
pages whose areas it touches: `core.md`, `flake.md`, `tests.md` and
`docs.md`.

It departs from `code.10`, which describes the release this change
removes: a release commit off `main` writing the version, `main` naming
`0.0.0`, CI cutting and tagging. The accepted claims above replace it.
A unit's change never edits `docs/architecture/` (`docs.7`), so the
design agent amends `code.10` after the landing, reading it from `main`'s
log.

## Goals / Non-Goals

**Goals:**

- No file of crew's tree carries a version, and nothing in crew's CI
  makes one.
- A build names its revision, and an installer that takes a version's
  tag can give it the version without building it again.
- Every reading of crew's version keeps working on a build of no
  version, on a checkout of timber's tags, and on an older build.
- timber's publish names, tags and records each version of crew.

**Non-Goals:**

- How a host follows `beta` or `stable`, which version a new Mac's flake
  starts from, and any installation of crew's, a GitHub release among
  them: the bolt's other unit,
  `crew-follows-beta-on-the-persons-machines-and-stable-on-others`.
- A set or a host's flake calling `withVersion`: its own change.
- A release of a maint line. `release.sh` made them; timber's publish of
  a maint branch is no part of this change.

## Decisions

### 1. The tree carries no version

`plugin/release.json` and `set-version.sh` leave the tree. The plugin
manifest loses its `version` key. The host template keeps
`crew.url = "github:boomdrivedev/crew";`, and its comment says the
host's flake sets the tag of the release it runs, since no release
writes it. The setup skill, which starts a Mac's flake from the template
at a tag, writes that tag into the crew input after `nix flake init`.

- Not taken: a release file in the tree with no version, `{}`. It says
  nothing a build needs, and its absence already reads as no release.

### 2. A build names its revision

crew compiles nothing: its package copies `plugin/` and writes a
wrapper. So its build names one thing, the commit it was built from.
`nix/packages/crew.nix`:

- takes `name = "crew"` in place of `pname` and `version`, and takes no
  `version` argument;
- where the flake knows `self.rev`, writes `{"commit": <rev>}` to
  `plugin/release.json` and sets the manifest's `version` to the same
  commit with jq; with no commit, writes neither;
- gives `passthru.release` (`{commit}` or null) and `passthru.revision`
  (the commit or null).

The manifest's `version` is the commit because Claude Code's own
commands and crew's activation reinstall a plugin only where the version
listed differs from the one a home holds. A version per commit installs
each build anew. Flume's change of this wave writes its plugin's
revision the same way (its design, decision 6).

- Not taken: a `build` field naming the Nix system. crew's bytes are the
  same on every system; the wrapper's interpreters are the package's
  inputs, which its store path already names.
- Not taken: `0-unstable-<date>` as the package's version. It is a
  version taken from outside the tree, the date of its last change.

### 3. withVersion gives the version without a build

`passthru.withVersion = v: …` makes a derivation named `crew` at version
`v`. It checks `v` against `^[0-9]+\.[0-9]+\.[0-9]+$` and throws, naming
`v`, where it does not match. Its install copies the package's `plugin/`
whole, writes `{"commit": <rev>, "version": v}` (the commit left out
where the package names none) to its `plugin/release.json`, and writes
its own `bin/crew`, the same wrapper naming its own `plugin/bin/crew`. It
compiles and tests nothing, and keeps the manifest's revision.

The wrapper is written anew because `plugin/bin/crew` finds its root
from its own path unresolved (`flake.1`): a copied wrapper would run the
package of no version.

- Not taken: `overrideAttrs` with a version. It installs again from the
  source with a version handed to the build.
- Not taken: a wrapper that exports the version. A version from the
  environment reaches every crew the agents run.

### 4. crew reads a build of no version

`release_read` reads a file naming a full commit and no version as
`{commit, version: None}`, and keeps its other readings: a release's
version with no commit, as an older tag's plugin copied whole holds,
reads with no commit; a missing or malformed commit otherwise reads as
no release (`read.2`). `release_version(version, commit)` gives
`v<x.y.z>` for a release's version and otherwise the commit's first
seven characters. So an older build's `0-unstable-…` or `0.0.0` reads by
its revision too.

`crew _release`, each start's record (`CREW_VERSION`), the bands and the
restart notices take that text as they take any version. The views'
shape does not change (`code.8`). Restarts already compare commits.

### 5. A checkout reads timber's tags as it reads main's own

A tag timber's publish makes names a commit of `main`, so `tag_source`
gives the commit itself, as it does for the tags before v0.57.0. The
older tags off `main` keep their release commits' parents as sources.
`RELEASE_TAG` already passes over a prerelease's tag, `v0.78.1-pre.2`:
crew's version is the newest release, with the commits past it. The code
does not change; the contract tier adds the two cases.

### 6. timber's policy

`.config/timber.toml`:

```toml
[[component]]
name = "crew"
outputs = []
paths = ["plugin/**", "flake.nix", "flake.lock", "nix/**"]
prefix = "v"

[version]
features_always_bump_minor = true
breaking_always_bump_major = false

[signers.main]
workflow = "https://github.com/boomdrivedev/crew/.github/workflows/release.yml@refs/heads/main"
kinds = ["provenance", "promotion"]

[acceptance]
require = [{ kind = "provenance", signers = ["main"] }]
```

- **No outputs.** A host takes crew as its flake's source at a tag, so a
  version is a name and a tag, with nothing packed. timber's policy file
  reads `outputs = []` (read with `timber policy --json` on a scratch
  repository, 2026-12-12).
- **The paths** are what a host takes: the plugin, the flake and its
  lock, and `nix/`. A landing of docs, tests or OpenSpec alone makes no
  version.
- **The bump** is crew's `cliff.toml`'s `[bump]` moved to timber's
  `[version]`: timber's given rule bumps the major version for a breaking
  change, which would make crew 1.0.0. The prefix and the initial version
  stay timber's givens, `v` and `0.1.0`.
- **The signer and the acceptance.** `main` is the publish job's
  workflow identity (`timber-signs-in-a-ci-job-by-its-workflow-identity`).
  A version counts only with a provenance it signed.
- `beta` and `stable` are timber's givens. Who follows them is the
  other unit's.
- **One file for both units.** The other unit,
  `crew-follows-beta-on-the-persons-machines-and-stable-on-others`,
  writes its installation, `installations.crew.github`, which follows
  `stable` to the GitHub release, into the same file. The file holds the
  tables of both: these four first, the installation below them, as that
  unit's design gives it. Its signer `main`, a workflow's identity, is a
  signer that unit lets claim a promotion.

### 7. CI: conventional and publish

`release.yml` keeps the name `release` and holds two jobs:

- `conventional` checks `"$BEFORE..HEAD"`, `BEFORE` the push's
  `github.event.before`, with convco from the nixpkgs `devenv.lock` pins,
  as today. It no longer reads a tag.
- `publish`, granted `contents: write` and `id-token: write`, the only
  job with `id-token`, in `concurrency: { group: timber-publish,
  cancel-in-progress: false }`. It checks out the whole history and its
  tags, reads the head's `Sluice-Tested` trailer and ends with nothing
  done where it has none, writes timber's bindings (the drive and the
  registry from the repository's variables `TIMBER_DRIVE` and
  `TIMBER_REGISTRY`, `[signing] workflow = "github-actions"`), runs
  `timber publish "$GITHUB_SHA" --json`, reads the version it named and
  runs `timber follow <version>`. timber is the one crew's lock pins
  through Boomdrive, `nix run --inputs-from . boomdrive#timber`, with
  the family's cache as the Boomdrive flake's `nixConfig` names it. It
  builds and tests nothing.

The workflow-wide `release` concurrency group goes. `release.sh` goes,
and with it a maint line's own release.

- Not taken: timber at a tag of its own in the workflow. crew's lock
  already names the Boomdrive release, and its timber, that crew runs
  with; the update place moves both together.
- Not taken: the conventional range from the newest tag `main` reaches.
  Before the bridge (Migration Plan) that is v0.56.1, and each push's
  commits were checked when they were pushed.

### 8. The notes and cliff.toml

timber's publish renders a version's notes under `cliff.toml` from the
version's commits (`a-versions-notes-are-rendered-by-the-version-rules-tool`).
`cliff.toml`:

- keeps its groups, its `### Moving a host` section and the parser that
  keeps a skipped type's `Host-move` commit in the hidden `Host moves`
  group;
- drops the `{% if extra.boomdrive %}` block, since nothing sets
  `extra` in timber's publish;
- drops `[bump]`, which moves to timber's policy (decision 6);
- keeps `tag_pattern`, which only a person's preview reads, so git-cliff
  there passes over a prerelease's tag as timber does;
- names no `output`, so crew takes no release commit.

Its opening comment says so.

- Not taken: a `Boomdrive:` footer on each commit that moves the pin.
  headwater's update place writes that commit
  (`crew-follows-each-set-release-by-an-update-place`), and its message
  already names the release in the notes' Fixes.
- Not taken: a release commit holding a changelog. crew keeps none, and
  each version would wait one more landing for its tag.

### 9. release-preview

`devenv shell -- release-preview` prints `git-cliff --config cliff.toml
--unreleased --strip all`: the notes of what `main` took since the
newest release tag it reaches, and a line saying timber's publish names
the version.

### 10. The pages

README's release section, the paragraph on what a crew is, the flake's
package and template, CLAUDE.md's `release-preview` line, and the setup
skill's step 4, say what holds: no file carries a version, timber's
publish names and tags each version, a build names its commit and gives
its version only through `withVersion`, and a Mac's flake names its
crew's tag itself. No check reads them (the family's principle 16).

## Risks / Trade-offs

- [A host that takes crew's package as it is has no version] → Its bands
  and notices show crew's revision, and its restarts still compare
  commits. An installer that knows the tag gives it with `withVersion`.
- [The first publish reads no tag above v0.56.1] → It would name a
  version that an older tag off `main` already holds, and timber's claim
  refuses a name another revision holds, so it publishes nothing. The
  bridge (Migration Plan) gives `main` the newest release before it.
- [The bolt's own landing runs `publish` before the bridge lands] → That
  run is refused as above and changes nothing. The bridge's landing
  publishes.
- [A chore that names a host's step is now a prerelease] → Its step is
  in the notes of the next release, which holds every commit since the
  last release. A change that asks a host's step is a fix or a feature.
- [crew's plugin version is a commit] → Claude Code shows it as the
  plugin's version. It changes on every build, which is what the
  activation needs.
- [timber's package attribute in Boomdrive's flake] → Boomdrive's
  `packages.<system>` holds its tools, `timber` among them, at the tag
  crew's lock names. A rename there is a bump that the update place's
  gate catches.

## Migration Plan

Before the first publish, these must stand. The planner orders them:

1. ops registers `boomdrivedev/crew` with the drive whose store holds
   crew's versions, and sets the repository's variables `TIMBER_DRIVE`
   and `TIMBER_REGISTRY`
   (`a-ci-job-reaches-its-drives-timber-store-by-its-forge-identity`).
2. After the bolt lands, so no older release job runs again, `main`
   takes the commit the newest release tag names (v0.77.2's release
   commit, or a later one's) as a second parent, by a merge that keeps
   `main`'s tree (`git merge -s ours <tag>`), landed as a fix on `main`
   through sluice on the user's word (`state.3`). `main` then reaches
   that tag, and timber's next publish bumps from it.

The rest:

- No state moves. The tags made before this change stay, and a
  checkout reads them as before.
- A host moves to a version of this change by its flake's tag, as
  before; `withVersion` is its installer's to call.
- The rollback is a revert of the change. Releases resume from the
  workflow and scripts it brings back.

## After deploy

- ops: the two steps of the Migration Plan, on the drive's runner host,
  once the bolt has landed. No check in crew's tiers can register a
  repository with a drive or land a merge on `main`.
- None else: each other behaviour is a case of the tiers.

## Task notes

**1.1** `plugin/lib/crew.py`: `release_read` reads `{"commit": <full>}`
as `{"commit": c, "version": None}`; a `version` that is present and not
a non-empty string still reads as no release. `release_version(version,
commit)` gives `v<x.y.z>` where `a_release(version)`, else `commit[:7]`.
`crew_read` passes `got["version"]` as it is. The comment above
`RELEASE` says the tree holds no release file, the package writes the
commit, and `withVersion` adds the version. `tests/py/test_release.py`:
replace `test_an_untagged_version_reads_with_the_commits_first_seven_characters`
and `test_mains_version_reads_with_the_commits_first_seven_characters_never_as_a_release`
with cases giving `fcedc22`; replace `test_a_file_with_no_version_reads_as_no_release`
with `test_a_file_naming_a_full_commit_and_no_version_reads_as_its_revision`;
`test_a_build_with_a_release_file_and_no_git_reads_it` writes
`{"commit": COMMIT}` and reads the version `fcedc22`.

**1.2** `tests/contract/test_release.py`, beside the checkout cases:
`test_a_prerelease_tag_is_passed_over` (main's commit M tagged `v0.78.0`,
two commits past it tagged `v0.78.1-pre.2` at HEAD: `v0.78.0+2`) and
`test_a_tag_timber_made_on_main_past_an_older_release_commit` (the
`history` fixture's R merged into main with `-s ours`, then a commit
tagged `v0.57.0` and one past it: `v0.57.0+1`). No code changes.

**1.3** `tests/t-session-hook.sh`: the build's release file is
`{"commit":"<built>"}`, as the package writes it; `crew _release` prints
the version `fcedc22`, and the start records `CREW_VERSION=fcedc22`.
Its opening comment says so.

**2.1** `nix/packages/crew.nix` as decision 2 and 3; its comment
rewritten. `flake.nix`: no `version`, no `nix/version.nix`, the comment
above it gone; `crew.nix` called with `commit = self.rev or null`.
Remove `nix/version.nix` and `nix/tests/version.nix`, and its import in
`nix/tests/default.nix`. `nix/tests/package.nix`: `carries` expects
`crew.release == { commit }` and the install to write the commit into
`plugin/release.json` and the manifest (`lib.hasInfix` on
`installPhase`); `unstable` becomes "The package names no version"
(`crew.name == "crew"`, `!(crew ? version)`); add "withVersion" cases:
`(crew.withVersion "0.78.0")` has `version == "0.78.0"`, `release ==
{ commit = rev; version = "0.78.0"; }` on the committed outputs, an
install naming its own `$out/plugin/bin/crew` and that release, and
`builtins.tryEval (crew.withVersion "0.78").drvPath` fails.

**2.2** `nix/packages/claude-plugins.nix`: crew's entry lists
`version = crew.revision` where it is not null and leaves `version` out
where it is; `copyOf` checks the copied manifest's `.version // "none"`
against the same, "none" for no revision; the comment says so.
`nix/tests/companions.nix`'s "The marketplace's plugins" expects crew at
`packages.crew.revision` (none for the tests' own `self`), and a case on
the committed outputs (as `package.nix` makes them) expects crew at
`rev`.

**2.3** `nix/moon.yml`: `typecheck` and `test` drop `/plugin/release.json`
from their inputs, and their comments drop the release file.

**3.1** Remove `plugin/release.json` and `set-version.sh`; remove
`"version"` from `plugin/.claude-plugin/plugin.json`; the template's
comment above `crew.url` says the host's flake sets the tag of the
release it runs. `tests/t-release.sh`: its first case reads that there
is no release file and no `set-version.sh`, that the manifest has no
`version` key, and that the template's crew input has no tag; the
`set-version.sh` cases go; its opening comment and `# Reads:` line say
what it now reads; run `tests/moon-tasks` and commit `tests/moon.yml`.

**3.2** `.config/timber.toml` as decision 6, with a comment naming the
claims. `cliff.toml` drops `[bump]`. `tests/t-release.sh` reads both
with `python3 -c 'import tomllib …'` and checks the scenarios of
"crew is one component of timber's policy", "timber's policy keeps
crew's bump", "A version of crew counts on main's provenance" and
"crew takes no release commit"'s "No output". Its `# Reads:` names
`.config/timber.toml` and `cliff.toml`; run `tests/moon-tasks`.

**3.3** `cliff.toml` as decision 8. `tests/contract/test_release.py`:
the `release.sh` cases and `RELEASE` go; a helper renders notes with
`git-cliff --offline --config cliff.toml --tag <tag> <last>..HEAD
--strip all`, as timber hands git-cliff a version's commits since its
last release; cases `test_a_releases_notes` (headed `v0.78.0`, the fix
in its group, `### Moving a host` last, no `### Boomdrive`),
`test_two_steps`, `test_no_step` and `test_a_chore_with_a_step` (the
step listed, no group naming the chore). The module docstring says what
it pins. `tests/moon-tasks`: the contract tier's extra inputs drop
`/release.sh`; run it and commit `tests/moon.yml`.

**3.4** `.github/workflows/release.yml` as decision 7, its opening
comment rewritten; remove `release.sh`; `devenv.nix`'s `release-preview`
as decision 9. `tests/t-release.sh`'s workflow cases: the jobs are
`conventional` and `publish`; no line runs `git tag`, `git push`, `git
commit`, `gh release`, `set-version.sh` or `release.sh`; the
conventional job runs `convco check -c .versionrc "$BEFORE..HEAD"`;
the publish job reads `Sluice-Tested`, runs `timber publish
"$GITHUB_SHA"` before `timber follow`, is granted `id-token: write` and
`contents: write`, and has `cancel-in-progress: false`; no other job is
granted `id-token`. Its `# Reads:` drops `set-version.sh` and
`plugin/release.json`; run `tests/moon-tasks`.

**3.5** Take the bolt at the revision its merge queue tested against, by
a merge, and resolve the files both units wrote as decision 6's "One
file for both units" gives: `.config/timber.toml` holds this change's
component, bump, signer and acceptance and, below them, the other
unit's `installations.crew.github` and its target; `tests/moon-tasks`
gives the contract tier `/.config/timber.toml` among its inputs and no
`/release.sh`, and `tests/moon.yml` is what it writes; the setup skill's
"Take a new release of crew" is the other unit's, taking crew's stable
alone, and says too that timber's publish renders the notes and that
the flake names its crew's tag itself. The other unit's
`tests/contract/test_release_policy.py` and this change's
`tests/t-release.sh` both read the merged policy.

**4.1** README (the paragraph on what a crew is, near "A checkout's
commit and version are read from git"; the flake's package; the
template; the release section), CLAUDE.md's `release-preview` line, and
`plugin/skills/setting-up-crew/SKILL.md`'s step 4 (after `nix flake
init`, set the crew input to `github:boomdrivedev/crew/$tag`) and its
"Take a new release of crew", say what decisions 1 to 9 give. No page
names `set-version.sh`, `release.sh`, `plugin/release.json` as a file of
the tree, `0-unstable` or `0.0.0` as crew's version.

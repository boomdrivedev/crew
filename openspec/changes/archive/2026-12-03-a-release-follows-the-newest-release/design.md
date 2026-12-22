# Design

## Context

CI's release workflow (`code.10`) cuts a release commit from each pushed commit of main that holds a new version. It tags that commit `v<x.y.z>` and publishes a release with git-cliff's notes. So every release tag since v0.57.0 names a commit off main's history, whose one parent is the commit of main's it was cut from. Tags before that, v0.56.1 and older, name main's own commits. `crew.git_version` already reads the newest tag by version and its source, the release commit's parent (host-holds-and-updates). The conventional job already starts at the newest `v*` tag by version.

crew also keeps maint lines. `maint/crew-0.41` is cut from v0.41.11's commit, and on 2026-12-03 the rescue lead cut v0.41.12 from it at 279b0265, the patch for a client's machine following v0.41.11. That line predates crew's release commits, so its tags name the line's own commits.

The version job and the release job's notes used `git-cliff --unreleased`. git-cliff 2.14.1 starts `--unreleased` at the release tag whose commit is the latest by date, and bumps from the version it finds before the range. v0.41.12, a maint line's tag on a later-dated commit than v0.68.3's, so made main's version and notes wrong.

Rules this relies on: `code.10` (how crew is released), `code.6` (conventional commits, which git-cliff reads), `state.5` (no force, the tag pushed alone), `read.1` (a maint line with no release of its own is refused, never given another line's), `tests.4` and `tests.11` (a tool's behaviour is the contract tier's), `tests.10` (a task's inputs). Pages whose areas the change touches: `tests.md` (`tests/`, `devenv.nix`) and `docs.md` (`README.md`, `openspec/`). `core.md`'s `code.10` stands: main's tree names 0.0.0, and each release's tag is on its own release commit. Its words "the newest tag" are the design agent's to sharpen (`docs.7`).

## Decisions

### Decision 1: one script owns a line's newest release

`release.sh` names a line's newest release and runs git-cliff over the commits since it. The version job, the release job's notes, the conventional job and `release-preview` call it. So the version, the notes and the conventional check read one set of commits, and the preview shows what CI would cut. It is POSIX sh beside `set-version.sh`, as the release job already runs that script. It needs only git, and git-cliff for the version and the notes. It reads the `cliff.toml` beside it, so the contract cases run crew's own bump rules.

Considered: keeping the step's lines in the workflow. Not taken, since no tier can run a workflow's step, and the brief asks for a test of it.

### Decision 2: a release follows its own line

Every command names the branch the release is cut from. On `main`, the line's releases are every `v<x.y.z>` tag, so main follows crew's newest release: v0.68.3 today, v0.68.4 next. On `maint/crew-<x.y>`, the line's releases are the `v<x.y>.<z>` tags alone, so `maint/crew-0.41` follows v0.41.12, never v0.68.3. Any other branch, or a `maint/crew-` name that is not `<major>.<minor>`, is refused with exit 2. A maint line with no release of its own is refused with exit 1, since no other line's release may stand in for it (`read.1`). The notes for a maint line refuse a tag outside it.

The workflow passes `"$GITHUB_REF_NAME"`, the branch it runs on. Its trigger stays main (`code.10`). A maint line's release is cut by whoever keeps the line, running `sh release.sh version maint/crew-<x.y>` in the line's checkout. `release.sh` reads the cliff.toml beside it and git in the directory it runs from, so it can run from a checkout of main against a line, such as `maint/crew-0.41`, that has no `release.sh`. `release-preview` passes `main`, since it shows what the next push to main would release.

Considered: reading the branch from the checkout. Not taken, since a checkout can be detached, and a line's release can be reckoned with main's script from the line's checkout. Considered: main following the newest tag outside every maint line. Not taken, since main's release follows crew's newest release, and a tag highest overall keeps main from cutting a version a maint line holds.

### Decision 3: the commits since the line's newest release, counted as the only release

A line's newest release is its tag highest by git's version sort, `git tag --list 'v*' --sort=-v:refname`, with every tag outside the line left out. git-cliff reads the range `<newest>..HEAD`, which starts at the commit the release was cut from (for a release on its line's own commit, at that commit). `--count-tags '^<newest>$'` makes the newest release the only tag git-cliff counts, so it is the version git-cliff bumps by cliff.toml's `[bump]`. Before main's first release, git-cliff reads main's whole history and gives `initial_tag`.

Read on a scratch clone of crew at ce189c64, with git-cliff 2.14.1:

- `--unreleased --bumped-version` gives v0.57.0, as CI did. With v0.41.12 deleted it gives v0.68.4.
- `--tag-pattern '^v0\.68\.3$'` is refused: "Next version (v0.68.4) does not match the tag pattern".
- `--unreleased` with `--count-tags`, or with `--ignore-tags` naming every other release, still starts at v0.41.12. It gives v0.69.0, and notes over hundreds of commits.
- `v0.68.3..HEAD` alone gives v0.41.13, bumped from v0.41.12.
- `v0.68.3..HEAD --count-tags '^v0\.68\.3$'` gives v0.68.4, and notes over the nine commits since 43a3911a.

Considered: reckoning the bump in the script from the commits' types. Not taken, since it would copy cliff.toml's `[bump]` rules beside git-cliff's own.

### Decision 4: a maint line takes patches alone

On a scratch line past v0.41.12, git-cliff bumps a feature to v0.42.0, which leaves the line and names a version main's history already released. So on a maint line, once git-cliff's bump is above the line's newest release, the next version is that release's next patch, and the message names git-cliff's bump when the two differ. `git-cliff --bump patch` gives the next patch even for chores alone (read with 2.14.1), so the script asks git-cliff's own bump first and takes the patch only when something is to be released.

Considered: refusing a feature on a maint line. Not taken, since a maint line's release is a patch whatever a commit's type, and a refusal would hold the box's patches on a word in a subject.

### Decision 5: a version at or below the line's newest release is never cut

When git-cliff finds nothing to bump, for a push of chores alone, it gives the line's newest release's own version. `release.sh version` then prints no tag and says the version is not above the line's newest release, and the release job does not run. It exits 0, as the job did for "already released", since a push with nothing to release is no failure. A version git-cliff gives that is not `v<x.y.z>` fails the job.

### Decision 6: v0.41.12 stays as it is

v0.41.12 is `maint/crew-0.41`'s newest release, and its tag and release stay as they are. It is never main's newest release by version, so main never reckons from it. `maint/crew-0.41`'s next release follows it.

## Risks

- git-cliff's reading of `--count-tags` and of a range is behaviour a later git-cliff could change. The contract cases pin it at the git-cliff crew's devenv carries, from the same nixpkgs the workflow takes from `devenv.lock`.

## After deploy

None. The landing's own push to main runs the release workflow, which cuts the next release from v0.68.3 with no step of anyone's.

## Task notes

**1.1** `release.sh` at the root: `newest <branch>`, `version <branch>` and `notes <branch> <tag>` as Decisions 1 to 5 have them. Messages go to stderr, `tag=<next>` to stdout. In `tests/contract/test_release.py`, the fixture `released` builds crew as it stood on 2026-12-03: v0.9.0 (annotated), v0.41.11 and v0.56.1 on main's own commits, v0.68.3 on a release commit cut from P, a landing on main since, and `maint/crew-0.41`, cut from v0.41.11's commit, whose later-dated patch carries v0.41.12. Cases on main: the newest release by version (`v9.9` is no release); a fix gives `tag=v0.68.4`; a feature gives `tag=v0.69.0`; chores alone give no tag; the notes hold the fix and nothing of P, before it or of the maint line. Cases on `maint/crew-0.41`: the newest release is v0.41.12; a fix gives `tag=v0.41.13`; a feature gives `tag=v0.41.13`; chores alone give no tag; the notes hold the line's new patch and nothing of v0.41.12's, before it or of main's. `maint/crew-0.42`, with no release of its own, is refused; a branch off the lines, a malformed maint name, a missing branch and a maint line's notes for main's tag are refused; with no release tag, main gives `tag=v0.1.0`. `tests/moon-tasks` adds `/release.sh` and `/cliff.toml` to the contract task's inputs, and `tests/moon.yml` is regenerated.

**1.2** `.github/workflows/release.yml`: the version step is `nix shell "$nixpkgs#git-cliff" -c sh release.sh version "$GITHUB_REF_NAME" >> "$GITHUB_OUTPUT"`. The release job's notes are `nix shell "$nixpkgs#git-cliff" -c sh release.sh notes "$GITHUB_REF_NAME" "$TAG" > notes.md`. The conventional job's `last` is `$(sh release.sh newest "$GITHUB_REF_NAME")`. `devenv.nix`'s `release-preview` runs `sh release.sh version main` and, when it gives a tag, `sh release.sh notes main "$tag"`. `tests/t-release.sh` reads the three commands, and no `--unreleased` or `git describe` in the jobs.

**1.3** README's release paragraph and `cliff.toml`'s header say the next version is the newest release's of the branch's line by version, bumped by the commits since its commit, a maint line's as its next patch, and that none at or below it is cut.

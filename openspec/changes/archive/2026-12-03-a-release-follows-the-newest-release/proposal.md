# A release follows the newest release of its line

## Why

crew's release workflow has cut no release from main since 2026-12-03. Each landing since a64fdda1 ran `.github/workflows/release.yml`, whose version job printed `v0.57.0 is already released` and cut nothing, though crew's newest release is v0.68.3 (2026-11-20). A client's machine's move waits on a crew release cut from main once the punch list's crew fixes land, so this fix lands first.

The version job ran `git-cliff --unreleased --bumped-version`. git-cliff 2.14.1 starts `--unreleased` at the release tag on the latest-dated commit, whatever its version. On 2026-12-03 the rescue lead cut v0.41.12 from `maint/crew-0.41` at 279b0265, a commit made at 15:33Z, as the patch for a client's machine following v0.41.11. Its commit is later than v0.68.3's release commit, so git-cliff counted from v0.41.12 and bumped from v0.56.1, the newest tag on main's own history: v0.57.0, a tag that exists. A release's tag names a release commit off its line's history (`code.10`, nothing is committed back to main), and a tag of another line can name a later commit, so neither reachability nor date finds a line's newest release: only its version within the line does.

crew releases on two kinds of line. main's releases follow crew's newest release, v0.68.3 today, so v0.68.4 next. A maint line's, `maint/crew-<x.y>`, follow that line's newest release, v0.41.12 on `maint/crew-0.41`. Neither follows the other's.

## What Changes

- **`release.sh`, beside `set-version.sh`, owns a line's newest release and its next.** Each command names the branch the release is cut from, `main` or `maint/crew-<x.y>`, and refuses any other. `sh release.sh newest <branch>` prints the line's newest release: the `v<x.y.z>` tag highest by version on main, the `v<x.y>.<z>` tag highest by version on a maint line. `sh release.sh version <branch>` prints `tag=<next>` for `$GITHUB_OUTPUT`, where the next version is git-cliff's bump of that release by the conventional commits since its commit, or on a maint line its next patch. It prints no tag when git-cliff finds nothing to release. `sh release.sh notes <branch> <tag>` prints git-cliff's notes over the same commits.
- **git-cliff reads `<newest>..HEAD`, with `--count-tags` naming the line's newest release alone.** The range starts at the commit the release was cut from, and the count makes that release the version git-cliff bumps.
- **A maint line takes patches alone.** When git-cliff finds something to release on a maint line, the next version is the line's next patch, whatever git-cliff's own bump, so a feature there never leaves the line. A maint line with no release of its own is refused.
- **The workflow's three jobs run `release.sh` with the branch they run on, and `release-preview` with main.** The version job runs `sh release.sh version "$GITHUB_REF_NAME"`, the release job's notes are `sh release.sh notes "$GITHUB_REF_NAME" "$TAG"`, and the conventional job's range starts at `sh release.sh newest "$GITHUB_REF_NAME"`. `devenv shell -- release-preview` runs the same for main, so it shows what CI would cut.
- Contract cases in `tests/contract/test_release.py` run `release.sh` with crew's `cliff.toml` on a scratch history like crew's on 2026-12-03, main and `maint/crew-0.41` both. `tests/t-release.sh` reads the jobs' commands.
- README and `cliff.toml`'s header say how the next version is reckoned on each line.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-release`: CI reckons the next release from the newest release of the branch's line by version, over the commits since its commit, a maint line's as its next patch, and cuts none at or below it.

## Impact

- `release.sh` (new), `.github/workflows/release.yml`, `devenv.nix`.
- `tests/contract/test_release.py`, `tests/t-release.sh`, `tests/moon-tasks` and `tests/moon.yml` (the contract task's inputs take `release.sh` and `cliff.toml`).
- `README.md`, `cliff.toml`: words only.
- v0.41.12 and its release stay as they are, the newest release of `maint/crew-0.41`.
- The rule `code.10` stands: main's tree names 0.0.0, and each release's tag is on its own release commit. It says CI releases "on each push to main, when git-cliff finds a new version in the conventional commits since the newest tag". This change makes "the newest tag" the newest release of the branch's line by version, with no version at or below it cut, and leaves CI's trigger on main. The rule's page is the design agent's alone (`docs.7`, record 0066), so this change leaves its wording, and a maint line's place in it, for the design agent to sharpen from main's log.
- The first push to main after this lands cuts the next release from v0.68.3.

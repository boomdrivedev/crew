# Design: crew's publish is one step of timber's action

## Context

`.github/workflows/release.yml` has two jobs, read at crew main `58a82138`:

- `conventional` installs Nix by `cachix/install-nix-action` and runs convco from the nixpkgs that `devenv.lock` pins, over `github.event.before..HEAD`.
- `publish` checks out the repository, installs Nix with the family's cache, installs proto by `moonrepo/setup-toolchain` pinned by commit and moon by `proto install moon`, writes a Docker login for `ghcr.io` and timber's settings, runs `nix run --inputs-from . boomdrive#timber -- publish "$GITHUB_SHA" --json`, prints `published.json` where it fails, reads the version, and runs `timber follow`.

`boomdrivedev/timber-action@v1` (v1.0.0, timber 0.18.0, read 2026-12-16) does all of `publish`'s steps on a push of the default branch (`timber-action-publishes-and-follows-a-push-of-the-default-branch`). It installs the timber release that its own version names, checked by digest, and checks out the repository with the job's `token`. It logs in to the registry that `registry` names with `registry-username` and `registry-password`, by default `github.actor` and `github.token`. It writes timber's settings with the signer `main` by default, and runs `timber publish <head> --branch <default branch> --drive <drive> --json`. Then it runs `timber follow` for each component that the publish gave a version. It fails its step on any answer but ok, with timber's words. Weir's, boom's, flume's and headwater's `release.yml` or `publish.yml` is this job, with `registry` and `drive` from `vars.TIMBER_REGISTRY` and `vars.TIMBER_DRIVE` (read on GitHub 2026-12-16). Weir and boom have no conventional job.

crew's component declares no outputs (`.config/timber.toml`), so its publish has nothing to build. Its job installs moon only because timber's moon build profile read moon's version on every publish. `a-publish-runs-no-build-tool@7a55a947d341` (accepted 2026-12-16) rules that a publish of components with no outputs opens no build profile. timber's bolt `a-publish-runs-no-build-tool` builds it (commit `c311a317`, "a repository with no outputs publishes with no moon"). That bolt is not yet on timber's main, and no release carries it. The planned timber-action bolt `timbers-action-offers-the-timber-that-publishes-without-moon` releases the action with it.

Rules this relies on: `code.6` (every commit is a Conventional Commit, held by the commit-msg hook crew's shell installs); `code.1` (devenv declares convco for that hook); `code.12` (crew names no fleet: the workflow names only GitHub's variables); `tests.2`, `tests.10` (the end-to-end test's opening comment and its `# Reads:` lines); `docs.7` (this change edits no page of `docs/architecture/` and no record). The change touches `tests.md`'s area (`tests/`, `devenv.nix`) and `docs.md`'s (`README.md`, `openspec/`). `.github/` belongs to no page.

## Goals / Non-Goals

**Goals:** crew's workflow is weir's and boom's: one job, `publish`, of one step, `boomdrivedev/timber-action@v1`, with no Nix and no setup in any job; `t-release` holds that shape and names each way a copy breaks it.

**Non-Goals:** the job that applies the installation `crew.github` (`.config/timber.toml`), which timber's setup writes and crew's tree does not hold yet; a change to timber's policy, `cliff.toml` or `.versionrc`; the family's other repositories' conventional jobs; the timber or timber-action release that the job depends on.

## Decisions

### 1. The publish job is the action's one step

`release.yml` keeps its name, so the signer `main`, `https://github.com/boomdrivedev/crew/.github/workflows/release.yml@refs/heads/main`, is unchanged. It runs on each push to `main` with no filter, and its top level grants `contents: read`. Its one job, `publish`, keeps `runs-on: ubuntu-latest`, the grants `contents: write` (timber pushes the tag), `id-token: write` (the store and the signature) and `packages: write` (the registry), and the concurrency group `timber-publish` with `cancel-in-progress: false`. Its one step is:

```yaml
      - uses: boomdrivedev/timber-action@v1
        with:
          registry: ${{ vars.TIMBER_REGISTRY }}
          drive: ${{ vars.TIMBER_DRIVE }}
```

The step gives no `signer`, since the action's default `main` is crew's signer. It gives no `registry-username`, `registry-password` or `token`, since the defaults are the job's own `github.actor` and `github.token`, as crew's login wrote them by hand. The action takes `v1`, the major tag that its releases move, as weir and boom take it.

Paths not taken:
- **The action pinned by its full commit hash.** The family's workflows take `v1`. A pin by hash is for a stuck release's fix build alone (`a-tools-workflows-run-its-release-or-a-stuck-releases-fix-build`, proposed).
- **Keeping crew's timber from `flake.lock`.** That is a Nix install in a job that builds no Nix package, and a step that runs the tool outside its action.

### 2. The conventional job goes

The `conventional` job goes, and crew keeps no CI check of commit messages. The commit-msg hook that entering crew's shell installs into the hooks every worktree shares refuses a message that is not a Conventional Commit, where the commit is made (`code.6`). sluice and Flume make every landing and merge commit as `chore(land)` or `chore(merge)`, and `cliff.toml` sets `filter_unconventional`, so a commit that skipped the hook is left out of a version's notes and changes no version. Weir and boom, the latest of the family to publish through the action, have the same.

Paths not taken:
- **Keep the job with Nix.** It breaks `nix-is-installed-on-a-github-hosted-runner-only-to-build-nix-packages`, which the brief cites.
- **Install convco's release in the job, checked by its digest.** It names convco's version in a second file beside devenv's nixpkgs, which `tools-at-their-pinned-versions` asks a check to hold equal. It is also a hand-written install in a workflow, which the family's actions exist to remove.
- **A gate task over the commits a submission brings.** sluice runs only the `check-static` tasks that a change's files affect, and a commit's message is no file. A task that reads every commit would run on every submission, or on none.

### 3. No Nix and no setup in any job

No job installs Nix, uses the family's cache, enters devenv, or installs proto or moon. A publish of crew, whose component declares no outputs, runs no build tool (`a-publish-runs-no-build-tool`), and the action installs no setup for a push (`timbers-action-installs-the-installations-setup-from-its-own-pins`, point 7). `.prototools` stays the hosts' pin of moon, read by crew's shell and by sluice's gate.

### 4. t-release holds the shape line by line

`tests/t-release.sh` already reads the workflow by awk, since no tool that crew's shell pins reads YAML. Each check of the workflow is a function that prints one line for each break and nothing where the workflow holds. The case runs it on the tree's workflow, which must print nothing. It then runs it on copies, each with one break, and asserts the line that names the break. `gated` already works this way. `onestep`, `registry` and `setups` join it, and `moonless` and the conventional, login and printed-answer cases go. A step form that the check does not read, such as a flow mapping, can hide a step. That is weir's trade-off too, and a reviewer reads the workflow.

### 5. The prose follows

README's paragraph on how timber versions crew says that the workflow's one job is the action's one step, and that the commit-msg hook holds commits to Conventional Commits. `devenv.nix`'s comment on the hook's script says that git-cliff leaves merges out, and no longer names CI's check. `code.6`'s and `code.10`'s details in `docs/architecture/core.md` still name CI's `conventional` job. They are the design agent's to amend after the landing (`docs.7`). This change departs from no rule's text.

## Risks / Trade-offs

- [timber-action@v1 installs timber 0.18.0, whose publish opens the moon build profile and fails on a runner with no moon] → The bolt lands after timber-action's release that names a timber with `a-publish-runs-no-build-tool`. A publish that fails names no version and loses no landing, since the next publish names a version from every commit since the newest tag.
- [A release of the action changes what crew's job runs with no commit of crew's] → Within `v1`, a release keeps each caller's inputs. A release that breaks them moves the major, which `v1` never names.
- [A commit made with the hook skipped reaches main unchecked] → git-cliff leaves it out of the notes and out of the version's bump. Its subject stays in the log.
- [The check reads lines, not YAML] → Decision 4. The negative copies hold the forms that the family's workflows use.

## Migration Plan

The landing's own push to `main` runs the new workflow. Land it once timber-action's `v1` names a timber release that carries `a-publish-runs-no-build-tool`: `action/release.json` at `v1` names that timber. That is the landing's order on the user's word, not a step of the change. To roll back, revert the landing's commit. The old workflow then runs on the next push.

## After deploy

None. The workflow takes effect with the landing's own push to `main`, through the variables `TIMBER_REGISTRY` and `TIMBER_DRIVE` and the grants that the job holds today. No host, secret or setting changes, and timber's publish of that push is the workflow's own run.

## Task notes

**1.1** `.github/workflows/release.yml`: the whole file. A head comment says what the workflow does and why, citing its claims by name as boom's does: `mains-ci-job-runs-timber-follow-after-its-publish`, `timber-action-publishes-and-follows-a-push-of-the-default-branch`, `publish-refuses-a-revision-that-has-not-landed`, `a-versions-tag-names-the-commit-that-main-landed`, `a-tool-runs-in-a-workflow-only-as-one-step-of-its-own-action`, `nix-is-installed-on-a-github-hosted-runner-only-to-build-nix-packages` and `a-publish-runs-no-build-tool`. The comment says that commits are checked by the commit-msg hook (`code.6`). A comment above `publish` says its grants, its group, and that it is the only job granted the identity token (`timber-signs-in-a-ci-job-by-its-workflow-identity`, `a-ci-job-reaches-its-drives-timber-store-by-its-forge-identity`, `the-registry-store-on-githubs-registry-asks-to-pull-and-push`). The body is Decision 1's, with no `conventional` job. `tests/t-release.sh`, in one edit with the workflow:
- The opening comment says what the test now proves (`tests.2`). The `# Reads:` lines stay as they are, since the test reads the same files. If they change, run `tests/moon-tasks` and commit `tests/moon.yml` (`tests.10`).
- `jobs` gives `publish ` alone. The words check, `git tag` and the rest, stays.
- The conventional section, the printed-answer section (`failed`), the login section (`login`, `logged`) and `moonless` with its copies go.
- The publish job's checks, its comments left out: it has `uses: boomdrivedev/timber-action@v1`, `id-token: write`, `contents: write` and `cancel-in-progress: false`, and no other job and not the workflow's head names `id-token`.
- `registry <workflow>` prints a line for each break: the job's step gives an input other than `registry: ${{ vars.TIMBER_REGISTRY }}` and `drive: ${{ vars.TIMBER_DRIVE }}`, or lacks one of them; a line names `DOCKER_CONFIG` or writes a `config.json`. `packages: write` is the job's alone, as today.
- `gated`'s copies anchor on `      - uses: boomdrivedev/timber-action@v1` in place of `      - run: proto install moon`. The trailer copy inserts its `run:` step before the action's step. The step copy puts `      - if: steps.landed.outputs.tested != ''` on the action's step, its `uses:` moved under it at eight spaces. The job and paths copies stay.

**1.2** `tests/t-release.sh`: `onestep <workflow>` reads the publish job, its comments left out. It prints a line for each break: the job holds other than one step, a step being a line that opens with `      - `; that step is not `uses: boomdrivedev/timber-action@v1`; a line of the job holds `run:`; a line of the workflow runs `timber publish`, `timber follow` or another `timber` command. The case asserts that it prints nothing for the tree's workflow. It then asserts the named line for three copies: one with `      - run: echo published` added at the job's end, one with `      - uses: actions/checkout@v5` added before the action's step, and one with the action at `@main`.

**1.3** `tests/t-release.sh`: `setups <workflow>` reads the whole workflow, its comments left out. It prints a line naming each line that names `install-nix-action`, `cachix`, `devenv`, `setup-toolchain`, or the words `nix`, `proto` or `moon`, matched as whole words so that `timber-action` and `TIMBER_` do not match. The case asserts that it prints nothing for the tree's workflow. It then asserts a line for three copies, each with one step added at the job's end: `      - uses: cachix/install-nix-action@v31`, `      - uses: moonrepo/setup-toolchain@966619d7b96f9e64b8b672ae3e1f70dc3aeb6dfc` and `      - run: proto install moon`.

**2.1** `README.md`, the paragraph that opens "timber's publish versions crew". Its sentence on the workflow's two jobs says instead that the workflow's one job, `publish`, is one step of `boomdrivedev/timber-action@v1`, with no Nix and no setup. The action runs `timber publish` on the pushed commit, which refuses a head that sluice has not landed, and then `timber follow` for each version that the publish named. The rest of the sentence stays. One sentence adds that the commit-msg hook in crew's shell holds each commit to Conventional Commits, and that git-cliff leaves any other out of the notes. `devenv.nix`, the comment above `conventional`: "git-cliff leaves merges out too (code.10)", with no CI's check. No check of crew's reads Markdown (the family's principle 16). The task's check enters the shell from the edited `devenv.nix`.

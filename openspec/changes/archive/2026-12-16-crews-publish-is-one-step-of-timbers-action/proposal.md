# crew's publish is one step of timber's action

## Why

crew's `.github/workflows/release.yml` breaks two accepted claims. Its `publish` job installs Nix to run timber, installs proto and moon by `moonrepo/setup-toolchain`, writes timber's settings and a Docker login, and runs `timber publish` and `timber follow` in shell. Each of these is a step outside timber's own action (`a-tool-runs-in-a-workflow-only-as-one-step-of-its-own-action@12e7e66d6bbd`). Its `conventional` job installs Nix to run convco, though it builds no Nix package (`nix-is-installed-on-a-github-hosted-runner-only-to-build-nix-packages@0d6f717edaec`). The person, 2026-12-15: "We said we want an actual GitHub action and we don't want fucking Nix installs like this." Weir, boom, flume and headwater already publish by one step of `boomdrivedev/timber-action@v1`.

## What Changes

- `release.yml` holds one job, `publish`. Its one step is `boomdrivedev/timber-action@v1`, with `registry` and `drive` from the variables `TIMBER_REGISTRY` and `TIMBER_DRIVE`, as weir's and boom's are. The action installs timber, checks out the repository, logs in to the registry with the job's own token, writes timber's settings, publishes the pushed head and follows each version that the publish named (`timber-action-publishes-and-follows-a-push-of-the-default-branch`).
- The job keeps its grants (`contents`, `id-token` and `packages: write`), its concurrency group with nothing cancelled, its trigger on each push to `main`, and the signer `main`. It holds no `run:` step, no other `uses:` step and no condition.
- **BREAKING** (CI only): the `conventional` job goes. Each commit stays checked where it is made, by the commit-msg hook that crew's shell installs (`code.6`). git-cliff's `filter_unconventional` leaves any other commit out of a version's notes, as weir and boom have it.
- The job writes no Docker login and no timber settings of its own, installs no Nix, no proto and no moon, and reads no `published.json`: the action prints timber's answer and fails its step with timber's words.
- `crew-versioning` drops the requirements of the moon, the login, the printed answer and the conventional check. It holds the one-step job and a workflow with no Nix and no setup step, and `tests/t-release.sh` holds each.
- README's paragraph on how timber versions crew, and the comment in `devenv.nix` that names CI's check, say the same.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-versioning`: main's publish job is one step of `boomdrivedev/timber-action@v1`, with no Nix, no proto and no moon. The workflow holds that job alone, with no conventional job. The job's login, its settings and its printed answer are the action's.

## Impact

- `.github/workflows/release.yml`: one job of one step.
- `tests/t-release.sh`: the workflow's cases. `tests/moon.yml` changes only where the test's `# Reads:` lines change.
- `README.md`: how timber versions crew. `devenv.nix`: one comment.
- crew's publish runs the timber release that the action's version names, in place of the timber that crew's `flake.lock` pins through Boomdrive (`a-tools-workflows-run-its-release-or-a-stuck-releases-fix-build`). Until the action names a timber whose publish of a component with no outputs runs no moon (`a-publish-runs-no-build-tool@7a55a947d341`), crew's publish fails at timber's build seam and names no version. The next publish names a version from every commit since the newest tag, so no landing is lost. The bolt lands after timber-action's release that names that timber (the planned bolt `timbers-action-offers-the-timber-that-publishes-without-moon`).
- Unchanged: `.config/timber.toml`, `cliff.toml`, `.versionrc`, crew's command, plugin, views and mod (`code.8`), and `docs/architecture/` and `docs/adr/` (`docs.7`).

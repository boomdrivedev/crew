# Verify: crews-publish-is-one-step-of-timbers-action

Verified at b6a432b0 on `change/crews-publish-is-one-step-of-timbers-action`, against `bolt/crew-publishes-in-one-step-of-timbers-action` at 58a82138, on 2026-12-16.

**Outcome: the checks pass, OpenSpec passes, and every requirement is met. The change is archived.**

## The repository's checks

`sluice exec bolt/crew-publishes-in-one-step-of-timbers-action`, run once, with no command after it: "passed: 6 tasks".

| Task | Outcome |
|---|---|
| `nix:format` | passed |
| `nix:lint` | passed |
| `nix:typecheck` | passed: "every case holds" |
| `plugin:format` | passed: "22 files already formatted" |
| `plugin:lint` | passed: "All checks passed!" |
| `plugin:typecheck` | passed: "Success: no issues found" in each of its five runs |

## OpenSpec

- `openspec instructions apply --change crews-publish-is-one-step-of-timbers-action --json`: `state` is `all_done`, with 4 of 4 tasks done and none left.
- `openspec validate crews-publish-is-one-step-of-timbers-action --strict`: "Change 'crews-publish-is-one-step-of-timbers-action' is valid".
- Each MODIFIED and REMOVED requirement names a requirement of `openspec/specs/crew-versioning/spec.md` by its exact header.

## The tasks' own checks

Every scenario of the delta is a reading by `tests/t-release.sh`, so the test the tasks name is the scenarios' proof.

- `tests/suite t-release` (tasks 1.1 to 1.3): "1 passed (0 replayed), 0 failed".
- `devenv shell -- release-preview` (task 2.1): exits 0.

## Requirements against the work

Each requirement was read against the diff from the bolt and against `tests/t-release.sh`.

### crew-versioning

- **crew's CI makes no version, tag or release of its own** (modified): `release.yml` holds the job `publish` and no other, and no line runs `git tag`, `git push`, `git commit`, `gh release`, `set-version.sh` or `release.sh`. `t-release` reads the jobs under `jobs:` and each word. Met.
- **Main's publish job publishes and follows each landing** (modified): the job's one step uses `boomdrivedev/timber-action@v1`, and the job holds `contents: write`, `id-token: write` and the group `timber-publish` with `cancel-in-progress: false`. The workflow's own `permissions` grant only `contents: read`, so no other job and not the workflow holds `id-token`. The trigger is `push` to `[main]` with no filter, and no line of the job reads `Sluice-Tested` or holds `if:`. `gated` names each break in the copies with a trailer read, a step's `if:`, a job's `if:` and a `paths` filter. Met.
- **Main's publish job reaches the registry by its own token** (modified): the job alone holds `packages: write`. Its step's `with:` gives `registry: ${{ vars.TIMBER_REGISTRY }}` and `drive: ${{ vars.TIMBER_DRIVE }}` and nothing else, and no line names `DOCKER_CONFIG` or `config.json`. `registry` names each break in the copies with `registry-password`, with no `drive` and with `DOCKER_CONFIG`. Met.
- **Main's publish job is one step of timber's action** (added): `onestep` finds one step in the job, its comments left out, and that step is `uses: boomdrivedev/timber-action@v1`. No line runs `timber`. It names each break in the copies with a `run:` step added, a second `uses:` step (`actions/checkout@v5`), the action at `@main` and a line that runs `timber follow`. Met.
- **crew's workflow installs no Nix and no setup** (added): `setups` finds no line, comments left out, that names `install-nix-action`, `cachix`, `devenv`, `setup-toolchain`, or `nix`, `proto` or `moon` as a whole word. It names each break in the copies with `cachix/install-nix-action`, `moonrepo/setup-toolchain` and `proto install moon`. `.config/timber.toml` gives the component `crew` no outputs, which `t-release` also reads. Met.
- **The conventional check covers the commits each push brings** (removed): the workflow holds no `conventional` job, and `t-release` no longer reads one. The commit-msg hook in `devenv.nix` still runs convco under `.versionrc`, and its comment now names git-cliff alone. Met.
- **Main's publish job prints timber's answer when its publish fails** (removed): no line of the workflow reads `published.json`, and `t-release` has no case for it. Met.
- **Main's publish job runs moon at the tree's pin** (removed): no line names `setup-toolchain`, `proto` or `moon`, and `t-release` holds the absence. Met.

### The prose

README's paragraph on how timber versions crew says that the workflow's one job, `publish`, is one step of `boomdrivedev/timber-action@v1` with no Nix and no setup, that the action runs `timber publish` and then `timber follow` for each version the publish named, and that the commit-msg hook holds each commit to Conventional Commits, git-cliff leaving any other out of the notes. `tests/moon.yml` is unchanged, and `tests/suite` ran, so the test's `# Reads:` lines are in step with its task.

## Left for the design agent

`docs/architecture/core.md`, the details of `code.6`, still says "CI's `conventional` job checks the commits since the last release (`code.10`)". The proposal leaves `docs/architecture/` unchanged, and `docs.7` gives that page to the design agent alone, after the landing. So this is not found work for the apply stage. Once the bolt lands, that clause no longer holds.

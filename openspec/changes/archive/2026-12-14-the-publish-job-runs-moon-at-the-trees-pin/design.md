# Design

## Context

**What happened.** crew's release run 49422632413, for 2cd51b13, logged in to `ghcr.io` and ran `timber publish`. timber answered the component `crew` unreadable: source build, profile moon, what `moon --version`, said `No such file or directory (os error 2)`. The job exited 3.

**What timber's build seam runs.** This was read at the timber crew runs. `nix run --inputs-from . boomdrive#timber` is Boomdrive's `packages.timber` at crew's `flake.lock` pin of Boomdrive v0.55.12 (d37cabbf), whose timber input is v0.16.0 (794b6b38). Its build profile, `crates/timber/src/profiles/build/moon/`, is the same as on timber's main at fe637b85.

- `profiles/build/mod.rs`: `bind` gives moon, the one build profile, for every repository.
- `profiles/build/moon/mod.rs`, `Moon::new`: moon is run as `moon`, found on `PATH`.
- `Moon::open` is the start of every operation. It reads the repository's common git directory and then runs `moon --version` in the repository. A moon that cannot run answers every operation unreadable (`absent-refused-and-unreadable-are-three-answers`). That is the answer the job got.
- `Build::ensure` runs `moon exec <tasks> --on-failure continue` in a checkout of the revision, and `moon task <target> --json` for each task, but only for the outputs that are handed a task. crew's one component has no outputs (`.config/timber.toml`), so for crew timber runs `moon --version` and git, and no task.
- timber runs moon with no `MOON_*` variable of its own environment, and with the repository or its checkout as the working directory. Each holds crew's `.prototools`.

So the job needs a moon on `PATH` that runs in crew's checkout. It needs no Python and no uv, which only crew's tasks run. Where a later component of crew is given an output with a task, the job will need that task's toolchain too.

**How the family gets moon.** Boomdrive's `.github/workflows/publish.yml` at main 1ad55134 is the family's one publish job that timber reads through moon. Its job `publish` runs `moonrepo/setup-toolchain@966619d7b96f9e64b8b672ae3e1f70dc3aeb6dfc # v0.6.5`, then `proto install moon`, and then the publish. Its spec requirement is *The publish job runs moon at the tree's pin* (`releases` spec), on `tools-at-their-pinned-versions`. That job's publish passed in run 49416933791. sluice, Flume, weir, boom and timber have no publish job on main.

**What the action does.** This was read from `moonrepo/setup-toolchain` v0.6.5 (`action.yml` at 966619d7, and `index.ts` and `helpers.ts` on its default branch):

- It adds `~/.proto/bin` and then `~/.proto/shims` to `PATH`. Each `addPath` prepends, so the shims come first.
- It installs proto with proto's install script. proto's version comes from the `proto-version` input or the moon toolchain file, and otherwise is the latest.
- Where the repository has `.moon/`, and `auto-install` is false, it installs a moon of its own into `~/.proto/bin`. Its version is the `moon-version` input, or else the latest. In Boomdrive's run that moon was 2.6.10.
- It restores `~/.proto/plugins`, `~/.proto/tools` and `~/.proto/id` from the Actions cache, keyed on `.prototools` and `.moon/toolchains.*`. It does not cache `~/.proto/shims`. The post step saves that cache.
- `auto-install: true` runs `proto install`, which installs every tool of `.prototools`.

**What `proto install moon` leaves.** This was read on mac-studio with proto 0.63.1, in a scratch `PROTO_HOME` with crew's `.prototools` and a stand-in `~/.proto/bin/moon` that answers 2.6.10. A fresh `proto install moon` installs moon 2.6.1, writes `shims/moon`, and `moon --version` answers 2.6.1. With the shims folder removed and the tools kept, as the cache restores them, `proto install moon` says 2.6.1 "has already been installed" and still writes `shims/moon`. `moon --version` then answers 2.6.1, though `bin/moon` is still the stand-in. So moon runs at the pin through the shim, whatever moon the action installed into `bin/`.

## Goals / Non-Goals

**Goals:**
- timber's publish in the job finds moon, at the version `.prototools` pins.
- The job gets moon the way Boomdrive's publish job does, so the family has one design for it.
- `t-release` fails on a job that runs the publish without moon.

**Non-Goals:**
- Python, uv or any other tool of `.prototools`, which nothing of the publish runs.
- Anything else in the job: its permissions, the `Sluice-Tested` check, the registry's login, timber's bindings, and the publish and follow lines.
- How timber is run (`nix run`), and its pin.

## Decisions

### 1. proto from `moonrepo/setup-toolchain`, and then `proto install moon`

```yaml
- if: steps.landed.outputs.tested != ''
  uses: moonrepo/setup-toolchain@966619d7b96f9e64b8b672ae3e1f70dc3aeb6dfc # v0.6.5
- if: steps.landed.outputs.tested != ''
  run: proto install moon
```

The steps come after the step `landed` and before the registry's login, as in Boomdrive's job. They run only where the head is a landing. crew's shell installs its application tools the same way: `devenv.nix` runs proto on `.prototools` (`code.1`). The action is taken with its defaults, as Boomdrive takes it.

Not taken:
- moon from nixpkgs, through `nix shell`, beside timber. That is not the moon `.prototools` pins, and there would be two pins of one tool that no check compares (`tools-at-their-pinned-versions`, `code.1`).
- `devenv shell -- timber …`, as timber's and sluice's CI run their checks. It needs devenv installed in the job, and it enters crew's whole shell, Python and uv among it, for a step that runs only moon.
- `auto-install: true`. It installs Python and uv too, which nothing of the publish runs.
- The action's `moon-version` input. That names a second pin of moon, in the workflow.

### 2. The action pinned by commit

crew's workflow takes `actions/checkout` and `cachix/install-nix-action` by tag. This action is pinned by its commit, with its tag as a comment, as Boomdrive's job pins it. It is a third party's, and it runs in the one job that holds the ID token, `contents: write` and `packages: write`. A tag can be moved, and a commit cannot.

Not taken:
- `moonrepo/setup-toolchain@v0`, as the action's README has it. Its code could change under the job with no change to crew's tree.

### 3. The workflow names no version of moon

Only `.prototools` pins moon. No line of the workflow, its comments among them, names a version of moon. The test holds this, as Boomdrive's does.

### Departures

None.

## Risks / Trade-offs

- **The action installs a second moon.** It is the latest moon, in `~/.proto/bin`. The shims come before it on `PATH`, and `proto install moon` writes the shim even where the cache restored the tool. So timber runs the pinned moon. A later action that changed that order would run the latest moon. The commit pin keeps the order until crew takes a new commit.
- **The installers come from moonrepo's default branch.** The action fetches proto's and moon's install scripts from `moonrepo/moon`'s default branch, and passes them the job's token by default. The checkout already keeps that token in `.git/config` for timber's push of the tag, so any step can read it. Boomdrive's job takes the same risk.
- **A later output with a task.** Where crew's component is given an output that a moon task makes, the job must install that task's toolchain too. The comment names this.

## After deploy

None. The job runs on GitHub at the next landing on main. What this change can prove is the workflow's text, which `t-release` reads. What the steps install was read in Boomdrive's run 49416933791 and on mac-studio, as the Context says.

## Task notes

**1.1** `.github/workflows/release.yml`, job `publish`: the two steps of Decision 1, after the step `landed` and before the login; a comment above them that says why, with the claim and the pin by commit; and the job's comment, which says that timber's build seam reads crew's build through moon.

**1.2** `tests/t-release.sh`, after the registry's case: `.prototools` pins moon; `moonless <workflow>` gives a line for each break: no `uses: moonrepo/setup-toolchain@<40 hex digits>`, no `run: proto install moon`, the install before the action, either step after `timber publish "$GITHUB_SHA"`, or a line of the workflow that names a version of moon. It gives nothing for the workflow, and a line for each of four copies made in the test's scratch folder: without the two steps, with `proto install moon` after the publish, with `proto install moon 2.6.1`, and with the action taken by tag. The opening comment names the case. The case fails on the job as it stood before this change.

**1.3** The crew-versioning spec, with this change's delta applied by its archive.

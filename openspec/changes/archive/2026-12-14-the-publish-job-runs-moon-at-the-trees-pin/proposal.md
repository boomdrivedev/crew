# The publish job runs moon at the tree's pin

## Why

crew's release job still publishes nothing. Its run for 2cd51b13 (#78, Sluice-Tested 98f7f993, run 49422632413) logged in to `ghcr.io` and ran `timber publish`. timber answered "ok" for the policy and the root, but the component `crew` came back unreadable, and the job exited 3:

```
"answer": "unreadable", "source": { "seam": "build", "profile": "moon" }, "what": "moon --version", "said": "No such file or directory (os error 2)"
```

timber's build seam has one profile, moon. Every operation of it starts by running `moon --version` in the repository. The job has only Nix and runs timber through `nix run --inputs-from . boomdrive#timber`, so no moon is on its `PATH`. crew's newest release is still v0.77.2. Since then, main has taken fda7bb6d (a bolt waiting on a batch holds its submission) and 2cd51b13 (an amendment never drops a live place), and deneb needs both.

## What Changes

- The job `publish` installs proto with `moonrepo/setup-toolchain`, pinned by commit, and then runs `proto install moon`, which installs the moon that `.prototools` pins. Both steps come before `timber publish` and run only where the head is a landing. This is the way Boomdrive's publish job gets moon.
- No line of the workflow names a version of moon. The pin stays in `.prototools` alone (`tools-at-their-pinned-versions`).
- The job's comment says why it installs moon.
- `tests/t-release.sh` holds the two steps and their order, and fails on a copy of the workflow without them, with moon after the publish, with a version of moon named, or with the action taken by tag.
- Unchanged: the job's permissions, signer, concurrency, the `Sluice-Tested` check, the registry's login, timber's bindings, and the publish and follow lines.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-versioning`: main's publish job installs the moon that `.prototools` pins before `timber publish`.

## Impact

- `.github/workflows/release.yml`: two steps in the job `publish`, and its comment.
- `tests/t-release.sh`: the moon case and the opening comment. It reads `.prototools`, which every test's task already takes, so its `# Reads:` lines and `tests/moon.yml` are unchanged (`tests.10`).
- Unchanged: `.prototools`, `.config/timber.toml`, `flake.lock`, `docs/architecture/` (`docs.7`), `board.agent_views` and crew's mod (`code.8`), since nothing crew models changes.

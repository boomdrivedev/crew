# The release job asks timber whether the head landed

## Why

A landing beside the queue publishes nothing. sluice landed crew's #81 (e259d0da) beside the queue. Its `Sluice-Result` reads "passed (0 run, 0 replayed) beside the queue: no required check reads its changes; covered by the result at 84b0e848", and it carries no `Sluice-Tested` trailer, as sluice's rule says (`a-landing-beside-names-its-own-verdict-passed-with-nothing-run`). The job `publish` read that trailer to learn whether sluice landed the head, so run 49439048057 skipped the publish: "e259d0da... has no Sluice-Tested trailer: no landing of sluice's, so nothing is published".

boomdrive-design ruled on 2026-12-15 that timber alone judges whether a head landed (`publish-refuses-a-revision-that-has-not-landed`). A job that reads a trailer for it is a second owner of timber's question, and it reads the wrong fact: `Sluice-Tested` names a tested tree, not a landing. Neither sluice nor any job adds a trailer, and no job parses "covered by".

## What Changes

- The job `publish` loses the step `landed`, which read the head's `Sluice-Tested` trailer, and every condition on its output. It runs `timber publish` on each push to main.
- Where the head did not land, timber refuses it, and the job ends with timber's words and exit code, as it already prints them (`absent-refused-and-unreadable-are-three-answers`).
- The workflow's comments say that timber judges the landing, and name no trailer as a landing.
- `tests/t-release.sh` holds the new rule: the workflow runs on each push to main, no step of the job reads `Sluice-Tested`, and neither the job nor a step holds a condition. It fails on copies that break each of these.
- README's section on versioning says the same.
- Unchanged: the job's permissions, signer, concurrency, moon, the registry's login, timber's bindings, and the publish and follow lines.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-versioning`: main's publish job runs `timber publish` on each push to main and leaves the landing to timber.

## Impact

- `.github/workflows/release.yml`: the job `publish`'s steps and its comment, and the workflow's opening comment.
- `tests/t-release.sh`: the publish case, a new case and its broken copies, and the opening comment. Its `# Reads:` lines are unchanged, so `tests/moon.yml` is too (`tests.10`).
- `README.md`: the versioning section.
- Unchanged: `.config/timber.toml`, `flake.lock`, `docs/architecture/` (no rule names the trailer), `board.agent_views` and crew's mod (`code.8`), since nothing crew models changes.
- Boomdrive's publish job has the same rule and takes the same fix in its own place.

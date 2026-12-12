# Tasks

## 1. crew's policy holds crew's channels

- [ ] 1.1 crew's `.config/timber.toml` declares the installation `github` of the component `crew`, following `stable` and applied by the repository's CI, with the target `github_release`, the credential `crew-releases` and no assets, the one installation whose target is a GitHub release, and `tests/contract/test_release_policy.py` holds it (design, Decision 2; Task notes 1.1): verify `devenv shell -- moon run tests:test-files -- tests/contract/test_release_policy.py -k github` passes.
- [ ] 1.2 The release policy's check names each signer that may claim a promotion and is no GitHub workflow's identity or member's passkey, and a stable that moves on each publish or is bound to another channel than beta, and crew's policy has none (design, Decision 3; Task notes 1.2): verify `devenv shell -- moon run tests:test-files -- tests/contract/test_release_policy.py -k stable` passes.
- [ ] 1.3 The release policy's check names each installation of crew that follows beta or comes after another, and crew's policy has none and no finding at all (design, Decision 1; Task notes 1.3): verify `devenv shell -- moon run tests:test-files -- tests/contract/test_release_policy.py -k "machines or no_finding"` passes.
- [ ] 1.4 The contract tier's moon task takes `/.config/timber.toml` as an input, written by `tests/moon-tasks` into `tests/moon.yml` (design, Decision 4; Task notes 1.4): verify `devenv shell -- tests/moon-tasks --check` exits 0.

## 2. The setup skill pins crew at crew's stable

- [ ] 2.1 The setup skill's step 4 and its description call the release a Mac starts from crew's stable, GitHub's latest release of crew, which moves only on the person's approval (design, Decision 5; Task notes 2.1): verify `devenv shell -- moon run nix:test` prints `nix: test: every case holds`.
- [ ] 2.2 The skill's "Take a new release of crew" takes only the tag of GitHub's latest release, changes nothing where the crew input already names it, and never takes main, a branch or another tag (design, Decision 5; Task notes 2.2): verify `devenv shell -- moon run nix:test` prints `nix: test: every case holds`.

## 3. README says which crew each host takes

- [ ] 3.1 README's The flake ends with a paragraph saying the person's machines take crew's beta through their own repository, another person's Mac takes crew's stable through GitHub's latest release, and no host key may move stable (design, Decisions 1 to 3; Task notes 3.1): verify `tests/suite t-docs` ends with "0 failed".

## Workflow follow-up

- The verify stage proves the change once, after every task is done, with `sluice exec bolt/crew-is-released-by-timbers-publish`. No task runs a suite or a whole tier.

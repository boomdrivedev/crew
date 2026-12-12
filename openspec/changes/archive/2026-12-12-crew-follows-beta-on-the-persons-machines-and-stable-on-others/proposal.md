# Proposal

## Why

The person accepted `the-persons-machines-take-beta-and-other-peoples-take-stable@cabd789af1b9`, which binds crew. The person's machines take crew's beta, deneb first and the person's NixOS box once deneb reports that it runs the version. Another person's machine takes crew's stable, and stable moves only on the person's approval.

Today crew has no channel. CI releases each push to main that git-cliff finds a version in, and publishes it as GitHub's latest release. The setup skill pins another person's Mac at GitHub's latest release, so that Mac takes each release of crew with no approval. Every agent on a host runs as the person's user (`every-agent-on-a-host-runs-as-its-persons-user`), so a stable that a host's key could move is one any agent could move.

## What Changes

- **crew's GitHub release follows crew's stable.** crew's timber policy, `.config/timber.toml`, declares the installation `github` of the component `crew`. It follows `stable`, the repository's CI applies it, and its target is the GitHub release. So GitHub's latest release of crew is a version that crew's stable held.
- **No host key moves crew's stable.** Every signer that crew's policy lets claim a promotion is a GitHub workflow's identity or a member's passkey, and never a host's SSH key. crew's stable stays timber's given: bound to beta, and moved by a promotion alone.
- **crew names none of the person's machines.** crew's policy declares no installation that follows beta or comes `after` another. The person's machines, and the order deneb and then the box, are installations of the repository that keeps those machines, which pins crew from crew's beta (code.12).
- **Another person's Mac takes crew's stable.** crew's setup skill starts a Mac's flake at GitHub's latest release of crew, and takes a later release only from GitHub's latest, never from main, a branch or a newer tag.
- A contract test holds crew's policy to the first three, and the contract tier's task takes the policy as an input.
- README says which of crew's channels each host takes.

## Capabilities

### New Capabilities

- `crew-channels`: what crew's timber policy holds of crew's channels and installations: crew's GitHub release follows stable, no host key moves stable, and the policy names none of the person's machines.

### Modified Capabilities

- `host-setup`: the setup skill starts a Mac at crew's stable, GitHub's latest release, and takes a later release only from it.

## Impact

- Files: `.config/timber.toml` (written, or added to where the bolt already holds it), `tests/contract/test_release_policy.py` (new), `tests/moon-tasks` and `tests/moon.yml`, `plugin/skills/setting-up-crew/SKILL.md`, `README.md`.
- Beside this change in the bolt, `crew-is-versioned-by-timbers-publish` gives crew's versions through timber's publish: the component `crew` with its signers and acceptance, and no release of CI's own (`no-file-of-a-tree-carries-a-version@05cb6ae7f0ac`). This change writes only the installation and its own test. Where both write `.config/timber.toml`, the file holds the tables of both, and crew's GitHub release follows stable (design, Decision 2).
- Other repositories: the repository that keeps the person's machines pins crew from crew's beta through headwater. It declares deneb, then the box `after = ["deneb"]`, and srv as `manual` with the person as approver. That is its own change.
- Not built here, and owed before crew's stable can move: crew's policy names the person as stable's one approver by their passkey under the trust domain the policy pins (`a-yes-that-moves-a-channel-is-the-members-signed-ask@7023970a0092`). Until then, crew's policy names no signer that may make a person's move of stable, so stable does not move, and another person's Mac stays on the release it has.
- Rules: departs from `plan.19`'s "crew's plugin reaches every host released, pinned … from crew's release tags and moved only by a bump the user asks for" for the person's machines (design, Decision 1). The design agent amends the page (`docs.7`).

# crew-channels Specification

## Purpose
What crew's timber policy, `.config/timber.toml`, holds of crew's channels and installations, so that the person's machines take crew's beta and another person's machine takes crew's stable, which only the person's approval moves (Boom: `the-persons-machines-take-beta-and-other-peoples-take-stable`).

## Requirements

### Requirement: crew's GitHub release follows crew's stable
crew's policy SHALL declare the installation `github` of the component `crew`. It SHALL follow `stable`, name `runs = { ci = "github-actions" }`, and give the target `github_release` with the credential `crew-releases` and no assets. No other installation of crew SHALL name the target `github_release`. So GitHub's latest release of crew is a version that crew's stable held.

#### Scenario: crew's policy
- **WHEN** crew's `.config/timber.toml` is read as TOML
- **THEN** `installations.crew.github` gives `channel` `stable`, `runs` `{ ci = "github-actions" }` and `target.github_release` `{ credential = "crew-releases", assets = [] }`, and no other installation gives a target `github_release`

#### Scenario: A second GitHub release, of beta
- **WHEN** a copy of crew's policy also declares `installations.crew.preview`, following `beta`, with a target `github_release`
- **THEN** the release policy's check fails, naming `preview`

#### Scenario: The GitHub release follows beta
- **WHEN** a copy of crew's policy gives `installations.crew.github` the `channel` `beta`
- **THEN** the release policy's check fails, naming `github` and `stable`

### Requirement: No host key moves crew's stable
Each signer crew's policy lists whose `kinds` hold `promotion` SHALL be named by `workflow` or `passkey`, and never by `ssh`, since every agent on a host signs with the host's key. crew's stable SHALL stay timber's given: neither `[channels.stable]` nor `[channels.crew.stable]` SHALL give `on_each_publish`, or a `bound_to` other than `beta`. So stable moves by a promotion alone, which no agent can sign.

#### Scenario: crew's policy
- **WHEN** crew's `.config/timber.toml` is read as TOML
- **THEN** every signer whose `kinds` hold `promotion` gives `workflow` or `passkey`, and no table of stable gives `on_each_publish` or a `bound_to` other than `beta`

#### Scenario: A host key that may promote
- **WHEN** a copy of crew's policy lists `signers.host-a` with `ssh = "ssh-ed25519 AAAA host-a"` and `kinds = ["promotion"]`
- **THEN** the release policy's check fails, naming `host-a`

#### Scenario: A stable that moves on each publish
- **WHEN** a copy of crew's policy gives `channels.crew.stable` `on_each_publish = true`
- **THEN** the release policy's check fails, naming `stable`

#### Scenario: A member's passkey that may promote
- **WHEN** a copy of crew's policy lists `signers.alice` with `passkey = "mbr_7Q2@acme"` and `kinds = ["promotion"]`
- **THEN** the release policy's check finds nothing wrong with `alice`

### Requirement: crew's policy names none of the person's machines
crew's policy SHALL declare no installation of crew that follows `beta` or names `after`. The person's machines take crew's beta through the repository that keeps them, which pins crew from crew's beta and orders its own installations, so crew names no host (code.12).

#### Scenario: crew's policy
- **WHEN** crew's `.config/timber.toml` is read as TOML
- **THEN** no installation of crew gives `channel` `beta` or an `after`

#### Scenario: A host's installation
- **WHEN** a copy of crew's policy declares `installations.crew.host-b` with `channel = "beta"` and `after = ["host-a"]`
- **THEN** the release policy's check fails, naming `host-b`

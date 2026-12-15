## ADDED Requirements

### Requirement: Main's publish job runs moon at the tree's pin
`release.yml`'s job `publish` SHALL install proto, by `moonrepo/setup-toolchain` pinned by commit, and then moon at the version `.prototools` pins, by `proto install moon`, before the step that runs `timber publish`, since timber's build seam reads crew's build through moon (`tools-at-their-pinned-versions`). No line of the workflow SHALL name a version of moon.

#### Scenario: The publish job's moon
- **WHEN** `tests/t-release.sh` reads `.prototools` and the workflow's `publish` job
- **THEN** `.prototools` pins moon, the job runs `moonrepo/setup-toolchain` at a 40-digit commit and after it `proto install moon`, both before `timber publish`, and no line of the workflow names a version of moon

#### Scenario: A publish job without moon
- **WHEN** `tests/t-release.sh` reads a copy of the workflow without the two steps, with `proto install moon` after `timber publish`, with a version of moon named, or with the action taken by tag
- **THEN** the case names each break

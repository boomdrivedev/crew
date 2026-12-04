# Tasks

Each check is a moon task run through `tests/suite`: `nix:format`, `nix:lint`, `nix:typecheck` and `nix:test` are the project `nix`'s, `t-specs` the `tests` project's test that reads `openspec/specs/`. Submit nothing: Flume submits the place once its last stage delivers.

## 1. The host's crit

- [x] 1.1 A crew host's module installs crit from crit's own flake at `v0.23.3`, its nixpkgs Boomdrive's, and `nix:test` holds the profile's crit on both platforms to the version `tests/stubs/crit` says it behaves as (design, Decisions 1 and 2; Task notes 1.1). Verify `tests/suite nix:format nix:lint nix:typecheck nix:test` ends with "0 failed".
- [x] 1.2 The crew-flake spec, with this change's delta applied by its archive, holds to `openspec validate --specs --strict` (Task notes 1.2). Verify `tests/suite t-specs` ends with "0 failed".

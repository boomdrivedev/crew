# Tasks

Each check is a moon task run through `tests/suite`: `nix:format`, `nix:lint`, `nix:typecheck` and `nix:test` are the project `nix`'s. Submit nothing: Flume submits the place once its last stage delivers.

## 1. The host's crit

- [x] 1.1 A crew host's module installs crit from crit's own flake at `v0.23.3`, its nixpkgs Boomdrive's, and `nix:test` holds the profile's crit on both platforms to the version `tests/stubs/crit` says it behaves as (design, Decisions 1 and 2; Task notes 1.1). Verify `tests/suite nix:format nix:lint nix:typecheck nix:test` ends with "0 failed".
- [ ] 1.2 Verify `tests/suite --affected` ends with "0 failed".

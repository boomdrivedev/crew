# Design

## Context

**What crew's reviews are tested against.** `crew-names-no-host` built a card's reading on crit and read crit 0.23.3 on deneb on 2026-12-04: its `Started crit daemon at <url> (session <key>, PID <pid>)` and `approved: true|false` lines, `--range` in a repository of the reading's own, and the `CRIT_*` variables `plan.session_env` drops. `tests/stubs/crit` behaves as that crit, its docstring's first line saying so, and every test of a reading runs on the stub.

**What a crew host installed.** `crews-flake-sets-up-a-crew-host` took crit from `boomdrive.inputs.llm-agents`, the numtide/llm-agents.nix Boomdrive's lock holds at `3c4f3e7c`, which gives crit 0.23.2. Boomdrive pins that commit for Plannotator 0.28.61 and plannotator-tui 0.9.9 (Boomdrive's `flake.nix`, read at v0.42.4 and main on 2026-12-04, both at `3c4f3e7c`), and its set installs no crit: crit is crew's alone in the family. llm-agents moved crit to 0.23.3 at `40fd823a` and to 0.24.0 at `59393c6e`.

**crit's own flake.** crit publishes a flake at each release tag; at `v0.23.3` it gives `packages.<system>.crit`, built with `buildGo126Module` from the tag's own source, whose hash is the one llm-agents' 0.23.3 package fetches. With its `nixpkgs` following Boomdrive's, it evaluates to `crit-0.23.3` on Go 1.26.10 for every system crew's flake gives (read on this branch, 2026-12-04).

**Area pages this change touches:** `flake.md` (`flake.3`), `docs.md` (`docs.6`, `docs.7`). Rules relied on: `roles.5`, under which crew builds no package another tool's flake gives; `flake.3`, under which the new case is part of `nix:test`, evaluated offline and read-only against no store with the inputs crew's devenv shell fetched, which `nix/inputs.nix` reads for any input the lock holds; `tests.4`, whose stub already behaves as the crit installed. No rule page is edited (`docs.7`).

## Goals / Non-Goals

**Goals:**
- A crew host's crit is the version crew's reviews are built and tested against.
- The installed crit and the stub cannot move apart without `nix:test` failing.

**Non-Goals:**
- Moving Boomdrive's llm-agents, which pins Plannotator, not crit.
- Moving crew to crit 0.24.0, which no reading of crew's has been tested against.

## Decisions

### 1. crew takes crit from crit's own flake at its release tag

`flake.nix` gains the input `crit = { url = "github:tomasz-tomczyk/crit/v0.23.3"; inputs.nixpkgs.follows = "boomdrive/nixpkgs"; }`, and `crit system` reads `inputs.crit.packages.${system}.crit`, throwing for a system that gives none. This is how the family takes a tool: Boomdrive takes each tool's own flake at its release tag and goes through llm-agents only for a tool that publishes no flake, as Plannotator does; crit publishes one. Its nixpkgs follows Boomdrive's, as crew's own does, so crit is built from the nixpkgs the set's paths are. Not taken: making Boomdrive's llm-agents follow a crew input at `40fd823a`, which would move the Plannotator Boomdrive pins; asking Boomdrive to move its llm-agents for a tool its set does not install; overriding llm-agents' crit 0.23.2 with 0.23.3's source and hashes in crew, which would make crew a second packager of crit; a second llm-agents input, which brings all of llm-agents' inputs for one package crit's own flake gives.

### 2. `nix:test` holds the profile's crit to the stub's version

`nix/tests/lib.nix` gives `critTested`, the version `tests/stubs/crit`'s docstring says it behaves as (`behaving as crit <x.y.z> was read`), throwing where it says none. The profile cases on nix-darwin and NixOS ask that the profile's crit packages, by version, are that one version alone. `tests/stubs/crit` is among `nix:test`'s inputs. So a change to the flake's crit that leaves the stub, or a stub moved to a crit the flake does not install, fails `nix:test` until both agree. Not taken: a version written in the test beside the flake's, which a change to the stub alone would leave passing; a constant added to the stub, which every end-to-end task takes as an input, so the change would re-run the whole suite for a line no end-to-end test reads.

### Departures

None.

## Risks / Trade-offs

- **crit is built on the host.** crit's own flake on Boomdrive's nixpkgs is a path no public cache holds, as llm-agents' crit on Boomdrive's nixpkgs was; a host builds it once from source, or substitutes it from the family's cache once that holds it.
- **The docstring is the version's one place.** A stub rewritten without its `behaving as crit <x.y.z> was read` line fails `nix:test` with that phrase, rather than passing.

## After deploy

None: the version a host installs is the flake's, which `nix:test` checks against the stub; nothing on a host is checked by hand.

## Task notes

**1.1** `flake.nix`: the input `crit` at `github:tomasz-tomczyk/crit/v0.23.3`, `inputs.nixpkgs.follows = "boomdrive/nixpkgs"`; `outputs` binds `inputs@{ … }`; `crit` reads `inputs.crit.packages.${system}.crit`. `flake.lock` adds the input by `nix flake lock`, every other node unchanged. `nix/modules/host.nix`'s comment on crit. `nix/tests/lib.nix`: `critTested`. `nix/tests/host-darwin.nix`, `nix/tests/host-nixos.nix`: "The profile" asks `map lib.getVersion (named "crit") == [ t.critTested ]`. `nix/moon.yml`: `/tests/stubs/crit` among `test`'s inputs. With the stub's line changed to another version, both profile cases fail naming the installed crit and the stub's. `README.md`'s host module section says crit comes from its own flake at the release crew's reviews are built and tested against, the one `tests/stubs/crit` behaves as, which `nix:test` checks; no check reads it (the family's principle 16).

**1.2** The change is proved by its own project's checks, the nix project's four (Task notes 1.1), and by the one named test that reads what it changes: `t-specs`, run once the archive has applied the delta to `openspec/specs/crew-flake/spec.md`. No end-to-end test reads the flake, the module or the nix tests.

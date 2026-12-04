# Design

## Context

sluice runs the tasks a branch's policy requires, by moon tag, of the projects a submission affects, and lands a submission that affects none with nothing run (sluice ADR 0044). crew's policy requires `#check-full` of every branch, the tag every test and every flake check carries. crew's moon projects are `tests`, which holds only tests, and `nix`, which holds the flake's `format`, `lint`, `typecheck` and `test` (`flake.3`).

## Decisions

### Decision 1: `check-static` is the flake's format, lint and typecheck

crew has no format, lint or typecheck task but the project `nix`'s three, so they alone carry `check-static`. `typecheck` evaluates every package and module offline and read-only against a dummy store, building nothing, so it is the flake evaluation the ruling keeps. `test` also evaluates and builds nothing, but it is a test, so it stays out of the gate.

Considered: a typecheck or lint task over crew's Python or its mod. Not taken, since the ruling tags the tasks a kit has and adds none.

### Decision 2: the tags sit beside `check-full`

Each of the three keeps `check-full`, so `tests/suite` with no name still runs every task of every project by hand, as it selects `:#check-full`. Nothing that `tests/suite` runs changes.

### Decision 3: every branch requires `#check-static` alone

`bolt/*`, `main` and `teamless/deneb` each require `["#check-static"]`. The policy keeps `executor = "open"`, its one signer and trust, `flaky = "fail"` and the twenty-minute timeout. So a change to `plugin/` alone, which no static task takes as an input but `plugin/lib/crew.py` and `plugin/release.json` for `typecheck`, lands with nothing run.

## Risks

- A bolt's verification and a landing on main no longer prove crew's behaviour. The only proof is the agent's `tests/suite --affected` before its merge, which CLAUDE.md asks for. That is the user's ruling.
- `tests.5` and `tests.12` say the suite gates every merge. The design agent amends them (`docs.7`).

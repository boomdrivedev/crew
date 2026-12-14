# Design

## Context

**What a gate reads.** sluice runs, on each submission, the tasks its policy requires that the change affects, a task being affected when a changed file matches its inputs (sluice ADR 0044). crew's policy requires `#check-static` of every branch (`.config/sluice.toml`, merge-gate), and until now the tasks tagged so were the project `nix`'s format, lint and typecheck (`nix/moon.yml`, `flake.3`), whose inputs are the flake's files and `plugin/lib/crew.py`, which the module reads its version from. A change to `plan.py` or `runner.py` affects none of them, so sluice lands it "beside the queue", nothing run, with a `Sluice-Result` and no `Sluice-Tested` trailer. timber's publish, in `release.yml`, takes a head with no `Sluice-Tested` trailer as no landing of sluice's and publishes nothing, so `92d58eda`, the amendment fix's landing, made no release of crew.

**The rule the user gave for every repository.** Every part of a repository with its own language or tooling is a project of its task runner, with one task per check: format, lint, typecheck, test (the user's instructions, cited in `flake.3`). crew's plugin is Python and had no project.

**The family.** sluice lints and formats its Python, the diagram scripts, by ruff's default rules through treefmt (sluice `treefmt.nix`). No tool of the family type-checks Python; sluice, Flume, timber, weir and boom are Rust.

**What the plugin's Python is.** 35,052 lines in 18 modules, of whose 2,074 functions three carry an annotation, and four hooks with no `.py`: `cards`, `questions`, `session-start` and `stop`. `status.js`, the fifth hook, is crew's mod, run by the task `tests:mod`. The code is written 120 columns wide.

**Area pages this change touches:** `core.md` (`code.1`, `code.6`, `code.7`, `state.3`), `tests.md` (`tests.4`, `tests.5`, `tests.10`, `tests.11`), `flake.md` (`flake.3`), `docs.md` (`docs.4`, `docs.5`, `docs.7`). No rule page is edited (`docs.7`).

## Goals / Non-Goals

**Goals:**
- Every change to the plugin's Python affects a task sluice requires, so its merge runs checks and its landing carries `Sluice-Tested`.
- The plugin's Python has a format, a lint and a type check, each a moon task, run by tools crew's shell pins.

**Non-Goals:**
- Checks of the plugin's other parts: `bin/crew` and `bin/crew-role`, which are bash; the mod, `status.js`, which `tests:mod` runs; the roles, skills and kinds, which are Markdown and TOML, and which no check reads for their words (blueprints principle 16). A landing that changes only those still carries no `Sluice-Tested` trailer.
- Annotating the plugin's functions, or a type check of their unannotated bodies.
- A check of `tests/`' own Python.

## Decisions

### 1. The project `plugin`, its three tasks tagged `check-full` and `check-static`

`plugin/moon.yml` gives `format`, `lint` and `typecheck`, as `nix/moon.yml` gives the flake's, each tagged `check-full`, so `tests/suite` runs it beside the suite, and `check-static`, so sluice requires it. Each runs from `plugin/`. Their inputs are the files each reads, the Python files and the four hooks, its tool's settings, and `devenv.nix`, `devenv.yaml` and `devenv.lock`, which pin the tools' versions, so a change to any of them affects the task and a change to nothing it reads affects none (`tests.10`'s rule for a test's inputs, held here for a check). The contract tier's `test_toolchain.py` pins the three tasks and their tags, and the set of `check-static` tasks, so a project's tag lost or a task tagged by mistake fails it.

Not taken: inputs of `plugin/**/*`, so that a change to a role's words or to the bash command made sluice run the Python checks and so carry the trailer. A task's key would then name files it never reads, and a pass would say nothing of them.

### 2. ruff for the format and the lint, mypy for the type check, from devenv's nixpkgs

devenv's nixpkgs carries ruff and mypy, and `devenv.nix` lists both with the flake's tools. crew imports nothing of either (`code.1`): they are tools of the shell, as nixfmt and statix are, and crew's Python still imports only the standard library. ruff's settings are `plugin/ruff.toml` and mypy's `plugin/mypy.ini`, beside the code they hold, since a `pyproject.toml` in `plugin/` would be read by moon's Python toolchain as a project to sync. Neither task writes a cache into the checkout: ruff runs with `--no-cache` and mypy with `cache_dir = /dev/null`. ruff reads what `ruff.toml`'s `include` names alone, the `.py` files and the four hooks, since its own list from 0.16 takes the Python blocks of Markdown files too, the roles' and `flume/turn.md` among them, which no check reads for their words (blueprints principle 16).

ruff's rules are named in `ruff.toml`, `E4`, `E7`, `E9` and `F`, ruff's defaults before 0.16, so a newer ruff in the shell adds no rule to the gate. Left out are three of pycodestyle's that crew's way of writing breaks on purpose: a single letter for a short-lived name, `l` among them (`E741`, 221 places), several imports on one line (`E401`, 22) and a lambda bound to a name (`E731`, 15). ruff 0.16's own defaults found 318 places, 120 of them `dict(...)` calls and 29 `subprocess.run` with no `check`, which crew reads by its exit code.

mypy runs at its default strictness: it checks each module's own level, every call it can see into and every annotated function, so a function is checked from the change that annotates it. Its hooks are run one at a time, after the modules, since `hooks/cards` and `lib/cards.py` are one module name to mypy and a single run refuses the second; each hook's run follows its imports into `lib/` by `mypy_path`.

Not taken, each run over `plugin/lib` on 2026-12-14 at the shell's versions:
- ty 0.0.80, which reported 175 diagnostics, 141 of them naming a value that may be None; it is not yet at a stable release, so a nixpkgs bump can change what fails.
- pyright 1.1.412, with 522 errors, and basedpyright 1.39.8, with 735 errors and 40,493 warnings.
- mypy with `check_untyped_defs`, with 323 errors.

Each checks the unannotated bodies, and each of their findings would be a change to crew's code with a case of its own (`tests.4`), the work of a change beyond this chore.

### 3. The findings are fixed, not waived

The lint and the type check pass on the plugin as it lands, with no rule dropped for a finding:

- `plan.py` defined `dashed` twice. The second, added with a card's preview (83a98911, 2026-10-28), was called nowhere and replaced the first for the whole module, so `capture_named` wrote a user's, a host's or an agent's name into a capture's name as given. The second goes, with a logic case (`tests.4`).
- Seven f-strings with no placeholder lose their `f`; the unused imports `base64` in `plan.py`, and `os` and `crew.fail` in `sites.py`, go.
- Thirteen module-level containers, a `dict` or a `set` made empty, are annotated as one, which mypy asks of each.
- `record.py`'s follow loop names its two caught refusals `refused`, since a later loop of the same function names an entry `e`.
- Three loops in `plan.py` name a kit `kit`, which shadows the module `kit`; the module is not used in those functions, so each line carries `# noqa: F402` saying so, rather than a new name for the kit across the lines that read it.

### 4. ruff's format lays out the plugin at 120 columns

`line-length = 120` in `ruff.toml`, the width the code is written to. The format moves 22 files' layout and nothing of what they do. It is a commit of its own, carrying only the format, so a reader can pass over it, and named in `.git-blame-ignore-revs`.

### Departures

- **`code.1`** says devenv declares only jq, proto, recutils and git-cliff, with convco for its hook, and nix, nixfmt, statix and deadnix for the flake's checks. This change adds ruff and mypy for the plugin's checks, which the chore's brief asks for ("Use the Python tools crew's devenv already has, ruff and a type checker, and add them where it has none"). The rule's clause on crew's Python importing only the standard library still holds. The amendment of `code.1`, naming them, is the design agent's (`docs.7`).

## Risks / Trade-offs

- **Work in flight on the plugin meets the format.** A place cut before this lands, which edits a module ruff's format moved, conflicts on taking main in, and fails `plugin:format` until it is formatted. `ruff format plugin` in its place lays it out again; a conflict is taken in as any is (`plan.8`).
- **mypy checks little of crew today.** Three functions carry an annotation. What it checks now is each module's level, the hooks' imports and every annotated call; what a function gains is checked from the change that annotates it.

## After deploy

None. What this change makes true is proved by the contract tier, which pins the shell's tools, the project's tasks and their tags, and by the project's own tasks, which pass on the plugin.

## Task notes

**1.1** `plugin/lib/plan.py`: the second `def dashed(name)` goes. `tests/py/test_signals.py`: a case in `TestCaptureNamed` naming a capture for the user `Chuck S` at the host `Mac-Studio.local`, whose name is `2026-10-12-chuck-s-mac-studio-local-<hash>`.

**1.2** `plugin/ruff.toml` and `plugin/mypy.ini` (Decision 2); `devenv.nix`, `pkgs.ruff` and `pkgs.mypy` in `packages`; the fixes of Decision 3 in `cards.py`, `crew.py`, `hold.py`, `plan.py`, `record.py`, `runner.py` and `sites.py`.

**1.3** `plugin/moon.yml` (Decision 1) and the project in `.moon/workspace.yml`. `tests/contract/test_toolchain.py`: `test_the_shell_carries_the_plugins_ruff_and_mypy`; `test_moon_gives_the_project_plugin_its_three_checks_each_tagged_check_full_and_check_static`; the set of `check-static` tasks in `test_the_static_checks_sluice_requires_are_the_flakes_and_the_plugins_format_lint_and_typecheck_alone`. `tests/moon-tasks`: the contract tier's inputs take `/plugin/moon.yml`; `tests/moon.yml` written again.

**1.4** `ruff format plugin`, a commit holding only it; `.git-blame-ignore-revs` naming that commit.

**1.5** The deltas of `merge-gate` and `test-suite`, applied by this change's archive.

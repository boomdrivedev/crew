# Design

## Context

See proposal.md for why. What stands today:

- `runner.reach` (`plugin/lib/runner.py`) writes `"Kind": "chore" if u.get("Kind") == "chore" else "change"` into each launch of a started bolt's unit or chore. `plan.reach_places` (`plugin/lib/plan.py`) appends what `reach` decides, in the write's own commit (`state.1`, `plan.1`). Every write that reaches a started bolt's places goes through it: a start, work added or moved in, an amendment launched anew, a drop of a unit, a chore or a bolt, and the carry of a cancel card's answer.
- `requests.rec`'s descriptor, `runner.REQUESTS`, types `Kind` as `regexp #^(change|chore|fix|crew/bolt)$#`, and `plan.requests_of` brings a branch's descriptor in step with crew's at each write (`plan.in_step`).
- `crew.fleet_of` (`plugin/lib/crew.py`) checks each drive's entry of the teams file at load and keeps the entry's other keys as the file gives them (`code.5`).
- The host module, `services.boomdrive-crew` (`nix/modules/host.nix`), writes each drive's keys into `services.crew.settings.drives.<label>`, each with `lib.mkDefault`, so a host's own value wins. `services.crew`'s drive type is free-form JSON (`nix/modules/options.nix`), so a key it does not declare reaches the file, and crew judges it at load (`flake.2`).
- Boomdrive's runner, at v0.65.5, the release crew's flake pins, reads a launch's `Kind` whole (`crates/boomdrive-crew/src/read.rs`, `launch`: `kind: named("Kind")?`), gives it to `flume launch --kind` unchanged (`crates/boomdrive/src/carry.rs`, `launch_args`: `kind: launch.kind.clone()`; `crates/boomdrive/src/flume.rs`, `launch_args`), and names the place's branch by the kind's name alone, its source and version left out (`carry.rs`, `branch_of`).
- `crew drive set` (`crew.drive_given`, `plan.py`'s parser) takes each key crew's module writes for a drive as a flag with no default (drive-setup, "Every key is a flag, with no default").
- Three writers make a host's teams file: crew's host module, the machine's own configuration (deneb's is swancloud's, `modules/boomdrive-set.nix` from `lib/crew-teams.nix`), and `crew drive set`, which `boomdrive setup` runs on a Mac Nix does not configure. crew of today keeps a drive entry's keys it does not check, so a writer may name `unit_kind` before this crew reaches its host.

Areas this change touches: `plan.md` (`plan.py`), `teams.md` (`crew.py`), `briefs.md` (`plugin/roles/planner.md`), `flake.md` (`nix/`), `tests.md` (`tests/`) and `docs.md` (`README.md`, `openspec/`). It edits nothing under `docs/architecture/` or `docs/adr/` (`docs.7`), and moves nothing the agents' views draw, so `board.agent_views` and `status.js` stay as they are (`code.8`).

## Goals / Non-Goals

**Goals:**

- A drive names the kind its units launch as, and crew launches each new unit as that kind, refusing a new unit's launch where the drive names none.
- Every drive the host module writes keeps launching `change` until its entry names another kind.

**Non-Goals:**

- A test that Boomdrive's runner hands a kind's identity to flume whole: its code does so at v0.65.5, and the test is test-only work in Boomdrive's repository.
- The other writers' `unit_kind`: swancloud's configuration and `boomdrive setup` each name it in a unit of its own repository.
- `runner.place_branch` stays as it is (Decision 6).
- What a kind of another name, as one of plugin-openspec's, needs of crew beyond its launch.

## Decisions

### 1. The kind is the drive entry's `unit_kind`

Boom's invariant `crew-launches-each-unit-as-the-kind-its-drive-entry-names@abcadea5f87c` puts it there: the key is `unit_kind`, in the drive's entry of `~/.config/crew/teams.json`, naming a kind by its identity (`a-kinds-name-resolves-to-exactly-one-kind-by-its-identity`). The teams file stays at version 6 (`code.5`), since the key is new and optional and no key is retired.

Not taken: a kind on each unit in the plan, which the plan's intent and marks have no place for (`state.2`), and a kind the runner chooses, which names the kind only as the launch gives it (`roles.9`).

### 2. crew checks `unit_kind` at load

`fleet_of` checks every entry before any is used (`code.5`): where an entry gives `unit_kind`, it is a string, `change` or a kind's identity, `<source>/<name>@<version>`, its source and name each lowercase words with dashes (`code.4`) and its version a whole number, as flume numbers its kinds (`change@11`, `crew/bolt@1`). Anything else is refused, naming the drive, `unit_kind` and the file's writer as the fix, as every refusal of the file is. An entry with none loads. The pattern is one compiled regex in `crew.py`, `UNIT_KIND`.

`change` is flume's own kind by its name, as crew launches it today. A bare name with a version (`change@11`), `chore`, `fix` and `crew/bolt` are refused: the brief takes `change` and an identity alone, a chore is always `chore` (Decision 4), and a unit is never crew's bolt kind (Decision 3).

Not taken: no check at load, leaving recfix to refuse the launch's write, which would refuse a value only at a bolt's start and in recfix's words (`code.5`, `read.1`).

### 3. `requests.rec` takes a kind's identity

`REQUESTS`'s `Kind` regexp becomes `#^(change|chore|fix|crew/bolt|[a-z0-9][a-z0-9-]*/[a-z0-9][a-z0-9-]*@[0-9]+)$#`. `requests_of` brings an older branch's descriptor in step at the next write, as it does for every field (`plan.in_step`), so a branch written before this change takes an identity at its first launch of one.

An identity also matches `crew/bolt@1`, which recfix refused until now. `request_refusal` keeps a bolt's base place at `crew/bolt` exactly, and refuses crew's bolt kind at any version on any other work: a `Kind` whose part before `@` is `crew/bolt` (`BOLT_KIND`).

### 4. `reach` launches each unit as the drive's `unit_kind`, and a new unit with none is refused

`runner.reach` takes the drive's `unit_kind` as a fact, beside `label`. A chore's launch names `chore`, whatever `unit_kind` names, since a chore's kind depends on nothing of the drive's (the invariant's body: "crew launches each chore as flume's chore"). A unit's launch names `unit_kind`. Where `unit_kind` is none, a unit that `reach` launches anew, its launch standing and dropped in the same write, names the kind its standing launch named, and a unit with no launch standing names none.

`plan.reach_places` reads `unit_kind` from the drive's entry in the fleet it is given and refuses the write when any launch `reach` asks for names no kind, before it appends anything. The refusal is a decision of plain facts (`code.7`), `runner.unkinded(asked, label)`, beside the priority refusal `reach_places` already makes: it names the drive, `unit_kind`, the teams file and the work it would have launched. A write that launches nothing of the plan's work, a drop of a unit, a chore or a bolt and the carry of a cancel's answer among them, launches no unit with no kind, so it goes on. A fix's launch is no plan work (`runner.fix_launch`) and is untouched.

Not taken:
- `change` where a drive names none. The invariant rules it out ("crew that launches a unit of a drive whose entry names no `unit_kind`" breaks it), and so does `read.1`.
- Refusing every write that launches a unit with no `unit_kind` named, a dependent launched anew on a drop among them. A drop would then be refused, which the brief rules out: a drop, a bolt drop and a cancel go on.
- Refusing a chore's launch too: a chore's kind is known without the key.

### 5. The host module writes `unit_kind = "change"`, and nothing of it reaches the runner or the cloud

`host.nix` adds `unit_kind = lib.mkDefault "change";` to each drive it writes into `services.crew.settings.drives`, beside `review` and `runs`, so the pinned files `developer.json`, `developer-cloud.json` and `developer-drives.json` each gain `"unit_kind":"change"` in each drive, and a host's own `services.crew.settings.drives.<label>.unit_kind` wins. The runner's accounts, `services.boomdrive.accounts`, which the same module writes, take no `unit_kind`, and the cloud form's drive gives the cloud nothing new: the key is crew's alone.

`options.nix` declares no option for it: the drive's free-form type carries it to the file, and crew judges it at load (Decision 2), as `flake.2` leaves a key crew judges.

### 6. A place's branch stays `change/<name>`

`runner.place_branch`, which `branch_free` and `drop_kept_said` use, names a unit's place's branch `change/<name>`. Boomdrive's runner and flume name a place's branch `<the kind's name>/<name>`, its source and version left out (`carry.rs` `branch_of`; flume's status, `branch`), so it stays right for `change` and for `boomdrive-alpha/change@1`, the kind the host module and Boom's invariant name. `place_branch` launches nothing, so `runner.py` names no fixed kind for a launch.

### 7. The planner's brief points to plugin-openspec's `change-or-fix` skill

`plugin/roles/planner.md`'s paragraph **Unit, fix or chore.** holds the rule for when work is a unit, a fix or a chore, its three questions in order. Boom's decision `plugin-openspec-gives-openspecs-skills-and-the-change-or-fix-skill@9bd52addafac` has no repository's own words carry that rule, which `a-fix-or-a-chore-edits-a-specs-text-and-writes-no-openspec-change@805359061827` states, and names crew's planner role among its copies. The paragraph's first sentences become one sentence sending the planner to plugin-openspec's `change-or-fix` skill to tell a unit, an OpenSpec change, from a fix or a chore. What is crew's own stays in the paragraph: a fix is the planner's or main-level ops's to start; a chore is built in its bolt as a Flume place of the chore kind with no change to write; its words say what is done; it is never split or amended; and a batch of chores is one proposal of one bolt (`briefs.3`). `tests/t-briefs.sh` pins the pointer to the skill, and that the rule is not copied (`tests.6`).

### 8. `crew drive set` requires `--unit-kind`

`crew drive set` takes `--unit-kind <kind>`, given once, required and with no default, as every other key crew's module writes for a drive (the design agent's ruling of 2026-12-21: "crew drive set takes --unit-kind in this change, required and with no default, as every other key that crew's module writes for a drive"; `code.5`). `drive_given` checks it with `fleet_of`'s `UNIT_KIND`, so the set and the load take the same values, refuses it left out, given twice or of another value, naming `--unit-kind`, before anything is read or written, and writes it into the drive's entry as `unit_kind`. The usage in `plugin/bin/crew`'s header, README and the crew skill name the flag together (`docs.2`).

Not taken: an optional flag, which would let a set name a drive that launches no new unit.

## Risks / Trade-offs

- [A teams file whose writer names no `unit_kind` launches no new unit once a host runs this crew.] → swancloud writes `unit_kind = "change"` in every drive's entry and deploys it to every host, and `boomdrive setup` passes `--unit-kind change` for each drive it sets up, each a unit of its own repository, both out before this crew's release reaches a host. Nothing in this change bridges them.
- [A crew before this release refuses `--unit-kind` as an argument it does not take, so a `boomdrive setup` that passes it to such a crew is refused.] → The order of `boomdrive setup`'s unit against the crew it runs is that unit's to hold; this change takes the flag from its release on.
- [A `unit_kind` naming a kind whose name is not `change` makes `branch_free` check, and a drop's words name, `change/<name>` where Flume makes `<name of the kind>/<name>`.] → No writer names one. A kind of another name would need `place_branch` to take the kind's name, a change of its own.
- [Until plugin-openspec's `change-or-fix` skill reaches the planner's host, the planner's brief names a skill the host does not carry.] → The skill is plugin-openspec's chore `plugin-openspec-gives-openspecs-skills-and-the-change-or-fix-skill`, which turns it on for every repository.

## Migration Plan

A host the host module writes takes `unit_kind = "change"` at the same switch that brings this crew. A host whose file swancloud writes, and a Mac `boomdrive setup` sets up, take it from those writers' own units, out before this crew's release reaches the host. So every drive launches as it did. A branch's `requests.rec` descriptor is brought in step at its next write (Decision 3).

## After deploy

None: every outcome is a case in crew's tiers or the flake's checks, and each writer of a teams file names the key before or with the crew that reads it.

## Size

The person lifted crew work for this unit at about +40/-5 lines with its tests. Counted by task, as a diff counts a changed line once each way, it adds about 92 lines past the +40:

| Task | Code and docs | Tests |
|---|---|---|
| 1.1 requests take an identity | +1 -1 | +8 -2 |
| 1.2 crew's bolt kind at any version | +1 -1 | +4 |
| 2.1 a unit launches as `unit_kind` | +5 -2 | +12 -1 |
| 2.2 a new unit with no kind is refused | +12 | +22 |
| 2.3 the end-to-end teams files | | +3 -3 |
| 2.4 the logic tier's fleets | | +4 -4 |
| 3.1 the load checks `unit_kind`, README and the skill | +7 -2 | +12 |
| 4.1 the host module writes `change` | +1 | +13 -3 |
| 4.2 crew reads the pinned files | | +2 |
| 5.1 the planner's brief | +1 -1 | |
| 6.1 `crew drive set --unit-kind` | +10 -5 | +14 -3 |
| **Total** | **+38 -12** | **+94 -16** |

So about +132 -28, of which `crew drive set`'s `--unit-kind` is +24 -8. The specs gain about +90 -11 more at the archive, `drive-setup`'s +18 -3 among them.

## Task notes

**1.1** `runner.REQUESTS`: the `Kind` line as Decision 3 has it. `tests/contract/test_recfix.py`, `test_a_bolts_base_place_launch_and_its_land_pass_and_a_kind_the_regexp_does_not_hold_is_refused`: `crew/bolt@1` now passes recfix, so it leaves the refused list and `boomdrive-alpha/change` (no version) and `Boomdrive-alpha/change@1` join `flume/bolt` there; a launch of `unit/a` with `Kind: boomdrive-alpha/change@1` passes. A case that a descriptor whose `Kind` takes the four names alone, brought in step by `plan.in_step(old, runner.REQUESTS)`, then passes with an identity launch, as `test_a_hold_with_words_and_a_bound_passes_recfix_and_a_bound_of_no_number_is_refused` does for `Bound`.

**1.2** `runner.request_refusal`: the check `new.get("Kind") == BOLT_KIND` for work not `bolt/` becomes the kind's part before `@` equal to `BOLT_KIND`, its words unchanged. `tests/py/test_runner.py`, `test_no_other_launch_names_crews_kind`: `Kind="crew/bolt@1"` on `unit/a` is refused in the same words; a bolt's own launch naming `crew/bolt@1` is refused as naming another kind, as `test_a_bolts_launch_naming_another_kind_base_a_brief_or_an_after_is_refused_naming_the_field` has for `change`.

**2.1** `runner.reach(plan, requests, bolt, label, unit_kind, again=(), priority=None)`: a chore's `Kind` `chore`; a unit's `unit_kind`, else, where it is None, the `Kind` of `newest.get(wk)` when that launch stands, else None. Docstring says so. `plan.reach_places` passes `crew.drive_of(fleet, w.label).get("unit_kind")`. `tests/py/facts.py` `madswan_fleet`: madswan's entry names `"unit_kind": "change"`, so every case that starts a bolt reads as before. `tests/py/test_cross.py`, class `TestStart`: a case with a fleet whose madswan names `boomdrive-alpha/change@1`, `x` holding unit `a` and chore `c`, giving `launch(1, "unit/a", "a", kind="boomdrive-alpha/change@1")` and `launch(2, "chore/c", "c", kind="chore")`; and one adding unit `d` to started `x` under that fleet, its launch of that kind (bolt-teams "A unit launches as the kind its drive's entry names").

**2.2** `runner.unkinded(asked, label)`: the refusal's words, or None, for `asked` as `reach` returns it: None unless a launch names no `Kind`; else naming each such work, the drive `label`, `unit_kind` and `~/.config/crew/teams.json`, saying a drive's entry names the kind its units launch as and its writer names it. `plan.reach_places` calls it right after `runner.reach`, beside `unset`, and `fail`s on its words before any `request`. `tests/py/test_cross.py`: under a fleet whose madswan names no `unit_kind`, a start of `x` holding unit `a` is refused naming madswan and `unit_kind`, with `requests(w)` empty; a drop of `a` with `b` after it, each launched as `change`, appends the drops of `a` and `b` and a launch of `b` of `change` with no After, as `test_a_unit_dropped_drops_its_launch_and_a_dependent_held_for_it_is_launched_again_without_it` does; and chore `c` added to started `x` launches as `chore` (bolt-teams "A drive whose entry names no unit kind launches no new unit"). One case of `runner.unkinded` itself in `tests/py/test_runner.py`: None for drops and for launches that name a kind, its words for one that names none.

**2.3** `tests/lib.sh` `teams_json`: every drive of each host's file names `"unit_kind": "change"`, so the end-to-end tests that start bolts launch as before. `tests/run t-journey-cross` proves it on a start.

**2.4** `tests/py/facts.py` `FLEET`, wldn's, and the fleets of `tests/py/test_bolt_submissions.py` and `tests/py/test_rail.py` name `"unit_kind": "change"`; `tests/py/test_landing.py`'s of madswan is `madswan_fleet()`.

**3.1** `crew.fleet_of`: after `review_of`, where `"unit_kind" in p`, the value is a `str` that `UNIT_KIND.fullmatch`es, `UNIT_KIND = re.compile(r"(change|[a-z0-9][a-z0-9-]*/[a-z0-9][a-z0-9-]*@[0-9]+)")`, else `fail` with `f"{what} in {TEAMS}: 'unit_kind' is the kind its units launch as, change or a kind's identity <source>/<name>@<version>, not {json.dumps(v)}: {fix}"`. `tests/py/test_teams.py`, class `TestLoad`: `boomdrive-alpha/change@1` and `change` load, the entry's `unit_kind` kept on the drive; an entry with none loads; each of `Change`, `change@11`, `boomdrive-alpha/change`, `chore`, `""` and `5` is refused naming madswan, `unit_kind` and the fix (main-level "A drive's entry may name the kind its units launch as"). `README.md`'s first paragraph on the teams file and `plugin/skills/crew/SKILL.md`'s on a drive's keys each gain one sentence: a drive may name `unit_kind`, `change` or a kind's identity, the kind each of its units that is not a chore launches as; a drive that names none launches no new unit, crew refusing the write naming the key; a chore launches as `chore`.

**4.1** `nix/modules/host.nix`: `unit_kind = lib.mkDefault "change";` in each drive's attributes under `crew.settings.drives`, beside `review` and `runs`. `nix/tests/files/developer.json`, `developer-cloud.json` and `developer-drives.json`: `"unit_kind":"change"` in each drive, between `state` and the next key in sorted order, as `json.nix` sorts keys. `nix/tests/host-darwin.nix`: in "The runner's account", `!(accounts.elm.drives.elm ? unit_kind)`; a system `ownKind`, as `ownReview`, giving `services.crew.settings.drives.elm.unit_kind = "boomdrive-alpha/change@1"`, and a case "The host's unit kind" that it evaluates and its file's drive `elm` names that kind (crew-flake "A host's own value for a drive's key wins over the host module's").

**4.2** `tests/py/test_module_file.py`: `test_crew_reads_the_file_the_host_module_writes` and `test_crew_reads_the_file_of_a_mac_of_two_drives` assert each loaded drive's `unit_kind` is `change` (crew-flake "crew reads the file the host module writes").

**5.1** `plugin/roles/planner.md` line 47, the paragraph **Unit, fix or chore.**, as Decision 7 has it. No `{{TOKEN}}` added or removed. `tests/run t-briefs` renders every brief and checks its pinned phrases.

**6.1** `plan.py`'s parser for `crew drive set`: `i.add_argument("--unit-kind", action="append", metavar="KIND")`, and its comment names the flag. `crew.drive_given`: `unit_kind = once("--unit-kind", "the kind each of its units that is not a chore launches as, change or <source>/<name>@<version>")`, refused naming `--unit-kind` and the value where `UNIT_KIND.fullmatch` fails, and the entry gains `unit_kind`. `plugin/bin/crew`'s usage header, README's usage block and its paragraph on `crew drive set`, and `plugin/skills/crew/SKILL.md`'s row for it name `--unit-kind <kind>` among the required flags. `tests/py/test_drive_set.py`: `flags` gives `--unit-kind change`; `test_a_persons_mac`'s entry names `unit_kind` `change`; `--unit-kind` joins `test_each_required_flag_left_out_is_refused_naming_it` and `test_a_flag_given_past_its_count_is_refused_naming_it`; a case giving `boomdrive-alpha/change@1` writes it; a case refusing `Change`, `change@11` and `boomdrive-alpha/change` naming `--unit-kind` (drive-setup "The unit kind is given once, as crew's load takes it"). `tests/t-drive-set.sh` `set_pat` gives `--unit-kind change`.

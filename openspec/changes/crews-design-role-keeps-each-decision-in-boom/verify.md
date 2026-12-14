# Verify: crews-design-role-keeps-each-decision-in-boom

Verified at 103e2134 on `change/crews-design-role-keeps-each-decision-in-boom`, against `bolt/a-drives-decisions-are-kept-in-boom`, on 2026-12-14.

**Outcome: not archived.** The repository's checks fail on `plugin:format`. The change goes back to its apply stage.

## The repository's checks

`sluice exec bolt/a-drives-decisions-are-kept-in-boom`, run once, with no command after it: 3 tasks passed and 1 failed.

| Task | Outcome |
|---|---|
| `plugin:format` | **failed**: "2 files would be reformatted, 20 files already formatted" |
| `plugin:typecheck` | passed: "Success: no issues found" in each of its five runs |
| `nix:typecheck` | passed: "every case holds" |

The two files that `plugin:format` (ruff format) would reformat, with the first line it names in each:

- `plugin/lib/cards.py:1343`: in `claims_card`, the `title = (...)` expression and the `said` concatenation, which ruff puts on one line each.
- `plugin/lib/plan.py:9827`: in `boom_kits_said`, the return expression. ruff names more blocks in the same file:
  - `queued_claims_refusal` (about line 9861): the `lines = [...]` comprehension and the `lines.append(...)` call.
  - `rail_text` (about line 16232): the claims card's `lines.append(...)`.
  - `claims_cmd` (about line 20314): the `default_label(...) or fail(...)` line and the `fail(...)` for JSON that crew can't read.
  - `cards_owned` (about line 20600) and `sweep_cards` (about lines 20818 and 20845): the `for c in [...] + j.get("claims", [])` lines.

All of these are lines this change adds. Running `ruff format` on the two files, through the repository's shell, makes them pass. That fix belongs to the apply stage.

## OpenSpec

- `openspec instructions apply --change crews-design-role-keeps-each-decision-in-boom --json`: `state` is `all_done`, with 18 of 18 tasks done and none left.
- `openspec validate crews-design-role-keeps-each-decision-in-boom --strict`: "Change 'crews-design-role-keeps-each-decision-in-boom' is valid".

## Requirements against the work

Each requirement was read against the diff from the bolt. No test was run beyond the repository's checks above.

### main-level

- **A repository keeps its decisions in Boom once its main declares it.** Met. `plan.boom_declared` reads `.config/boom.toml` as one `repository` key that holds a name matching `crew.NAME`. It reads no file as `{}`, meaning records stay in `docs/adr/`. For a file that is not TOML, has no `repository`, has other keys, or has a value that is not a name, it gives `{"why"}`, and each decision refuses that. `declaration_of` and `declaration_at` read the file from the kit's checkout at a revision.
- **The design agent's brief names the repositories that keep their decisions in Boom.** Met. `crew.main_tokens` sets `BOOM_KITS` for the design role only. It uses `boom_kits_read`, which reads each kept kit at `origin/main` as last fetched, and `boom_kits_said`, which names held kits, names a kit it can't read with why, and gives "none yet" when no kit declares. `plugin/roles/design.md` reads `{{BOOM_KITS}}`.
- **The design agent proposes a Boom repository's decisions to Boom.** Met. The brief's *Decisions kept in Boom* section says to use `boom propose`, to use `--amends` for an amendment, and to write explanations as narratives. It says to write nothing under `docs/adr/` or `docs/architecture/`, to run no `crew record` and to raise no record card. *Decision records*, *Queuing work*, *Answering a design question* and *Talking design with the user* now apply only to repositories that keep their records in `docs/adr/`.
- **crew record refuses a repository that keeps its decisions in Boom.** Met. `record_read` calls `record_declared_refusal` on the kit's main now. `record_status` calls `record_read` before any card is raised or closed, for every status. The refusal names Boom, `.config/boom.toml`, `boom propose` and `crew claims`.
- **A unit queued in a Boom repository rests on a claim Boom holds accepted.** Met. `op_unit_add` asks `ctx.queued` for a unit only, not a chore. `Direct.queued` calls `queued_claims`, which reads the declaration fresh and asks `boom show <name>@<version> --json` (`BOOM_SHOW`) for each claim in the kit's checkout on the main-level host. `queued_claims_refusal` refuses when no claim names a version, or when a version is not accepted, giving its status or Boom's words. A kit that keeps its records asks Boom nothing. A unit inside a proposal is checked by the proposal's own claim check (`Proposed.queued`).
- **A unit of a Boom repository names no decision record of it.** Met. `queued_claims_refusal` gives one line for each `docs/adr/<n>` of the kit that the sources name, and refuses the unit.
- **The design agent's brief says how a repository moves into Boom.** Met. *Moving a repository into Boom* lists the steps in order: the dry runs of `boom import adr` and `boom import rules`, the drafts, the imports, `crew claims` for the person's one accept, and then one `crew chore add` that removes `docs/adr/` and the rules pages and declares `.config/boom.toml`.

### rail-cards

- **crew claims puts Boom's waiting batches on the design agent's one card.** Met. `claims_cmd` is refused away from the drive's machine. It runs `boom accept --waiting --json` with `BOOM_DRIVE` from `start_drive` and refuses on a non-zero exit, on output that is not JSON, or on a format other than `boom-waiting/1` (`claims_grouped`), posting nothing. It changes the card in place with `row_card_change` under `claims/waiting`. When no batch waits, it closes the card with "Nothing waits on you in Boom".
- **The claims card gives each batch's accept command grouped by subject.** Met. `claims_grouped` keeps Boom's order for groups and for batches within each group. `cards.claims_card` gives each batch's shape, title and counts, then Boom's command as Boom gave it, or Boom's words when there is no command. A batch that binds no repository is listed under "the whole system".
- **The claims card asks nothing and accepts nothing.** Met. The card is an `fyi` notice with intent `tell`. It says that the person's key signs each accept in a terminal and that `boom page` shows each batch. The rail's sweep reads the card's answer as its answer alone.
- **The claims card is crew's.** Met. `CREWS["claims"]` makes `claims/...` a crew key, so `card_refusal` refuses an agent's post, change or close of it.
- **The rail lists the open claims card apart.** Met. `card_kind` gives `claims`. `sweep_judged` puts the card under `claims` and never under `gone`. `rail_text` lists it under its own heading. `board.card_line` names it on the agent's band (`code.8`).
- **A record card of a repository that keeps its decisions in Boom is closed.** Met. `rail_read`'s sweep reads `record_kits_declared` as last fetched. `record_boom_close` closes such a card with "<kit> keeps its decisions in Boom now: this record's decision is a claim there." When the declaration can't be read, it keeps the card and says why.

## What goes back to the apply stage

Run `ruff format` on `plugin/lib/cards.py` and `plugin/lib/plan.py` through the repository's shell, commit, and get a passing `sluice exec bolt/a-drives-decisions-are-kept-in-boom`. Nothing else in the work falls short.

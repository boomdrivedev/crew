# crew's design role keeps each decision in Boom

## Why

Boom's accepted decision `a-repository-moves-its-records-and-rules-into-boom-whole-and-a-person-accepts-many-with-one-signature@98af05d5c0c8` moves a repository's decision records and rules into Boom whole: after the move, each new record, rule or amendment is only proposed to Boom, a person accepts it there, and nobody writes it as a file. crew's design role still writes every decision as a `docs/adr/` record, raises a record card for it with `crew record`, and queues units from those records, so a repository that moves into Boom would get records nobody reads and cards for decisions Boom does not hold. The import that a move starts from, `an-import-proposes-a-repositorys-records-and-rules-in-their-own-words-with-what-its-agent-drafts@9a8da238a0c1`, is built in boom (`boom import adr`, `boom import rules`), and nothing in crew's brief tells the design agent how to run it.

## What Changes

- crew reads whether a repository keeps its decisions in Boom: its `.config/boom.toml` on the repository's main, whose one key `repository` names it as Boom does (Boom's `an-agent-gets-a-repositorys-rules-from-boom-query-each-claim-attached-to-the-repositories-it-binds@239403a580cc`, decision 5). A repository with no such file keeps its records in `docs/adr/`, as today.
- The design agent's brief names the drive's repositories that keep their decisions in Boom. For each of them, the design agent proposes each decision, rule and amendment to Boom as a claim or a narrative, and writes no decision record, no rule page and no record card.
- A new command, `crew claims`, puts every batch that waits on the person in Boom on one card in the design agent's name, `claims/waiting`. The card carries each batch's accept command as Boom gives it, grouped by subject, the repositories the batch binds. The card asks nothing, and an answer on it accepts nothing: only the person's key accepts, in a terminal.
- `crew record` refuses a repository that keeps its decisions in Boom, naming Boom and what to do instead, and records nothing.
- `crew unit add` in such a repository is refused unless its sources name at least one Boom claim at a version, `<name>@<version>`, and Boom holds each version that they name accepted. A source that names a decision record of that repository is refused.
- The rail lists the open claims card apart, as it lists record cards, and never closes it as a card whose row is gone. The rail closes an open record card of a repository that keeps its decisions in Boom now.
- The design agent's brief says how a repository moves: `boom import adr` and `boom import rules`, the person's one accept of what they propose, and then one chore that removes the records and the rules pages and declares the repository in `.config/boom.toml`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `main-level`: the design agent's decisions for a repository that keeps them in Boom are proposals to Boom; `crew record` refuses that repository; a unit queued there rests on an accepted claim; the brief names those repositories and says how a repository moves.
- `rail-cards`: the design agent's one card of Boom's waiting batches, raised by `crew claims`; the rail lists it apart; a record card of a repository that moved is closed.

## Impact

- `plugin/lib/plan.py`: the declaration read (`.config/boom.toml` on a kit's main) and the decisions it feeds; `record_status` and `record_read` refuse a Boom-held kit; `op_unit_add`'s direct run checks its sources against Boom (`boom_held`, `BOOM_SHOW`, as `proposal_claims` asks); the new `crew claims` command, with `boom accept --waiting --json` read under the drive's `BOOM_DRIVE` (`start_drive`); `CREWS`, `card_kind` and the rail's sweep for the `claims/` key.
- `plugin/lib/cards.py`: the claims card's builder.
- `plugin/lib/crew.py`: the `BOOM_KITS` token of the design agent's brief.
- `plugin/lib/board.py`: an agent's band names its claims card (`card_line`, `code.8`); `plugin/hooks/status.js` draws the lines it is given and is unchanged.
- `plugin/roles/design.md`: the section on decisions kept in Boom, and the record, queuing and answering sections scoped to repositories that keep records in `docs/adr/`.
- `plugin/bin/crew` (usage header), `README.md`, `plugin/skills/crew/SKILL.md` (`docs.2`).
- Tests: `tests/py/` cases for each decision, `tests/t-cards.sh`, `tests/t-briefs.sh`, and `tests/t-journey-plan.sh`'s stand-in boom.
- Unchanged: `docs/architecture/` and `docs/adr/`, which only the design agent writes (`docs.7`); crew's own repository, which keeps its records until it moves by the steps this change writes; a proposal's claim check (`plan-proposals`), which this change leaves as it stands.

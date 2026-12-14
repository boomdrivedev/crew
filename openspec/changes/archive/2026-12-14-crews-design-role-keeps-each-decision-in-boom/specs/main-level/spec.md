## ADDED Requirements

### Requirement: A repository keeps its decisions in Boom once its main declares it
crew SHALL read a repository as keeping its decisions in Boom when its `.config/boom.toml` on its main, as GitHub holds it, holds one key, `repository`, whose value is a name in kebab case. A repository whose main holds no such file SHALL keep its decision records in `docs/adr/`. A file that crew cannot read, or that names no such repository, SHALL be refused by each decision that reads it, naming the file and why, and SHALL NOT be read as either.

#### Scenario: A repository that declares itself
- **WHEN** sluice's main holds `.config/boom.toml` with `repository = "sluice"`
- **THEN** crew reads sluice as keeping its decisions in Boom, under the name `sluice`

#### Scenario: A repository with no declaration
- **WHEN** crew's main holds no `.config/boom.toml`
- **THEN** crew reads crew as keeping its decision records in `docs/adr/`

#### Scenario: A declaration crew cannot read
- **WHEN** sluice's main holds a `.config/boom.toml` that is not TOML, or whose `repository` is `Sluice Tool`
- **THEN** each decision that reads it refuses, naming `.config/boom.toml` on sluice's main and why, and reads sluice as neither

### Requirement: The design agent's brief names the repositories that keep their decisions in Boom
The design agent's brief SHALL name each of the drive's kept repositories whose main declares it keeps its decisions in Boom, read in the main-level host's checkout at `origin/main` as that host last fetched it, and SHALL say when none does. A repository whose declaration crew cannot read SHALL be named with why, so the agent reads it itself.

#### Scenario: One repository declares itself
- **WHEN** crew builds boomdrive's design brief, and of its kept repositories only sluice's `origin/main` holds `.config/boom.toml` naming `sluice`
- **THEN** the brief names sluice as keeping its decisions in Boom and every other repository as keeping its records in `docs/adr/`

#### Scenario: No repository declares itself
- **WHEN** no kept repository's `origin/main` holds `.config/boom.toml`
- **THEN** the brief says that no repository of the drive keeps its decisions in Boom yet

#### Scenario: A declaration crew cannot read
- **WHEN** flume's `origin/main` holds a `.config/boom.toml` with no `repository` key
- **THEN** the brief names flume with why crew could not read it, and still builds

### Requirement: The design agent proposes a Boom repository's decisions to Boom
For a repository that keeps its decisions in Boom, the design agent's brief SHALL tell it to propose each decision, rule and amendment to Boom as a claim or a narrative, an amendment naming the version it amends, and to write no decision record, no rule page and no amendment of either, raise no record card and run no `crew record` for it.

#### Scenario: A decision about a Boom repository
- **WHEN** crew builds the design agent's brief for a drive whose sluice keeps its decisions in Boom
- **THEN** the brief tells it to propose sluice's decisions with `boom propose`, its explanations as narratives, and to write nothing of them under sluice's `docs/adr/` or `docs/architecture/`

#### Scenario: A repository that keeps its records
- **WHEN** crew builds the same brief, and crew keeps its records in `docs/adr/`
- **THEN** the brief's words on decision records and `crew record` hold for crew as before

### Requirement: crew record refuses a repository that keeps its decisions in Boom
`crew record <kit> <number>` SHALL refuse a kit whose main declares that it keeps its decisions in Boom, for every status, naming Boom and its declaration and saying to propose the decision to Boom and to put its batch on the claims card with `crew claims`. It SHALL record nothing and raise, change or close no card.

#### Scenario: A record proposed in a Boom repository
- **WHEN** boomdrive-design runs `crew record sluice 12 --proposed`, and sluice's main declares `repository = "sluice"`
- **THEN** the command is refused, saying that sluice keeps its decisions in Boom, as its main's `.config/boom.toml` declares, to propose the decision with `boom propose` and to run `crew claims`; no entry is recorded and no card is raised

#### Scenario: A record accepted in a Boom repository
- **WHEN** boomdrive-design runs `crew record sluice 12 --accepted`
- **THEN** the command is refused in the same words, and no card is closed

### Requirement: A unit queued in a Boom repository rests on a claim Boom holds accepted
A `crew unit add` run directly in a kit whose main declares it keeps its decisions in Boom SHALL be refused unless its sources name at least one claim at a version, `<name>@<version>`, and Boom holds each version they name accepted, asked through `boom show <name>@<version> --json` in the kit's checkout on the drive's main-level host. A refusal SHALL name each version and its status, or Boom's words, and write nothing.

#### Scenario: A unit with no claim
- **WHEN** boomdrive-design runs `crew unit add a-hold-is-read-once "…" --repo sluice --source "the person's words of 2026-12-14"`, and sluice keeps its decisions in Boom
- **THEN** the command is refused, saying that a unit of sluice names the accepted claim it comes from as `<name>@<version>`, and nothing is written

#### Scenario: A unit naming a version Boom holds proposed
- **WHEN** its source names `a-hold-is-read-once@0123456789ab`, and Boom holds that version proposed
- **THEN** the command is refused, naming `a-hold-is-read-once@0123456789ab` and that Boom holds it proposed, and nothing is written

#### Scenario: A unit naming a version Boom holds accepted
- **WHEN** its source names `a-hold-is-read-once@0123456789ab`, and Boom holds that version accepted
- **THEN** the unit is queued in sluice's queue with that source

#### Scenario: Boom cannot answer
- **WHEN** `boom show a-hold-is-read-once@0123456789ab --json` exits non-zero, saying `boom: refused: the claim a-hold-is-read-once has no version 0123456789ab`
- **THEN** the command is refused with those words, and nothing is written

#### Scenario: A chore in a Boom repository
- **WHEN** boomdrive-design runs `crew chore add sluice-takes-boom-0-9-0 "…" --repo sluice` with no source
- **THEN** the chore is queued, and Boom is asked nothing

#### Scenario: A unit in a repository that keeps its records
- **WHEN** boomdrive-design runs `crew unit add` in crew's queue, and crew keeps its records in `docs/adr/`
- **THEN** its sources are checked as before, and Boom is asked nothing

### Requirement: A unit of a Boom repository names no decision record of it
A `crew unit add` run directly in a kit whose main declares that it keeps its decisions in Boom SHALL be refused when a source names a decision record of that kit, `docs/adr/<number>`, saying that the kit keeps its decisions in Boom and that the source names the claim that holds the decision.

#### Scenario: A unit citing a record of a Boom repository
- **WHEN** boomdrive-design runs `crew unit add a-hold-is-read-once "…" --repo sluice --source docs/adr/0071 --source a-hold-is-read-once@0123456789ab`
- **THEN** the command is refused, naming `docs/adr/0071` and saying that sluice keeps its decisions in Boom, and nothing is written

### Requirement: The design agent's brief says how a repository moves into Boom
The design agent's brief SHALL say how a repository moves its records and rules into Boom: `boom import adr` and `boom import rules` with the drafts the agent writes, after a dry run; the person's one accept of what they propose, given on the claims card; and only then one chore that removes the repository's records and rules pages, declares it in `.config/boom.toml` and removes the rules pages from what its agents' instructions load.

#### Scenario: The brief's move
- **WHEN** crew builds any drive's design brief
- **THEN** the brief names `boom import adr`, `boom import rules`, the person's one accept and then one chore with `crew chore add` that removes `docs/adr/` and the rules pages and declares the repository in `.config/boom.toml`, in that order

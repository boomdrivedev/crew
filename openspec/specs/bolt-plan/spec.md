# bolt-plan Specification

## Purpose
Keeps what a drive means to build, its bolts and their units, in one plain-text plan per blueprints repo. Every stage of the work is read from the kits rather than recorded by hand.

## Requirements

### Requirement: Writes go through crew and are never merged
Agents SHALL write the plan only through `crew bolt …` and `crew unit …`. Each write SHALL fetch the drive's branch of its state repository over https into crew's own bare cache of that repository, with no working tree, and apply the change to its tip. It SHALL then check the result with `recfix --check` and crew's own rules, commit it without touching any working tree, and push without force. A rejected push SHALL have its write replayed on the new tip after a growing wait.

#### Scenario: Two writes race
- **WHEN** the planner moves a unit while a conductor narrows the same unit's intent, from different hosts
- **THEN** both writes land, one after the other, and neither is merged

#### Scenario: The subject is gone
- **WHEN** a write names a unit that another write has just dropped
- **THEN** it is refused, naming the commit that dropped the unit

#### Scenario: No ssh on a Mac
- **WHEN** a write runs on a Mac
- **THEN** git reaches the state repository over https and never waits on 1Password

### Requirement: Units change while a bolt runs
`crew unit add` SHALL add a unit to a bolt, or to the queue, at the end or before a named unit. `crew unit split` SHALL narrow a unit and add the remainder right after it. `crew unit order` SHALL move a unit within its bolt. `crew unit after` SHALL set or clear a dependency, refusing a cycle or a unit of another bolt. `crew unit move` SHALL move a unit to another bolt of the same repo, or to the queue. `crew unit drop` SHALL remove a unit, with the reason in the commit.

#### Scenario: Splitting a unit in code
- **WHEN** `crew unit split` names a unit whose stage is code or later
- **THEN** it is refused; the remainder is added as a new unit instead

#### Scenario: Moving a unit with a worktree
- **WHEN** a unit in construct moves to another bolt in the same checkout
- **THEN** its branch is rebased onto the new bolt; a conflict aborts the move and leaves the plan unchanged

#### Scenario: Dropping merged work
- **WHEN** `crew unit drop` names a unit that has merged into its bolt
- **THEN** it is refused

### Requirement: What is in flight can be read from anywhere
`crew bolts [<bolt>] [--json]` SHALL list each of the drive's bolts with its repo, its kit's host and its state, each unit's and chore's stage and place, the fixes in flight on it, and the queue. Bolts with no work started, and queued work, SHALL be listed without reaching any host. Each host holding a bolt's work SHALL be read once. No line SHALL name a team.

#### Scenario: A host is unreachable
- **WHEN** the box is asleep
- **THEN** its bolts are listed from the plan, with every stage shown as unknown and the host named

### Requirement: Work is queued from a signal
`crew unit add … --signal <id>` SHALL queue the unit with the signal as its source, `signals/<id>`, and SHALL record the signal's one move, `route`, targeting the unit, in `moves.rec` on the drive's branch, in the same commit as the unit. A signal that is missing from the drive's first blueprints repo, already moved, or whose move would fail `recfix --check` SHALL be refused, and nothing written.

#### Scenario: A signal routed to work
- **WHEN** the planner queues a unit from a signal
- **THEN** one commit on the drive's branch adds the unit with `Source: signals/<id>` and a `route` move for that signal

#### Scenario: A signal in another blueprints repo
- **WHEN** madswan's planner queues a flywheel-next unit, whose design is in agentplot/blueprints, from a signal in afterthought/blueprints, the drive's first blueprints repo
- **THEN** the unit's `Source` is `signals/<id>`, which names that signal in afterthought/blueprints, and the route move is in `moves.rec` on `madswan/main`, in the same commit as the unit

#### Scenario: A signal already moved
- **WHEN** the signal named already has its move
- **THEN** the command is refused, naming the move it has, and the plan is unchanged

### Requirement: A started bolt's work reads its stage from the runner's records
For every unit, chore and fix of a bolt marked `Path: flume`, crew SHALL read its stage from its newest launch not dropped, its answer and its place's record on the runner's branch, never from the kit: unknown where its host was not read or it has no launch; launching before an answer; waiting while the runner holds it and its `After` names work, else launching with the runner's words; refused with the runner's words. `crew bolts` and every decision SHALL read the same.

#### Scenario: A dependent waits
- **WHEN** `b`'s launch is answered held, `a`'s place not yet landed
- **THEN** `crew bolts` shows `b` waiting on `a`

#### Scenario: A claimed launch is not held for After work
- **WHEN** deneb's runner answers the launch of `a`, which names no `After`, held with the words `claimed by deneb's runner; launching once no other runner has claimed it`
- **THEN** `a` reads launching, and `crew bolts`, the board and the planner's band show it launching with the runner's words, never waiting on After work

#### Scenario: The runner's host is silent
- **WHEN** deneb's runner branch can't be read
- **THEN** every piece launched on deneb reads unknown, and `crew bolts` names deneb

### Requirement: A unit's intent is amended through crew, and its place is told
`crew unit amend <unit> "<new intent>"` SHALL replace the unit's intent, and words as they were SHALL change nothing. While a started bolt's unit's launch stands, held, unanswered or launched, the plan SHALL record its new words, the words replaced as `Was` and `Amended`, and a `message` request SHALL tell its place, dropping and launching nothing. A unit no place of which can stand SHALL be launched with the new words, unmarked. Merged or landed work SHALL be refused.

#### Scenario: A queued unit
- **WHEN** an amendment to a queued unit's intent is applied
- **THEN** the unit's intent is the new one, and nothing else changes

#### Scenario: A unit in code
- **WHEN** an amendment to a unit in code is applied
- **THEN** the unit's intent is the new one, the unit is marked amended, its place is told and none is dropped, and the command answers once its write is made, naming no team, host or conductor

#### Scenario: A unit whose place stands
- **WHEN** the user approves proposal 4 amending `a`, whose place runs `main.apply#1/1`
- **THEN** `a`'s intent is the new one, `Was` holds the old, it is marked `proposal/4`, and `requests.rec` gains one `message` of `a`'s launch carrying the new words, the old and the planner's case, and no drop, launch or retry

#### Scenario: A held answer while the place stands
- **WHEN** the runner launched `a`'s place and still answers its launch held as proposal 510 amends it
- **THEN** the approval appends one `message` and drops nothing

#### Scenario: Words as they were
- **WHEN** an amendment gives `a`, whose place runs, the intent it already has
- **THEN** nothing is appended, and `a` is neither marked nor given a `Was`

#### Scenario: A unit whose launch the runner refused
- **WHEN** an amendment is approved of `a`, whose newest launch the runner answered refused
- **THEN** `a`'s launch is dropped and made anew with the new words, unmarked, with no message

#### Scenario: A merged unit
- **WHEN** `crew unit amend` names a unit that has merged into its bolt
- **THEN** it is refused; what is needed is a fix or a new unit

### Requirement: A command reads each kit and the plan once, and fetches again only when refused
A crew command SHALL read each kit once and fetch the state branch once on each host it runs on, however many steps it has. A step that makes or removes a worktree in a kit SHALL leave the next step to read that kit again. A plan write SHALL start from the tip the command holds and fetch again only when its push is refused. The host's follower and `crew events --follow` SHALL check at each look whether what they read has moved, and read again only what has.

#### Scenario: Bolts with three units in flight
- **WHEN** `crew bolts` runs for a drive whose one bolt has three units in flight on one host
- **THEN** that host reads the kit once and fetches the state branch once, and `openspec` is not started

#### Scenario: A write after the plan moved
- **WHEN** another agent's write lands on the state branch after a command fetched it, and the command then writes
- **THEN** the command's push is refused, it fetches the new tip and applies its change there, as any write does

#### Scenario: Nothing is left behind
- **WHEN** a command ends, whether it succeeded or was refused
- **THEN** what it kept for its steps is gone, and the next command reads afresh

#### Scenario: A follower's look after nothing moved
- **WHEN** the host's follower looks again and nothing it read has moved
- **THEN** it reads no kit and fetches no branch at that look

### Requirement: A fix names its bolt, and a fix of main its kit alone
`crew fix <bolt> <name> "<words>"` SHALL request a fix place on `bolt/<bolt>`, and `crew main fix <kit> <name> "<words>"` one on the kit's main, each in the kit's repository and naming no host or stream, for a runner whose configuration names it to take, in the stream its host maps it to. Neither SHALL take a team; `--drop` SHALL drop either's launch, and `crew fix` SHALL take no `--merge`, `--wait` or `--bolt`. A fix of main where no runner answers for the drive SHALL be refused, naming it.

#### Scenario: A fix on a bolt
- **WHEN** wldn-planner runs `crew fix b zone-check "the zone check fails on tenants with no region"`
- **THEN** a launch request of a fix on `bolt/b` names its kit's repository and the words and no host or stream, and no slot or agent of crew's is involved

#### Scenario: A team's name where the bolt goes
- **WHEN** an agent runs `crew fix swb-1 zone-check "<words>"` and no bolt is named `swb-1`
- **THEN** it is refused, naming no bolt `swb-1`, and nothing is requested

### Requirement: crew reads each kit by the name its record gives it
crew SHALL read a kit by the name each of its records gives it: a `Repo` in the plan, `requests.rec` or the run record; the kit in a fix of main's work or a card key; and the repository a source names. No reader SHALL map one kit's name to another's, through `kit.rename` entries or any list of former names. A drive's kits SHALL be the names its plan and its landings give, each once.

#### Scenario: Landings under another name
- **WHEN** madswan's plan names `timber`, and its run record holds a `bolt.land` with `Repo: tailrace` and, after it, a `kit.rename` entry of `tailrace` to `timber`
- **THEN** madswan's kits are `tailrace` and `timber`, each once, on the board too, and the agents' views keep the keys the mod reads

#### Scenario: A launch read as written
- **WHEN** request 1 launched `one-seam-turns-every-credential-into-a-principal` with `Repo: flywheel-cloud`, and the run record holds a `kit.rename` entry of `flywheel-cloud` to `boomdrive-cloud`
- **THEN** crew reads request 1 as `flywheel-cloud`'s launch, and no runner is read as having taken `boomdrive-cloud`'s work from it

#### Scenario: A fix of main read as written
- **WHEN** request 1 launched the fix of main `x` as `fix/main/tailrace/x`, its code delivered and its submission held, and the run record holds a `kit.rename` entry of `tailrace` to `timber`
- **THEN** it is shown on `tailrace`'s landings row, the user's send of that row posts a land with `Work: fix/main/tailrace/x` and `Of: 1`, and no land names `fix/main/timber/x`

#### Scenario: A source read as written
- **WHEN** a unit's source names `WilldanGroup/old-board:docs/adr/0017`, and the work's kit is `switchboard-kit`
- **THEN** a proposal resting on it reads record 0017 of `WilldanGroup/old-board`, as the source names it

### Requirement: A command given a kit writes it as given
A plan command given a kit by `--repo`, `bolt new`, `unit add` and `chore add` among them, SHALL write the kit as it was given. It SHALL read the kit through no rename and say nothing of one. A unit or chore given `--repo` with `--bolt` SHALL be refused unless `--repo` names the bolt's kit as the plan writes it.

#### Scenario: A kit given by --repo is written as given
- **WHEN** the run record holds a `kit.rename` entry of `tailrace` to `timber`, and the user runs `crew bolt new y "…" --repo tailrace`
- **THEN** bolt `y` is written with `Repo: tailrace`, and its answer says nothing of a rename

#### Scenario: A chore given another name of its bolt's kit
- **WHEN** bolt `trc-1` is in `timber`, the run record holds a `kit.rename` entry of `tailrace` to `timber`, and the planner adds `chore add bump "…" --bolt trc-1 --repo tailrace`
- **THEN** it is refused naming `trc-1` as in `timber`, not `tailrace`, and the plan is unchanged

### Requirement: A repository is renamed by one explicit command
`crew kit rename <old> <new>` SHALL rename a repository in crew's records as one act: one commit with one `kit.rename` entry. Nothing SHALL rename a repository on its own. The rename SHALL append no request and SHALL launch, retry or drop nothing. A proposal MAY hold it, applied as any of its commands, and the user MAY run it at a shell. The planner's direct run SHALL be refused naming `crew plan propose`, and any other agent crew started SHALL be refused naming the planner.

#### Scenario: The user renames tailrace once its work is finished
- **WHEN** madswan's plan holds no bolt, unit or chore in `tailrace`, its run record holds two `bolt.land` entries with `Repo: tailrace`, no card, batch or open proposal names it, deneb's runner reports `agentplot/timber` and not `agentplot/tailrace` in `repositories.rec`, and the user runs `crew kit rename tailrace timber --label madswan`
- **THEN** one commit renames its records, no request is appended, and the run record holds one `kit.rename` entry naming both names

#### Scenario: A proposal holds it
- **WHEN** madswan-planner proposes `kit rename tailrace timber` and the user approves it
- **THEN** the approval's one commit renames the records, and its entry's `From` names `proposal/<n>` beside `kit/tailrace`

#### Scenario: The planner and the other agents
- **WHEN** madswan-planner runs `crew kit rename tailrace timber`, and madswan-ops runs the same
- **THEN** the planner's run is refused naming `crew plan propose`, and ops's naming the planner

### Requirement: A rename waits until the repository's work is finished
`crew kit rename <old> <new>` SHALL be refused, with nothing written, naming all that stands, while `<old>`'s work stands, matched by name or address:
- a bolt, unit or chore of the plan;
- a fix of its main or a role's work in it, not landed or dropped;
- a place Flume holds live;
- a card open under `land/<old>` or `record/<old>/<n>`;
- an unanswered batch holding its work that still waits;
- an open proposal, but the one applying it, whose `Do` names it.

#### Scenario: A bolt not landed
- **WHEN** madswan's plan holds bolt `trc-1` with `Repo: tailrace`
- **THEN** `crew kit rename tailrace timber` is refused naming `trc-1` as not landed, and nothing is written

#### Scenario: A fix of main not landed
- **WHEN** request 9 launched `fix/main/tailrace/cargo-lock` with no drop, and deneb's runner carries its place at code
- **THEN** the rename is refused naming the fix and its stage

#### Scenario: A place Flume holds live
- **WHEN** deneb's runner carries Flume's status of request 4's place, launched with `Repo: tailrace`, its phase live
- **THEN** the rename is refused naming the place and deneb

#### Scenario: An open card
- **WHEN** madswan-ops holds a card open under `land/tailrace`, or its last card there was closed as lost to its owner
- **THEN** the rename is refused naming `land/tailrace` and madswan-ops

#### Scenario: An unanswered batch
- **WHEN** batch 12 holds a unit of a landed `tailrace` bolt beside a unit of another kit that still waits, and the user has not answered it
- **THEN** the rename is refused naming batch 12

#### Scenario: An open proposal names it
- **WHEN** proposal 170 is open and one of its `Do` lines holds `--repo tailrace`, an object built on `tailrace` or a source `agentplot/tailrace:docs/adr/0017`
- **THEN** the rename is refused naming proposal 170, while a goal whose words mention tailrace names nothing

#### Scenario: Several things stand
- **WHEN** bolt `trc-1` has not landed and madswan-ops holds a card open under `land/tailrace`
- **THEN** the one refusal names both

### Requirement: A rename takes only a name some record holds, and a new name of its own
`crew kit rename <old> <new>` SHALL be refused, with nothing written, where `<old>` and `<new>` name one repository, where `<new>` is the name of one of the drive's bolts, since `land/<new>` would name the bolt, and where no record of the drive names `<old>`.

#### Scenario: No record names it
- **WHEN** no record of madswan names `rocs-kit`
- **THEN** `crew kit rename rocs-kit rocs --label madswan` is refused saying no record names `rocs-kit`

#### Scenario: One repository, or a bolt's name
- **WHEN** the user runs `crew kit rename tailrace agentplot/tailrace`, or `crew kit rename tailrace crew-bolt` where `crew-bolt` is a bolt of madswan
- **THEN** the first is refused as two names of one repository and the second naming the bolt, and nothing is written

### Requirement: A rename renames every record a reader matches the repository by
In its one commit, `crew kit rename <old> <new>` SHALL rename `<old>` to `<new>` in each plan Source naming a decision record in `<old>`'s repository, and each Hold's `Kit`; each request's `Repo`, and a fix of its main's `Work`; and each run-record entry, its `Repo` and the objects of its `On` and `From` built on the name. A field keeps its form: a name becomes `<new>`'s, an address `<owner>/<old>` becomes `<owner>/<new>` unless `<new>` is an address, and an object takes `<new>`'s name.

#### Scenario: A request, a landing, a card and a source
- **WHEN** request 3 has `Repo: flywheel-cloud` and `Work: fix/main/flywheel-cloud/one-seam`, a `bolt.land` entry has `Repo: flywheel-cloud`, a closed landings card's `card.post` has `On: kit/flywheel-cloud` and `Key: land/flywheel-cloud`, a crew unit's Source names `agentplot/flywheel-cloud:docs/adr/0017`, and the user renames `flywheel-cloud` to `boomdrive-cloud`
- **THEN** the request's `Repo` is `boomdrive-cloud` and its `Work` `fix/main/boomdrive-cloud/one-seam`, the landing's `Repo` is `boomdrive-cloud`, the `card.post` has `On: kit/boomdrive-cloud` and keeps `Key: land/flywheel-cloud`, the Source names `agentplot/boomdrive-cloud:docs/adr/0017`, and the entry's `Count` is 4

#### Scenario: Every object built on the name
- **WHEN** entries name `kit/tailrace`, `land/tailrace`, `queue/tailrace`, `record/tailrace/0017` and `fix/main/tailrace/cargo-lock` in their `On` or `From`, and the user renames `tailrace` to `timber`
- **THEN** each names `timber` in its place, and an object of another repository, `kit/tailrace-web`, is as it was

#### Scenario: A forge address keeps its owner
- **WHEN** a request has `Repo: agentplot/flywheel-cloud` and the user renames `flywheel-cloud` to `boomdrive-cloud`
- **THEN** its `Repo` is `agentplot/boomdrive-cloud`

#### Scenario: A hold on the kit
- **WHEN** a hold on flywheel-cloud stands, saying "Cutover", and the user renames `flywheel-cloud` to `boomdrive-cloud`
- **THEN** the Hold names `Kit: boomdrive-cloud` with the words "Cutover", and no land of boomdrive-cloud's is posted while it stands

### Requirement: A rename leaves what no reader looks a repository up from
`crew kit rename` SHALL leave as written the plan's Goals and Intents, a Source naming no decision record, `proposals.rec`, signals, `moves.rec`, `asks.rec`, `roles.rec`, an entry's `Key`, `Why` and `Refused`, every `kit.rename` entry, the runners' branches and each host's own run-record files. It SHALL rewrite a file record by record, its descriptor, comments and order kept, and SHALL leave a file in which it renames no record byte for byte.

#### Scenario: What stays as written
- **WHEN** a bolt's Goal says "tailrace", a closed proposal's `Do` holds `--repo tailrace`, an earlier `kit.rename` entry has `From: kit/tailrace`, and the user renames `tailrace` to `timber`
- **THEN** each is as it was, and a run-record file naming no `tailrace` is unchanged byte for byte

### Requirement: A rename run again renames what an earlier one left
`<old>` MAY be any name a record still holds, so running `crew kit rename <old> <new>` again renames whatever an earlier rename left under `<old>`, writing its own entry. Before it reads the branch, the rename SHALL push the entries its own host kept unpushed, so they are renamed with the rest.

#### Scenario: Run again over what an earlier rename left
- **WHEN** madswan's plan names `boomdrive-cloud` while request 3 and two landings still name `flywheel-cloud`, and the user runs `crew kit rename flywheel-cloud boomdrive-cloud --label madswan`
- **THEN** request 3 and both landings name `boomdrive-cloud`, the entry's `Count` is 3, and the earlier `kit.rename` entry is as it was

#### Scenario: The host's kept entries go first
- **WHEN** deneb kept a `bolt.land` entry under `tailrace` unpushed, and the user runs the rename on deneb
- **THEN** crew pushes that entry before it reads the branch, and the rename's commit renames it with the others

### Requirement: A fix the runner reports merged holds nothing
`crew bolts`, the board, the bolt's landing and `crew fix <bolt> <name> --drop` SHALL read a fix on a started bolt from the runner's records alike. A fix the runner reports merged, a record Flume holds for the runner among them, SHALL hold its bolt's landing no longer, and its drop SHALL be refused as any merged fix's is. A fix at any other stage SHALL read that stage, whatever its bolt's landing commits name.

#### Scenario: A landed fix holds its bolt's landing no longer
- **WHEN** every unit of `x` has merged, the runner reports `x`'s head as `a`'s landing, and it carries the record Flume holds for it of fix `x--tidy`'s place, tidied and landed on `bolt/x`
- **THEN** `fix/x/tidy` reads merged, no fix is in flight on `x`, and `x` reads proven

#### Scenario: A landed fix is not dropped
- **WHEN** the runner carries `fix/x/tidy`'s place landed on `bolt/x`, and the planner runs `crew fix x tidy --drop`
- **THEN** it is refused, saying the fix has merged into `bolt/x`, and nothing is appended to `requests.rec`

#### Scenario: A fix the runner last carried at submitted
- **WHEN** the runner last carried `fix/x/tidy`'s place at submitted, and `bolt/x` holds a landing commit naming `fix/x--tidy` in its `Sluice-From`
- **THEN** `fix/x/tidy` reads submitted and is in flight on `x`, holding its landing, and `crew fix x tidy --drop` appends its drop

### Requirement: A bolt on GitHub is fetched before crew bolts reads it
As main is read (plan.18), crew SHALL read a bolt on GitHub as the host last fetched it on every read of a kit and every refresh of the rail and the board, fetching nothing. `crew bolts` SHALL fetch the kit's origin first. A fetch that fails SHALL be named with git's words, never read past to the host's copy.

#### Scenario: crew bolts after a landing elsewhere
- **WHEN** a merge has landed on GitHub's `bolt/b` since the host last fetched, and `crew bolts` runs
- **THEN** it fetches the kit's origin once on the kit's host and shows the merged unit as `merged`

#### Scenario: The board does not fetch
- **WHEN** the rail's or the board's refresh reads the kit
- **THEN** no fetch is run, and the bolt is read at `origin/bolt/b` as the host last fetched it

#### Scenario: A fetch that fails
- **WHEN** `crew bolts` runs and the fetch of the kit's origin on the kit's host fails
- **THEN** the kit's stages read `unknown`, naming that GitHub could not be fetched and git's words, and nothing is read from the host's `bolt/b`

### Requirement: A bolt is created and dropped through crew
`crew bolt new` SHALL add a bolt with its repo, goal and sources; `crew bolt order` moves it; `crew bolt drop` SHALL remove it and its units, or with `--requeue` queue them, its commit dropping each of the bolt's launches still standing, a requeued unit's among them, as bolt-teams "A bolt's drop drops its base place last" and "A base place's drop the runner refused is asked again once nothing on its branch is live" have it, and asking nothing of a host. No command SHALL give a bolt to a team.

#### Scenario: The drop's host does not answer
- **WHEN** the planner drops started bolt `x`, whose unit `a`'s launch stands, while `x`'s kit's host does not answer
- **THEN** `x` and its units are gone from the plan, the drop's commit holds the drops of `a`'s and `bolt/x`'s launches, and no host is asked

#### Scenario: Requeuing a unit that has a place
- **WHEN** `crew bolt drop x "Later." --requeue` runs while unit `a` of started `x` has a launched place
- **THEN** `a` is in its repository's queue with no bolt or `After`, `x` is gone from the plan, and `requests.rec` gains a drop of `a`'s launch and then a drop of `bolt/x`'s launch, in the drop's commit, so `a` is launched afresh once a bolt it is placed in is started

#### Scenario: A give
- **WHEN** anyone runs `crew bolt give swb-1`
- **THEN** crew refuses it as no command it has, and the plan is unchanged

### Requirement: A landed bolt leaves the plan with its units
`crew bolt land` SHALL remove a landed bolt and its units from the plan, and SHALL be refused while one of its units has not landed on main. A bolt SHALL land only as bolt-teams "A bolt lands on the user's send alone, carried to the runner as a land" has it, and no plan command SHALL make, submit or delete its branch (record 0056).

#### Scenario: Landing too early
- **WHEN** `crew bolt land` runs while one of the bolt's units has not landed on main
- **THEN** it is refused, naming that unit

#### Scenario: A landed bolt's close deletes no branch
- **WHEN** the runner carries Flume's status of `b`'s base place over, landed at `9f1c2ab`, and `crew bolt land b` runs
- **THEN** `b` and its units leave the plan, no sluice, `wt` or `gh` command is run, and `bolt/b` is left to Flume's tidy and sluice

### Requirement: The file's order is a bolt's build order, and a unit with no bolt is queued work
A bolt's units SHALL be ordered by the file: a bolt's launches SHALL take their priority from the order the bolts appear, and a unit is ahead of every unit after it in its bolt. A unit with no `Bolt` SHALL be queued work.

#### Scenario: Queued work
- **WHEN** a unit is added with no bolt
- **THEN** `crew bolts` lists it under the queue of its repo

### Requirement: A unit's After holds its launch until that work has landed on the bolt
A unit's `After` SHALL name units or chores of the same bolt that it builds on. Its launch SHALL be held by the runner until each of them has landed on the bolt, so its place is cut from a bolt that holds their work, as bolt-teams "A dependent launches once its After work has landed" has it.

#### Scenario: A dependency still in construct
- **WHEN** unit B of started bolt `x` has `After: A`, and A's construct has not committed
- **THEN** B's stage is `waiting` on A, and its launch is held

#### Scenario: A dependency constructed
- **WHEN** unit B has `After: A`, and A's change is committed while A is in code
- **THEN** B still waits on A, its launch held until A has landed on `bolt/x`

#### Scenario: A dependency not yet merged
- **WHEN** unit B has `After: A`, and A has not landed on `bolt/x`
- **THEN** no place of B's is launched, so nothing of B's merges into the bolt before A

### Requirement: A drive's one plan holds only Bolt, Unit and Hold records of what is meant to be built
Each drive SHALL keep one plan, the recutils file `plan.rec` on its branch of its state repository, for all of its kits. The plan SHALL hold only Bolt, Unit and Hold records. A Bolt has its name, repo, goal, sources and its mark to stay. A Unit has its name, repo, bolt, intent, sources and `After`; one marked `Kind: chore` is a chore. A Hold names a kit, or none for the whole drive, with its words. The plan SHALL never hold how far the work has got.

#### Scenario: Business and agentplot work
- **WHEN** the drive `madswan` builds kits whose design is in afterthought/blueprints and kits whose design is in agentplot/blueprints
- **THEN** its bolts and units for both are in one `plan.rec` on `madswan/main`, and afterthought's plan is `plan.rec` on `afterthought/main`

#### Scenario: A plan that fails its schema
- **WHEN** a hand edit leaves a duplicated key or a field the schema does not allow
- **THEN** crew refuses to read that plan, and names the commit and `recfix --check`'s message

#### Scenario: A source in a blueprints repo
- **WHEN** a unit's source is a page of the drive's first blueprints repo
- **THEN** its `Source` is that page's path, and a page of another repo is `<owner>/<name>:<path>`

#### Scenario: A chore among the units
- **WHEN** a bolt holds two units and a chore between them
- **THEN** `plan.rec` holds the chore's Unit record, marked `Kind: chore`, between the two units' records, and the file's order is their build order

#### Scenario: A bolt marked to stay and a hold
- **WHEN** bolt `console-pages` of switchboard-kit is marked to stay, and the user put a hold on switchboard-kit, saying "Cutover"
- **THEN** `plan.rec` holds `console-pages`'s Bolt record with `Stays: yes`, and a Hold record naming `Kit: switchboard-kit` with `Why: Cutover`

#### Scenario: Two holds on one kit
- **WHEN** a hand edit leaves two Hold records naming switchboard-kit, or two naming no kit
- **THEN** crew refuses to read that plan, naming the holds

#### Scenario: A branch from before the mark and the holds
- **WHEN** a drive's `plan.rec` was written before Bolt allowed `Stays` and before the Hold record set
- **THEN** it is read as it stands, and its next write brings its descriptors in step, allowing both

### Requirement: A Bolt record's Team field is read by nothing, and a new branch allows none
A Bolt record that still carries a `Team` field, written before teams left, SHALL be read as any bolt, the field read by nothing; a new branch's schema SHALL allow no `Team`.

#### Scenario: A bolt given before teams left
- **WHEN** `plan.rec` holds a Bolt record with `Team: swb-1`, and its branch's schema allows the field
- **THEN** `recfix --check` passes, `crew bolts` shows the bolt with no team, and the next write leaves the field as it is

#### Scenario: A new branch
- **WHEN** `crew state init` starts a drive's branch
- **THEN** its `plan.rec` declares no `Team` field and its `proposals.rec` no `Agreed` field

### Requirement: crew reads a bolt at GitHub's copy where its policy names a remote, and else at the host's own
crew SHALL read a bolt at GitHub's copy of its branch, `origin/bolt/<bolt>`, when the host holds that copy and the policy in it names a remote for the bolt. Otherwise it SHALL read the bolt at the host's own `bolt/<bolt>`. crew SHALL never read a bolt on GitHub from the host's own `bolt/<bolt>`, which is sluice's copy, whether or not sluice has levelled it.

#### Scenario: A merge landed on GitHub while the host's copy stayed behind
- **WHEN** sluice lands a unit's merge and a chore's merge on GitHub's `bolt/b`, the host has fetched it, and the host's own `bolt/b` is still at the commit before them
- **THEN** the unit and the chore read `merged`, the bolt's head is GitHub's, and its verification is read at that head

#### Scenario: A bolt kept on its host
- **WHEN** a bolt was made before gives went through sluice, the policy at GitHub's copy of it names no remote for its bolts, and the host's own `bolt/b` holds merges GitHub's copy lacks
- **THEN** the bolt is read at the host's `bolt/b`, those merges counted

#### Scenario: A bolt GitHub's copy of which this host has not got
- **WHEN** the host holds no `origin/bolt/b`
- **THEN** the bolt is read at the host's `bolt/b`, the only copy the host has, and is missing when that is not there either

#### Scenario: A policy crew can't read
- **WHEN** the policy in GitHub's copy of the bolt is not TOML
- **THEN** the bolt's stages read `unknown`, naming the file and the bolt, and nothing is read from the host's `bolt/b`

### Requirement: A bolt's head, work, stages and verification come from the ref it is read at
A bolt's head, the changes and chores it holds, and every stage read from it SHALL come from the ref crew reads the bolt at. So SHALL its verification: whether that head is the landing of its work, as the runner reports it.

#### Scenario: A proven bolt whose copy lags
- **WHEN** every unit of a bolt on GitHub has merged, GitHub's head is the commit at which the runner carries the bolt's last unit landed, and the host's `bolt/b` is at an earlier landing
- **THEN** the bolt reads proven, and its row on its kit's landings card is offered

#### Scenario: A chore's place and a fix beside a bolt on GitHub
- **WHEN** a chore's place holds one commit of its own beyond GitHub's `bolt/b`, and a fix's tip is in GitHub's `bolt/b` but not in the host's
- **THEN** the chore reads `verify` and the fix reads merged

### Requirement: A launched place reads its stage up to its submission
Once launched, a unit, chore or fix SHALL read queued while Flume waits for room; construct, code with its ticked tasks of all, or verify while a stage runs; needing an answer with the agent's question when it stopped short asking; its stage, sent back, with sluice's words when a submission failed or conflicted; submitted with sluice's number.

#### Scenario: A unit in code
- **WHEN** deneb's runner record for `a`'s launch carries Flume's status of its place in code with three of seven tasks ticked
- **THEN** `crew bolts` shows `a` at `code 3/7`

#### Scenario: A construct that asked
- **WHEN** the runner's record shows `a`'s construct stopped short with "Which drive's rail?"
- **THEN** `crew bolts` shows `a` as needing an answer, with the question

#### Scenario: A stop-short whose agent is kept open
- **WHEN** the runner carries Flume 0.17.0's status of `a`'s place, its code ended short needing an answer, its agent kept open for it until `open_until`, its end keyed `stage/code/1/ended-short`
- **THEN** `a` reads needing an answer at code, with the agent's words, and `crew bolts` shows it so

#### Scenario: Sent back by sluice
- **WHEN** the runner's record shows `b`'s place back in code after sluice found its submission in conflict on `plugin/lib/plan.py`
- **THEN** `crew bolts` shows `b` in code, sent back, with sluice's words

### Requirement: A launched place reads waiting on its caller, stalled, or its end
Once launched, a unit, chore or fix SHALL read waiting on its caller, with Flume's words and the stage it waits to retry or its submission, whenever Flume's status says it waits on its caller for a retry, past its kind's bound among them, whatever stage it last delivered; stalled once Flume's status says it is stalled; merged once it has landed on its bolt and landed once its bolt has; or dropped.

#### Scenario: A place past its bound
- **WHEN** the runner carries Flume 0.17.0's status of `a`'s place after its fourth verify delivered and its submission conflicted, the place having gone back as often as its kind allows, so Flume says it waits on its caller to retry code past its bound
- **THEN** `a` reads waiting on its caller at code with Flume's words, never at verify, and `crew bolts`, the board's ledger and the planner's band show it so

#### Scenario: A submission that waits on its retry
- **WHEN** the runner carries Flume 0.17.0's status of `a`'s place, its last stage delivered and its submission refused by the merge queue, so Flume says it waits on its caller to retry its submission
- **THEN** `a` reads waiting on its caller at its submission with Flume's words, and `crew bolts` shows it so

#### Scenario: Landed on the bolt
- **WHEN** the runner's record shows `a`'s place landed on `bolt/x`, and `x` has not landed
- **THEN** `crew bolts` shows `a` merged

### Requirement: A tidied place reads as the record Flume holds of it for the runner
A place Flume has tidied SHALL read as the record Flume holds of it for the runner, which the runner carries as its status until its report holds it: merged or landed at the commit it landed at, or dropped. Where the runner carries no such record, the place SHALL read as the status the runner last carried. Nothing else SHALL be read for a place's end.

#### Scenario: A landing held for the runner
- **WHEN** Flume landed `a`'s place on `bolt/x` and tidied it, holding its record for the runner, and deneb's runner carries that record as `a`'s status, Flume 0.20.0's tidied phase, its work over and landed at `d185a87`, pending for `boomdrive`
- **THEN** `a` reads merged at `d185a87`, and landed once main holds its change

#### Scenario: A drop held for the runner
- **WHEN** `a`'s place was dropped and Flume tidied it, holding its record for the runner, and deneb's runner carries that record as `a`'s status, its work over and dropped
- **THEN** `a` reads dropped

#### Scenario: A place tidied before the runner carried its end
- **WHEN** the runner last carried `b`'s place at submitted, Flume tidied it holding no record for the runner, and `bolt/x` holds a landing commit naming `change/b` in its `Sluice-From`
- **THEN** `b` reads submitted, as the runner last carried it, and no landing commit is read for it

### Requirement: crew bolt start requests a bolt's base place and then its pieces in one plan write
`crew bolt start <bolt>` SHALL mark the bolt `Path: flume` and request, in one plan write that records `bolt.start`, the launch of the bolt's base place and after it a launch of each unit and chore of it on `bolt/<bolt>`, with its `After` and priority, as bolt-teams "A bolt is a base place of crew's kind" and "A start launches the bolt's base place before its pieces" give their fields (record 0056).

#### Scenario: A bolt is started
- **WHEN** the user approves a proposal holding `crew bolt start b`, a bolt of switchboard-kit with unit `a` and chore `c`, and a runner answers for wldn
- **THEN** `b` is marked `Path: flume`; `requests.rec` gains, in that one commit, the launch of `bolt/b`'s base place and then the launches of `a` and `c` on `bolt/b`, each naming switchboard-kit and no host or stream; no branch is made and no agent starts; and the run record has `bolt.start` on `bolt/b`

### Requirement: A start's launches name no host or stream, and a start reads no host
Each launch `crew bolt start <bolt>` requests SHALL be in the bolt's repository and name no host or stream, for a runner whose configuration names the repository to take. `crew bolt start` SHALL start no agent, make no branch and read no host.

#### Scenario: A start reads no host
- **WHEN** `crew bolt start console-pages` runs for wldn, where any read of a host fails the run
- **THEN** it requests the launch of `bolt/console-pages`'s base place, naming the bolt's repository, and reads no host

### Requirement: Only a proposal or the user starts a bolt
A proposal MAY hold `crew bolt start`; the user runs it directly; no other agent SHALL.

#### Scenario: An agent starts a bolt directly
- **WHEN** `wldn-ops` runs `crew bolt start b` outside a proposal
- **THEN** it is refused, naming the planner and the user, and the plan is unchanged

### Requirement: A start is refused while no runner answers or the bolt is started already
`crew bolt start <bolt>` SHALL be refused, with the plan unchanged and nothing requested, while no runner answers for the drive, and for a bolt started already, but one whose own launch the runner answered refused, which it launches anew as bolt-teams "A start run again launches a bolt whose launch the runner refused" has it.

#### Scenario: A drive no runner answers for
- **WHEN** `crew bolt start b` runs and wldn's state repository holds no runner's branch
- **THEN** it is refused, naming that no runner answers for wldn, the plan is unchanged and nothing is requested

#### Scenario: A bolt started before bolts were base places
- **WHEN** `b` is started, `requests.rec` holds its units' launches and no launch of `bolt/b`, and `crew bolt start b` runs
- **THEN** it is refused, saying `b` is started already, and nothing is written

### Requirement: A unit's stage is read from the plan before its bolt starts, never from the kit
crew SHALL read each unit's and chore's stage from the plan and the runner's records alone, never from a place in the kit or a landing commit on its bolt or on main: `queued` while it has no bolt; for a bolt not started, `ready`, or `waiting` while it names `After` work, which builds only once the bolt starts; and `unknown`, naming why, where crew cannot read what it rests on.

#### Scenario: Queued work
- **WHEN** a unit has no bolt
- **THEN** its stage is `queued`

#### Scenario: A bolt not started
- **WHEN** bolt `y` is planned and not started, unit `a` names no `After` and `b` has `After: a`
- **THEN** `a` reads `ready` and `b` `waiting`, and nothing of a runner or a place in the kit is read for them

#### Scenario: A worktree of crew's from before
- **WHEN** a `unit/a` worktree from before teams left stands under the kit's `places/` with every task ticked, and `x` is started
- **THEN** `a`'s stage is the runner's, and nothing of that worktree is read for it

### Requirement: A started bolt's unit reads its stage from the runner, and nothing is kept by hand
For a started bolt, crew SHALL read each unit's and chore's stage as "A started bolt's work reads its stage from the runner's records", "A launched place reads its stage up to its submission", "A launched place reads waiting on its caller, stalled, or its end" and "A tidied place reads as the record Flume holds of it for the runner" give it, `landed` once main holds its change, open or archived, or a chore's trailer. Nothing SHALL be kept by hand to say how far work has got.

#### Scenario: Nothing kept by hand
- **WHEN** `x` is started and deneb's runner reports `a`'s place in code with 6 of 26 tasks ticked
- **THEN** `crew bolts` shows `a` at `code 6/26`, and no file was edited to say so

#### Scenario: A launch refused for a change the bolt holds
- **WHEN** the runner refused this drive's launch of `a` because the base `bolt/x` already holds a change named `a`, and `bolt/x` holds a landing commit naming `change/a`
- **THEN** `a` reads refused, in the runner's words, and nothing of `bolt/x`'s landing commits is read for it

### Requirement: A rename is refused while a host of the drive keeps the old name
`crew kit rename <old> <new>` SHALL be refused while any host still keeps `<old>`, naming the host and what keeps it. The hosts read SHALL be each host with a runner branch of the drive, and the drive's main-level host. No host needs to keep `<new>`.

#### Scenario: A host still keeps it
- **WHEN** deneb's runner reports `agentplot/tailrace` among its repositories
- **THEN** the rename is refused naming deneb's runner and `agentplot/tailrace`

#### Scenario: The new name kept by no host
- **WHEN** no host keeps `timber` or `tailrace`, and nothing else stands
- **THEN** `crew kit rename tailrace timber` renames the records

### Requirement: A host's keeping is its runner's repositories, and otherwise the teams file's
A host's keeping SHALL be its runner's `repositories.rec` where that runner reports one, and otherwise what the teams file keeps there: its `repositories`, where the host is the one the file is written on, and the `repos` of each drive whose machine is the host.

#### Scenario: A runner that reports no repositories
- **WHEN** deneb's runner branch holds no `repositories.rec` and a drive whose machine is deneb lists `agentplot/tailrace` in its `repos`
- **THEN** the rename is refused naming deneb's teams file and `agentplot/tailrace`

### Requirement: A rename is refused where crew can't read a host's keeping
A host whose runner reports no repositories, that is not the host the file is written on, and that no drive of the file runs on is one whose keeping crew can't read. Where crew can't read something this depends on, `crew kit rename <old> <new>` SHALL be refused naming what it could not read.

#### Scenario: What crew can't read
- **WHEN** deneb's runner branch can't be read, or a runner's host reports no repositories, is not the host the rename runs on, and runs no drive of the teams file
- **THEN** the rename is refused naming that host and why, and nothing is written

### Requirement: A bolt is marked to stay only when it is planned or started
`crew bolt new … --stays` and `crew bolt start <bolt> --stays` SHALL mark the bolt `Stays: yes`, in the same write that plans or starts it, by the hands that may run each, a proposal's among them (record 0067). No other command SHALL set the mark, so it is set ahead of time and never after the bolt is proven.

#### Scenario: Planned to stay
- **WHEN** the user approves a proposal holding `crew bolt new console-pages "Console pages" --repo switchboard-kit --stays`
- **THEN** `console-pages` is in the plan marked `Stays: yes`, and the run record's `bolt.new` names it

#### Scenario: Started to stay
- **WHEN** the user runs `crew bolt start console-pages --stays --label wldn`, and a runner answers for wldn
- **THEN** the start's one write marks `console-pages` `Path: flume` and `Stays: yes`, and requests its launches as any start does

#### Scenario: No mark later
- **WHEN** anyone runs `crew bolt stay console-pages`
- **THEN** crew refuses it as no command it has, and the plan is unchanged

### Requirement: The user lifts a bolt's mark to stay
`crew bolt unstay <bolt>` SHALL lift a bolt's mark to stay, in one write recording `bolt.unstay`. The user SHALL run it, or approve a proposal holding it; any agent running it directly SHALL be refused, naming the planner. It SHALL be refused for a bolt not marked, naming it. Once a started bolt's mark is lifted, crew SHALL hand a raise of its kit's landings card to the main level's host, and the bolt lands on its next proof.

#### Scenario: Lifted
- **WHEN** `console-pages`, marked to stay, reads proven as a row of `land/switchboard-kit`, and the user runs `crew bolt unstay console-pages --label wldn`
- **THEN** its mark is gone from the plan, and the raise the lift hands posts its land on proof, the card no longer asking for it

#### Scenario: An agent lifts it
- **WHEN** wldn-ops runs `crew bolt unstay console-pages`
- **THEN** it is refused, naming wldn-planner, who proposes it, and the plan is unchanged

#### Scenario: Not marked
- **WHEN** the user runs `crew bolt unstay apex-zones`, which is not marked to stay
- **THEN** it is refused, saying `apex-zones` is not marked to stay, and nothing is written

### Requirement: A hold on a drive or a kit is put and lifted through crew
`crew plan hold "<why>" [--repo <kit>]` SHALL put a hold on the drive's landings, or one kit's, with its words, as one Hold record, a second on the same kit or drive changing its words. `crew plan go [--repo <kit>]` SHALL lift it, refused where none stands, and hand a raise of each landings card it held to the main level's host. Each SHALL be the user's, ops's hold only as main-level has it; the planner and the design agent are refused.

#### Scenario: A kit held
- **WHEN** the user runs `crew plan hold "Cutover" --repo switchboard-kit --label wldn`
- **THEN** the plan holds a Hold naming switchboard-kit with the words "Cutover", the run record holds a `plan.hold` on `kit/switchboard-kit` with none of the words, and no land of switchboard-kit's is posted while it stands

#### Scenario: The drive held
- **WHEN** the user runs `crew plan hold "Cutover" --label wldn`
- **THEN** the plan holds a Hold naming no kit, and no land of any of wldn's kits is posted while it stands

#### Scenario: Lifted
- **WHEN** the user runs `crew plan go --repo switchboard-kit --label wldn`
- **THEN** the Hold is gone from the plan, the run record holds a `plan.go` on `kit/switchboard-kit`, and a raise of `land/switchboard-kit` is handed to wldn's main level's host

#### Scenario: The drive's hold lifted
- **WHEN** a hold on the drive wldn and one on breadboard-kit stand, atlas-kit's card holds only a fix of main, and the user runs `crew plan go --label wldn`
- **THEN** the drive's Hold is gone from the plan, and a raise of the landings card of each of wldn's kits is handed to its main level's host, atlas-kit's among them, but breadboard-kit's, which its own hold still holds

#### Scenario: Nothing to lift
- **WHEN** the user runs `crew plan go --repo atlas-kit --label wldn` and no hold names atlas-kit
- **THEN** it is refused, saying no hold names atlas-kit and naming the drive's hold where one stands, and nothing is written

#### Scenario: The planner holds
- **WHEN** wldn-planner runs `crew plan hold "Cutover" --label wldn`
- **THEN** it is refused, naming the user and wldn-ops, and the plan is unchanged

### Requirement: A proposal's drop of work whose place stands drops nothing until the user answers its card
A proposal's `unit drop` or `chore drop` of a started bolt's work whose launch stands, or that crew can't read, SHALL keep it in the plan marked `Cancel: proposal/<n>`, its entry held, and drop nothing; its card SHALL ask the user to cancel its place or keep it. The user's own drop, run directly, SHALL drop at once. Work no place of which can stand SHALL be dropped as any drop is.

#### Scenario: A proposal drops a unit whose place stands
- **WHEN** the user approves proposal 4 dropping `a`, whose place runs `main.apply#1/1`
- **THEN** `a` stays in the plan marked `Cancel: proposal/4`, `requests.rec` gains nothing, its `unit.drop` entry is marked `State: held`, and `a`'s place stays live

#### Scenario: The user drops it at a shell
- **WHEN** the user runs `crew unit drop a "Not needed now."` while `a`'s place runs
- **THEN** `a` leaves the plan and its launch is dropped

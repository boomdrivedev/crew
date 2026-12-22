# merge-gate Specification

## Purpose
Every merge into a bolt and every landing on main is a submission sluice tests on the checks the kit's policy requires and lands only when they pass; a bolt's verification is its work's landing at its head, as the runner reports it, and crew's own policy requires its whole suite.

## Requirements

### Requirement: A bolt's verification is its work's landing, or sluice's passed landing, at its head
A bolt's verification SHALL be green when its head, read where the bolt lives, is the commit at which one of its units, chores or fixes reads merged or landed as the runner reports it, or else a landing sluice made on the bolt beyond main whose one `Sluice-Result` reads passed, whoever submitted it; unknown with no head, or with that commit's trailers unread; else none. Its words SHALL name the head and the work or sluice's landing. crew SHALL run no sluice command for it.

#### Scenario: A bolt after its last unit's landing
- **WHEN** the runner carries unit `a`'s place on `bolt/b` landed at `e25fea4`, and `bolt/b`'s head is `e25fea4`
- **THEN** `crew bolts` shows the bolt's verification green, naming `e25fea4` and `a`

#### Scenario: A landing held for the runner
- **WHEN** Flume landed unit `a`'s place on `bolt/b` at its head and tidied it, holding its record for the runner, and the runner carries that record as `a`'s status, tidied and landed at the head
- **THEN** the bolt's verification is green, naming the head and `a`, as the runner reports it

#### Scenario: A passed landing at the head that no piece names
- **WHEN** every unit of `bolt/b` reads merged as the runner reports it, and then a record's fix landed straight onto `bolt/b` as sluice's #70 at `8df8e1d`, its commit naming `Sluice-Result: passed (3 run, 0 replayed)`, so no piece of `b` landed at its head
- **THEN** the bolt's verification is green, naming `8df8e1d` and sluice's landing #70, and `b` is a row of its kit's landings card that can land

#### Scenario: A head only a landing commit names
- **WHEN** unit `a`'s place was tidied before the runner carried its end, the runner last carrying it at submitted, and the landing commit at `bolt/b`'s head names `a`'s branch in its `Sluice-From` and a passed `Sluice-Result`
- **THEN** the bolt's verification is green as sluice's landing, no landing commit makes `a` merged, and the bolt is not offered for landing while `a` reads submitted

#### Scenario: A take-main fix landed beside the queue
- **WHEN** every unit of `bolt/b` has merged, and the runner carries the place of `b`'s take-main fix landed at the bolt's head, which sluice landed beside its queue with nothing run
- **THEN** the bolt's verification is green, naming the fix, and `b` is a row of its kit's landings card that can land

#### Scenario: A head that is no landing of the bolt's work
- **WHEN** `bolt/b`'s head is a commit at which none of its units, chores or fixes reads merged or landed, and the commit names no `Sluice-Result`, or one that does not read passed, or more than one
- **THEN** its verification reads none, saying its head is no landing of its work that the runner reports, and the bolt is not offered for landing

#### Scenario: A head main already holds
- **WHEN** `bolt/b` stands where its kit's main holds it, main's tip itself a landing sluice passed
- **THEN** the head is no landing on the bolt, and its verification reads none

#### Scenario: A head whose trailers can't be read
- **WHEN** no piece of `bolt/b` landed at its head, and git can't list the bolt's own line beyond main or read the head's trailers
- **THEN** its verification reads unknown, naming what could not be read, and the bolt is not offered for landing

#### Scenario: No head
- **WHEN** crew can't read `bolt/b`'s head where it lives
- **THEN** its verification reads unknown, and the bolt is not offered for landing

#### Scenario: Nothing of sluice's is read
- **WHEN** a kit holding `bolt/b`, whose first-parent line holds sluice's landing commits, each naming a place's branch in its `Sluice-From`, and whose head is a landing beside the queue, is gathered, with a `sluice` on the path that records every call
- **THEN** the gather runs no `sluice` command and reads none of sluice's records, its answer for `b` carries the head's `Sluice-Submission` and `Sluice-Result` values, and it carries no `verdict`, `beside`, `landings`, `landed`, `landings_error` or `landed_error` for `b`

### Requirement: Every merge into a bolt or onto main lands only through sluice, never by crew's git
Every merge into a bolt, every landing on main, and every commit that reaches a kit's main, the user's and the design agent's among them, SHALL be a submission to sluice from a branch, landed as a merge commit only when the checks the kit's policy requires of the target pass with it merged, and otherwise landing nothing.
Nothing of crew's SHALL move a bolt's branch or main by git, or run a merge gate or verification of its own.

#### Scenario: A red check refuses a unit's merge
- **WHEN** a unit's place holds a change under which a required check fails, and its merge stage runs `sluice submit bolt/<bolt> --no-wait --json`
- **THEN** its agent's `sluice wait` exits 1 naming the check, and `bolt/<bolt>` is at the commit it was at before

#### Scenario: A green submission lands
- **WHEN** every required check passes on the bolt with the unit merged
- **THEN** `bolt/<bolt>` is a merge commit sluice made, holding the unit's commits

#### Scenario: The design agent's record
- **WHEN** the design agent writes a decision record for a kit
- **THEN** it commits the record on a branch in a worktree of its own, submits it with `sluice submit main --no-wait --json` and waits on it with `sluice wait`, and the kit's main holds it only once sluice lands it, when the agent removes the worktree and its branch

#### Scenario: A submission is never read from a listing
- **WHEN** an agent waits on its submission to a kit's main or a bolt
- **THEN** it reads the outcome from `sluice wait`'s exit and record, never from `sluice status <branch>`'s listing, which a decided submission leaves

### Requirement: A bolt's landing on main is the runner's submission through Flume, and crew submits nothing for it
A bolt's landing on main SHALL be the runner's submission of the bolt's base place through Flume, `sluice submit main --head bolt/<bolt>`, and a fix of main's the runner's submission of the fix's place, each on the land crew posts for the user's send (record 0056 points 3 and 5); crew SHALL submit nothing to sluice for either, and run no sluice, `wt` or `gh` command for a landing.

#### Scenario: A landing is gated the same way
- **WHEN** crew has posted the land of bolt `b` on the user's send, and the runner reports `b`'s base place refused, a required check of main failing on main with the bolt merged
- **THEN** nothing lands, main is at the commit it was at before, and crew reads `b`'s landing refused in Flume's words

#### Scenario: crew submits nothing for a landing
- **WHEN** a bolt runs on the stubs from its start to its close, its land posted on the user's send and its base place reported landed by the runner
- **THEN** the stubs' log holds no `sluice`, `wt` or `gh` call, and no scratch kit's `HEAD`, index or refs moved but its remotes'

### Requirement: crew's own policy gates every branch on its static checks and its fast tier alone
crew's `.config/sluice.toml` SHALL require `#check-static` and `#check-fast` alone of every branch it names, for the projects a submission affects, run open, and SHALL accept no replayed task, so no slow tier runs. Every branch SHALL trust two signers alone: `sessions`, deneb's key, and `forge`, the pool's workflow on main. `[place]` SHALL keep `#check-fast` on the hosts, whose Claude Code its mod's cases need. The live test SHALL be no task.

#### Scenario: crew's policy
- **WHEN** crew's `.config/sluice.toml` is read
- **THEN** `[branches."bolt/*"]`, `[branches.main]` and `[branches."teamless/deneb"]` each require `#check-static` and `#check-fast` and nothing else, its executor is `open`, `[signers.sessions]` names deneb's key, `[signers.forge]` names `.github/workflows/sluice.yml` at `refs/heads/main`, every branch it names trusts `sessions` and `forge` alone, and `[place]` names `#check-fast` alone, on `hosts`

#### Scenario: The static checks are every check that reads only what a change declares
- **WHEN** moon lists every project's tasks in crew's checkout
- **THEN** the tasks tagged `check-static` are `nix:format`, `nix:lint`, `nix:test`, `nix:typecheck`, `plugin:format`, `plugin:lint`, `plugin:typecheck`, `tests:t-release`, `tests:t-specs` and `tests:t-word`, each reading only what a change declares with no key and no network (`a-check-that-reads-only-a-changes-declaration-is-in-the-static-layer`), and no other task

#### Scenario: The fast tier is the logic tier and the mod's cases
- **WHEN** moon lists every project's tasks in crew's checkout
- **THEN** the tasks tagged `check-fast` are `tests:logic` and `tests:mod`, and no other task: the contract tier and every other end-to-end test are tagged `check-full` alone, or `check-static` beside it

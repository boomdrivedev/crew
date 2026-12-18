# Spec Delta

## Purpose

crew carries each request of a drive into Flume itself, on the drive's machine, and writes on `<label>/runner/<host>` the report that the other specs call the runner's, with no runner of Boomdrive's between them.

## ADDED Requirements

### Requirement: crew carries a drive's requests on the drive's machine
`crew _carry <label>` SHALL run one carry pass for the drive on the drive's machine, the `machine` its teams file names. Run on another host, it SHALL forward the pass to that machine (`code.3`). A pass SHALL answer the drive's requests there and nowhere else.

#### Scenario: A pass on the drive's machine
- **WHEN** `crew _carry madswan` runs on deneb, the machine of `madswan`, and `requests.rec` holds launch 8 with no answer
- **THEN** the pass carries request 8 on deneb

#### Scenario: A pass asked on another host
- **WHEN** `crew _carry madswan` runs on macbook-pro
- **THEN** it runs the pass on deneb over ssh, and carries nothing on macbook-pro

### Requirement: The runner the specs name is crew's carry
What answers crew's requests on `<label>/runner/<host>`, which crew's specs call the host's runner, SHALL be crew's carry on that host. crew SHALL read the branch as it read Boomdrive's runner's, in the same files and formats, and SHALL take each answer and place that Boomdrive's runner wrote there as its own.

#### Scenario: A piece's stage after the cutover
- **WHEN** Boomdrive's runner answered launch 3 of unit `a` and carried its place's status on `madswan/runner/deneb`, and crew's pass then writes the place's newer status there
- **THEN** `a`'s stage is read from the newer status, and launch 3 is answered once

### Requirement: Each request is answered once, in order
A pass SHALL carry each request the host's branch holds no answer for, in the order of their numbers, and a launch answered `held` again until it is answered otherwise. A request answered on the branch, by crew or by Boomdrive's runner, SHALL never be carried again.

#### Scenario: Requests the runner answered
- **WHEN** `madswan/runner/deneb` answers requests 1 to 7 and `requests.rec` holds requests 1 to 9
- **THEN** the pass carries request 8, then request 9, and nothing of 1 to 7

### Requirement: A launch is Flume's launch in the repository's kept folder
A pass SHALL carry a launch by `flume --json launch` with `--repository` the folder crew's teams file keeps for its `Repo`. It SHALL give each field the launch names as Flume's flag of it, each `Recipient` and then `crew` as recipients, the brief in a file removed once Flume answers, and the mark `crew:<label>/<n>`.

#### Scenario: A unit's launch
- **WHEN** request 8 launches unit `a` of `afterthought/crew` on `bolt/x`, recipient `madswan/planner`, priority 7, and the teams file keeps `afterthought/crew` at `/r/afterthought/crew`
- **THEN** Flume is run with `launch --repository /r/afterthought/crew`, its kind, name, base, priority and intent, `--recipient madswan/planner --recipient crew`, a `--brief-file`, and `--mark crew:madswan/8`

### Requirement: A launch whose repository is not kept is refused
A pass SHALL answer `refused` a launch whose `Repo` no kept folder of the host names, naming the repository, and one whose `Repo` names two kept repositories by one name, naming both. It SHALL make no folder and clone nothing.

#### Scenario: No kept folder
- **WHEN** request 8 launches work of `birch/tool` and the teams file keeps no `birch/tool`
- **THEN** request 8 is answered `refused`, naming `birch/tool`, and Flume is not run

### Requirement: A launch waits on the launches it names to land first
A pass SHALL answer `held` a launch whose `After` names a launch whose place has not landed, its words saying it waits on each such launch and where it stands, and SHALL carry it again at each pass until each has landed.

#### Scenario: A dependent launch
- **WHEN** request 9 names `After: 8` and request 8's place is live
- **THEN** request 9 is answered `held`, waiting on request 8, and Flume is not run for it; once request 8's place reads landed, the next pass launches request 9

### Requirement: A launch Flume already holds is not launched again
Before a launch, a pass SHALL read Flume's place of the launch's kind and name in its folder. Where that place's mark is `crew:<label>/<n>` or `boomdrive:<label>/<n>`, the pass SHALL answer the launch `launched` with that place and launch nothing. Where another mark is on it, it SHALL answer `refused`, naming the place.

#### Scenario: A launch made just before a pass stopped
- **WHEN** request 8 has no answer, and Flume holds the place `change--a` in its folder with the mark `crew:madswan/8`
- **THEN** request 8 is answered `launched` with that place, and no second launch is run

### Requirement: An act is Flume's command on its launch's place
A pass SHALL carry a retry, land, drop, priority, hold, message or confirm by Flume's command of that act on the place its `Of` launch was answered with. A land SHALL be a retry of the submission, and a hold `--waiting` for its `Bound`. An act whose launch has no place SHALL be answered `refused`, naming the launch.

#### Scenario: A land
- **WHEN** request 12 lands request 1, answered with the place `/p/bolt--x`
- **THEN** Flume is run with `retry /p/bolt--x --submission`

#### Scenario: A hold
- **WHEN** request 13 holds request 1 with `Bound: 604800` and its words
- **THEN** Flume is run with `hold /p/bolt--x --waiting --for=604800s --` and the words

#### Scenario: An act on a launch with no place
- **WHEN** request 14 drops request 9, answered `held` with no place
- **THEN** request 14 is answered `refused`, naming request 9

### Requirement: A drop of a place whose agent is not quiet is asked again with force
A drop that Flume refuses because the place's agent is not quiet SHALL stay unanswered, and the next pass SHALL ask it again with `--force`.

#### Scenario: An agent that is not quiet
- **WHEN** Flume refuses request 14's drop, its reason saying the agent is not quiet
- **THEN** request 14 has no answer, and the next pass runs `drop` with `--force`

### Requirement: Flume's exit decides the answer
A pass SHALL answer a request by Flume's or sluice's exit: 0 `launched` with the place Flume names, or `done`; 1 `refused` with the refusal's reason as given; anything else, or a command that could not run, no answer, said in one line and asked again at the next pass.

#### Scenario: Flume could not run
- **WHEN** Flume exits 2 for request 8
- **THEN** request 8 has no answer, the pass says why, and the next pass carries it again

#### Scenario: Flume refuses
- **WHEN** Flume exits 1 for request 8 with the reason `no stream madswan`
- **THEN** request 8 is answered `refused` with the words `no stream madswan`

### Requirement: A launch goes to the drive's cloud drive where the host knows it
A launch SHALL name `--drive` with the drive's cloud drive: its teams file's `cloud_id` where a `host.toml` of the host names it, else the drive those files name that registers the most of the drive's repositories. Where two tie or none registers one, it SHALL name none. Every write of the host's branch SHALL hold `drive.rec` giving that drive, else `local`.

#### Scenario: The drive that registers the most
- **WHEN** the drive `boomdrive` names no `cloud_id`, and the host's `host.toml` files register three of its repositories to `drv-a` and one to `drv-b`
- **THEN** each launch names `--drive drv-a`, and `drive.rec` gives `boomdrive` the target `drv-a`

#### Scenario: A tie
- **WHEN** `drv-a` and `drv-b` each register two of the drive's repositories
- **THEN** no launch names `--drive`, and `drive.rec` gives the target `local`

### Requirement: A pass reads each place that is not over, one at a time
A pass SHALL read each place whose last recorded status is not over by `flume --json status <place>`, one place at a time, and SHALL never ask Flume for every place. A place Flume no longer holds, or whose status Flume refuses, SHALL keep its last status until its work leaves the plan.

#### Scenario: A tidied place
- **WHEN** request 3's place last read landed, and Flume now holds no such place
- **THEN** the pass does not read it, and `places.rec` keeps its last status

#### Scenario: A live place
- **WHEN** request 8's place last read live
- **THEN** the pass runs `flume --json status` of that place alone, and records its status as Flume gave it where it changed

### Requirement: A pass confirms each end it has recorded
After its write, a pass SHALL read again each place the host's branch holds owing `crew` or `boomdrive` an end no pass has confirmed, and confirm each end Flume still owes, by `flume --json confirm` as that recipient, in Flume's order, so Flume keeps no record for either name forever. An end whose place Flume holds no more, or no longer owes, SHALL be settled with no confirm. A confirm refused or unrun SHALL be made again later; while a status could not be read, none.

#### Scenario: An end owed to the runner
- **WHEN** a place Boomdrive's runner launched owes `boomdrive` the end `k1`, and the pass has pushed the status that holds it
- **THEN** Flume is run with `confirm --recipient=boomdrive -- k1`

#### Scenario: A confirm refused
- **WHEN** Flume refuses a pass's confirm of `k1` as `crew`, and the next pass reads no new status
- **THEN** the next pass runs `confirm --recipient=crew -- k1` again, and the drive holds work to carry until it is confirmed

#### Scenario: An end on a place that is over
- **WHEN** the branch holds a place Boomdrive's runner recorded landed, owing `boomdrive` the end `k2` that no pass has confirmed, and Flume's status of it still owes `k2`
- **THEN** the pass reads the place's status again and confirms `k2` as `boomdrive`, and a later pass reads it no more

#### Scenario: A place Flume holds no more
- **WHEN** the branch's status of a place owes `boomdrive` the end `k3`, and Flume answers that no such place stands on the host
- **THEN** the pass runs no confirm, counts `k3` settled, and the drive holds no work to carry for it

#### Scenario: An end Flume owes no more
- **WHEN** the branch's status of a place owes `boomdrive` the end `k4`, and Flume's status of the place now owes it to no one of `crew` or `boomdrive`
- **THEN** the pass runs no confirm and counts `k4` settled

#### Scenario: A status that could not be read
- **WHEN** Flume cannot run for the status of a live place, and another place owes `crew` an end no pass has confirmed
- **THEN** the pass confirms no end, and a later pass confirms it

### Requirement: A role that runs as its kind is launched while it is wanted
For each role a drive runs `on-demand`, a pass SHALL launch the role's run, of the role's kind in the drive's own stream, while crew's rules read the role wanted and no run of it stands. It SHALL record the run by the role's address, and run `flume --json done` on it once its turn has delivered.

#### Scenario: A wanted role
- **WHEN** `madswan`'s planner runs on demand, an ask of it is pending, and no run of it stands
- **THEN** the pass launches one run of the planner's kind in the stream `madswan`, and records it in `places.rec` under `madswan/planner`

### Requirement: A preview is sluice's in the repository's kept folder
A pass SHALL carry a preview by `sluice preview <branch> <revision> --json`, and one marked `Done` by `sluice release <name> --json`, each in the repository's kept folder, and SHALL read each preview that stands by `sluice previews --json` there, recording each answer in `previews.rec`.

#### Scenario: A preview
- **WHEN** request 12 asks a preview of `bolt/x` at `abc1234` in `afterthought/crew`, kept at `/r/afterthought/crew`
- **THEN** sluice is run with `preview bolt/x abc1234 --json` in `/r/afterthought/crew`, and `previews.rec` holds its answer for request 12

### Requirement: A pass writes the host's branch in one commit
A pass SHALL write every file of `<label>/runner/<host>` it changed in one commit, `runner.rec` naming the host and crew's version, and push it with no force, a refused push applied again to the new tip (`state.1`). A pass that changed nothing SHALL push nothing.

#### Scenario: A first pass
- **WHEN** a pass runs on deneb for a drive whose state repository holds no `madswan/runner/deneb`, and nothing is due
- **THEN** it pushes `madswan/runner/deneb` with `runner.rec` naming deneb and crew's version, and `drive.rec` giving `madswan` the target `local`

#### Scenario: A refused push
- **WHEN** another write moves `madswan/runner/deneb` between the pass's fetch and its push
- **THEN** the pass makes its commit again on the new tip and pushes it

### Requirement: A pass raises the landings due after a report whose places changed
After a pass pushes a change of a place, it SHALL raise on the drive's machine each kit's landings card that holds a bolt due a land on proof, as `crew _reported` does. A raise refused SHALL stay owed on the host, and the next pass SHALL raise again. A pass that changed no place, with no raise owed, SHALL raise nothing.

#### Scenario: A bolt proven by the pass
- **WHEN** the pass records `q`'s one chore landed on `q`, `q` not marked to stay and its base place live
- **THEN** the pass raises `land/crew`, the kit of `q`

#### Scenario: A raise refused
- **WHEN** the pass's raise of `land/crew` is refused, and the next pass changes no place
- **THEN** the next pass raises `land/crew` again, and the raise is owed no longer once it succeeds

### Requirement: A pass carries nothing while a runner or another pass holds its lock
A pass SHALL hold crew's lock of the drive and, where the runner's data folder exists, the runner's lock `<data>/lock`, each taken with no wait. Where either is held, the pass SHALL carry nothing, write nothing and say which lock is held.

#### Scenario: Boomdrive's runner still runs
- **WHEN** a pass starts on deneb while Boomdrive's runner holds `~/.local/share/boomdrive/lock`
- **THEN** it carries nothing, writes nothing, and says that a runner holds the lock and carries the drive's requests

### Requirement: The follower starts a pass while the drive holds work to carry
For each drive whose machine is its host, the host's follower SHALL start `crew _carry <label>` after the drive's branch moves and at each tick, while the drive holds an unanswered request, a launch answered `held`, a place not over, a preview that stands, a role run wanted or standing, a raise owed, or an end neither confirmed nor settled. It SHALL never run two passes of one drive.

#### Scenario: A new request
- **WHEN** a write on deneb appends request 8 to `madswan`'s `requests.rec`
- **THEN** the follower's next refresh starts `crew _carry madswan` and does not wait for it

#### Scenario: An idle drive
- **WHEN** every request of `madswan` is answered, no place is live, no preview or role run stands, and every end owed is confirmed or settled
- **THEN** the follower's tick starts no pass

#### Scenario: A pass still running
- **WHEN** a pass of `madswan` still runs at the follower's tick
- **THEN** the follower starts no second pass of `madswan`

# Design

## Context

Read on 2026-12-18 at this change's base, `914d8702`, with Boomdrive at the tag crew's lock pins, `v0.64.1` (`a4541d48fc`). See the proposal's *Why* for what the change is for.

**How crew's work reaches Flume today.** A plan write appends a request to `requests.rec` on `<label>/main` (`runner.REQUESTS`, the acts `launch`, `retry`, `drop`, `priority`, `land`, `preview`, `confirm`, `hold` and `message`). Boomdrive's runner reads it on its own clock. Its crew part (`crates/boomdrive-crew`) turns each request into a want (`read.rs` `want`), and the runner's carrier (`crates/boomdrive/src/carry.rs`) runs Flume or sluice for it (`flume.rs` `launch_args` and `act_args`, `sluice.rs`). The runner answers on `<label>/runner/<host>`, in crew's formats (`runner.FILES`): `runner.rec`, `answers.rec`, `places.rec` (Flume's status of each place it launched, and each role's run), `repositories.rec`, `previews.rec` and `drive.rec`. After a report whose places changed, it runs `crew _reported <label>`. crew reads that branch and never writes it (`runner.host_read`, `plan.runners`, `plan.runner_tips`). About 240 requirements across 24 specs read "the runner" this way.

**What the runner does that crew relies on**, read from v0.64.1:

| Act | What the runner runs |
|---|---|
| launch | `flume --json launch --repository <clone> --kind --name --drive <drive> [--base] [--stream] [--priority] [--intent] --recipient <each> --recipient boomdrive [--hold-submission] [--brief-file <tmp>] --mark boomdrive:<label>/<n>`, held with "waits on …" while a launch its `After` names has not landed, and answered `launched` without a second launch where Flume's listing already holds a place under its mark |
| retry | `flume --json retry <place> [--stage <s>] [--words <w>] [--submission]` |
| land | `flume --json retry <place> --submission` |
| drop | `flume --json drop <place>`, and again with `--force` at a later pass after Flume refused it as its agent not quiet |
| priority | `flume --json priority <place> <n>` |
| hold | `flume --json hold <place> --waiting --for=<bound>s -- <words>` |
| confirm | `flume --json confirm --recipient=<role> -- <key>…` |
| preview | `sluice preview <branch> <revision> --json` in the clone, `sluice previews --json` for its listing, `sluice release <name> --json` for `Done` |
| message | none: v0.64.1 refuses it, "which crew's implementation does not read" |

The runner reads Flume's exit: 0 is the answer, 1 is a refusal with Flume's `reason`, and a Flume that could not run is no answer, asked again at the next pass. It names itself a recipient, `boomdrive`, so Flume keeps each place's record past its tidy until the runner confirms each end. It launches a role that runs as its kind while the role is wanted and no run stands, by crew's rules in `asks.py`, and declares the run done once its turn delivered (`roles.rs`). It takes `<data>/lock` for its whole life and refuses to start where another holds it (`run.rs` `lock`).

**How fast Flume answers on deneb**, measured 2026-12-18: `flume status --json` of every place took 50 seconds, and the same from flume host's socket 98 seconds; one place's `flume status --json <place>` took 0.24 seconds, and `flume list --json` 8 seconds. So no read of crew's can ask Flume for every place.

**The Nix side.** crew's flake carries the runner's module from Boomdrive v0.49.2 (`nix/modules/runner/`): its options, its rendered file, its launchd agent and systemd unit running `boomdrive run --config`, the signing of its copy, the link of its file, NixOS's keep step, and the runner's package in the system profile. The same module gives Flume each drive's stream, crew each drive's machine and state, crew's kept repositories, crew's Flume source and the launcher's entries. swancloud reads the runner's `logFile`, `package`, `settings` and command line in its own checks (`lib/boomdrive.nix`, `flake.nix`).

**Pages of `docs/architecture/` whose area this change touches:** `core.md`; `plan.md` (`plan.py`); `teams.md` (`plugin/bin/crew`, `crew.py`); `briefs.md` (`plugin/roles/`, `plugin/skills/`); `tests.md`; `docs.md`; `flake.md`.

## Goals / Non-Goals

**Goals:**

- No crew release installs or runs Boomdrive's runner, and the release that drops it carries every request of crew's into Flume itself.
- Every request is answered once, with the outcome Boomdrive's runner gave it, and every reader of `<label>/runner/<host>` reads as before.
- On a host where crew's release is live before the host's switch removes the runner, the two never carry at once.

**Non-Goals:**

- Renaming `<label>/runner/<host>`, `runner.py`, `nix/modules/runner/`, `services.boomdrive.accounts` or the word "runner" in crew's specs and code. A chore of its own does it.
- Making a host's clones or moving its views. The clones and views Boomdrive's runner made stay where they are.
- The attach and `boomdrive login` (the batch's other units), and swancloud's own change.
- Any change to Flume, sluice or Boomdrive.

## Decisions

### Decision 1: crew carries its own requests, keeping its records

crew takes in the runner's crew part: a pass reads the drive's requests and answers each one, as Boomdrive's runner did at v0.64.1. `requests.rec`, its descriptor and crew's rules over it stay as they are. So do the plan writes that append to it, and every decision over requests and readings in `runner.py`, `plan.py`, `asks.py` and `board.py`.

The pass writes `<label>/runner/<host>` itself, in the six files and the formats crew reads there now. `runner.rec` names the host and crew's version, and its `Since` is when the host's first pass of crew's wrote it. Each request Boomdrive's runner answered stays answered, and each place it launched keeps its record. So the release changes no reader, and a bolt in flight at the cutover carries on.

The specs keep the name "the runner" for what answers on `<label>/runner/<host>`. After this change, that is crew's carry on the drive's machine. The new capability `request-carry` says so, and a later chore renames the words.

Paths not taken:

- **crew runs Flume at each write and keeps no request log.** Each decision that reads requests and answers, about 240 requirements' worth, would read Flume's places by name instead. That is a rewrite of crew, not a transport change.
- **Answers and statuses on `<label>/main`.** Each change of a place's status would be a commit on the drive's branch, beside every plan write (`state.1`). The runner's branch took a commit every few seconds on busy days.
- **A branch of a new name.** The first pass would need to read the old branch for every answer the runner wrote, and every reader would read two branches.

### Decision 2: A pass runs on the drive's machine, started by the follower

`crew _carry <label>` runs one pass on the drive's machine, forwarded there from another host (`code.3`). The host's follower starts it for each drive whose machine is its host. It starts a pass at the refresh after `<label>/main` moves and at each tick of its clock, once a minute (`plan.12`). It starts one only while the drive holds work to carry, and never waits for it.

The drive holds work to carry when its records hold one of these:

- a request with no answer, or a launch answered `held`;
- a place whose last status is not over;
- a preview that stands;
- a role run that is wanted or stands;
- a raise of a landings card that a pass owes (Decision 8);
- an end a status on the host's branch owes `crew` or `boomdrive` that no pass has confirmed (Decision 6).

`runner.py` decides this from the branch and the requests the follower has read (`carry_due`, a function of facts, `code.7`). So an idle drive starts no process (crew-board, "With nothing moved, the follower starts nothing").

A write does not carry. It answers once its commit is made, as now (`code.9`). The follower sees the drive's cache move within a second and starts the pass. A pass that ends with a request still unanswered, because Flume could not run, is started again at the next tick.

Each pass takes crew's own lock for the drive, `~/.local/state/crew/carry-<label>.lock`, with no wait. A pass that finds the lock held carries nothing and says so. The holder writes its commit on the newest tip of the host's branch (`plan.land`), and a request the holder did not read is carried by the pass the follower starts at its next tick.

Paths not taken:

- **The write carries its own requests.** A start launches a whole bolt, and a launch can take seconds, so a start could pass an agent's two minutes (`code.9`). Every end-to-end test that appends a request would also run stub Flume.
- **A service of its own for the carry.** `state.4` and `roles.6` rule out a daemon a tool requires. The follower already runs as the host's job, or in the rail tab where no job runs it, never two and never none.

### Decision 3: A pass carries nothing while Boomdrive's runner runs

The runner holds `<data>/lock` for its whole life, `<data>` being `$XDG_DATA_HOME/boomdrive` where that variable is an absolute path, else `~/.local/share/boomdrive` (`run.rs` `lock`). A pass takes that lock too, by `flock` with no wait, for as long as it runs, where the folder exists. Where it cannot take it, it carries nothing, and says that a runner holds the lock and still carries the drive's requests. A runner that starts while a pass holds the lock refuses to start, and its service starts it again 30 seconds later.

So on a live host, where crew's new release runs minutes after it lands but the host's switch still runs the runner, only the runner carries until the switch. After the switch, no runner runs and crew carries. Either way, one process carries at a time, and each reads the branch's answers before it acts, so no request is carried twice.

This is a guard for the cutover alone. It stays harmless once no host runs a runner, and a chore of its own removes it.

### Decision 4: Each act is the command Boomdrive's runner ran

`carry.py`, a new module of decisions (`code.7`, `code.1`), gives each request's command line and reads its answer. Each answer has the runner's outcomes:

- A launch is `flume --json launch` as the table in *Context* has it, with three changes:
  - its folder is the one crew's teams file names for the repository, `repositories.<address>.dir`, or for a cloud drive `<clones>/<owner>/<name>` (cloud-drives);
  - it names crew's own recipient, `crew`, beside its own, in place of `boomdrive`;
  - its mark is `crew:<label>/<n>`.
- A launch whose `Repo` no kept folder of this host names is refused, naming the repository. A `Repo` that names two kept addresses by one name is refused, naming both.
- A launch whose `After` launches have not all landed is answered `held`, "waits on" each with where it stands, and carried again at each pass until they have.
- Before a launch, a pass asks Flume for the place of the launch's kind and name in its folder, `flume --json status <kind>--<name> --repository <folder>`, the kind without its source or version. Where that place's `mark` is the launch's, `crew:<label>/<n>`, or the runner's, `boomdrive:<label>/<n>`, it is the launch's place: it is answered `launched` with no second launch. A place there under another mark is not taken, and the launch is refused naming it (`read.4`). `flume list` gives no mark, so it is not read.
- A retry, a land, a drop, a priority, a hold and a confirm run as the table has them, on the place their `Of` launch was answered with. An act whose launch has no place is refused, naming the launch.
- A drop Flume refuses as its agent not quiet stays unanswered. The next pass asks again with `--force`.
- A message runs `flume --json message <place> <words>`. Boomdrive's runner refused it, so this is new.
- A preview runs sluice in the repository's kept folder as the table has it.

Flume's or sluice's exit decides the answer:

- **0:** `launched` with the place Flume's answer names, or `done`.
- **1:** `refused`, with the `reason` of the refusal as given.
- **Anything else, or a command that could not run:** no answer. The pass says it, and the next pass asks again.

Each call runs with `FLUME_RECIPIENT` unset. A brief goes in a temporary file, removed once Flume answers.

### Decision 5: The drive a launch goes to

A launch names `--drive` only where its drive's cloud drive is known, and `drive.rec`'s `Target` is that drive, else `local`, written at every write of the host's branch as Boomdrive's runner wrote it (`write.rs` `Texts`). This is Boom `a-launch-goes-to-the-cloud-drive-its-repositorys-drive-names@0d79d007b3e0`:

- the drive's `cloud_id` in crew's teams file, where an attachment of the host, a `host.toml`, names it;
- else the drive among those the host's attachments name that registers the most of the drive's repositories (`crew.registered`);
- none where two tie, or where none registers one.

crew reads the `host.toml` files at each pass (`crew.host_tomls`), as the runner read them.

The runner's own account's `cloud_id` of a listed drive is not read: no host sets one (swancloud names none, its `flake.nix` on 2026-12-18), and crew's teams file names a drive's `cloud_id` only in the cloud form.

### Decision 6: What a pass reads of Flume, and what it confirms

A pass reads each place whose last status is not over by `flume --json status <place>`, one place at a time. The pass records the place's status as Flume gave it, where it changed. A place Flume no longer lists keeps the last status recorded, until its work leaves the plan, as the runner kept it. A place whose status Flume refuses keeps its last status, and the pass says why.

Each launch names `crew` as a recipient, so Flume keeps each place's record past its tidy until crew confirms its ends. After its write, a pass takes each end owed to `crew` or to `boomdrive` in a status the host's branch holds, over or not, that no pass has confirmed or settled. The branch holds only statuses a pass pushed, so each is an end crew has recorded. The pass reads each place owing one again by `flume --json status <place>`, unless it read it already that pass:

- where Flume's status still owes the end, the pass confirms it, by `flume --json confirm --recipient=<name> -- <key>…`, one call for each name, in the order of the host's feed (`asks.owed_to`, each end's `number` in the status just read);
- where Flume no longer owes it, or holds no such place (exit 1: "no place … stands on this host", Flume `status.rs` `Engine::status`), the pass settles it with no confirm.

Flume refuses a confirm of a key it no longer holds ("no delivery is recorded under K", Flume 0.55.0), and does not count it confirmed. On deneb on 2026-12-18, every one of the 157 places on `boomdrive/runner/deneb` whose recorded status owed `boomdrive` an end was no longer held by Flume, and 47 of those ends had no feed number. Confirming from the recorded statuses alone would stall at the first stale key, and the drive would be due forever. The runner's ends Flume still owes are confirmed by the same pass, so no record the runner left is kept forever.

What a pass confirmed or settled is kept on the host, `~/.local/state/crew/carry-<label>.confirmed`, each key while the branch's statuses still owe it, so a place is read again only while one of its ends is neither. A confirm Flume refuses, or that could not run, is said and made again by a later pass, and the drive holds work to carry while an end is neither (Decision 2). Flume takes a confirm of a key at or before the recipient's position as confirmed already and writes nothing (`deliveries.rs` `confirm`), so a key sent twice or a lost file costs one more read of each place owing.

Flume takes a confirm as delivering every earlier end owed to that recipient in its store. Boomdrive's runner read Flume's whole listing before it confirmed, and confirmed nothing where it could not read it. A pass reads one place at a time, so where it could not read a place's status, Flume not running or not answering, it confirms nothing that pass: a later key would deliver an end of that place crew has not recorded. A place Flume holds no more has no end crew could lose, and stops no confirm.

### Decision 7: A role that runs as its kind

For each role of a drive whose `runs` names `on-demand`, a pass launches the role's run while `asks.wanted` says the role is wanted and no run stands, as the runner did (`roles.rs`). The run is of the role's kind from its record, in the drive's own stream, and its mark is `crew:<label>/<role>/<k>`. The pass records the run in `places.rec` by the role's address. It runs `flume --json done <place>` once the run's turn has delivered.

No drive runs a role on demand on 2026-12-18 (every teams file's `runs` is `standing`), so this keeps the capability as it stands.

### Decision 8: The pass writes the branch, then raises the landings due

A pass makes one commit on `<label>/runner/<host>`, holding every file it changed, by crew's one way of writing a branch (`plan.land`, `state.1`). The commit is pushed with no force; a refused push is applied again to the new tip. The commit's subject names the requests answered and the places whose status changed, and ends ` (crew)`. A pass that changed nothing pushes nothing.

After a pass whose push changed a place, the pass raises each kit's landings card due a land on proof, by `plan.reported`'s steps, in the same process (rail-cards). A raise refused is owed: the pass writes `~/.local/state/crew/carry-<label>.owed`, and the next pass raises again and removes the file once the raise succeeds, as the runner's crew part kept a run owed after a failure (`reported.rs`). `crew _reported <label>` stays as a command, for a person to run by hand.

### Decision 9: crew's flake runs and installs no runner

`nix/modules/runner/darwin.nix` and `nixos.nix` lose these:

- the agent `boomdrive` and the unit `boomdrive`;
- the runner's package in `environment.systemPackages`;
- the rendered file and its link;
- the signing step;
- NixOS's keep step;
- the hosted plane's assertion of systemd 256.

`options.nix` loses `package` and `logFile`. Each is a removed option, so a host that sets one fails evaluation, naming it and saying crew carries its requests itself. The rest stays as it is:

- `accounts` and its checks of repositories and drives;
- `settings.repository_root`;
- `dataDir`, now `<home>/.local/share/boomdrive` alone, since no job of the runner's has an environment;
- `cloneDirs`, crew's kept repositories, the drives' streams to Flume, crew's drives, crew's Flume source and the launcher.

Each key the runner's file alone read, a key of `settings` but `repository_root` and a drive's `cloud_id`, is said in one warning naming it as read by nothing. So swancloud's next pin evaluates, and its operator sees what to remove. The checks that kept a secret out of the runner's file in the Nix store go with the file.

An account's `control_plane` stays read, and is warned of by nothing. Where an account names `crew`, the checks hold that each drive crew's settings set up is named under an account, and that an account holding one names its state repository. A host that writes its own accounts names the control plane where they hold: swancloud gives each account `crew`, `hosted` or none, none on a host whose crew settings name drives that no account of its own holds (`modules/boomdrive-set.nix` on 2026-12-18). Run for every account, the checks would fail that host's next pin. `host.nix` names no control plane and needs neither check: it gives every drive of crew's settings an account with the host's state repository.

`host.nix` stops giving an account a `control_plane` and a cloud drive its `cloud_id`. crew's teams file keeps the drive's `cloud_id` as it is.

Two steps of `host-activate.sh` take the place of `link` and `keep`:

- **`unlink`:** on both platforms, it removes `~/.config/boomdrive/config.toml` where it is a link into `/nix/store`, saying so, and leaves anything else there.
- **`stop`:** on NixOS, as the set's user, it stops `boomdrive.service` where its main process runs, saying so. NixOS stops no user unit that a configuration no longer declares.

nix-darwin unloads an agent the system no longer declares, so the Mac needs no step.

The flake's own words, and its input comments, stop saying it adds the runner. `a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa`, proposed by this change, says the same.

Path not taken: removing every option the runner's file read, so a host that sets one fails evaluation. swancloud's pin would then need its configuration changed in the same bump as its checks. A warning tells the operator the same and moves nothing at once. A chore removes the keys once no host sets them.

### Rules relied on

`code.1` (`carry.py` imports the standard library alone), `code.2`, `code.3`, `code.7`, `code.9`, `state.1`, `state.2`, `read.1`, `read.3`, `read.4`, `read.5`, `roles.2`, `roles.4`, `plan.1`, `plan.12`, `plan.18` (crew reads `origin/main` in the clone as sluice host last fetched it), `flake.1` to `flake.3`, `tests.4`, `tests.10`, `tests.11`, `docs.2`.

### Rules this design departs from, for the design agent to amend after the landing (`docs.7`)

- **`state.4`.** The follower starts passes that act on Flume and write a branch, beside the frames it writes. The follower's job is the host's one loop, and the carry needs one.
- **`state.5`.** crew pushes `<label>/runner/<host>` as well as `<label>/main`. The branch was the runner's, and crew now writes it.
- **`roles.5`.** crew holds the carry into Flume, a mechanism the runner held. No tool of the family holds it once the runner goes (`a-host-has-no-runner`).
- **`roles.7`.** A role that runs as its kind is launched by crew's pass, where the runner launched it. `flume wake` would need the role's run declared in crew's Flume source, and no drive runs a role on demand.
- **`roles.9`.** No thin runner keeps a host's repositories, and crew carries a drive's work on the drive's machine, which crew names. The runner is gone (`a-host-has-no-runner`).
- **`plan.18`'s clause on the runner's view.** No one moves the views the runner made.

## Risks / Trade-offs

- **[A host with no follower job carries only while a rail tab is open]** → Every crew host runs the follower as a job: the host module's `crew-follow`, or swancloud's. `crew _carry <label>` carries by hand.
- **[A new host has no clone to launch in]** → A launch whose repository no kept folder names is refused, naming the repository, and nothing is made (`read.1`). No tool of the family makes a host's clone once the runner goes. This is a need of the family's design, told to the caller of this stage, and not built here.
- **[Places launched just before a pass stops are launched twice]** → Before each launch, the pass reads the mark on Flume's place of the launch's kind and name (Decision 4).
- **[A pass reads Flume slowly on a busy host]** → It reads only the places whose last status is not over, one each, at 0.24 seconds a place on deneb. It never asks for every place.
- **[The host's views stop moving]** → crew reads only `origin/main` there, as sluice host fetches it (`plan.18`). A person browsing a view sees it where the runner last put it.
- **[`host-runner`'s Purpose still names the runner's file and service]** → A delta cannot change a Purpose. The words chore that renames "runner" edits it too.
- **[The specs keep the word "runner"]** → `request-carry` says what the word names after this change.

## Migration Plan

1. The landing goes live on a live host minutes after it lands. The runner still holds its lock there, so crew carries nothing until the host's switch (Decision 3).
2. The host's switch to a pin of crew's flake that holds this change stops the runner: nix-darwin unloads its agent, and the `stop` step ends NixOS's unit. The `unlink` step removes crew's link of the runner's file. The next pass of the host's follower carries every request the runner left unanswered.
3. On a released host, the switch brings crew's carry and the runner's removal together.

To roll back, move the pin back. The runner starts and takes its lock, and crew's live carry, where crew is live, carries nothing while it runs.

## After deploy

None. Every step a host takes is code in this change, run by its switch: the runner's agent unloaded, the `stop` and `unlink` steps, and the follower's first pass. Moving swancloud's pin is swancloud's own change, gated by its own checks, and not a step of this change.

## Task notes

**1.1** `plugin/lib/carry.py`, new, the standard library alone. Functions of facts:

- `argv(request, launch, place, kept, drive, label)`: the command line of each act, as Decision 4 and the table in *Context* give it, `flume` first and `--json` before the subcommand. A preview's argv carries the folder it runs in.
- `answer(act, exit, stdout, stderr)`: one of these:
  - `("launched", place, None)`, the place from Flume's answer's place location;
  - `("done", None, None)`;
  - `("refused", None, reason)`, the reason of `{"refused": {"refusal": {"reason": …}}}` as Flume prints it on exit 1, and sluice's error message for a preview;
  - `None` for any other exit, or a drop refused as not quiet (`"not quiet" in reason`).
- `held(request, requests, reading)`: the "waits on …" words where an `After` launch has not landed, else `None`.
- `marked(status, label, n)`: from Flume's status of the place `<kind>--<name>`, its location where its `mark` is `crew:<label>/<n>` or `boomdrive:<label>/<n>`, a refusal naming the place where another mark is on it, and `None` where Flume holds no such place.
- `folder(repo, kept)`: the kept folder of a request's `Repo` by address, or by name where one kept address has it; a refusal naming the repository where none does, or both where two do.
- `recipients(given)`: the request's own, then `crew`.

Cases in `tests/py/test_carry.py`, one for each act and each outcome. Port the cases of Boomdrive's `flume.rs` and `read.rs` tests at v0.64.1 for the same lines.

**1.2** `carry.py` `drive_of(teams_drive, files)`: Decision 5. `files` is what `crew.host_tomls` answers. The result is the cloud drive's id or `None`, and `drive.rec`'s `Target` is that id or `local`. Cases in `tests/py/test_carry.py`: `cloud_id` named by an attachment; `cloud_id` named by none; the most registered; a tie; none registering one.

**1.3** `carry.py` `report(reading, answered, statuses, now, host, version, kept, previews, runs)`: the six files' new texts, each with `runner.py`'s descriptor byte for byte. It answers only the files that changed, and `None` where none did. `runner.rec`'s `Since` is kept from the reading. A place Flume no longer lists keeps its status. A place whose work has left the plan is left out, as the runner left it out (`write.rs` at v0.64.1). `drive.rec` is written at every write (Decision 5). Cases: a first pass on a host with no branch writes `runner.rec` and `drive.rec` alone; an answer is added and nothing else changes; a status changes; a tidied place keeps its last status.

**1.4** `carry.py` `confirms(statuses, confirmed)`: the keys owed to `crew` and to `boomdrive` in every status the host's branch holds (`statuses`), less those a pass has confirmed (`confirmed`, by name), in Flume's order, by `asks.owed_to`. Cases: an end owed to each name; nothing owed.

**1.5** `carry.py` `role_runs(…)`: Decision 7, from `asks.wanted` and `runner.role_run`. The answers are a launch of the role's kind in the drive's stream, with its mark; `done` once its turn delivered; or nothing. Port `roles.rs`'s cases at v0.64.1.

**1.6** `runner.py` `carry_due(requests, reading, plan, owed, wanted, host, unconfirmed)`: Decision 2's conditions, `owed` whether the drive's `.owed` file stands, and `unconfirmed` whether an end is not confirmed (Task notes 1.7). Cases in `tests/py/test_carry.py`: each condition alone, and an idle drive.

**1.7** `carry.py`, Decision 6: `owed_ends(statuses)`, each recipient's keys in feed order; `confirms(statuses, confirmed)` over it, the ends neither confirmed nor settled; `owing(held, confirmed)`, those ends by place; `settle(held, confirmed, fresh, gone)`, from Flume's statuses read again (`fresh`) and the places it holds no more (`gone`), the ends to confirm in the fresh feed's order and those settled, an end of a place in neither, or whose fresh status gives no `ends`, being neither; `still_confirmed(statuses, confirmed)`, what a pass keeps, each key the statuses still owe; `confirmed_of(text)`, the kept file read back, nothing where it is absent or does not read. `runner.carry_due` takes `unconfirmed`, which `plan.carry_due_here` reads from the host's branch and the file. Cases in `tests/py/test_carry.py`: an end confirmed is given no more; an over place's end is given; the places owing; an end still owed is confirmed and one owed no more settled; an end of a place Flume holds no more settled; an end of a place not read, or read with no `ends`, neither; the fresh feed's order; what a pass keeps; the file read back and a bad one; an end not confirmed is due.

**1.8** `carry.report` writes `drive.rec` at every write (Decision 5). Cases: a first pass writes `runner.rec` and `drive.rec`; a branch with no `drive.rec` takes one at its next write.

**2.1** `plan.py` `carry(fleet, label)`, the pass, and `crew _carry <label>`:

- it is forwarded to the drive's machine (`code.3`), and refused elsewhere when ssh fails;
- crew's lock, then the runner's (Decision 3), each `fcntl.flock(LOCK_EX | LOCK_NB)`;
- one fetch of `<label>/main` and `<label>/runner/<host>` (`tip_of`, `runner_tips`);
- the reads: the plan, `requests.rec`, the branch (`runners`), the teams file, `host_tomls`;
- for each unanswered launch, `flume --json status <kind>--<name> --repository <folder>` first (Decision 4);
- each unanswered request in order, then each `held` launch; each place not over by `flume --json status <place>`; each standing preview's listing; the role runs;
- one `land(repo, f"{label}/runner/{host}", None, make)`; then the confirms (Task notes 2.6); then, where a place changed, `reported`'s steps.

Each process goes through crew's one way of running a tool, with the family's limits. The pass takes its tool calls and its branch write as arguments, so `tests/py/test_carry.py`'s `pass` cases run it in-process with fakes that record each call and answer as scripted: a launch, a refusal, an unrun Flume, a held launch carried once its `After` lands, and an act on a launch with no place. Wire `_carry` in `plugin/bin/crew` beside `_reported`, and parse it in `plan.py`'s parser.

**2.2** `tests/contract/test_carry.py`: the branch write against a bare remote in a scratch folder.

- A first write makes `<label>/runner/<host>`.
- A push refused because the branch moved is applied again on the new tip.
- Two locks held by another process make the pass carry nothing. Hold one with a real `flock` from a child process.

**2.3** `tests/stubs/flume` answers `launch`, `retry`, `drop`, `priority`, `hold`, `message`, `confirm`, `done` and `status <place>`, with `--repository` or without, from `$HOME/.stub-flume/`. Each call is logged as now. Each scripted answer is `<subcommand>.json` with its exit in `<subcommand>.exit`, defaulting to 0 and `{}`. `status --json` alone answers as now. `tests/stubs/sluice` answers `preview`, `previews --json` and `release` the same way. Each stub's header says what it answers.

**2.4** `tests/t-carry.sh`, new, one case per wiring (`tests.12`):

- `crew _carry <label>` on a drive with a start's launches carries each by stub flume in order, names `crew` and the mark, and pushes `answers.rec` and `places.rec` on `<label>/runner/<host>`;
- a second run carries nothing;
- with `<data>/lock` held it carries nothing and says so;
- a plan write that appends a request pushes nothing to `<label>/runner/<host>`.

Its `# Reads:` line names `plugin/lib/carry.py`. Run `tests/moon-tasks` and commit `tests/moon.yml`.

**2.5** README, `plugin/skills/crew/SKILL.md` and the usage header of `plugin/bin/crew` (`docs.2`) say that crew carries a drive's requests into Flume on the drive's machine, by the host's follower or `crew _carry`, and answers on `<label>/runner/<host>`. They also say that a pass carries nothing while Boomdrive's runner holds its lock. The usage lists `crew _carry`. `plugin/skills/setting-up-crew/SKILL.md`'s last line says the drives' code is in the repository root and drops "kept current by the runner" (host-setup). The briefs in `plugin/roles/` that say the runner takes or launches work say crew's carry does. No check reads Markdown (the family's principle 16), so the usage's `_carry` line is what `tests/t-docs.sh` and `tests/t-help.sh` read.

**2.6** `plan.carry_pass`, after its write, pushed or not, reads again each place `carry.owing` gives over the places the branch holds after it, unless its status loop read it (exit 0 into `fresh`, exit 1 into `gone`), settles and confirms what `carry.settle` gives, one `flume --json confirm` for each name, and says how many ends it settled; a name whose confirm exits other than 0 is said and its keys stay unconfirmed; where a status read exited other than 0 or 1, it confirms nothing and says which place. It hands `carry.still_confirmed` to `tools.keep`, which writes `carry-<label>.confirmed` as JSON, or removes it where nothing is kept; `carry_facts` reads it back by `carry.confirmed_of`; `carry_key` holds its text, so the follower reads whether the drive is due again once a pass confirmed. Cases in `tests/py/test_carry.py`'s `pass`: the ends confirmed are kept and not sent again; a refused confirm is sent again at the next pass; an end the runner left on a place over is read again and confirmed where Flume still owes it, and read no more after; an end whose place Flume holds no more is settled with no confirm, and the drive is due no more; an end Flume owes no more is settled with no confirm; nothing is confirmed while a status could not be read, and a place Flume holds no more stops nothing.

**2.7** The words that said crew never writes the host's branch say crew's carry writes it: `runner.py`'s module docstring and the comment of `REQUESTS`, which opens new `requests.rec` files alone (`in_step` keeps a branch's own comment), and `plan.beside`'s docstring.

**3.1** `board.py` `Follower`: at each refresh after a drive's `<label>/main` moved, and at each tick, for each drive whose machine is `crew.this_host()` and where `runner.carry_due` holds, start `crew _carry <label>` with no wait. Use `Popen`, output to the follower's log, one at a time for each drive, and never two. Cases in `tests/py/test_board.py`, with the start stubbed: a due drive is started once; a drive whose pass still runs is not started again; an idle drive starts nothing; a drive of another machine starts nothing.

**3.2** The pass raises the landings due after a push whose places changed, by `reported`'s steps, and keeps a refused raise owed in `~/.local/state/crew/carry-<label>.owed` (Decision 8). A decision of facts, `carry.raise_due(changed, owed)`, says whether to raise. Cases in `tests/py/test_reported.py`: a changed place; an unchanged one; an owed raise with no change. `reported`'s and `_reported`'s docstrings say crew's carry runs them.

**4.1** `nix/modules/runner/darwin.nix`, `nixos.nix`, `options.nix`, `accounts.nix` (drop `fileOf`) and `data-dir.nix`, as Decision 9 has them. Use `lib.mkRemovedOptionModule` for `package` and `logFile`, and `warnings` for the keys read by nothing. Update the cases under `nix/tests/`:

- `runner-darwin.nix` and `runner-nixos.nix`: no agent or unit `boomdrive`, no runner in `environment.systemPackages`, no signing step of the runner's;
- `runner-file.nix`: gone, with `nix/tests/files/runner/*.toml`;
- `runner-values.nix`: the removed options fail, naming crew's carry, and each runner-only key gives its warning;
- `runner-folders.nix`: `dataDir` under the home alone.

**4.2** `nix/modules/host.nix` gives no `control_plane` and no account `cloud_id`. `nix/modules/host-activate.sh` gets `unlink` and `stop` in place of `link` and `keep`, with its header's usage. The NixOS user activation runs `unlink` first and `stop` last; nix-darwin's runs `unlink`. Cases in `nix/tests/host-activate.sh`: `unlink` removes a store link and leaves a file and a link elsewhere; `stop` stops a running unit as its user and does nothing as another user. Cases in `nix/tests/host-darwin.nix` and `host-nixos.nix`: the accounts with no `control_plane` or `cloud_id`.

**4.3** `flake.nix`'s comments and description, and the header comments of `nix/modules/runner/*.nix`, `host.nix` and `host-darwin.nix`, say crew's flake runs no runner, and cite `a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa`. `nix/tests/companions.nix` and `default.nix` pass as before.

**4.4** README's bullets on `darwinModules.boomdrive-crew` and `nixosModules.boomdrive-crew` say what host-runner and crew-flake now say: the set's switch turned on with an account for each drive and no control plane, the runner's options' module's options, its checks and warnings, the `unlink` and `stop` steps, and no agent, unit, file, link, signing or package of the runner's. The State section says what a pass confirms (Decision 6), that the drive holds work to carry while an end is not confirmed, and that `drive.rec` is written at every write (Decision 5). The header of `nix/modules/runner/drives.nix` drops "which runs the runner". No check reads Markdown, so `tests/suite t-docs` is the README's check (Task notes 2.5).

**4.5** `nix/modules/runner/options.nix` keeps its two checks under an account naming `crew`, drops `control_plane` from the keys warned of, and says so in its header and the option's description (Decision 9). Cases in `nix/tests/runner-values.nix`: no warning names `control_plane`; a drive no account names fails under an account naming crew and evaluates where none does; an account naming crew with a drive crew's settings set up and no state repository fails, naming its `state_repository`, and evaluates under `hosted`.

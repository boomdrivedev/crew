# Design

## Context

See proposal.md, Why.

`crew-role <label> <role>` starts a drive's standing main-level role. `crew.py launch_shell` prints shell assignments (`CWD`, `NAME`, `LABEL`, `ROLE`, `LAUNCH`, `args`), and `crew-role` evals them and exports `CREW_AGENT`, `CREW_LABEL`, `SLUICE_AGENT`, `CREW_ROLE` and `CREW_LAUNCH` before it runs `claude` (`teams.6`). The start already fetches the drive's state branch once, through `resolve` → `launch` → `kits_on` → `plan.kits_read` → `plan.tip_of`. That fetch brings every `<label>/runner/*` branch with it (`plan.beside`), so a runner's report at the tip the start fetched costs no second fetch (`plan.12`).

A runner writes `<label>/runner/<host>` in the drive's state repository, and crew reads it and never writes it (`state.5`, `roles.9`). `runner.rec` holds one `Runner` record: `Host`, `Version` and `Since` today (`runner.RUNNER`, Boomdrive's `crates/boomdrive-crew/src/write.rs`). `runner.host_read` reads the branch's files into one reading per host, with `why` set where it cannot read them.

Boomdrive's unit `the-runner-reports-the-cloud-drive-each-configured-drive-goes-to`, on boomdrive's main at `f51f266a`, has the runner write `drive.rec` at every write of its branch: one `Drive` record naming the crew drive the branch's label names, as `Drive`, and the drive its launches go to, as `Target`: the cloud drive's id where an attachment of the host names it, else `local`. Where the runner's configuration names no drive by the label, `drive.rec` holds its descriptor alone. That is the outcome of `a-launch-goes-to-the-cloud-drive-its-repositorys-drive-names@6a5a95484541`, which the runner alone computes from its configuration, its kept links (`drive-links.json`) and the host's attachments. `runner.rec` keeps its one `Runner` record as it was. Boomdrive proposes the descriptor, `DRIVE` in `crates/boomdrive-crew/src/write.rs`, for crew to hold byte for byte, as crew holds the runner's other descriptors.

boom reads `BOOM_DRIVE` when a command names no `--drive` (`boom-takes-its-drive-from-drive-boom-drive-or-local@e388e3fec8b2`). An agent's boom commands, Boom's session hook and Boom's MCP server all run as children of the agent's `claude`, so they inherit its environment.

crew's SessionStart hook (`plugin/hooks/session-start`) records a crew agent's session in `~/.local/state/crew/sessions/<id>`. When herdr resumes the session without crew's environment, the hook gives `CREW_AGENT`, `CREW_LABEL` and `SLUICE_AGENT` back through `CLAUDE_ENV_FILE`, on the main level's host alone (`main-level`, `crew.identity_withheld`).

The areas this touches are `teams.md` (`plugin/bin/crew-role`, `plugin/lib/crew.py`), `tests.md` (`tests/`) and `docs.md` (README, `openspec/`). `plugin/lib/runner.py` and the runner reads in `plugin/lib/plan.py` are under `plan.md`. Rules relied on: `roles.5`, `roles.9`, `read.1`, `read.2`, `state.5`, `plan.12`, `code.2`, `code.4`, `code.7`, `code.8`, `teams.6`, `teams.9`, `teams.19`, `docs.2`, `docs.7`, `tests.4`, `tests.10`, `tests.11`.

## Goals / Non-Goals

**Goals:**

- Each standing main-level agent reads and writes the Boom store of the drive that its drive's places write to, as the runner on its host names that drive.
- One owner for the choice of the cloud drive: the runner. crew reads the runner's report and decides nothing from the runner's configuration, its links, the attachments or a place's status (`roles.5`).

**Non-Goals:**

- On-demand roles. Their runs are Flume places that the runner launches with `--drive`, and Flume's unit `an-agents-settings-give-it-its-places-drive` gives a place's agent its drive. crew sets nothing for them.
- `BOOM_REPOSITORY`. The brief names only the drive.
- A restart when the reported drive changes. A change reaches an agent at its next start (Decision 5).
- The teams file, crew's module or its flake. No `cloud_id` key comes to crew's drive (Decision 1).
- The agents' bands. Nothing that crew models changes (`code.8`).

## Decisions

### 1. crew reads the runner's report, never the configuration

The value comes from `drive.rec`'s `Target` on the branch of the runner on the drive's machine. The design agent ruled this on 2026-12-07, answering this stage's question: "(a). The runner owns the choice of the cloud drive … so the runner reports it and crew reads that report; crew never decides it a second time."

Not taken:
- `cloud_id` from `services.boomdrive.accounts`, given to crew's drive by `crew-drives.nix` as it gives `machine` and `state`. It misses a drive linked by name, which is every drive on deneb, and a drive whose host is not attached. Every deneb agent would get `local` while the drive's places write `boom_32eaa027-…`.
- crew reading `drive-links.json`, the config and `host.toml` itself. That builds the runner's mechanism a second time (`roles.5`) and reads another tool's private state.
- The newest place's `drive` in `places.rec`. A crew drive's repositories can belong to several configured drives (afterthought's crew drive keeps `madswan-dev/*`, which the runner gives to madswan). Past places also name the drives of past links: afterthought's places on deneb name four.

### 2. The runner on the drive's machine, at the start's own fetch

The agent runs on the drive's machine (`crew-role` refuses elsewhere, `main_elsewhere_said`), and boom opens that machine's store. So the runner that names the drive is that machine's, `<label>/runner/<machine>`. Another host's runner is never read for it.

The read takes the runner tips that the start's fetch brought (`plan.runner_tips`, whose `tip_of` the process already holds), cats `runner.rec` and `drive.rec` at the machine's tip in one `cat-file`, checks each with recfix as every runner file is checked (`plan.read_checked`), and parses them. It reads no other file of the branch. `runner.rec` says that a runner answers on the branch, as every reading of a runner checks; `drive.rec` holds the report. A broken `places.rec` hides that host's work on the board (`read.3`) but does not stop an agent's start, which depends only on those two files.

Not taken: `plan.runners`, which reads and checks every file of every host's branch. A start needs two small files of one host, and `places.rec` runs to megabytes on a busy host.

### 3. One decision, from plain facts

`runner.FILES` gains `drive.rec`, and `runner.host_read` gains `drive`: the `Target` of `drive.rec`'s `Drive` record, or `None` where the branch holds no `drive.rec` (a runner older than the report) or a `drive.rec` with no `Drive` record (a runner whose configuration names no drive by the label). A `drive.rec` holding more than one `Drive` record, or one naming another drive, cannot be read, as a `runner.rec` naming another host cannot. This is the `drive-state` requirement, and every reader of a runner gets it.

A new decision in `runner.py`, `boom_drive(label, host, tip, files, refused)`, starts no process and calls no tool (`code.7`):

| Facts | Answer |
|---|---|
| `tip` is `None`: the machine has no runner branch for the drive | `local` |
| `host_read` gives a `why`: `runner.rec` or `drive.rec` refused by recfix, `runner.rec` missing or holding other than one Runner record naming the host, or `drive.rec` holding more than one Drive record or one naming another drive | `Refusal` naming the why (`read.1`, `code.2`) |
| `drive` is `None`: the runner reports none, with no `drive.rec` or no `Drive` record in it | `local` |
| `drive` does not match `crew.NAME` (`code.4`) | `Refusal` naming the host, the branch at its tip and the value |
| otherwise | the value as written |

`local` where nothing reports a drive is the design agent's ruling ("with local where the runner reports none or no runner carries the drive"). It is boom's own default too, so a missing report gives the agent what boom gives it with no variable. A branch that exists and cannot be read is refused rather than read as `local`. crew cannot tell what the runner reported, and `read.1` rules out a guess. A start already refuses so when Flume's answer cannot be read.

### 4. crew-role exports BOOM_DRIVE

`launch_shell` adds `BOOM_DRIVE=<value>` to its assignments, quoted with `shlex.quote` (`teams.9`). It reads the value after `resolve`'s fetch and before Flume's wait, so a refusal starts no wait. `crew-role` exports `BOOM_DRIVE` beside `CREW_AGENT` and the rest. A start with `resume` reads the value again: a resumed conversation takes the drive as it stands at that start.

`crew-role`'s header, README's paragraph on `crew-role`, and `teams.6`'s list of variables (`docs.7`: the design agent's, after the landing) name it.

### 5. A change of the drive reaches the agent at its next start

`launch_digest` stays over the model, effort, folders and brief. `BOOM_DRIVE` is no part of it, so a runner that links a drive mid-session makes no agent due (`teams.19`). The value cannot change a running session's environment anyway: `claude` and its children took it at the start. The next start through `crew-role` reads it again: a `crew main up`, `crew revive`, an update's restart, `crew main down` then `up`, or the user's own restart.

Not taken: adding the drive to the digest. Every agent of a drive would restart at once when its runner first links it, and again on every relink. The design agent asked for the next start alone.

### 6. herdr's resume gives BOOM_DRIVE back

At a start with `CREW_AGENT` set, the SessionStart hook writes `BOOM_DRIVE=<value>` into the session's record when the environment holds it. A herdr resume on the main level's host writes `BOOM_DRIVE` into `CLAUDE_ENV_FILE` beside `CREW_AGENT`, `CREW_LABEL` and `SLUICE_AGENT` when the record holds it, and nothing for it when the record holds none. A resume off the host gets nothing, as today. The record's rewrite on herdr's resume keeps every key but the loaded ones, so `BOOM_DRIVE` stays recorded.

`CLAUDE_ENV_FILE` reaches only the agent's Bash commands. Boom's hook and MCP server, started by a bare `claude --resume`, do not see it until crew starts the agent again. That is the same limit that `CREW_AGENT` and `SLUICE_AGENT` have today.

## Risks / Trade-offs

- [Boomdrive changes `drive.rec` after `f51f266a`] → `runner.DRIVE` holds the descriptor as boomdrive's main writes it at `f51f266a`, its comment naming the file and the commit, as `runner.PREVIEWS` does. A later change of Boomdrive's is a change of crew's.
- [This lands before a host's runner writes the report] → That runner reports no drive, and its agents start with `local`, as they do today. They move at their next start after the runner's report arrives.
- [A host whose runner branch is corrupt cannot start its main-level agents] → The refusal names the branch, its tip and the fault, which is the runner's to mend (`read.1`). This is the same outcome as a Flume answer crew cannot read.
- [An agent keeps `local` for a session after its drive is linked] → Accepted by the design agent's ruling: the next start gives the new drive.

## Migration Plan

None by hand. Each standing agent gets `BOOM_DRIVE` at its next start through `crew-role` once a host runs this crew. Until then, and for an agent herdr resumes from a record made before it, boom reads `local` as it does today.

## After deploy

None. Every scenario is proved by a check in crew's tiers. Which drive a host's runner reports is the runner's, proved by Boomdrive's unit.

## Task notes

**1.1** The precondition for the code. Read the report's descriptor on boomdrive's main: `gh api repos/boomdrivedev/boomdrive/contents/crates/boomdrive-crew/src/write.rs -H 'Accept: application/vnd.github.raw' | grep -A6 '%rec: Drive'`. It names `Drive` and `Target` in `%allowed`. If it does not, boomdrive's `the-runner-reports-the-cloud-drive-each-configured-drive-goes-to` has not landed: stop short with `flume needs "boomdrive's main does not carry the runner's drive report yet"`, change nothing, and the planner retries the code stage once it lands.

**2.1** `plugin/lib/runner.py`: `DRIVE`, the descriptor boomdrive's main writes for `drive.rec`, byte for byte, its comment naming the file and the commit it was read at. `RUNNER` already is the descriptor boomdrive's main writes for `runner.rec`, and its comment names the same commit. `FILES` gains `"drive.rec": "Drive"`. `host_read` adds `"drive"` to its reading: the `Target` of the Drive record naming the label, or `None` with no `drive.rec` or no Drive record. It also adds `"drive": None` to the out dict, so an unreadable reading carries the key. A `drive.rec` with two Drive records, or one naming another drive, gives a `why`. The docstring names the file. Cases in `tests/py/test_runner.py`, from the `drive-state` scenarios:
- a drive.rec whose Drive record names `Target: 32eaa027-…` reads that drive;
- one with `Target: local` reads `local`;
- a branch with no drive.rec reads `None` and is otherwise read as before, as does one whose drive.rec is its descriptor alone;
- a runner with no drive.rec and places whose statuses name a drive still reads `None`;
- a drive.rec with two Drive records, or one naming another drive, is read with its `why`.

The fixture helper at `test_runner.py:459` takes an optional drive. The existing fixtures across `tests/py` and `tests/contract`, which hold no drive.rec, stay valid, since a runner older than the report writes none.

**2.2** `plugin/lib/runner.py`: `boom_drive(label, host, tip, files, refused)`, as Decision 3's table. It calls `host_read` with only `runner.rec` and `drive.rec` in `files`. A refusal goes through `fail` and its words name the branch at its tip. Cases in a new `tests/py/test_boom_drive.py`, one for each row of the table, the scenarios of the `main-level` requirements "A main-level role starts with BOOM_DRIVE…" (reported, local, none, no branch) and "A main-level role whose runner crew cannot read…" (two Runner records, no runner.rec, two Drive records, `Boom Drive`).

**2.3** `plugin/lib/plan.py`: `start_drive(fleet, label)`, the read around the decision (`code.7`): `repo, _ = state_of(fleet, label)`, the machine from `crew.drive_of`, `tip = runner_tips(repo, label).get(machine)`, then for a tip the text of `runner.rec` and `drive.rec` at it in one `cat_file`. Check each the tip holds with `read_checked(repo, f"{label}/runner/{machine}", <file>, text)`, catching its `Refusal` into `refused`, and parse it as `Plan(text)`, `None` for one the tip lacks. Then `runner.boom_drive(...)`. It runs no fetch of its own: `runner_tips` reuses the tip the start's `kits_read` fetched (`plan.12`). Contract cases in `tests/contract/test_recfix.py`, beside "What a runner writes on <label>/runner/<host>", each named with `start_drive` so the task's `-k start_drive` selects them: a drive.rec in Boomdrive's descriptor passes `read_checked`, and `start_drive` gives its `Target`. One with two Runner records is refused naming the branch.

**3.1** `plugin/lib/crew.py` `launch_shell`: after `resolve(...)` and before `flume_values_waited`, `drive = plan.start_drive(fleet, l["label"])` (import plan inside the function, as `kits_on` does), and a line `BOOM_DRIVE={shlex.quote(drive)}` in the returned assignments. The docstring says so. `plugin/bin/crew-role`: `BOOM_DRIVE=$BOOM_DRIVE` joins the `export` line, and its header comment and the comment above the export name it. The cases go in `tests/py/test_teams.py` `TestHostInstructionsAtStart`, whose `started` stubs `resolve`, `brief` and Flume. It now stubs `plan.start_drive` too, defaulting to `local`, so the existing cases read no git (`tests.11`). With it stubbed to report a drive, the assignments hold `BOOM_DRIVE=<drive>`. With it refusing, `launch_shell` refuses with its words before Flume is asked (`flume_values` stubbed to fail the test if called).

The `main-level` requirement "A change of the runner's reported drive reaches an agent at its next start": a case in `tests/py/test_teams.py` `TestHostInstructionsAtStart`, beside `test_its_launch_digests_the_brief_alone` and shaped like it. Two starts whose `plan.start_drive` gives `local` and then `32eaa027-…` have the same `LAUNCH`, equal to `launch_digest` of the brief alone, so `update_due` reads the agent as not due. Each start's assignments hold its own `BOOM_DRIVE`.

**3.2** `tests/stubs/claude` logs `"boom_drive": os.environ.get("BOOM_DRIVE")`. `tests/lib.sh` `runner_writes` writes drive.rec under `runner.DRIVE`, one Drive record with `Drive: wldn` and `Target: $RUNNER_DRIVE`, when `RUNNER_DRIVE` is set, and removes the host's drive.rec otherwise, so each call writes the branch as that call's report has it. It takes `RUNNER_REC`, when set, as runner.rec's whole text. Its comment says both, and `runner_commit` commits drive.rec where it is written. `tests/t-roles.sh` proves the start's environment for the `main-level` scenarios:
- with `RUNNER_DRIVE=32eaa027-ca86-8bc8-aaa8-f77481c0a7c1 runner_writes chuck-herdr-alpha`, `crew-role wldn design` starts with that `BOOM_DRIVE`, and a `resume` does too. The planner start that the off-host resume reads (`role chuck-herdr-alpha wldn planner`, before `replayed`) runs with the same report, so its record holds `BOOM_DRIVE` (Task notes 3.3);
- with `runner_writes chuck-herdr-alpha` and no drive, ops starts with `local`;
- with no `wldn/runner/chuck-herdr-alpha` and a `wldn/runner/mac-studio` reporting a drive, the operator starts with `local`;
- with the box's runner.rec given by `RUNNER_REC` holding two Runner records, the start is refused naming the branch, and the stub claude logs no start.

The `role` helper's printed line adds `| boom <value>`, and the lines the test expects follow. Its opening comment names `BOOM_DRIVE`. Since the test now reads `tests/lib.sh`'s runner, which every task takes already, its `# Reads:` line is unchanged. Run `tests/moon-tasks` only if it says otherwise.

**3.3** `plugin/hooks/session-start`: at a start with `CREW_AGENT`, the record gains `BOOM_DRIVE=<value>` when `os.environ` holds it. On herdr's resume, the `CLAUDE_ENV_FILE` line adds ` BOOM_DRIVE=<quoted>` when `saved` holds it. The module's docstring names it. `tests/t-session-hook.sh`, from the scenarios of "A main-level session herdr resumes gets its BOOM_DRIVE back":
- a session started with `BOOM_DRIVE` set, resumed without crew's environment, gets `export CREW_AGENT=wldn-planner CREW_LABEL=wldn SLUICE_AGENT=wldn-planner BOOM_DRIVE=<drive>`, and the sourced file gives the four values back;
- the existing case, a record with no `BOOM_DRIVE`, keeps its exact line.

Its opening comment names `BOOM_DRIVE`. The scenario "Resumed off its host" is `tests/t-roles.sh`'s off-host resume (`replayed`, which asserts an empty env file). Task 3.2's planner start, with the box's runner reporting a drive, makes that record hold `BOOM_DRIVE`, so the existing assertion proves it gives none back.

**4.1** `README.md`, the paragraph on `crew-role` (the one beginning "A definition's frontmatter names its model and effort"): `crew-role` starts each standing role with `BOOM_DRIVE`, the drive the runner on the drive's machine reports in its `drive.rec`, else `local`. It refuses a start whose `runner.rec` or `drive.rec` it cannot read. A change of the drive reaches an agent at its next start. The paragraph on herdr's resume names `BOOM_DRIVE` among what the hook gives back. `tests/t-docs.sh` checks README against the usage. Run it by name.

# crew's main-level agents read Boom from their drive

## Why

boom takes the drive whose store it reads and writes from `--drive`, else `BOOM_DRIVE`, which a launcher sets, else `local` (Boom: `boom-takes-its-drive-from-drive-boom-drive-or-local@e388e3fec8b2`). crew starts each standing main-level agent with no `BOOM_DRIVE`, so every design agent, planner, ops and operator reads and writes `boom_local`. Meanwhile the runner sends the drive's places to the cloud drive it links: on deneb, boomdrive's places write `boom_32eaa027-…`. The design agent's claims then never reach the places that build from them.

The runner owns the choice of a drive's cloud drive (`a-launch-goes-to-the-cloud-drive-its-repositorys-drive-names@6a5a95484541`: its `cloud_id`, else the link it made once by name and keeps by id, where an attachment names that drive, else `local`). The design agent ruled on 2026-12-07 that the runner reports that choice and crew reads the report, never deciding it a second time. Boomdrive's unit `the-runner-reports-the-cloud-drive-each-configured-drive-goes-to`, which the planner places before this one, adds the report to the runner's branch as `drive.rec`; it landed on boomdrive's main at `f51f266a`.

## What Changes

- crew reads the drive that a host's runner reports for a crew drive from `drive.rec` on `<label>/runner/<host>`: its `Drive` record names the crew drive as `Drive` and the drive its launches go to as `Target`. A branch with no `drive.rec`, or a `drive.rec` with no `Drive` record, reports no drive.
- `crew-role` starts each standing main-level role of a drive with `BOOM_DRIVE` set to the drive that the runner on the drive's machine reports. Where that runner reports none, or no runner on the machine carries the drive, the value is `local`. A runner's branch that crew cannot read refuses the start and names what crew could not read, as a start already refuses when Flume does not answer. A reported value that is neither `local` nor an id is refused too.
- crew's SessionStart hook records `BOOM_DRIVE` with the session. It gives `BOOM_DRIVE` back, beside `CREW_AGENT`, `CREW_LABEL` and `SLUICE_AGENT`, to a main-level session that herdr resumes on its main level's host.
- A change to the reported drive reaches an agent at its next start. A change to it alone does not make the agent due a restart, so the launch digest stays as it is (`teams.19`).
- The code waits until boomdrive's main carries the runner's report. The first task checks for it, and the code stage stops short until it is there.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `drive-state`: crew reads the drive that a runner reports on its branch from `drive.rec`.
- `main-level`: a main-level agent starts with `BOOM_DRIVE` set to its drive as the runner reports it, else `local`. It gets the value back when herdr resumes it.

## Impact

- `plugin/lib/runner.py`: `host_read` reads `drive.rec`'s `Target` as the runner's drive, and a decision gives a start's Boom drive from one runner's reading. `DRIVE` holds the descriptor that boomdrive's main writes for `drive.rec`, byte for byte.
- `plugin/lib/crew.py`: `launch_shell` gives `BOOM_DRIVE`, read from the runner of the drive's machine at the tip that the start's own fetch brought (`plan.12`). `plugin/bin/crew-role` exports it.
- `plugin/hooks/session-start`: records `BOOM_DRIVE` and gives it back on herdr's resume.
- `tests/py/`: cases of the reading and the decision. `tests/t-roles.sh`, `tests/t-session-hook.sh` and the stub claude: the start's environment and its return on a resume.
- `README.md`: the main level's environment.
- Unchanged: on-demand roles, which Flume's places run with the drive that their launch names; the teams file; crew's module and flake; the views and the mod (`code.8`: nothing the agents' bands draw changes).
- Depends on: boomdrive's `the-runner-reports-the-cloud-drive-each-configured-drive-goes-to`, landed on boomdrive's main.

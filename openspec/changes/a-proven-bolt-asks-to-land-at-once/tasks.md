# Tasks

Submit nothing, and never run `wt submit --help`.

## 1. The runner's report raises a kit whose proven bolt is due a land on proof

- [x] 1.1 `plan.reported_due` decides from the plan, `requests.rec`, the runners' records and the run record alone which kits hold a bolt due a land on proof, keyed on the head Flume read its base place at, or on no land of it standing where Flume gives none, and names each started bolt it cannot read (design Decision 1). Verify `tests/suite logic` ends with "0 failed" (`tests/py/test_reported.py`, `TestReportedDue`).
- [x] 1.2 `crew _reported <label>` raises each kit `reported_due` names on the drive's main machine, in its own process there or through `crew _land-card` from another host. It says so when none is due, and is refused naming each failed raise and unread bolt (design Decision 2). Verify `tests/suite logic` ends with "0 failed" (`tests/py/test_reported.py`, `TestReported`).
- [x] 1.3 The command is dispatched by `plugin/bin/crew`, named in its usage, and answers `-h` and `--help` acting on nothing (`code.11`). Verify `tests/suite t-help` ends with "0 failed".
- [x] 1.4 A bolt's proof recorded by the runner posts its land with no rail read, and a second run asks nothing again. Verify `tests/suite t-journey-land` ends with "0 failed".

## 2. The how-to

- [x] 2.1 README, `plugin/skills/crew/SKILL.md` and `plugin/roles/main-ops.md` say the runner's report posts a proven bolt's land on proof, the rail's read still doing so where it comes first (`docs.2`, `briefs.11`). Verify `tests/suite t-docs t-briefs t-roles` ends with "0 failed".

## 3. The whole

- [x] 3.1 The tests the change affects pass. Verify `tests/suite --affected` ends with "0 failed".

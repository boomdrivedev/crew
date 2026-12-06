# Design

## Context

`gather.kit` runs on the kit's host, piped there by `plan.survey`, and reads no plan. It listed every `bolt/*` ref and read each one's first-parent line beyond main, so `carried_bolts` counted a dropped bolt's line like an open bolt's. The design agent's ruling: crew reads a bolt line only for a bolt that its plan holds open.

## Decisions

### 1. The request names the open bolts

`survey` takes the plans the command read, `{label: plan}`, and asks each kit with `open`, the bolts those plans hold in its repository (`open_bolts`, `kits_open`), started or not, by the drives whose work reaches the kit. `gather.kit` gives `bolt_lines` only those bolts' refs. The kit's own `bolts`, the bolts asked for, can't stand for this: a command asking about one bolt (`land_facts`, `crew bolts <bolt>`) would read the others' lines for none and miss what that bolt carries.

Considered: reading every line on the host and leaving out a dropped bolt's carries on crew's side, after the answer. Its outcome for one bolt is the same, since `carried_bolts` judges each other bolt's line apart, but it still reads a line the ruling says is not read, and a dropped branch git can't list would hold every bolt of the kit through `carries_error`.

### 2. A bolt the plan does not hold open gets neither carries nor its head's landing

Both are facts of a bolt's own line, which is read only for an open bolt. A dropped bolt's kept branch is still read as a branch, its existence, head, changes and chores, since the drop keeps it and other reads see it. Nothing reads either fact for a bolt outside the plan.

### 3. No plan, no guess

A kit asked with no `open` answers every bolt's carries and head landing as unreadable, `gather.NO_PLAN`, never as nothing carried (`read.1`). Every survey whose reader reads either fact, `stages_for`, `crew bolts`, the rail and the page, passes its plans. A kit a drive reaches whose plan was not given is asked with no `open`.

### 4. A kept answer serves only the same open bolts

A command keeps each kit's answer for its later steps (`plan.12`). The answer echoes `open`, and `open_served` lets it serve a later request only when that request names no open bolts or the same ones. The follower's kept answers already serve only an identical request (`kit_served`).

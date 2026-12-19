# Spec Delta

## MODIFIED Requirements

### Requirement: A start marks the bolt Flume's and launches its pieces in order
`crew bolt start`'s write SHALL set `Path: flume` on the bolt, and no `Team`, and append the bolt's own launch ("A start launches the bolt's base place before its pieces"), then a launch for each of its units and chores in the file's order, cut from `bolt/<bolt>`, in the kit's repository and naming no host or stream, for crew's carry on the drive's machine to take. `crew bolt start` SHALL start, restart and greet no agent.

#### Scenario: A bolt of three
- **WHEN** `crew bolt start x` runs, `x` holding units `a` and `b`, `b` after `a`, and chore `c`, and a runner answers for madswan
- **THEN** the plan marks `x` `Path: flume` with no `Team`, `requests.rec` holds a launch of `crew/bolt` for `bolt/x` and after it three launches of `change`, `change` and `chore` on `bolt/x`, each in crew's repository and naming no host or stream, and no agent starts

### Requirement: A launch names its repository, intent, recipient, priority and brief
Each launch of a started bolt's work SHALL name the kit's repository as the plan names it and no host or stream, crew's carry on the drive's machine taking it, in the stream that host's Flume configuration maps the repository to, the intent `<label>/<bolt>`, the recipient `<label>/planner`, its bolt's priority, the plan's first bolt the highest, and its brief, the work's own words as crew's prompts give them.

#### Scenario: Two bolts in order
- **WHEN** `x` and then `y` are started, `x` above `y` in the plan
- **THEN** `x`'s launches carry a higher priority than `y`'s, each names crew's repository and no host or stream, intent `madswan/<bolt>` and recipient `madswan/planner`

#### Scenario: Work added to a started bolt
- **WHEN** started bolt `x`'s requests set its priority at 1000000000000, and unit `c` is added to `x`
- **THEN** `c`'s launch carries priority 1000000000000, and `requests.rec` gains no priority

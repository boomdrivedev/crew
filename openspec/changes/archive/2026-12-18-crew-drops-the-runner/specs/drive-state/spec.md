# Spec Delta

## RENAMED Requirements

- FROM: `### Requirement: crew reads a host's runner from its own branch, in one fetch, and never writes it`
- TO: `### Requirement: crew reads a host's runner from its own branch, in one fetch, and writes it only by its carry`

## MODIFIED Requirements

### Requirement: A kit's launch names its work and no host or stream
A launch of a kit's work SHALL name the work it serves, its repository as the plan names it, its kind, name and base, its priority, intent and recipient, and its brief, and SHALL name no host or stream, crew's carry on the drive's machine taking it, in the stream that host's Flume configuration maps the repository to; a launch of a role's work SHALL also name the host and stream its role runs in. A launch MAY name launches that must land first and a held submission.

#### Scenario: A launch with no stream
- **WHEN** a bolt's start appends a launch of a kit's work naming no `Stream`
- **THEN** it is appended, and crew's carry on the drive's machine launches it with no `--stream`, so Flume's configuration there gives its stream

#### Scenario: A kit's launch naming a host
- **WHEN** a bolt's start would append a launch naming a `Host` or a `Stream`
- **THEN** the write is refused by crew's rules and the branch is unchanged

### Requirement: crew reads a host's runner from its own branch, in one fetch, and writes it only by its carry
crew SHALL read a host's runner from `<label>/runner/<host>` of the drive's state repository, fetched with `<label>/main` in one fetch, and SHALL write it only by its carry pass on that host. Among its files:
- `runner.rec` says what serves the drive there;
- `answers.rec` says where each request stands;
- `places.rec` holds Flume's status of each place, as Flume gave it;
- `repositories.rec` holds each repository kept on the host, by its forge address with its clone's folder.

#### Scenario: One fetch
- **WHEN** a command reads the plan and the runners
- **THEN** it fetches the state repository once, `<label>/main` and `<label>/runner/*` together

#### Scenario: The repositories a runner keeps
- **WHEN** `madswan/runner/deneb` holds a `repositories.rec` naming `agentplot/boomdrive-cloud` at `/r/boomdrive-cloud`
- **THEN** crew reads that deneb's runner keeps `agentplot/boomdrive-cloud` in `/r/boomdrive-cloud`

#### Scenario: No write but the carry's
- **WHEN** a plan write, a read or the follower's refresh runs for `madswan` on deneb
- **THEN** it pushes nothing to `madswan/runner/deneb`; only a carry pass does

### Requirement: crew records a kit's work by its repository and reads each piece's stage from its runner
crew SHALL record a kit's work against its repository and look up no kit's host. crew's carry on the drive's machine takes the work where the teams file keeps the repository there, and launches it in the stream that host's Flume configuration maps the repository to.
crew SHALL read a launched piece's stage from the runner whose answers hold its launch, and read it as launching while none does.

#### Scenario: The runner that took the work
- **WHEN** deneb's carry answers launch 1 of crew's unit `a` on `bolt/x` and carries Flume's status of its place, naming its stream `madswan`, and its `repositories.rec` names `afterthought/crew` at `/w/crew`
- **THEN** `a`'s stage is read from deneb's records, and `x` is read and landed on deneb in `/w/crew`, its ledger saying deneb and `madswan`

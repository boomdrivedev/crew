## MODIFIED Requirements

### Requirement: A help flag shows a command's usage and acts on nothing
Every crew command SHALL answer `-h` or `--help` among its own arguments by printing its usage and exiting 0, before it reads the teams file, records, asks, launches, starts, tells or sends anything to another host. Its usage SHALL be the one text its entry point already prints. An argument that is not exactly `-h` or `--help` SHALL be read as it was before.

#### Scenario: A tell's usage
- **WHEN** the design agent runs `crew tell wrnl-planner --help`, or `crew tell wrnl-planner -h`, where the planner runs as its kind
- **THEN** crew prints `crew tell`'s lines of its usage and exits 0; nothing is asked of the planner, nothing is typed into a pane and no entry is written

#### Scenario: A fix's usage
- **WHEN** ops runs `crew fix tenant-environments tidy --help`, or `crew fix tenant-environments tidy "The banner flickers." -h`
- **THEN** crew prints the usage of `crew fix` and exits 0, and no fix is launched: no request and no entry

#### Scenario: Every command
- **WHEN** any command crew dispatches is run with arguments of its own shape and `--help` or `-h` among them, the internal `_` commands, `crew hold <host> "<why>" --help`, `crew send <drive> "<text>" --help`, `crew main up <label> --help` and `crew revive --help` among them
- **THEN** it prints its usage and exits 0, with no call to herdr, ssh, sluice or any other tool, no agent started, no entry on any host and no write to the state branch; a command `crew` reads itself prints its own lines of `crew`'s usage header, and a command `crew` hands to a Python parser prints that parser's usage

#### Scenario: crew's own usage
- **WHEN** the user runs `crew --help`, `crew -h` or `crew-role wrnl planner --help`
- **THEN** each prints its whole usage and exits 0, starting nothing

#### Scenario: A command a Python parser reads
- **WHEN** an agent runs `crew bolt start tenant-environments --help`, or `crew plan approve three --help`, where `three` is no proposal's number
- **THEN** crew prints the usage of `crew bolt start`, or of `crew plan approve`, and exits 0, before it checks for recutils or reads the teams file

#### Scenario: A word that is not the flag
- **WHEN** the design agent runs `crew tell wrnl-planner "--help with which table holds tenants"`, where the planner runs as its kind
- **THEN** the words are asked of the planner, as any tell to a role that runs as its kind is

### Requirement: crew runs itself on another host from the checkout of the repository it is
When a crew command runs crew on another host, as a tell, a send, an ops act or a command forwarded to a main level's host does, it SHALL run the crew in the checkout that host keeps of the repository crew is, found as the host's sessions in the hosts file keep it. Where none of the host's sessions keeps that repository, the command SHALL be refused, naming the host and the repository crew looked for, and nothing SHALL be run there. No former address of crew's SHALL be followed.

#### Scenario: A send reaches another host's drive
- **WHEN** crew is `agentplot/crew`, chuck-herdr-alpha's sessions keep `agentplot/crew` at `/workspace`, and the user runs `crew send wrnl "<text>"` on deneb
- **THEN** crew runs `/workspace/crew/main/plugin/bin/crew` on chuck-herdr-alpha, and wrnl-operator receives the text

#### Scenario: A host that keeps no checkout of crew
- **WHEN** none of chuck-herdr-alpha's sessions keeps `agentplot/crew`, and a command on deneb runs crew there
- **THEN** it is refused saying none of chuck-herdr-alpha's sessions keeps agentplot/crew, the repository crew is, so crew can't run there, and nothing is run on chuck-herdr-alpha

#### Scenario: A checkout kept under crew's former address
- **WHEN** chuck-herdr-alpha's sessions keep `afterthought/crew` and nothing by `agentplot/crew`, and a command on deneb runs crew there
- **THEN** it is refused the same way, naming `agentplot/crew`

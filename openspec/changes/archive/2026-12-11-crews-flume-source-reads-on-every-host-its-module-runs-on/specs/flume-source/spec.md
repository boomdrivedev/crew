## MODIFIED Requirements

### Requirement: A host with no main level declares nothing
On a host that is no drive's machine, crew SHALL keep the roles file with no entry: it SHALL write one already there with no entry, and make one with no entry where none is, so the source the host declares reads and declares no role (record 0057 as amended 2026-12-11, `teams.25`).

#### Scenario: A main level moved away
- **WHEN** the teams file moves wldn's main level from chuck-herdr-alpha to mac-studio's session `wldn-5`, and the follower runs on chuck-herdr-alpha
- **THEN** chuck-herdr-alpha's roles file, where its follower wrote wldn's entries before, holds no entry; and where it had none, one is made that holds no entry

#### Scenario: Read as Flume reads it with no entry
- **WHEN** crew keeps the roles file on a host that is no drive's machine
- **THEN** the file parses as TOML holding no key, its lines comments alone, and declares no address

### Requirement: crew's kinds folder holds its bolt kind
Wherever crew keeps the roles file, with an entry or with none, it SHALL make the folder `~/.local/share/flume/kinds/crew` when it is missing, and keep in it crew's one kind package, `bolt@1/kind.toml`, byte for byte as crew ships it in `plugin/flume/kinds/bolt@1/kind.toml`, and nothing else (record 0056; record 0057 as amended 2026-12-11).

#### Scenario: The package beside the file
- **WHEN** crew's follower first writes the roles file on mac-studio
- **THEN** `~/.local/share/flume/kinds/crew/bolt@1/kind.toml` holds crew's bolt kind byte for byte, and the folder holds nothing else

#### Scenario: A main level started
- **WHEN** `crew main up wldn` starts wldn's main level on chuck-herdr-alpha
- **THEN** chuck-herdr-alpha's kinds folder holds `bolt@1/kind.toml`

#### Scenario: A host with no main level
- **WHEN** crew keeps the roles file on a host that is no drive's machine, where no kinds folder is
- **THEN** the kinds folder is made and holds `bolt@1/kind.toml` byte for byte, and nothing else

## ADDED Requirements

### Requirement: crew _source keeps crew's source on this host
`crew _source` SHALL keep the roles file and the kinds folder on this host from its teams file, as the follower keeps them, on a host with or without a main level. It SHALL name each file it wrote, one line each, and say nothing where it wrote none. It SHALL run no `flume` command, lock no kind, change nothing in the teams file, and act on this host alone, never forwarded to another.

#### Scenario: A host with no main level and no source yet
- **WHEN** `crew _source` runs on a host that is no drive's machine, with no roles file and no kinds folder
- **THEN** the roles file is made with no entry, the kinds folder holds `bolt@1/kind.toml`, both are named, the teams file is unchanged, and no `flume` command ran

#### Scenario: A main level's host
- **WHEN** `crew _source` runs on mac-studio, the machine of madswan and swancloud, with no roles file there
- **THEN** the roles file holds madswan's and swancloud's ten entries, and the kinds folder holds `bolt@1/kind.toml`

#### Scenario: Nothing moved
- **WHEN** `crew _source` runs again with the teams file and crew's package unchanged
- **THEN** it writes nothing, says nothing and exits 0

### Requirement: crew _source fails naming what it could not read or write
Where crew refuses the teams file, `crew _source` SHALL leave the roles file and the kinds folder as they are, say why naming the teams file, and exit non-zero. Where it cannot write a file, it SHALL say so naming that file, and exit non-zero.

#### Scenario: A teams file at another version
- **WHEN** the teams file is rewritten at version 4, and `crew _source` runs
- **THEN** the roles file and the kinds folder are as they were, it names the teams file, and it exits non-zero

#### Scenario: A roles file it cannot write
- **WHEN** the folder of the roles file cannot be written, and `crew _source` runs
- **THEN** it names the roles file and exits non-zero

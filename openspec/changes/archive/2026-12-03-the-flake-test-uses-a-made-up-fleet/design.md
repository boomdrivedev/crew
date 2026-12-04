# Design

## Context

The flake test (`flake.3`) evaluates crew's module over a host's settings and holds the file it writes byte for byte to a pinned file, which the logic tier then loads as a teams file. The settings and pinned files were deneb's, read on 2026-11-07 and 2026-11-09 (`flake.2`'s source). This change touches the area of `docs/architecture/flake.md`, and `tests.md` for the logic tier. It relies on `code.12` (crew names no fleet) and on `flake.2` and `flake.3`, which hold the module to its pinned file. None of their rules changes.

## Decisions

### Decision 1: a made-up fleet with the same shape

The cases need a particular shape, not deneb's names. The made-up fleet keeps each feature a case reads:

- Two hosts, one `darwin` and one `nixos`. `host-a` is the host whose kind and keys the host cases change.
- Four drives in label order. `alder`, the first, gives no `roles`, and the folder and account cases change it. `birch` shares `alder`'s state repository, and the "written twice" cases give it to two modules. `cedar` shares `alder`'s folder, names two blueprints repos, and the label cases change it. `dogwood` is on the NixOS host in its own session, with its planner in another session (`dogwood-1`) and its planner and reviewer on another account.
- Consoles for the four drives on `host-a`. `dogwood`'s is the one made relative.
- Home folders under `/Users/alice` and `/home/alice`, the user the darwin and NixOS systems already declare.
- Two kept repositories for `runner.json`. `birch/tool` is kept by a drive on each host, so a name alone reads the runner's folder on `host-a` and `dogwood`'s on `host-b`. `alder/site` is the second.

The pinned files are named for what they are: `fleet.json`, and `runner.json` as before.

Considered: keeping deneb's shape with names that are only partly changed. Not taken: the decision is that nothing on main names a real client repository, host or home folder.

### Decision 2: `runner.json` is made up too

`runner.json` held deneb's drives and the runner's folders under the user's home. So the decision about `deneb.json` covers it too, though the brief names only `deneb.json`.

### Decision 3: the NixOS system is the fleet's NixOS host

The NixOS system in `lib.nix` was `host-a`, which the old file did not name. In the made-up file `host-a` is the Mac, so the NixOS system is now `host-b`, and `nixos.nix`'s link names `host-b`. The darwin system stays `host-a`. The module's example for `services.crew.host` is `host-a`, not `deneb`.

### Decision 4: the record of past changes stays as written

Archived changes under `openspec/changes/archive/` mention `deneb.json` and deneb's drives as they stood when each change was archived. They are a record of past changes, like the history that the decision keeps, so this change leaves them as they are. Considered: rewriting them. Not taken: it would be a rewrite of the record, and it would make them disagree with the commits they describe.

### Decision 5: the rule page and record that name the file

The brief names `docs/architecture/flake.md` and record 0058. `docs.7` makes the design agent the one writer of those pages on main. This change edits them anyway, because the brief asks for it, and the edits only rename the pinned file in `flake.2`'s source and record 0058's point 7. No rule's meaning changes.

## Non-goals

- Other places on main that name a real client repository, host or home folder: the logic, contract and end-to-end tests' own fixtures (`tests/py/facts.py`, the `tests/py/flume-*` readings, `tests/lib.sh`, `tests/journeys.sh`, most `tests/t-*.sh`), and the rule pages, records, specs and explorations that cite readings by host. These are outside this change, which is about the flake test's fleet. They are named for the design agent to decide.

## Risks

- None for hosts: no file crew reads or writes changes.

## After deploy

None: the change is to tests and words, and the flake test proves it.

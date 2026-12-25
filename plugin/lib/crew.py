#!/usr/bin/env python3
"""crew.py: read the teams file and answer from it.

  crew.py labels                      every drive's label
  crew.py brief <label> <definition> [name]
                                      a definition's brief for a drive's main level; name is the agent's own
  crew.py launch <label> <role> [resume]
                                      how crew-role starts a main level's role, as shell assignments
  crew.py tell <agent> "<text>" [--taken]
                                      prompt an agent wherever it runs, the text marked [crew tell from <sender>];
                                      refused, with nothing typed, while it waits on a question in its pane; with
                                      --taken, read back from its transcript and sent once more when not taken
  crew.py tell --board < word.json    a word posted from a dock, {label, key, to, text}, checked and told its item's
                                      agent, marked [crew tell from <user>@board] (on <kind> <name>)
  crew.py send <label> "<text>"       send the text to the drive's operator, its door, marked
                                      [crew tell from <sender>] (sent to <label>)
  crew.py found <agent>               an agent of this host as herdr lists it, one JSON object, its name given back in
                                      the pane crew keeps for it when herdr dropped it there from the session crew
                                      started (crew _found, read_agent from another host)
  crew.py _release                    what this crew is, crew_read of its own root, as one line of JSON, read before the
                                      teams file and reading nothing else (crew _release)
  crew.py run-name                    the name and drive of the role's run FLUME_PLACE is, as shell assignments of
                                      CREW_AGENT and CREW_LABEL; nothing for a place that is no run
  crew.py _source                     crew's Flume roles file and kinds folder kept on this host from its teams file,
                                      each file written named, nothing said where nothing differed, no flume command
                                      run (crew _source, which crew's module runs at each activation)

The agents themselves, a main level's, are started, greeted and ended by plan.py's commands, through Agents here.

Each role is an agent definition, roles/<role>.md: frontmatter naming its model and effort, which a drive's
`roles` in the teams file may override, and its brief as the body, with its {{TOKENS}} filled. Every token is built here
from the drive's data; a token with no builder, or data a builder needs and the drive lacks, is an error, never
blank text."""

import functools, getpass, hashlib, itertools, json, os, pathlib, re, shlex, subprocess, sys, time, tomllib

# Run as the command, this module is the crew the modules it imports import, so a refusal raised in plan.py, which a
# tell to a role that runs as its kind writes its ask through, is the Refusal main catches.
if __name__ == "__main__":
    sys.modules.setdefault("crew", sys.modules[__name__])
import source

LIB = pathlib.Path(__file__).resolve().parent
HOME = LIB.parent.parent
TEAMS = pathlib.Path.home() / ".config/crew/teams.json"
# The version of the teams file crew reads (code.5; Boomdrive record 0028): 6, its drives alone, each named by its label
# and naming how each of its main-level roles runs, `runs`, standing or on demand (record 0064 as amended 2026-11-09).
VERSION = 6
# What writes the teams file, named as the fix of every refusal of it (code.5): crew's own module, crew's own command,
# `crew drive set`, at setup's asking where Nix does not link the file, or the machine's configuration that writes it,
# and no module of another repository's, since crew is the family's tool.
WRITER = "crew's own module, services.crew, crew drive set, or the machine's configuration that writes it"
NAME = re.compile(r"^[a-z0-9][a-z0-9-]*$")
# The kind a drive's units launch as, its entry's `unit_kind`: flume's change, or a kind's identity.
UNIT_KIND = re.compile(r"change|[a-z0-9][a-z0-9-]*/[a-z0-9][a-z0-9-]*@[0-9]+")
EFFORTS = ("low", "medium", "high", "xhigh", "max")
# The roles a drive's entry may override: each is a definition in roles/.
MAIN_ROLES = ("design", "planner", "main-ops", "operator", "reviewer")
# A main level's standing roles, each in the session its drive names for it (record 0035): the design agent, the
# planner, ops and the operator, the drive's one door. The reviewer opens beside the planner unless named apart.
MAIN_STANDING = ("design", "planner", "ops", "operator")
# A main level's roles that may run as Flume kinds crew's release carries (record 0047 move 6), each by the name its
# agent takes, <label>-<role>: a drive's `runs` names every one, RUNS_STANDING or RUNS_ON_DEMAND.
KIND_ROLES = ("design", "planner", "reviewer", "ops", "operator")
# How a drive's `runs` says each role runs (record 0064 as amended 2026-11-09): standing, crew keeping the role's agent
# running in its pane on the drive's machine, or on demand, the host's runner having Flume run it in the drive's own
# stream, named by its label, while something is pending for it, each run ending when its work is done.
RUNS_STANDING, RUNS_ON_DEMAND = "standing", "on-demand"
RUNS = (RUNS_STANDING, RUNS_ON_DEMAND)
# What tells whether an agent waits on a question crew's own hook saw it open: piped to the agent's host, whose crew may be older.
QUESTIONS = (LIB / "questions.py").read_text()
# What reads whether an agent's session received a prompt crew sent: piped to the agent's host the same way.
TRANSCRIPT = (LIB / "transcript.py").read_text()
# A prompt taken or sent again (teams.15), in seconds: how long an agent is given to be ready for input before a
# sending, a stage's fresh agent once it has started; how long crew reads on in the transcript of an agent that went to
# work with no record of the prompt; and the pause after a ctrl+c, so that a press on an input already empty, which
# arms Claude's "press again to exit", lapses before the prompt is sent again.
READY_WAIT = 60
WORKING_GRACE = 60
CLEARED = 2


class Refusal(Exception):
    """Data that is missing or inconsistent: crew says what and stops, never guesses."""


def fail(msg):
    raise Refusal(msg)


class Stopped(Exception):
    """A command of crew's that has said, and recorded, why it stops: it ends with code and says nothing more."""

    def __init__(self, code=1):
        super().__init__(code)
        self.code = code


# A help flag: either one among a command's arguments asks for the command's usage, and crew does nothing else (code.11).
HELP = ("-h", "--help")


def usage_asked(ap, argv):
    """The parser whose usage a command's arguments ask for, or None when they ask for none: -h or --help anywhere
    among them asks for the usage of the deepest command their leading words name, so no word before the flag that the
    parser would refuse answers in its place. A word that is not exactly -h or --help is a word."""
    if not any(w in HELP for w in argv):
        return None
    import argparse

    for w in argv:
        subs = next((x for x in ap._actions if isinstance(x, argparse._SubParsersAction)), None)
        if subs is None or w not in subs.choices:
            break
        ap = subs.choices[w]
    return ap


def answer_usage(ap, argv):
    """A command whose arguments ask for its usage prints it and exits 0, first, before it reads, records, starts or
    sends anything to another host (code.11)."""
    asked = usage_asked(ap, argv)
    if asked is not None:
        asked.print_help()
        sys.exit(0)


def need(entry, what, field, kind=None):
    if field not in entry or entry[field] in (None, "", []):
        fail(f"{what} in {TEAMS} has no '{field}'")
    if kind and not isinstance(entry[field], kind):
        fail(f"{what} in {TEAMS}: '{field}' must be a {kind.__name__}, not {json.dumps(entry[field])}")
    return entry[field]


def roles_of(entry, what):
    """A drive's role overrides: a main-level role's model, effort or the session it runs in (record 0035), a session
    of the main level's machine named and checked against no list of sessions: herdr runs the session the file names."""
    roles = entry.get("roles") or {}
    if not isinstance(roles, dict):
        fail(f"{what} in {TEAMS}: 'roles' must map a role to its model, effort or session")
    for role, o in roles.items():
        if role not in MAIN_ROLES:
            fail(
                f"{what} in {TEAMS} overrides role '{role}', which it has no definition for. roles: "
                + " ".join(MAIN_ROLES)
            )
        if not isinstance(o, dict) or not o or set(o) - {"model", "effort", "session"}:
            fail(f"{what} in {TEAMS}: roles.{role} sets only 'model', 'effort' or 'session', not {json.dumps(o)}")
        if "session" in o and (not isinstance(o["session"], str) or not o["session"]):
            fail(f"{what} in {TEAMS}: roles.{role}.session must name a session of the main level's machine")
        if "effort" in o and o["effort"] not in EFFORTS:
            fail(
                f"{what} in {TEAMS}: roles.{role}.effort is '{o['effort']}', which is no effort level. levels: "
                + " ".join(EFFORTS)
            )
        if "model" in o and (not isinstance(o["model"], str) or not o["model"]):
            fail(f"{what} in {TEAMS}: roles.{role}.model must name a model")
    return roles


def runs_of(entry, what):
    """A drive's `runs`, how each of its main-level roles runs (record 0064 as amended 2026-11-09): every role of
    KIND_ROLES named, and no other, each RUNS_STANDING or RUNS_ON_DEMAND. An entry naming `flume`, the former key, is
    refused first, whatever else it gives, its value never read (Decision 4 of a-roles-way-of-running-says-what-it-means)."""
    fix = f"regenerate {TEAMS} from {WRITER}"
    words = " or ".join(RUNS)
    "flume" not in entry or fail(
        f"{what} in {TEAMS} names 'flume', which crew does not read: the file names how each of its roles runs under "
        f"'runs', each {words}: {fix}"
    )
    "runs" in entry or fail(
        f"{what} in {TEAMS} has no 'runs', which names how each of its roles runs, "
        + ", ".join(KIND_ROLES)
        + f", each {words}: {fix}"
    )
    runs = entry["runs"]
    isinstance(runs, dict) or fail(
        f"{what} in {TEAMS}: 'runs' names how each of its roles runs, not {json.dumps(runs)}: {fix}"
    )
    for role in runs:
        role in KIND_ROLES or fail(
            f"{what} in {TEAMS}: 'runs' names {role}, which crew has no kind for. roles: "
            + " ".join(KIND_ROLES)
            + f": {fix}"
        )
    for role in KIND_ROLES:
        role in runs or fail(f"{what} in {TEAMS}: 'runs' leaves out {role}: {fix}")
        runs[role] in RUNS or fail(f"{what} in {TEAMS}: runs.{role} is {words}, not {json.dumps(runs[role])}: {fix}")
    return {role: runs[role] for role in KIND_ROLES}


def review_of(entry, what):
    """A drive's `review`, its batch setting (record 0064 as amended 2026-11-09): exactly `after_changes`, how many of
    its constructed changes waiting for the user's read make a batch due, a whole number of at least 1, and
    `after_hours`, how many hours since its last batch make one due while one waits, a number above 0. A `review`
    naming `every` or `hours`, the former keys, is refused first, its values never read (Decision 4 of
    a-roles-way-of-running-says-what-it-means). Never a default: the machine's configuration writes it for every drive."""
    fix = f"regenerate {TEAMS} from {WRITER}"
    said = "the batch setting is 'review.after_changes' and 'review.after_hours'"
    r = entry.get("review")
    isinstance(r, dict) or fail(
        f"{what} in {TEAMS} has no batch setting ('review', with 'after_changes' and 'after_hours'): {fix}, which gives "
        f"every drive one"
    )
    for former in ("every", "hours"):
        former not in r or fail(f"{what} in {TEAMS} names 'review.{former}', which crew does not read: {said}: {fix}")
    for key in ("after_changes", "after_hours"):
        key in r or fail(f"{what} in {TEAMS}: 'review' has no '{key}': {said}: {fix}")
    for key in r:
        key in ("after_changes", "after_hours") or fail(
            f"{what} in {TEAMS}: 'review' names '{key}', and {said} alone: {fix}"
        )
    n, h = r["after_changes"], r["after_hours"]
    isinstance(n, int) and not isinstance(n, bool) and n >= 1 or fail(
        f"{what} in {TEAMS}: 'review.after_changes' is how many of the drive's constructed changes, waiting for the "
        f"user's read, make a batch due, a whole number of at least 1, not {json.dumps(n)}: {fix}"
    )
    isinstance(h, (int, float)) and not isinstance(h, bool) and h > 0 or fail(
        f"{what} in {TEAMS}: 'review.after_hours' is how many hours since the drive's last batch make one due while at "
        f"least one change waits, a number above 0, not {json.dumps(h)}: {fix}"
    )
    return {"after_changes": n, "after_hours": h}


def on_demand(drive, role):
    """Whether a drive runs a main-level role on demand, as its kind, its runs in the drive's own stream, named by its
    label, as the drive's `runs` names it (record 0064 as amended 2026-11-09); False for a role that stands and for a
    role that is no main-level role of KIND_ROLES."""
    return role in KIND_ROLES and drive["runs"][role] == RUNS_ON_DEMAND


# A repository's forge address, <owner>/<name>, as the teams file names blueprints, state and kept repositories.
ADDRESS = re.compile(r"[^/\s]+/[^/\s]+")


def repositories_of(data):
    """The host's kept repositories as its teams file names them (record 0061): {<owner>/<name>: {"dir", "checkout"}},
    the folder crew names as the kit's and the working tree it names as the kit's checkout, each an absolute path; {}
    for a file that names none, which names no repository (code.5). Every entry is checked before any is used: a
    `repositories` that is no object, a key that is no owner/name, or an entry that is not exactly an absolute `dir`
    and `checkout` is refused, naming the file, the repository and the machine's configuration (read.1)."""
    fix = f"regenerate {TEAMS} from {WRITER}"
    if "repositories" not in data:
        return {}
    repos = data["repositories"]
    isinstance(repos, dict) or fail(
        f"{TEAMS}: 'repositories' maps each kept repository, <owner>/<name>, to its 'dir' and "
        f"'checkout', not {json.dumps(repos)}: {fix}"
    )
    for repo, e in repos.items():
        ADDRESS.fullmatch(repo) or fail(
            f"{TEAMS} names kept repository {json.dumps(repo)}, which is no <owner>/<name>: {fix}"
        )
        isinstance(e, dict) and set(e) == {"dir", "checkout"} or fail(
            f"{TEAMS}: kept repository {repo} gives exactly its 'dir' and its 'checkout', not {json.dumps(e)}: {fix}"
        )
        for k in ("dir", "checkout"):
            isinstance(e[k], str) and e[k].startswith("/") or fail(
                f"{TEAMS}: kept repository {repo}'s '{k}' is an absolute path, not {json.dumps(e[k])}: {fix}"
            )
    return {repo: {"dir": e["dir"], "checkout": e["checkout"]} for repo, e in repos.items()}


# The kinds of host crew reads (record 0064): whether a host is a Mac is all crew asks of its kind.
HOST_KINDS = ("darwin", "nixos")


def hosts_of(data):
    """The hosts crew reaches or reads, as the teams file names them (record 0064): {<host>: {"ssh", "kind"}}, each by
    the name `hostname -s` gives it, with exactly the name ssh reaches it by and its kind, darwin or nixos. Required,
    with no default: a file with no `hosts`, a host's name crew does not accept, and an entry that lacks either key,
    gives another or gives a kind crew does not read are refused, naming the file, the host, the key and the teams
    file's writer (read.1)."""
    fix = f"regenerate {TEAMS} from {WRITER}"
    "hosts" in data or fail(
        f"{TEAMS} gives no 'hosts', the ssh name and kind of each host crew reaches or reads: {fix}"
    )
    hosts = data["hosts"]
    isinstance(hosts, dict) or fail(
        f"{TEAMS}: 'hosts' names each host crew reaches or reads, by its name, with its 'ssh' "
        f"and its 'kind', not {json.dumps(hosts)}: {fix}"
    )
    for host, e in hosts.items():
        NAME.match(host) or fail(f"{TEAMS}: 'hosts' names {json.dumps(host)}, which is no name crew accepts: {fix}")
        isinstance(e, dict) or fail(
            f"{TEAMS}: host {host} in 'hosts' gives exactly its 'ssh' and its 'kind', not {json.dumps(e)}: {fix}"
        )
        for k in sorted(set(e) - {"ssh", "kind"}):
            fail(
                f"{TEAMS}: host {host} in 'hosts' gives '{k}', which crew has no place for: it gives exactly its 'ssh' "
                f"and its 'kind': {fix}"
            )
        for k in ("ssh", "kind"):
            k in e or fail(f"{TEAMS}: host {host} in 'hosts' has no '{k}': {fix}")
        isinstance(e["ssh"], str) and e["ssh"] or fail(
            f"{TEAMS}: host {host}'s 'ssh' is the name ssh reaches it by, not {json.dumps(e['ssh'])}: {fix}"
        )
        isinstance(e["kind"], str) and e["kind"] in HOST_KINDS or fail(
            f"{TEAMS}: host {host}'s 'kind' is " + " or ".join(HOST_KINDS) + f", not {json.dumps(e['kind'])}: {fix}"
        )
    return {host: {"ssh": e["ssh"], "kind": e["kind"]} for host, e in hosts.items()}


def accounts_of(entry, what):
    """A drive's `accounts`, the Claude account each of its main-level roles runs under (record 0064): every role of
    KIND_ROLES named, and no other, each a name crew accepts, with no default (read.1)."""
    fix = f"regenerate {TEAMS} from {WRITER}"
    "accounts" in entry or fail(
        f"{what} in {TEAMS} has no 'accounts', which names the Claude account each of its roles, "
        + ", ".join(KIND_ROLES)
        + f", runs under: {fix}"
    )
    accounts = entry["accounts"]
    isinstance(accounts, dict) or fail(
        f"{what} in {TEAMS}: 'accounts' names each of its roles with its Claude account, not "
        f"{json.dumps(accounts)}: {fix}"
    )
    for role in accounts:
        role in KIND_ROLES or fail(
            f"{what} in {TEAMS}: 'accounts' names {role}, which is no main-level role. roles: "
            + " ".join(KIND_ROLES)
            + f": {fix}"
        )
    for role in KIND_ROLES:
        role in accounts or fail(f"{what} in {TEAMS}: 'accounts' leaves out the {role}: {fix}")
        a = accounts[role]
        isinstance(a, str) and NAME.match(a) or fail(
            f"{what} in {TEAMS}: accounts.{role} is the Claude account it runs under, a name crew accepts, not {json.dumps(a)}: {fix}"
        )
    return {role: accounts[role] for role in KIND_ROLES}


def consoles_of(data, labels):
    """The consoles of the host the teams file is written on (record 0064): {<label>: <folder>}, each drive whose
    console this host opens, by its label, with the absolute folder its tabs open in; {} for a file that names none,
    which opens no console. A label the file lists no drive by and a folder that is not absolute are refused, naming
    the file and the teams file's writer (read.1)."""
    fix = f"regenerate {TEAMS} from {WRITER}"
    if "consoles" not in data:
        return {}
    consoles = data["consoles"]
    isinstance(consoles, dict) or fail(
        f"{TEAMS}: 'consoles' maps each drive whose console this host opens, by its label, to "
        f"the folder its tabs open in, not {json.dumps(consoles)}: {fix}"
    )
    for label, folder in consoles.items():
        label in labels or fail(
            f"{TEAMS}: 'consoles' names {label}, which is no drive the file lists. drives: "
            + " ".join(labels)
            + f": {fix}"
        )
        isinstance(folder, str) and folder.startswith("/") or fail(
            f"{TEAMS}: consoles.{label} is the absolute folder its console's tabs open in, not {json.dumps(folder)}: {fix}"
        )
    return dict(consoles)


# A host's name as review links open on it (record 0071): `localhost`, or a name of letters, digits, dots and dashes,
# such as the host's Tailscale name; never a URL, a port or a path.
LINK_HOST = re.compile(r"[A-Za-z0-9.-]+")


def link_host_of(data):
    """The name this host's review links open on, as its teams file names it (record 0071; code.12): `localhost` or a
    host name, such as its Tailscale name; None for a file that names none, which opens no reading. Anything else, a
    URL, a port or a number among it, is refused naming the file, `link_host` and the teams file's writer (read.1)."""
    if "link_host" not in data:
        return None
    v = data["link_host"]
    isinstance(v, str) and LINK_HOST.fullmatch(v) or fail(
        f"{TEAMS}: 'link_host' is the name this host's review links open on, localhost or a host name such as its "
        f"Tailscale name, not {json.dumps(v)}: regenerate {TEAMS} from {WRITER}"
    )
    return v


def deployers_of(data):
    """The kits whose deployer offers their deploys on this host, as its teams file names them (record 0071; code.12):
    a list of repositories, each <owner>/<name>; [] for a file that names none, which takes no deploy offer. A value
    that is no list, or an entry that is no <owner>/<name>, is refused naming the file, `deployers` and the teams
    file's writer (read.1)."""
    if "deployers" not in data:
        return []
    v = data["deployers"]
    fix = f"regenerate {TEAMS} from {WRITER}"
    isinstance(v, list) or fail(
        f"{TEAMS}: 'deployers' lists the repositories, each <owner>/<name>, whose deployer offers "
        f"their deploys on this host, not {json.dumps(v)}: {fix}"
    )
    for repo in v:
        isinstance(repo, str) and ADDRESS.fullmatch(repo) or fail(
            f"{TEAMS}: 'deployers' names {json.dumps(repo)}, which is no <owner>/<name>: {fix}"
        )
    return list(dict.fromkeys(v))


def flume_accounts():
    """flume's accounts folder on this host, as flume and the runner find it: `$XDG_CONFIG_HOME/flume/accounts` where
    that variable names an absolute folder, else `~/.config/flume/accounts`. Each account's `host.toml` is in a folder
    of its own under it, written by flume's attach and its resident, `flume host`."""
    config = os.environ.get("XDG_CONFIG_HOME") or ""
    return (pathlib.Path(config) if config.startswith("/") else pathlib.Path.home() / ".config") / "flume" / "accounts"


def host_tomls():
    """Each account's `host.toml` in flume's accounts folder (flume_accounts), `<account>/host.toml`, in the order of
    their paths, as (path, data, None) where it reads as TOML, by Python's own tomllib (code.1), or (path, None, why)
    where it does not: the one reader of flume's host files, with no decision in it (code.7), read again at each call,
    so crew keeps no copy of what the cloud registers to a drive (registered)."""
    out = []
    for path in sorted(flume_accounts().glob("*/host.toml")):
        try:
            with open(path, "rb") as f:
                out.append((str(path), tomllib.load(f), None))
        except (OSError, ValueError) as e:  # TOMLDecodeError and UnicodeDecodeError are ValueErrors
            out.append((str(path), None, str(e)))
    return out


# The table of a host.toml that holds each drive's registered repositories, by the drive's id, as flume's resident
# writes it and the runner reads it.
REGISTERED = "registered_repositories"


def registered(drive_id, files, folder):
    """The repositories the cloud registers to the drive whose id is drive_id, from the host.toml files of flume's
    accounts folder (folder) as host_tomls answers them, [(path, data or None, why or None)], a decision of plain facts
    (code.7) that reads them as the runner does: the union of the `registered_repositories` key of the id in each file
    whose `drives` names it, each <owner>/<name> once, in order of address, owner then name without case, an entry that
    is no address passed over, and a key of a drive the file does not name read nowhere. (repos, None), or (None, why)
    where crew cannot read them, why naming the id and the file or the folder, with no default (read.1): a file that
    does not read, or whose `drives` or table is not of the form; no file naming the id; a file naming it that gives it
    something other than a list of strings; and no file naming it that gives it a key, the cloud not having sent the
    drive's repositories yet."""
    naming, values = [], []
    for path, data, why in files:
        if why is not None:
            return None, f"{path} does not read ({why})"
        drives = data.get("drives", [])
        if not (isinstance(drives, list) and all(isinstance(d, dict) and isinstance(d.get("id"), str) for d in drives)):
            return None, f"{path}'s 'drives' is not a list of drives, each with its 'id'"
        if drive_id not in {d["id"] for d in drives}:
            continue
        naming.append(path)
        table = data.get(REGISTERED, {})
        if not isinstance(table, dict):
            return None, f"{path}'s '{REGISTERED}' is not a table of each drive's repositories"
        if drive_id not in table:
            continue
        value = table[drive_id]
        if not (isinstance(value, list) and all(isinstance(v, str) for v in value)):
            return None, (
                f"{path} gives drive id {drive_id} the '{REGISTERED}' {json.dumps(value)}, which is not a list "
                "of repositories' addresses"
            )
        values.append(value)
    if not naming:
        return None, (
            f"no host.toml in {folder} names drive id {drive_id}: this host is not attached to the account of the drive"
        )
    if not values:
        return None, (
            " and ".join(naming) + (" names" if len(naming) == 1 else " name") + f" drive id {drive_id} and "
            f"give it no key in '{REGISTERED}': the cloud has not yet sent the drive's repositories"
        )
    repos = {v for value in values for v in value if ADDRESS.fullmatch(v)}
    return sorted(repos, key=lambda r: (r.split("/")[0].lower(), r.split("/")[1].lower(), r)), None


def read_teams(text):
    """The teams file's data from its text, or its bytes as read: refused, naming the file and the JSON parser's words,
    where it is no JSON, or no UTF-8, never a traceback (code.2)."""
    try:
        return json.loads(text)
    except ValueError as e:
        fail(f"{TEAMS} is no JSON ({e}): it must be regenerated by {WRITER}; crew has done nothing.")


def known(data):
    """A teams file's data, where crew can read it at all: refused, naming the file and the writer, where it is no JSON
    object, or gives a version this crew does not read, a missing one or one that is no integer among them (code.5).
    Every other check of the file is fleet_of's, which calls this first, so each refusal keeps one text."""
    isinstance(data, dict) or fail(
        f"{TEAMS} holds {json.dumps(data)[:80]}, not a teams file's object: it must be regenerated "
        f"by {WRITER}; crew has done nothing."
    )
    version = data.get("version")
    if type(version) is not int or version != VERSION:
        fail(
            f"{TEAMS} is version {json.dumps(version)}, and crew reads only version {VERSION}. "
            f"It must be regenerated by {WRITER}; crew has done nothing."
        )
    return data


def readable(text):
    """The data of a teams file's text, or its bytes as read, where crew can read it at all (read_teams, then known):
    refused, in the words crew.load gives for the same file, where it is no JSON or no UTF-8, holds no object, or gives
    a version this crew does not read. A file it gives the data of is at crew's own version, and every later check is
    fleet_of's (record 0065, point 6)."""
    return known(read_teams(text))


@functools.lru_cache(maxsize=None)
def load():
    """The drives, and everything crew reads of the hosts that serve them, from the teams file alone (record 0064;
    code.5): the file read (readable) and checked whole (fleet_of), once a process, a later call answered with the
    same fleet. The file is written by crew's own module, by `crew drive set` at setup's asking where Nix does not link
    it, or by the machine's configuration (WRITER); no fleet's file is read. This host is read
    only where the file names kept repositories. A missing file is refused naming its writers."""
    TEAMS.exists() or fail(f"{TEAMS} is missing: it must be written by {WRITER}; crew has done nothing.")
    return fleet_of(readable(TEAMS.read_bytes()), this_host, host_tomls)


def fleet_of(data, here, tomls=host_tomls):
    """The fleet a teams file's data makes, every entry checked before any is used (code.7): a function of the file's
    data and here, this host's name, or a function that reads it, called only where the file names kept repositories,
    which the fleet keeps with this host. The file at version 6 (Boomdrive record 0028) gives its drives under
    `drives`, each named by its label, with its main level, its herdr session's `folder` on its machine, the `repos`
    that folder keeps or, for a cloud drive, its `cloud_id` and the runner's two folders, `clones` and `views`, never
    both and never neither, the cloud drive's `repos` in the fleet being the repositories the cloud registers to it, read
    at each load from this host's host.toml files (tomls, host_tomls's answer, read at most once and only where a drive
    names a `cloud_id`; registered), on its own machine alone, its first blueprints repo among them, the Claude account each of its main-level roles runs under (`accounts`), how each of those
    roles runs (`runs`, runs_of), standing or on demand in the drive's own stream, and its batch setting (`review`,
    review_of), `after_changes` and `after_hours`; where given, `unit_kind`, the kind its units launch as (UNIT_KIND); `hosts`, each host crew reaches or reads, with its ssh name and kind (hosts_of); and,
    for the host it is written on, its kept repositories (repositories_of, record 0061), which the fleet keeps with
    that host as `repositories`, {"host", "named"}, or {} for none, and the consoles it opens (consoles_of), {<label>:
    <folder>}, the name its review links open on (link_host_of), `link_host`, None for none, and the kits whose deployer
    offers their deploys here (deployers_of), `deployers`, [] for none (record 0071). Data that is no object, or a file at any other version, one that still lists teams among them, is
    refused first, by known, in its words; a `teams` list in a version-6 file, which holds none, is refused here
    (code.5). No key of a former version is read: a file with no `drives` lists none."""
    known(data)
    "teams" not in data or fail(
        f"{TEAMS} lists teams, which version {VERSION} has no place for: crew runs no team. It must be "
        f"regenerated by {WRITER}; crew has done nothing."
    )
    fix = f"regenerate {TEAMS} from {WRITER}"
    # The host's kept repositories, for the host this file is written on alone (record 0061; Decision 4 of
    # a-kept-repositorys-folder-is-the-runners-container): the host is read only when the file names any.
    named = repositories_of(data)
    asked = {}

    def host():
        if "host" not in asked:
            asked["host"] = here() if callable(here) else here
        return asked["host"]

    def files():
        if "files" not in asked:
            asked["files"] = tomls()
        return asked["files"]

    repositories = {"host": host(), "named": named} if named else {}
    hosts = hosts_of(data)
    parts = {}
    for p in data.get("drives") or fail(
        f"{TEAMS} lists no drives: it must be regenerated by {WRITER}; crew has done nothing."
    ):
        label = need(p, "a drive", "label", str)
        what = f"drive {label}"
        NAME.match(label) or fail(f"{what}: a label is lowercase words with dashes")
        label not in parts or fail(f"{TEAMS} lists drive {label} twice")
        machine, session = (need(p, what, f, str) for f in ("machine", "session"))
        blueprints = need(p, what, "blueprints", list)
        for b in blueprints:
            isinstance(b, str) and re.match(r"^[^/\s]+/[^/\s]+$", b) or fail(
                f"{what}: a blueprints repo is GitHub owner/name, not {json.dumps(b)}"
            )
        # Where the drive's plan, moves and run record live: a branch <label>/main of this repository. Never a
        # default: a file without it predates state repositories and is regenerated, not guessed at.
        p.get("state") not in (None, "") or fail(
            f"{what} in {TEAMS} names no state repository ('state'): regenerate {TEAMS} from {WRITER}, which gives every "
            f"drive one"
        )
        isinstance(p["state"], str) and re.match(r"^[^/\s]+/[^/\s]+$", p["state"]) or fail(
            f"{what}: 'state' is its state repository as GitHub owner/name, not {json.dumps(p['state'])}"
        )
        # The drive's batch setting: a batch of its constructed changes is due once `after_changes` of them wait for
        # the user's read, or once `after_hours` hours have passed since its last batch with one waiting (briefs.12).
        # Never a default: the machine's configuration writes it for every drive.
        review = review_of(p, what)
        # The kind each of its units that is not a chore launches as, checked where given and never a default: a drive
        # that names none launches no new unit (runner.unkinded).
        if "unit_kind" in p:
            v = p["unit_kind"]
            isinstance(v, str) and UNIT_KIND.fullmatch(v) or fail(
                f"{what} in {TEAMS}: 'unit_kind' is the kind its units launch as, change or a kind's identity "
                f"<source>/<name>@<version>, not {json.dumps(v)}: {fix}"
            )
        # Its machine, a host the file names (hosts_of), and its herdr session's folder there, which keeps its repos.
        machine in hosts or fail(
            f"{what} runs on {machine}, which {TEAMS}'s 'hosts' does not name. hosts: "
            + (" ".join(hosts) or "none")
            + f": {fix}"
        )
        "folder" in p or fail(
            f"{what} in {TEAMS} has no 'folder', the absolute folder of its herdr session on {machine}: {fix}"
        )
        folder = p["folder"]
        isinstance(folder, str) and folder.startswith("/") or fail(
            f"{what} in {TEAMS}: 'folder' is the absolute folder of its herdr session on {machine}, not {json.dumps(folder)}: {fix}"
        )
        # Its repositories: the `repos` its folder keeps, or, for a cloud drive, the ones the cloud registers to its
        # `cloud_id`, read from this host's host.toml files, never both and never neither.
        cloud = "cloud_id" in p
        if cloud:
            "repos" not in p or fail(
                f"{what} in {TEAMS} gives both 'repos' and 'cloud_id': a drive keeps the repositories its 'repos' lists, "
                f"or, as a cloud drive, the ones the cloud registers to its 'cloud_id', never both: {fix}"
            )
            cloud_id = p["cloud_id"]
            isinstance(cloud_id, str) and cloud_id or fail(
                f"{what} in {TEAMS}: 'cloud_id' is the id of its drive in Boomdrive Cloud, not {json.dumps(cloud_id)}: {fix}"
            )
            for k, of in (("clones", "the runner's folder of clones"), ("views", "the runner's folder of views")):
                k in p or fail(
                    f"{what} in {TEAMS} names 'cloud_id' {cloud_id} and gives no '{k}', {of}, an absolute folder: {fix}"
                )
                isinstance(p[k], str) and p[k].startswith("/") or fail(
                    f"{what} in {TEAMS}: '{k}' is {of}, an absolute folder, not {json.dumps(p[k])}: {fix}"
                )
            machine == host() or fail(
                f"{what} in {TEAMS} names 'cloud_id' {cloud_id} and runs on {machine}, and crew runs on {host()}: crew "
                f"reads a cloud drive's repositories only on its own machine, from the host.toml files there: {fix}"
            )
            repos, why = registered(cloud_id, files(), flume_accounts())
            repos is not None or fail(
                f"{what}'s repositories, those the cloud registers to its drive {cloud_id}, can't be "
                f"read: {why}; crew has done nothing."
            )
        else:
            "repos" in p or fail(
                f"{what} in {TEAMS} gives neither 'repos', the repositories its folder keeps on {machine}, each "
                f"<owner>/<name>, nor 'cloud_id', the id of its drive in Boomdrive Cloud, whose repositories the cloud "
                f"registers: {fix}"
            )
            repos = p["repos"]
            isinstance(repos, list) or fail(
                f"{what} in {TEAMS}: 'repos' lists the repositories its folder keeps on "
                f"{machine}, each <owner>/<name>, not {json.dumps(repos)}: {fix}"
            )
            for k in repos:
                isinstance(k, str) and ADDRESS.fullmatch(k) or fail(
                    f"{what} in {TEAMS}: 'repos' names {json.dumps(k)}, which is no <owner>/<name>: {fix}"
                )
        accounts = accounts_of(p, what)
        # Its first blueprints repo, kept on its machine: among its repos, or named in `repositories` where its
        # machine is the host the file is written on; a cloud drive's among the repositories the cloud registers to it.
        b0 = blueprints[0]
        if cloud:
            b0 in repos or fail(
                f"{what}: {b0}, its first blueprints repo, is not among the repositories the cloud registers to its drive "
                f"{cloud_id}, which are " + (", ".join(repos) or "none") + f": pick {b0} for the drive on the cloud's "
                "page, or name another of them as the drive's blueprints repository; crew has done nothing."
            )
        else:
            b0 in repos or b0 in named and repositories["host"] == machine or fail(
                f"{what}: {machine} keeps no {b0}, its first blueprints repo: {TEAMS} lists it neither in the drive's "
                f"'repos' nor in 'repositories' for {machine}: {fix}"
            )
        drive = dict(
            p,
            label=label,
            ssh=hosts[machine]["ssh"],
            folder=folder,
            repos=list(dict.fromkeys(repos)),
            accounts=accounts,
            review=review,
            roles=roles_of(p, what),
        )
        # A herdr session runs under one account: two of the drive's roles in one session name one.
        by = {}
        for role in MAIN_STANDING + ("reviewer",):
            by.setdefault(role_session(drive, role), []).append(role)
        for s, rs in by.items():
            named_ = sorted({accounts[role] for role in rs})
            len(named_) == 1 or fail(
                f"{what}'s "
                + ", ".join(f"{role} ({accounts[role]})" for role in rs)
                + f" run in session {s} under "
                + " and ".join(named_)
                + f", and a herdr session runs under one account: {fix}"
            )
        # The drive's checkout, where its roles start: its first blueprints repo where its machine keeps it, the
        # teams file's checkout where the file names it for this host (Decision 6 of
        # a-kept-repositorys-folder-is-the-runners-container), else the runner's view of it for a cloud drive, else its
        # folder's (kept_at).
        drive["checkout"] = kept_at({"repositories": repositories}, machine, drive, b0)["main"]
        drive["runs"] = runs_of(p, what)
        drive["sessions"] = {r: role_session(drive, r) for r in MAIN_STANDING + ("reviewer",)}
        parts[label] = drive
    return {
        "hosts": hosts,
        "drives": parts,
        "repositories": repositories,
        "consoles": consoles_of(data, list(parts)),
        "link_host": link_host_of(data),
        "deployers": deployers_of(data),
    }


# ---------------------------------------------------------------------------------------------- crew drive set
# The decisions of crew drive set <label>, which names a drive in this host's teams file from its flags and makes its
# state, at setup's asking on a host Nix does not configure (Boomdrive record 0009's amendment; record 0064; code.5),
# each key a flag named as the file names it, how each role runs by --runs <role> standing|on-demand and the batch
# setting by --review <after_changes> <after_hours> (record 0064 as amended 2026-11-09): each a function of plain facts
# (code.7), the reads and acts thin around them in plan.py's drive_set.


def aside_of(teams):
    """Where crew drive set moves a teams file crew cannot read at all, once, beside it."""
    return teams.with_name(teams.name + ".before-drive-set")


def sentence(words):
    """A refusal's words ended with one period, whether or not they end with one, so the next sentence follows."""
    words = words.rstrip()
    return words if words.endswith(".") else words + "."


def drive_given(a, here):
    """The drive crew drive set's flags give (a, the parsed flags), from the flags alone, every key a flag with no
    default (code.5): {"drive": its entry, "hosts": {<host>: {"ssh", "kind"}}, "console": its folder or None,
    "repositories": {<owner/name>: {"dir", "checkout"}}}. here is the host the command runs on, whose kept repositories
    --repositories names. A cloud drive gives --cloud-id, --clones and --views together, in place of --repos and
    --repositories, and its entry names `cloud_id`, `clones` and `views` and no `repos`, its repositories being the ones
    the cloud registers to it (the cloud-drives spec). A flag left out, given more often than its count or given a
    value crew does not accept for its key is refused naming the flag, before anything is read or written (read.1,
    code.2), as are flags that disagree: a first --blueprints not among --repos, a --machine not among --hosts, a
    --repositories address not among --repos, --repositories where --machine is not here, a cloud drive's three flags
    not all given, and --repos or --repositories given with --cloud-id."""
    label = a.label
    NAME.match(label or "") or fail(
        f"crew drive set: a drive's label is lowercase words with dashes, not {json.dumps(label)}; "
        "nothing was read or written"
    )

    def no(flag, why):
        fail(f"crew drive set {label}: {flag} {why}; nothing was read or written")

    def given(flag):
        return getattr(a, flag[2:].replace("-", "_")) or []

    def once(flag, what, required=True):
        v = given(flag)
        if not v:
            if required:
                no(flag, f"is required: {what}")
            return None
        len(v) == 1 or no(flag, f"is given {len(v)} times, and it is given once: {what}")
        return v[0]

    def some(flag, what):
        return given(flag) or no(flag, f"is required, once or more: {what}")

    def address(flag, v):
        ADDRESS.fullmatch(v) or no(flag, f"names {json.dumps(v)}, which is no <owner>/<name>")
        return v

    def absolute(flag, v):
        v.startswith("/") or no(flag, f"is an absolute path, not {json.dumps(v)}")
        return v

    def distinct(flag, names):
        seen = set()
        for n in names:
            n not in seen or no(flag, f"names {n} twice, and each is given once")
            seen.add(n)
        return names

    def per_role(flag, what, value):
        pairs = given(flag) or no(flag, "is required once for each role, " + ", ".join(KIND_ROLES) + f": {what}")
        out = {}
        for role, v in pairs:
            role in KIND_ROLES or no(flag, f"names {role}, which is no main-level role. roles: " + " ".join(KIND_ROLES))
            role not in out or no(flag, f"names the {role} twice, and each role is given once")
            out[role] = value(role, v)
        for role in KIND_ROLES:
            role in out or no(flag, f"leaves out the {role}: it is given once for each role, " + ", ".join(KIND_ROLES))
        return {role: out[role] for role in KIND_ROLES}

    def account(role, v):
        NAME.match(v) or no(
            "--accounts", f"gives the {role} {json.dumps(v)}, which is no Claude account's name crew accepts"
        )
        return v

    def runs(role, v):
        v in RUNS or no("--runs", f"gives the {role} {json.dumps(v)}, and a role runs " + " or ".join(RUNS))
        return v

    state = address("--state", once("--state", "the drive's state repository, <owner>/<name>"))
    blueprints = distinct(
        "--blueprints",
        [
            address("--blueprints", b)
            for b in some("--blueprints", "the drive's blueprints repos, each <owner>/<name>, the first its default")
        ],
    )
    machine = once("--machine", "the host its main level runs on, as hostname -s names it")
    NAME.match(machine) or no("--machine", f"is a host's name crew accepts, not {json.dumps(machine)}")
    session = once("--session", "the herdr session its main level runs in")
    session or no("--session", "names no herdr session")
    folder = absolute("--folder", once("--folder", "the absolute folder of its herdr session on its machine"))
    # A cloud drive's three flags, all or none, in place of --repos and --repositories.
    cloud_flags = ("--cloud-id", "--clones", "--views")
    cloud = [f for f in cloud_flags if given(f)]
    for flag in cloud_flags:
        not cloud or flag in cloud or no(
            flag,
            "is required with "
            + " and ".join(cloud)
            + ": a cloud drive gives "
            + ", ".join(cloud_flags[:-1])
            + f" and {cloud_flags[-1]} together",
        )
    for flag in ("--repos", "--repositories"):
        not cloud or not given(flag) or no(
            flag,
            "is given with --cloud-id: a cloud drive's repositories are the ones the cloud "
            "registers to it, which crew reads from this host's host.toml, so it gives neither "
            "--repos nor --repositories",
        )
    if cloud:
        cloud_id = once("--cloud-id", "the id of the drive's drive in Boomdrive Cloud")
        cloud_id or no("--cloud-id", "names no drive's id")
        clones = absolute("--clones", once("--clones", "the runner's folder of clones, <dataDir>/repositories"))
        views = absolute("--views", once("--views", "the runner's folder of views, its repository root"))
        repos = []
    else:
        repos = distinct(
            "--repos",
            [
                address("--repos", r)
                for r in some("--repos", "the repositories its folder keeps on its machine, each <owner>/<name>")
            ],
        )
    accounts = per_role("--accounts", "the Claude account each role runs under", account)
    runs_ = per_role("--runs", "how each role runs, " + " or ".join(RUNS), runs)
    changes, hours = once(
        "--review",
        "after_changes, how many of the drive's constructed changes waiting for the user's "
        "read make a batch due, and after_hours, how many hours since its last batch make one due",
    )
    re.fullmatch(r"[0-9]+", changes) and int(changes) >= 1 or no(
        "--review",
        f"gives after_changes {json.dumps(changes)}, how many of the drive's constructed changes waiting for the "
        "user's read make a batch due, and that is a whole number of at least 1",
    )
    re.fullmatch(r"[0-9]+(\.[0-9]+)?", hours) and float(hours) > 0 or no(
        "--review",
        f"gives after_hours {json.dumps(hours)}, how many hours since the drive's last batch make one due, and "
        "that is a number above 0",
    )
    review = {
        "after_changes": int(changes),
        "after_hours": int(float(hours)) if float(hours).is_integer() else float(hours),
    }
    unit_kind = once(
        "--unit-kind",
        "the kind each of its units that is not a chore launches as, change or a kind's identity "
        "<source>/<name>@<version>",
    )
    UNIT_KIND.fullmatch(unit_kind) or no(
        "--unit-kind",
        f"is {json.dumps(unit_kind)}, and the kind a drive's units launch as is change or a kind's identity "
        "<source>/<name>@<version>",
    )
    hosts = {}
    for host, ssh, kind in some("--hosts", "each host the drive needs, by its name, with its ssh name and its kind"):
        NAME.match(host) or no("--hosts", f"names {json.dumps(host)}, which is no host's name crew accepts")
        host not in hosts or no("--hosts", f"names {host} twice, and each host is given once")
        ssh or no("--hosts", f"gives {host} no ssh name")
        kind in HOST_KINDS or no(
            "--hosts", f"gives {host} the kind {json.dumps(kind)}, which is " + " or ".join(HOST_KINDS)
        )
        hosts[host] = {"ssh": ssh, "kind": kind}
    roles = {}
    for role, key, v in given("--roles"):
        role in MAIN_ROLES or no(
            "--roles", f"names {role}, which crew has no definition for. roles: " + " ".join(MAIN_ROLES)
        )
        key in ("model", "effort", "session") or no(
            "--roles", f"sets {role}'s {json.dumps(key)}, and a role's model, effort or session is set"
        )
        key not in roles.get(role, {}) or no("--roles", f"sets {role}'s {key} twice, and each is set once")
        v or no("--roles", f"sets {role}'s {key} to nothing")
        key != "effort" or v in EFFORTS or no(
            "--roles",
            f"sets {role}'s effort to {json.dumps(v)}, which is no effort level. levels: " + " ".join(EFFORTS),
        )
        roles.setdefault(role, {})[key] = v
    console = once("--console", "the absolute folder the drive's console's tabs open in on this host", required=False)
    console is None or absolute("--console", console)
    repositories = {}
    for repo, d, checkout in given("--repositories"):
        address("--repositories", repo)
        repo not in repositories or no("--repositories", f"names {repo} twice, and each is given once")
        repositories[repo] = {"dir": absolute("--repositories", d), "checkout": absolute("--repositories", checkout)}
    cloud or blueprints[0] in repos or no(
        "--blueprints",
        f"names {blueprints[0]} first, the drive's default, and --repos does not name it: the drive's first "
        "blueprints repo is kept on its machine, among --repos",
    )
    machine in hosts or no(
        "--machine", f"is {machine}, which --hosts does not name: the drive's machine is among --hosts"
    )
    for repo in repositories:
        repo in repos or no(
            "--repositories",
            f"names {repo}, which --repos does not: a kept repository of the drive is among its --repos",
        )
    not repositories or machine == here or no(
        "--repositories",
        f"names the kept repositories of the host crew drive set runs on, {here}, and the drive's machine is {machine}",
    )
    drive = {
        "label": label,
        "blueprints": blueprints,
        "state": state,
        "machine": machine,
        "session": session,
        "folder": folder,
        "accounts": accounts,
        "runs": runs_,
        "review": review,
        "unit_kind": unit_kind,
    }
    drive.update({"cloud_id": cloud_id, "clones": clones, "views": views} if cloud else {"repos": repos})
    if roles:
        drive["roles"] = roles
    return {"drive": drive, "hosts": hosts, "console": console, "repositories": repositories}


def teams_text(data):
    """A teams file's text as crew's module writes it (json.nix, flake.2): every object's keys sorted, no space between
    tokens and no newline after, so for the same settings it holds the same bytes whichever wrote it."""
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def settable(data):
    """A teams file's data, as readable gives it, in the shape crew drive set needs to keep what each part holds beside
    the drive (record 0065, point 8): refused, naming the key, where `drives` is no list of objects, or `hosts`,
    `consoles` or `repositories` is no object, since the set could neither read nor keep what such a part holds. A
    part that is absent or null holds nothing to keep, and passes. Every other check is fleet_of's, of the file the set
    would write."""
    drives = data.get("drives")
    drives is None or isinstance(drives, list) or fail(
        f"{TEAMS}: 'drives' lists each drive as an object, not {json.dumps(drives)[:80]}"
    )
    for d in drives or []:
        isinstance(d, dict) or fail(f"{TEAMS}: 'drives' lists {json.dumps(d)[:80]}, which is no drive's object")
    for key in ("hosts", "consoles", "repositories"):
        v = data.get(key)
        v is None or isinstance(v, dict) or fail(f"{TEAMS}: '{key}' is an object, not {json.dumps(v)[:80]}")


def teams_set(data, given, here):
    """The teams file's data (None for no file) with the drive given (drive_given) set in it, and the path of each key
    it changed, never its value: the drive's entry replaced whole, drives.<label> for a new drive or one the file lists
    more than once, which is written once, else drives.<label>.<key> for each key that changed; each host given set,
    hosts.<host>; the drive's console set or removed, consoles.<label>; each kept repository given set, and one the file
    holds kept only while another drive whose machine is here lists it in its repos, repositories.<owner/name>; the
    drives with a label that is a string in the order of their labels, then any other in the file's order; the version
    crew's own; every other key the file holds kept as it is, every other drive as the file holds it, its repos read
    only where they are a list and only their strings, and a consoles or repositories left empty left out. A file's
    data settable refuses is refused in its words, with nothing set (record 0065, point 8)."""
    if data is not None:
        settable(data)
    was = data if data is not None else {}
    drive = given["drive"]
    label = drive["label"]
    new = dict(was, version=VERSION)
    mine = [d for d in was.get("drives") or [] if d.get("label") == label]
    others = [d for d in was.get("drives") or [] if d.get("label") != label]
    new["drives"] = sorted(
        others + [drive], key=lambda d: (0, d["label"]) if isinstance(d.get("label"), str) else (1, "")
    )
    new["hosts"] = dict(was.get("hosts") or {}, **given["hosts"])
    consoles = {k: v for k, v in (was.get("consoles") or {}).items() if k != label}
    if given["console"] is not None:
        consoles[label] = given["console"]
    kept_by = {
        r
        for d in others
        if d.get("machine") == here and isinstance(d.get("repos"), list)
        for r in d["repos"]
        if isinstance(r, str)
    }
    repositories = {r: e for r, e in (was.get("repositories") or {}).items() if r in kept_by}
    repositories.update(given["repositories"])
    for key, value in (("consoles", consoles), ("repositories", repositories)):
        if value:
            new[key] = value
        else:
            new.pop(key, None)

    def same(x, y):
        return teams_text(x) == teams_text(y)

    old = mine[0] if len(mine) == 1 else None
    changed = (
        [f"drives.{label}"]
        if old is None
        else [
            f"drives.{label}.{k}"
            for k in sorted(set(old) | set(drive))
            if k not in old or k not in drive or not same(old[k], drive[k])
        ]
    )
    was_hosts = was.get("hosts") or {}
    changed += [
        f"hosts.{h}" for h in sorted(given["hosts"]) if h not in was_hosts or not same(was_hosts[h], given["hosts"][h])
    ]
    if (was.get("consoles") or {}).get(label) != consoles.get(label):
        changed.append(f"consoles.{label}")
    was_kept = was.get("repositories") or {}
    changed += [
        f"repositories.{r}"
        for r in sorted(set(was_kept) | set(repositories))
        if r not in was_kept or r not in repositories or not same(was_kept[r], repositories[r])
    ]
    return new, changed


def teams_step(f):
    """What crew drive set does to the teams file, from plain facts (f): whether it is a link (linked) and where it
    points (target), its text or None where there is none or it cannot be read (text), whether its aside is taken
    (aside_taken), the drive given (drive_given) and this host (here), the text as read in bytes or as a string. One of: {"step": "write", "text", "changed"},
    a new file or the drive set in one that loads; {"step": "unchanged"}, the text it would write being the file's
    own; {"step": "aside", "reason", "text", "changed"}, a file crew cannot read at all (readable: no JSON, no UTF-8,
    no object, or at a version this crew does not read) moved once to its aside and the file written new;
    {"step": "linked", "target"}, a link whose file names the drive as given, written nothing. A file at crew's own
    version is crew's own, never moved aside, since that would drop every other drive it names (record 0065, point 6;
    code.5): the drive is set in it (teams_set) before it is checked, whatever it held for the drive's entry, the hosts,
    console and kept repositories the flags give, so the set mends what it replaces, and the file it would write is
    checked (fleet_of) (record 0065, point 8). Refused, with nothing written: an aside already taken (read.4); a file at
    crew's own version whose parts are of a shape the set cannot keep (settable), in settable's words, or that still
    fails a check once the drive is set, in fleet_of's, each saying the set sets only what its flags give and that the
    file and every drive it names are left as they are, whether or not the aside is taken; a link whose file does not
    name the drive as given, naming each key that differs or is missing and services.crew.settings.drives.<label>; and
    a file crew would write where there was none or it was moved aside that it would refuse (fleet_of), in fleet_of's
    words."""
    given, here = f["given"], f["here"]
    label = given["drive"]["label"]

    def checked(data):
        try:
            fleet_of(data, here, host_tomls)
        except Refusal as e:
            fail(f"the teams file crew drive set would write is refused: {e} Nothing was written.")
        return data

    if f["linked"]:
        where = (
            f"{TEAMS} is a link to {f['target']}, which crew's module writes, and crew drive set writes nothing there"
        )
        fix = (
            f"the machine's configuration gives the drive in services.crew.settings.drives.{label}, and its hosts, console and kept "
            "repositories beside it in services.crew.settings; nothing was made"
        )
        f["text"] is not None or fail(f"{where}; crew cannot read the file it links to: {fix}")
        try:
            data = read_teams(f["text"])
            fleet_of(data, here, host_tomls)
        except Refusal as e:
            fail(f"{where}; crew cannot load the file it links to ({e}): {fix}")
        changed = teams_set(data, given, here)[1]
        not changed or fail(
            f"{where}; the file it links to does not name drive {label} as given, "
            + ", ".join(changed)
            + f" differing or missing: {fix}"
        )
        return {"step": "linked", "target": f["target"]}
    if f["text"] is None:
        data, changed = teams_set(None, given, here)
        return {"step": "write", "text": teams_text(checked(data)), "changed": changed}
    try:
        old = readable(f["text"])
    except Refusal as e:
        aside = aside_of(TEAMS)
        not f["aside_taken"] or fail(
            f"{TEAMS} is a file crew cannot load ({e}), and {aside}, where crew drive set moves such a file once, is taken: "
            "both are left as they are, and nothing was written"
        )
        data, changed = teams_set(None, given, here)
        return {"step": "aside", "reason": str(e), "text": teams_text(checked(data)), "changed": changed}
    # crew's own file is set before it is checked, so a fault in what the set replaces is mended by it, and never moved
    # aside, since that would drop every other drive it names (record 0065, points 6 and 8).
    kept = (
        f"crew drive set sets only drive {label}'s entry and the hosts, console and kept repositories its flags give, and "
        f"moves aside only a file crew cannot read at all, so {TEAMS} and every drive it names are left as they are, and "
        "nothing was written"
    )
    try:
        data, changed = teams_set(old, given, here)
    except Refusal as e:
        fail(
            f"{TEAMS} is at crew's version {VERSION}, and crew drive set cannot keep what it holds beside drive {label}: "
            f"{sentence(str(e))} {kept}"
        )
    try:
        fleet_of(data, here, host_tomls)
    except Refusal as e:
        fail(f"the teams file crew drive set would write is refused: {sentence(str(e))} {kept}")
    text = teams_text(data)
    now = f["text"].decode() if isinstance(f["text"], bytes) else f["text"]  # UTF-8, since it loaded
    return {"step": "unchanged"} if text == now else {"step": "write", "text": text, "changed": changed}


def state_unmade(label, words):
    """What crew drive set says when the teams file names the drive as given and its state was not made (words, the
    state's refusal): that the file names it, why the state was not made, and that the same command run again makes
    it, finishing what this run left (record 0065, point 7)."""
    return (
        f"{TEAMS} names drive {label} as given, and its state was not made: {sentence(words)} crew drive set {label} run "
        "again with the same flags makes it."
    )


def state_said(st):
    """What crew state init says it did to a drive's branch (plan.py's state_init returns st): the steps it took, or
    that the branch exists and there was nothing to do."""
    if st["outcome"] == "exists":
        return f"{st['branch']} of {st['repository']} exists, at {st['tip'][:7]}: nothing to do"
    return f"{st['branch']} of {st['repository']} {st['tip'][:7]}: " + "; ".join(st["did"])


def drive_said(done, as_json):
    """crew drive set's answer from what it did (done: its label, its teams file's {"file", "outcome", "aside",
    "reason", "target", "changed"} and its state's, as state_init returns it): a line for a file moved aside, then
    one for the teams file and one for the state; or, as_json, one JSON object naming the label, the teams file's
    outcome, written, unchanged or linked, the path a file was moved to or null and the keys changed, and the state's
    repository, branch, tip, outcome, made, finished or exists, and the steps it took."""
    label, t, st = done["label"], done["teams"], done["state"]
    if as_json:
        return json.dumps(
            {
                "label": label,
                "teams": {
                    "file": t["file"],
                    "outcome": t["outcome"],
                    "aside": t.get("aside"),
                    "changed": t.get("changed") or [],
                },
                "state": {k: st[k] for k in ("repository", "branch", "tip", "outcome", "did")},
            }
        )
    lines = [f"{t['file']} moved to {t['aside']}: crew could not load it: {t['reason']}"] if t.get("aside") else []
    if t["outcome"] == "written":
        lines.append(
            f"{t['file']}: drive {label} set, "
            + ("changing " + ", ".join(t["changed"]) if t.get("changed") else "no key changed")
        )
    elif t["outcome"] == "unchanged":
        lines.append(f"{t['file']} names drive {label} as given: nothing written")
    else:
        lines.append(
            f"{t['file']} is a link to {t['target']}, which crew's module writes: nothing written there, and it names "
            f"drive {label} as given"
        )
    return "\n".join(lines + [state_said(st)])


def ssh_of(fleet, host):
    """The name ssh reaches a host by, as the teams file's `hosts` gives it (record 0064); refused, naming the host and
    `hosts`, for a host the file does not name, with no ssh run (read.1)."""
    e = fleet["hosts"].get(host) or fail(
        f"{host} is no host {TEAMS}'s 'hosts' names, so crew can't reach it. hosts: "
        + (" ".join(sorted(fleet["hosts"])) or "none")
    )
    return e["ssh"]


def is_mac(fleet, host):
    """Whether a host is a Mac, as the teams file's `hosts` gives its kind (record 0064): True for darwin, False for
    nixos, and None for a host the file does not name, which is neither (read.1)."""
    e = fleet["hosts"].get(host)
    return None if not e else e["kind"] == "darwin"


def drive_of(fleet, label):
    return fleet["drives"].get(label) or fail(f"no drive '{label}'. drives: " + " ".join(fleet["drives"]))


def role_runs(fleet, label, role):
    """How a drive's main-level role runs, RUNS_STANDING or RUNS_ON_DEMAND, as the drive's `runs` names it (record 0064
    as amended 2026-11-09); refused for a role of no KIND_ROLES and a drive the teams file does not name."""
    role in KIND_ROLES or fail(f"{role} is no main-level role that runs as a kind. roles: " + " ".join(KIND_ROLES))
    return drive_of(fleet, label)["runs"][role]


def kind_role_of(fleet, name):
    """The drive and role an agent name is, (label, role), where the name is <label>-<role> and its drive's `runs`
    names that role on demand (on_demand); None for any other name, a role that stands among them."""
    for label, p in fleet["drives"].items():
        for role in KIND_ROLES:
            if name == f"{label}-{role}" and on_demand(p, role):
                return label, role
    return None


# The place a role's run is, as its role record names it: <Kind>--<Name>, crew-<role>--<label>.
RUN_PLACE = re.compile(r"crew-([a-z]+)--([a-z0-9][a-z0-9-]*)")


def run_of(fleet, place):
    """The role's run a Flume place is (record 0047 move 6), (label, role), from its path alone: its folder is
    crew-<role>--<label>, the place the role record names, and its drive's `runs` names that role on demand
    (on_demand). None for any other place, a change's or a fix's among them, and for one so named whose role stands."""
    m = RUN_PLACE.fullmatch(pathlib.PurePath(place or "").name)
    if not m or m[2] not in fleet["drives"] or m[1] not in KIND_ROLES:
        return None
    return (m[2], m[1]) if on_demand(fleet["drives"][m[2]], m[1]) else None


def run_here(fleet=None):
    """The role's run this command runs in, (label, role), read from FLUME_PLACE, the place Flume started it in; None
    elsewhere. The teams file is read only for a place named as a run's."""
    place = os.environ.get("FLUME_PLACE")
    if not place or not RUN_PLACE.fullmatch(pathlib.PurePath(place).name):
        return None
    return run_of(fleet or load(), place)


def caller(fleet=None):
    """The agent a crew command runs as: CREW_AGENT, which crew gives each agent it starts, else the role's run its
    place is, named as the role, <label>-<role> (run_here); None for the user."""
    name = os.environ.get("CREW_AGENT")
    if name:
        return name
    run = run_here(fleet)
    return f"{run[0]}-{run[1]}" if run else None


def caller_label(fleet=None):
    """The drive a crew command runs as: CREW_LABEL, which crew gives each agent it starts, else the label of the
    role's run its place is (run_here); None for none."""
    label = os.environ.get("CREW_LABEL")
    if label:
        return label
    run = run_here(fleet)
    return run[0] if run else None


def run_exports(run):
    """What plugin/bin/crew sets for a role's run before it runs or forwards any command (code.3): its name and
    drive as a standing agent's CREW_AGENT and CREW_LABEL, and no Claude session, which a run has none of crew's
    to read, as shell assignments quoted (teams.9); nothing for a place that is no run."""
    if not run:
        return ""
    return "export " + " ".join(
        f"{k}={shlex.quote(v)}"
        for k, v in (("CREW_AGENT", f"{run[0]}-{run[1]}"), ("CREW_LABEL", run[0]), ("CREW_SESSION", ""))
    )


def role_session(p, role):
    """The session a main-level role runs in: the one its drive's `roles` names for its definition, else the
    main level's; the reviewer, named none, opens beside the planner (record 0035)."""
    o = (p.get("roles") or {}).get("main-ops" if role == "ops" else role) or {}
    if "session" in o:
        return o["session"]
    return role_session(p, "planner") if role == "reviewer" else p["session"]


@functools.lru_cache(maxsize=None)
def this_host():
    """The host crew runs on, as `hostname -s` names it: the same name the teams file's `hosts` and each drive's
    `machine` use. Read once a process."""
    return subprocess.run(["hostname", "-s"], capture_output=True, text=True, check=True).stdout.strip()


def on_machine(fleet, host, argv, input=None):
    """Run a command on a host: here when it is this host, else over ssh by the name the teams file gives it (ssh_of),
    never prompting. A host that does not answer exits 255, as ssh does. herdr here goes through its session's Herdr, so what it does is read again."""
    if host == this_host():
        if argv[:2] == ["herdr", "--session"] and input is None:
            return herdr_in(argv[2]).run(*argv[3:])
        return subprocess.run(argv, input=input, capture_output=True, text=True)
    return subprocess.run(
        ["ssh", "-o", "BatchMode=yes", ssh_of(fleet, host), shlex.join(argv)],
        input=input,
        capture_output=True,
        text=True,
    )


def place_of_agent(fleet, name):
    """The host and herdr session an agent crew starts runs in, from its name alone: a main level's standing role or
    its reviewer."""
    for p in fleet["drives"].values():
        l = p["label"]
        for role in MAIN_STANDING + ("reviewer",):
            if name == f"{l}-{role}":
                return p["machine"], role_session(p, role)
    fail(f"no agent {name}: crew starts none by that name")


def label_of_agent(fleet, name):
    """The drive an agent crew starts works for, from its name alone."""
    for l in fleet["drives"]:
        if name in (f"{l}-{r}" for r in MAIN_STANDING + ("reviewer",)):
            return l
    return None


def send_door(fleet, name, caller, here):
    """Where crew send delivers (briefs.10, record 0035): a drive named by its label, as (label, its operator). Any
    other name, a team's from before teams left among them, is refused naming the drives, never placed by a guess
    (read.1), and so is the operator sending to its own drive, which it carries on with crew tell. here is this host:
    a drive another host runs is sent to from here once this host's teams file names it, never by crew send run on
    that host over ssh (record 0068), which the refusal says, with nothing sent."""
    name in fleet["drives"] or fail(
        f"crew send sends to a drive by its label, not '{name}': drives "
        f"{' '.join(sorted(fleet['drives'])) or 'none'}. A drive another host runs is "
        f"sent to from here once {TEAMS} on {here} names it, as the host's "
        "configuration writes it, never by crew send run on that host over ssh; "
        "nothing was sent"
    )
    door = f"{name}-operator"
    if caller == door:
        fail(f"you are {name}'s door: carry it on with `crew tell <agent>`")
    return name, door


# Whom a word from the board goes to, by the role its item's kind names (record 0038 §3, board-page "A word goes to the
# agent its item's kind names"): a bolt's, a unit's or chore's, a fix's, a proposal's or a batch's planner; a signal's or
# a record's design agent; a landing's, a deploy's or an operation's main-level ops; and any other kind's, the
# drive's operator.
ROLE_OF = {
    "bolt": "planner",
    "unit": "planner",
    "fix": "planner",
    "proposal": "planner",
    "batch": "planner",
    "signal": "design",
    "record": "design",
    "landing": "ops",
    "deploy": "ops",
    "operation": "ops",
}


def tell(
    fleet, name, text, record=True, sender=None, taken=False, what="its prompt", again="", ask="tell", reading=None
):
    """Send an agent a prompt wherever it runs, marked as crew's: `[crew tell from <sender>]` for what crew tell
    carries for someone, `[crew]` for crew's own greetings and notices, so the recipient, and crew reading its
    transcript, never take it for the user's typing. A tell reaches its agent as a prompt or not at all (teams.11):
    an agent that is not up, one waiting on a question in its pane, and one crew can't read that of is reported, with
    nothing typed, and the tell fails. With taken, the text is taken or sent again (send_taken), and a sending not
    taken fails the tell, saying so of what was sent, with again, what to do once it is ready, when it was never
    taken. A tell is in the run record of the recipient's drive, with its length and never its text.

    To a role its drive runs as its kind (record 0047 move 6), with no standing agent of it up, the tell is an ask
    of the role instead, of the kind ask, from the sender or crew (tell_ask), and does not fail for the agent not being
    up; a standing agent of it still up is told as today, and one crew can't read is refused (asks_instead). reading,
    what waits_on_question read of the agent, where the caller already read it."""
    host, session = place_of_agent(fleet, name)
    status, asking, unread = reading or waits_on_question(fleet, name)
    run = kind_role_of(fleet, name)
    if asks_instead(run, status, unread):
        return tell_ask(fleet, run, text, sender or "crew", ask)
    why = tell_refusal(name, host, status, asking, unread, run)
    if why:
        print(why, file=sys.stderr)
        return False
    mark = f"[crew tell from {sender}]" if sender else "[crew]"
    if taken:
        how, why = send_taken(fleet, name, f"{mark} {text}")
        if how != "taken":
            print(untaken_said(name, what, how, why, again), file=sys.stderr)
        sent = how == "taken"
    else:
        r = on_machine(fleet, host, ["herdr", "--session", session, "agent", "prompt", name, f"{mark} {text}"])
        if r.returncode:
            print(typed_refusal(name, host, r.stderr), file=sys.stderr)
        sent = r.returncode == 0
    if sent and record:
        import record as rec  # record imports this module

        rec.emit(label_of_agent(fleet, name), "tell", on=[f"agent/{name}"], why=f"tell {name}", Chars=len(text))
    return sent


def asks_instead(run, status, unread):
    """Whether a tell is an ask of the role rather than a prompt (role-runs "A tell finds a standing agent of the role
    first"): the agent is a role its drive runs as its kind, run, and crew read that no standing agent of it is up.
    One still up is told as today; one crew could not read is refused (tell_refusal), never asked on a guess (read.1)."""
    return bool(run) and status is None and not unread


def tell_ask(fleet, run, text, frm, what="tell"):
    """A tell to a role that runs as its kind, run (label, role), written as an ask of the role on its drive's
    branch (plan.ask_write), from frm, carrying the text, typed into no pane; `asked <label>-<role>` once it is
    written. Whether it was written: an ask crew could not write is said, as a tell not typed is."""
    import plan  # plan imports this module

    name = f"{run[0]}-{run[1]}"
    try:
        plan.ask_write(fleet, run[0], run[1], what, frm, words=text)
    except Refusal as e:
        print(f"could not ask {name}: {e}; nothing was sent", file=sys.stderr)
        return False
    print(f"asked {name}")
    return True


def send(fleet, name, text):
    """Send the text to the door of the drive named by its label (briefs.10): a tell to its operator, marked with
    who sent it and `(sent to <name>)` before the text, so the operator knows whom it is for. A send runs on this host
    for any drive its teams file names, whichever machine runs it (record 0068): the prompt is typed there through ssh
    and herdr (tell), and the entry is this host's, pushed from here. A send is one `send` entry in
    the receiving drive's record, with its length and never its text, and no tell entry; one that typed nothing
    records nothing, and one whose entry's push was refused, the entry kept here (record.2), is still made. To an
    operator that runs as its kind, with no standing operator up, the send is a `send` ask of it
    carrying `(sent to <name>)` and the text, its entry the ask's (tell)."""
    import record as rec  # record imports this module

    label, door = send_door(fleet, name, caller(fleet), this_host())
    run = kind_role_of(fleet, door)
    reading = waits_on_question(fleet, door) if run else None
    asked = bool(reading) and asks_instead(run, reading[0], reading[2])
    sent = tell(fleet, door, f"(sent to {name}) {text}", record=False, sender=rec.who(), ask="send", reading=reading)
    if sent and not asked:
        rec.emit(label, "send", on=[f"agent/{door}"], why=f"send {name}", Chars=len(text))
    return sent


# The kinds of item a word from the board is on: a dock's, and a batch, a record and the drive itself.
KINDS = (
    "signal",
    "proposal",
    "bolt",
    "unit",
    "fix",
    "landing",
    "deploy",
    "operation",
    "subscription",
    "batch",
    "record",
    "drive",
)
BOARD_KEY = re.compile(r"^([a-z]+):([A-Za-z0-9._:/+-]{1,200})$")
WORD_MOST = 1000


def board_word(fleet, raw):
    """A word posted from a dock, as the board's listener pipes it (record 0038 §4): one JSON object holding the
    drive, the item's key, the agent and the text, each a string, the agent the one its item's kind goes to in that
    drive (ROLE_OF); the text one line of at most WORD_MOST characters. Returns the agent
    and the text to tell it, `(on <kind> <name>) <text>`; anything else is refused (read.2)."""
    try:
        w = json.loads(raw)
    except ValueError:
        w = None
    if not isinstance(w, dict) or not all(isinstance(w.get(f), str) for f in ("label", "key", "to", "text")):
        fail("a word from the board is one JSON object holding label, key, to and text")
    label, key, to, text = w["label"], w["key"], w["to"], w["text"]
    drive_of(fleet, label)
    m = BOARD_KEY.match(key) or fail(f"a word from the board is on an item's key, <kind>:<name>, not '{key}'")
    kind, name = m.groups()
    kind in KINDS or fail(f"a word from the board is on no item of the kind '{kind}': kinds " + " ".join(KINDS))
    role = ROLE_OF.get(kind, "operator")
    a = "an" if kind[0] in "aeio" else "a"
    to == f"{label}-{role}" or fail(f"a word on {a} {kind} goes to {label}-{role}, not {to}")
    if "\n" in text or "\r" in text:
        fail("a word from the board is one line")
    text.strip() or fail("a word from the board holds no text")
    len(text) <= WORD_MOST or fail(f"a word from the board is at most {WORD_MOST} characters, not {len(text)}")
    return to, f"(on {kind} {name}) {text}"


def board_tell(fleet, raw):
    """crew tell --board: the word checked (board_word) and told its agent as the user's from the board,
    `[crew tell from <user>@board]`, the user being whom the listener runs as; `sent to <agent>` once it is typed, and
    tell's own words on standard error when it is not."""
    to, text = board_word(fleet, raw)
    sent = tell(fleet, to, text, sender=f"{getpass.getuser()}@board")
    if sent:
        print(f"sent to {to}")
    return sent


def tell_refusal(name, host, status, asking, unread, run=None):
    """Why a tell types nothing (teams.11), from what crew read of the agent: what it could not read, the agent not
    up, or waiting on a question in its pane; None when the tell may be typed. For a role that runs as its kind, run,
    what crew could not read is whether a standing agent of it is up, so it neither types nor asks."""
    if unread and run:
        return (
            f"could not tell {name} on {host}: {unread}, so crew can't tell whether a standing agent of it is up or "
            f"its role is to be asked; nothing was sent or asked"
        )
    if unread:
        return f"could not tell {name} on {host}: {unread}, so crew can't tell whether it is waiting on a question; nothing was sent"
    if status is None:
        return f"could not tell {name} on {host}: it is not up"
    return waiting_said(name) if asking else None


def untaken_said(name, what, how, why, again=""):
    """What a tell sent to be taken or sent again says when it was not (teams.15): never taken, with how to send it once
    the agent is ready, or not told whether it was, so nothing more was sent."""
    if how == "never":
        return f"{name} did not take {what}, {why}; nothing is left typed" + (f"; {again}" if again else "")
    return f"crew could not tell whether {name} took {what}: {why}; nothing more was sent"


def typed_refusal(name, host, stderr):
    """What a tell herdr refused to type says: herdr's own check, at the moment of typing, of a question opened since crew
    read the agent, in the same words as crew's; else herdr's words, or that the agent is not up."""
    return (
        waiting_said(name)
        if herdr_error(stderr) == "agent_blocked"
        else f"could not tell {name} on {host}: " + ((stderr or "").strip() or "it is not up")
    )


def waiting_said(name):
    return f"{name} is waiting on a question in its pane: nothing was sent; tell it again once the question is answered"


def herdr_error(stderr):
    """The code of the error herdr's CLI writes on standard error, {"error": {"code": ..., "message": ...}}, or None."""
    for line in (stderr or "").splitlines():
        try:
            e = json.loads(line)["error"]
        except (ValueError, KeyError, TypeError):
            continue
        if isinstance(e, dict) and isinstance(e.get("code"), str):
            return e["code"]
    return None


def unanswered(host, r):
    """What a failed run on a host says could not be read, or None when the host answered: a host that does not
    answer exits 255, as ssh does."""
    if host == this_host() or r.returncode != 255:
        return None
    return f"{host} did not answer ({((r.stderr or '').strip().splitlines() or ['ssh exited 255'])[-1]})"


def read_agent(fleet, name, fresh=True):
    """An agent crew starts, as herdr answers wherever it runs: (the agent, None), (None, None) when it is not up, or
    (None, what could not be read) when its host does not answer or herdr's answer can't be read. One herdr lists by no
    name is looked for in the pane crew keeps for it there and given its name back (found_again), the host's own crew
    looking when it is another host (`crew _found`, asked of the crew that host installed, crew_argv). On this host,
    with fresh False, it is answered from its session's listing as this command read it (Herdr)."""
    host, session = place_of_agent(fleet, name)
    if host == this_host():
        try:
            a = herdr_in(session).agent(name, fresh)
            return (a, None) if a else found_again(fleet, name, fresh)
        except Refusal as e:
            return None, str(e)
    found = shlex.join(crew_argv(fleet, host, "_found", name))
    r = on_machine(
        fleet,
        host,
        ["sh", "-c", f"{shlex.join(['herdr', '--session', session, 'agent', 'get', name])} || exec {found}"],
    )
    return found_answer(host, r)


def found_answer(host, r):
    """read_agent's reading of an agent on another host, from what ran there, as subprocess.run gives it: herdr's agent
    get, or that host's `crew _found` when herdr lists no agent by its name, each answering herdr's
    {"result": {"agent": ...}}, which `crew _found` answers too, its agent null when it is not up, or its {"unread": why}.
    A host that does not answer, a `crew _found` that fails, as one on a host whose crew is older or that has no crew
    on its login path (NO_CREW), and an answer crew can't read are each a read it names (read.1)."""
    if r.returncode:
        return None, unanswered(host, r) or (
            f"crew on {host} could not look for it in the pane it keeps for it: "
            + ((r.stderr or "").strip().splitlines() or [f"exit {r.returncode}"])[-1]
        )
    try:
        got = json.loads(r.stdout)
    except ValueError:
        got = None
    if isinstance(got, dict) and isinstance(got.get("unread"), str) and got["unread"]:
        return None, got["unread"]
    a = (
        got.get("result", {}).get("agent", False)
        if isinstance(got, dict) and isinstance(got.get("result"), dict)
        else False
    )
    return (a, None) if a is None or isinstance(a, dict) else (None, f"herdr's answer on {host} about it can't be read")


def name_back(name, pane, agent, started):
    """Whether crew gives an agent it started its name back in its pane (briefs.17), from the pane crew keeps for it
    ("" when none), the agent herdr lists in that pane (None when none) and the Claude session crew's last start of it
    on this host recorded (start_of; None when none): (True, None) when herdr lists an agent there by no name whose
    session is that one, herdr having dropped its name when another session reported itself in the pane; (False, None)
    when crew keeps no pane for it or herdr lists no agent there, so it is not up; and (False, why) when the pane holds
    an agent crew did not start as it, another agent's or a session crew started for none, which is never given its
    name and is a read crew names (read.1)."""
    if not pane or agent is None:
        return False, None
    if agent.get("name"):
        return False, f"herdr lists no agent named {name}, and its pane {pane} holds {agent['name']}"
    sess = agent.get("agent_session")
    sid = sess.get("value") if isinstance(sess, dict) else None
    if not isinstance(sid, str) or not sid:
        return (
            False,
            f"herdr lists the agent in its pane {pane} by no name and names no session for it, so crew can't tell it is {name}",
        )
    if sid != started:
        return (
            False,
            f"herdr lists the agent in its pane {pane} by no name, in session {sid}, which crew did not start as {name}",
        )
    return True, None


def found_again(fleet, name, fresh=True):
    """An agent crew started on this host that herdr lists by no name, found in the pane crew keeps for it and given its
    name back when its session there is the one crew started (name_back): (the agent, None), (None, None) when it is not
    up, or (None, why) when its pane holds an agent crew does not name so, or herdr would not take the name. It is said
    on standard error when given back."""
    held = held_in(fleet, name)
    if not held:
        return None, None
    agents, role = held
    pane = agents.pane(role)
    a = agents.herdr.agent(pane, fresh) if pane else None
    started = start_of(name) if a is not None and not a.get("name") else None
    back, why = name_back(name, pane, a, started and started["session"])
    if not back:
        return None, why
    r = agents.herdr.run("agent", "rename", pane, name)
    if r.returncode:
        return None, f"herdr dropped its name in its pane {pane} and would not take it back: " + (
            (r.stderr or "").strip().splitlines() or [f"exit {r.returncode}"]
        )[-1]
    print(
        f"herdr had dropped {name}'s name in its pane {pane}, whose session crew started as {name}; crew gave it back",
        file=sys.stderr,
    )
    return dict(a, name=name), None


def found_here(fleet, name):
    """crew.py found, as `crew _found` runs it: read_agent of an agent of this host, its dropped name given back
    (found_again), as one JSON object found_answer reads: herdr's {"result": {"agent": ...}}, or {"unread": why}."""
    host, _ = place_of_agent(fleet, name)
    if host != this_host():
        return {"unread": f"{name} runs on {host}, not on {this_host()}, where crew looked for it"}
    a, why = read_agent(fleet, name)
    return {"unread": why} if why else {"result": {"agent": a}}


def agent_get(fleet, name, fresh=True):
    """An agent crew starts, as herdr answers wherever it runs, or None when it is not up."""
    return read_agent(fleet, name, fresh)[0]


def agent_status(fleet, name, fresh=True):
    """An agent crew starts, as herdr sees it wherever it runs: idle, done, working, blocked, or None when it is not up.
    With fresh False, an agent on this host is answered from its session's listing as this command last read it."""
    a = agent_get(fleet, name, fresh)
    return a.get("agent_status") if a else None


def pane_holds(name, pane, item, agent):
    """Whether a standing agent's pane holds an agent, as the rail's sweep reads a question's asker (briefs.11, read.1),
    from the pane crew keeps for it ("" when none), herdr's item for that pane in its pane list and the agent herdr lists
    in it (each None when herdr lists none): (True, None) while herdr lists an agent there, named or not, since herdr
    drops a name when the pane's session changes; (False, None) when herdr lists the pane with no agent in it, the one
    reading that the agent ended; (None, why) when crew keeps no pane for it or herdr lists none by that id."""
    if not pane:
        return None, f"crew keeps no pane for {name}"
    if item is None:
        return None, f"herdr lists no pane {pane}, which crew keeps for {name}"
    return agent is not None, None


def held_in(fleet, name):
    """The Agents an agent crew starts is kept in on its host and its role there, from its name alone: a main level's
    for its roles and its reviewer; None for a name crew starts no agent by."""
    label = label_of_agent(fleet, name)
    if not label:
        return None
    role = name[len(label) + 1 :]
    return main_holding(fleet, label, role), role


def holding_of(fleet, name):
    """The Agents a standing agent's role is kept in and that role, from its name alone, a main level's; None for a
    name that is no standing agent's (standing_role)."""
    return held_in(fleet, name) if standing_role(fleet, name) else None


def read_pane_agent(fleet, name):
    """pane_holds for a standing agent on this host, from its pane in crew's panes file and one listing of its
    session's panes and agents (Herdr): an agent on another host, or one crew keeps no pane for, is a read it names,
    never taken for ended (read.1)."""
    try:
        host, _ = place_of_agent(fleet, name)
        if host != this_host():
            return None, f"{name} runs on {host}, whose panes this host does not read"
        held = holding_of(fleet, name)
        if not held:
            return None, f"{name} is no standing agent of crew's, so crew keeps no pane for it"
        agents, role = held
        pane = agents.pane(role)
        return pane_holds(name, pane, agents.herdr.item(pane), agents.herdr.agent(pane))
    except Refusal as e:
        return None, str(e)


# What each herdr command a crew command runs leaves to read again in its session: the agents (`agent list`), the panes
# (`pane list`), both, or neither. A command not named here leaves both.
STALE = {
    ("agent", "list"): "",
    ("agent", "get"): "",
    ("agent", "read"): "",
    ("pane", "list"): "",
    ("pane", "get"): "",
    ("pane", "read"): "",
    ("workspace", "list"): "",
    ("workspace", "get"): "",
    ("tab", "list"): "",
    ("tab", "get"): "",
    ("tab", "rename"): "",
    ("workspace", "create"): "pane",
    ("tab", "create"): "pane",
    ("pane", "split"): "pane",
    ("pane", "run"): "agent",
    ("pane", "send-keys"): "agent",
    ("agent", "prompt"): "agent",
    ("agent", "send-keys"): "agent",
    ("agent", "rename"): "agent",
    ("pane", "process-info"): "",
}


class Herdr:
    """herdr's session on this host, as one crew command reads it (read.2): its agents (`agent list`) and its panes
    (`pane list`), each listed once and listed again only after crew acts in the session in a way that can change it
    (STALE), so every agent's status and every pane's life at a moment is answered from one listing, never a call each;
    a poll of one agent, or a tell's reading of it, asks herdr of that agent afresh, and what it answers stands for that
    agent until crew acts again. A session whose server is not running has no agents and no panes; any other listing
    crew can't read is a refusal (read.1). An agent unnamed has no `name`, as herdr lists it."""

    def __init__(self, session):
        self.session, self.listed, self.got = session, {}, {}

    def run(self, *args):
        """herdr in this session, acting or reading: its answer, as subprocess.run gives it."""
        stale = STALE.get(tuple(args[:2]), "agent pane")
        for what in stale.split():
            self.listed.pop(what, None)
        if "agent" in stale:
            self.got.clear()
        return subprocess.run(["herdr", "--session", self.session, *args], capture_output=True, text=True)

    def listing(self, what, fresh=False):
        """herdr's `<what> list` in this session, agent or pane: its items, from this command's listing unless fresh."""
        if fresh or what not in self.listed:
            r = subprocess.run(["herdr", "--session", self.session, what, "list"], capture_output=True, text=True)
            self.listed[what] = listed(
                what, r.returncode, r.stdout, r.stderr, f"in session {self.session} on {this_host()}"
            )
        return self.listed[what]

    def agent(self, target, fresh=False):
        """The agent in a pane, or by its name: herdr's item for it, or None when there is none. Fresh, it is herdr's
        agent get of that one agent now, as a poll or a tell reads it, any failure taken as no agent; else it is from
        this command's listing."""
        if not target:
            return None
        if fresh:
            r = self.run("agent", "get", target)
            try:
                a = None if r.returncode else json.loads(r.stdout)["result"]["agent"]
            except (ValueError, KeyError, TypeError):
                a = False
            isinstance(a, dict) or a is None or fail(f"herdr's answer on {this_host()} about {target} can't be read")
            self.got[target] = a
            return a
        if "agent" not in self.listed and target in self.got:
            return self.got[target]
        return next((a for a in self.listing("agent") if target in (a.get("pane_id"), a.get("name"))), None)

    def status(self, target, fresh=False):
        """An agent's status, by its pane or name: idle, done, working, blocked, or None when it is not up."""
        s = (self.agent(target, fresh) or {}).get("agent_status")
        return s if isinstance(s, str) and s else None

    def item(self, pane):
        """A pane's item in this command's listing of the session's panes, or None when herdr lists none."""
        return next((p for p in self.listing("pane") if p.get("pane_id") == pane), None) if pane else None

    def live(self, pane):
        """Whether the pane is there."""
        return self.item(pane) is not None

    def process_info(self, pane):
        """What runs in a pane's terminal, as herdr's pane process-info answers: its process_info object, or None when
        herdr's answer can't be read (tab_holds reads it)."""
        r = self.run("pane", "process-info", "--pane", pane)
        try:
            return json.loads(r.stdout)["result"]["process_info"] if r.returncode == 0 else None
        except (ValueError, KeyError, TypeError):
            return None


def tab_holds(info, words):
    """What a tab's pane holds of the command crew runs in it, from herdr's process-info of the pane (info) and the
    words that end the command's argv: ("running", None) when a process in the pane's foreground runs it; ("shell",
    None) when the pane's shell alone is in its foreground, as herdr brings a pane back after a restart, or as the
    command left it when it ended; ("other", what runs there) for anything else, which crew leaves (read.4); and
    (None, why) when herdr's answer can't be read (read.1). Read against herdr 0.9.3 on mac-studio on 2026-10-18
    (read.2): {"shell_pid": n, "foreground_process_group_id": n, "foreground_processes": [{"pid": n, "argv": [...]}]},
    the group the shell's own pid while it waits at its prompt."""
    shell, group, procs = (
        (info.get("shell_pid"), info.get("foreground_process_group_id"), info.get("foreground_processes"))
        if isinstance(info, dict)
        else (None, None, None)
    )
    if not isinstance(shell, int) or not isinstance(group, int) or not isinstance(procs, list):
        return None, "herdr's process-info for it can't be read"
    argvs = [
        p["argv"]
        for p in procs
        if isinstance(p, dict) and isinstance(p.get("argv"), list) and all(isinstance(a, str) for a in p["argv"])
    ]
    if any(a[-len(words) :] == words for a in argvs):
        return "running", None
    if group == shell:
        return "shell", None
    return "other", shlex.join(argvs[0]) if argvs else f"process group {group}"


def start_holds(info, scope, role):
    """What a role's pane holds as a start finds it (teams.2), from herdr's process-info of the pane (info): "shell"
    when its shell alone is in the foreground, where alone crew types; "starting" when a crew-role of the role runs
    there, or the claude it handed the pane to, which herdr reads no agent of yet; else as tab_holds answers. As (what,
    words). A decision of facts alone (code.7)."""
    if tab_holds(info, [scope, role, "resume"])[0] == "running":
        return "starting", None
    held, what = tab_holds(info, [scope, role])
    if held == "running" or held == "other" and pathlib.Path(what.split(" ", 1)[0]).name == "claude":
        return "starting", None
    return held, what


def dead_said(scope, role, item, status):
    """What crew says of a role's pane that herdr lists but holds no terminal for, or None when crew can drive it or
    herdr lists none (teams.2): item is the pane's in herdr's pane list, and status its agent's. herdr 0.9.3 lists a
    pane it could not bring back when its server started, its saved folder gone, with a restore_error, and answers its
    read, run, send-keys and process-info with pane_not_found, so nothing typed there runs, while pane close closes it
    (read.2: read on mac-studio on 2026-10-19 in a scratch session, and in a fleet's, where crw-3's w10:p6 stood in a
    removed worktree). A pane an agent holds is never dead (read.4), nor one whose folder went while herdr ran, whose
    shell takes what crew types."""
    err = unrestored(item)
    if status or not err:
        return None
    cwd = item.get("cwd")
    where = f" in {cwd}" if isinstance(cwd, str) and cwd else ""
    return f"{scope}'s {role} pane {item['pane_id']} is dead: herdr could not bring it back{where} ({err})"


def unrestored(item):
    """herdr's words for a pane it lists but could not bring back when its server started (dead_said), from the pane's
    item in its pane list: its restore_error, or None when it has none or none crew can read (read.2)."""
    err = item.get("restore_error") if isinstance(item, dict) else None
    return err.strip() if isinstance(err, str) and err.strip() else None


def revived(item, status):
    """How crew revive brings back a standing role after a restart, from its pane's item in herdr's pane list (None
    when herdr lists none) and its agent's status (teams.2, teams.6): "dead" when herdr brought the pane back with no
    terminal behind it (unrestored), to be closed and opened again in its layout before its agent is picked up there;
    "empty" when herdr brought it back with no agent in it, which herdr may still be resuming; None when an agent holds
    it or there is no pane to bring back."""
    if status or item is None:
        return None
    return "dead" if unrestored(item) else "empty"


def opens_at(beside, workspace):
    """Where a role's pane opens when it is not there: split from beside, the open pane it shares its tab with, as
    ("split", beside); else as a tab of its workspace while that stands, ("tab", workspace); else as the first tab of a
    new workspace, ("workspace", None). beside and workspace are "" when not open or not standing."""
    return ("split", beside) if beside else ("tab", workspace) if workspace else ("workspace", None)


def listed(what, code, out, err, where):
    """The items of herdr's `agent list` or `pane list` (what: agent or pane), from its exit, standard output and
    standard error (read.2): {"result": {"<what>s": [...]}} as herdr 0.9.3 answers, each item a JSON object; none when
    the session's server is not running, as herdr says with the error code server_not_running. Any other failure, or
    an answer crew can't read, is refused, saying where (read.1)."""
    if code:
        herdr_error(err) == "server_not_running" or fail(
            f"herdr's {what} list {where} failed: " + ((err or "").strip().splitlines() or [f"exit {code}"])[-1]
        )
        return []
    try:
        items = json.loads(out)["result"][f"{what}s"]
    except (ValueError, KeyError, TypeError):
        items = None
    isinstance(items, list) or fail(f"herdr's {what} list {where} can't be read")
    return [i for i in items if isinstance(i, dict)]


def herdr_made(group, cmd, code, out, err, where, ids=()):
    """What herdr's act (group and cmd, as `workspace create`) made, from its exit, standard output and standard error:
    its result, each of ids (a path of keys into it) a string that is not empty. An answer crew can't read, or one whose
    id is missing or empty, is refused in herdr's words, saying where (read.1, read.2), so crew keeps nothing of it and
    acts on no id it lacks."""
    try:
        result = json.loads(out)["result"]
        ok = all(isinstance(v, str) and v for v in (functools.reduce(lambda d, k: d[k], path, result) for path in ids))
    except (ValueError, KeyError, TypeError):
        ok = False
    ok or fail(
        f"herdr could not {cmd} a {group} {where}: " + ((err or "").strip().splitlines() or [f"exit {code}"])[-1]
    )
    return result


_SESSIONS: dict = {}


def herdr_in(session):
    """This command's Herdr of a session on this host."""
    return _SESSIONS.setdefault(session, Herdr(session))


def herdr_fresh():
    """herdr's sessions listed again at their next read: a long-lived process's, the host's follower at its tick."""
    _SESSIONS.clear()


def waits_on_question(fleet, name):
    """Whether an agent crew starts waits on a question in its pane, as a tell and a greeting read it: (herdr's status
    of it, None when it is not up; whether it waits; what crew could not read to know, or None). It waits when herdr
    reports it blocked, or when the mark crew's hook left as it opened a question or a plan for the user
    (hooks/questions) is still open in its session, read by questions.py on its host. Either is enough: herdr reads
    the dialog from the screen alone, and on 2026-10-07 took a tell into one it did not see. A host with no mark, such
    as an agent started before the hook, reads as no question open, and herdr's reading alone guards it (the
    a-tell-never-lands-in-a-question design, decision 5, departing from read.1). So does an agent whose session neither
    herdr nor crew's record of its pane names, which goes on rather than refusing, since every message between agents
    is a tell (roles.4) and a refusal would leave it unreachable (the crew-tell-reaches-a-pane-with-no-recorded-session
    design, decision 3, departing from read.1)."""
    status, asking, _, unread = agent_reading(fleet, name)
    return status, asking, unread


def agent_reading(fleet, name):
    """What waits_on_question reads of an agent, with its session: (herdr's status of it, None when it is not up;
    whether it waits on a question in its pane; its Claude session, or None; what crew could not read, or None). Its
    session is the one herdr names for its pane, or, when herdr names none, the newest crew's session-start hook
    recorded of the agent starting in that herdr session and pane, read by questions.py --pane on its host; whether it
    waits is read from crew's own mark of that session. With neither session it reads as waiting on nothing herdr does
    not report, and herdr's reading alone guards it (waits_on_question)."""
    host, session = place_of_agent(fleet, name)
    a, unread = read_agent(fleet, name)
    if a is None:
        return None, False, None, unread
    status = a.get("agent_status")
    sess = a.get("agent_session")
    sid = sess.get("value") if isinstance(sess, dict) else None
    sid = sid if isinstance(sid, str) and sid else None
    if status == "blocked":
        return status, True, sid, None
    if not sid:
        pane = a.get("pane_id")
        if not isinstance(pane, str) or not pane:
            return status, False, None, None
        got = piped(fleet, host, QUESTIONS, "questions", "--pane", session, pane, name)
        if isinstance(got, str):
            return status, False, None, got
        sid = got.get("session")
        if sid is None:
            return status, False, None, None
        if not isinstance(sid, str) or not sid:
            return status, False, None, f"crew's reading of its questions on {host} gave no answer crew reads"
    else:
        got = piped(fleet, host, QUESTIONS, "questions", sid)
        if isinstance(got, str):
            return status, False, sid, got
    if got.get("question") not in (None, "open", "answered"):
        return status, False, sid, f"crew's reading of its questions on {host} gave no answer crew reads"
    return status, got["question"] == "open", sid, None


def piped(fleet, host, script, what, *args):
    """A reading crew pipes to python3 on a host, questions.py or transcript.py: its answer, one JSON object, or what
    could not be read, its own {"unread": ...} among it. On this host it is read in this process, the same reading."""
    if host == this_host():
        try:
            got = here_reading(what, *args)
        except Exception as e:
            return f"crew's reading of its {what} on {host} failed ({e})"
    else:
        r = on_machine(fleet, host, ["python3", "-", *args], input=script)
        if r.returncode:
            return unanswered(host, r) or (
                f"crew's reading of its {what} on {host} failed ({((r.stderr or '').strip().splitlines() or [f'exit {r.returncode}'])[-1]})"
            )
        try:
            got = json.loads(r.stdout)
        except ValueError:
            got = None
    if isinstance(got, dict) and isinstance(got.get("unread"), str):
        return got["unread"]
    return got if isinstance(got, dict) else f"crew's reading of its {what} on {host} gave no answer crew reads"


def here_reading(what, *args):
    """What questions.py or transcript.py answers on this host, as its own command line would print it, read in this
    process: questions <session> | --pane <herdr session> <pane> <agent>, or transcript end <session> | received
    <session> <offset> <text>."""
    if what == "questions":
        import questions

        return questions.answer(list(args))
    import transcript

    return transcript.end(args[1]) if args[0] == "end" else transcript.received(args[1], int(args[2]), args[3])


@functools.lru_cache(maxsize=None)
def taken_within():
    """How long crew reads an agent's transcript for a prompt it sent before taking it as not taken: 15 seconds, or
    CREW_TAKEN_WITHIN's whole seconds, which only crew's tests set (tests.8)."""
    v = os.environ.get("CREW_TAKEN_WITHIN")
    if v is None:
        return 15
    v.isdigit() and int(v) > 0 or fail(f"CREW_TAKEN_WITHIN is a whole number of seconds above 0, not {json.dumps(v)}")
    return int(v)


class Pane:
    """An agent's pane as the taken-or-sent-again exchange reads it and types into it (teams.15): herdr on the agent's
    host, and its session's transcript there, read by transcript.py piped to the host; the clock it waits by. A logic
    test hands send_taken a pane of its own."""

    def __init__(self, fleet, name):
        self.fleet, self.name = fleet, name
        self.host, self.session = place_of_agent(fleet, name)

    def reading(self):
        return agent_reading(self.fleet, self.name)

    def agent(self):
        return read_agent(self.fleet, self.name)

    def end(self, sid):
        return piped(self.fleet, self.host, TRANSCRIPT, "transcript", "end", sid)

    def received(self, sid, size, text):
        return piped(self.fleet, self.host, TRANSCRIPT, "transcript", "received", sid, str(size), text)

    def herdr(self, *args):
        return on_machine(self.fleet, self.host, ["herdr", "--session", self.session, "agent", *args])

    def unanswered(self, r):
        return unanswered(self.host, r)

    def now(self):
        return time.monotonic()

    def sleep(self, seconds):
        time.sleep(seconds)


def send_taken(fleet, name, text, ready_wait=READY_WAIT, pane=None):
    """Send an agent a prompt so that it is taken or sent again (teams.15). crew waits until the agent is ready for
    input (ready_for), notes where its session's transcript ends, sends the text, and reads the transcript for it
    (read_back). Not taken while the agent sits idle or done, its input is cleared with one ctrl+c, which Claude Code
    documents as clearing the prompt input when nothing runs, and it is sent once more, from the wait; the second not
    taken either, the input is cleared again. Returns ("taken", how many sendings), ("never", why) when the agent never
    took it, or was never ready and nothing was typed, or ("unread", what) when crew could not tell whether it took
    it: then nothing more is sent and nothing is pressed (read.1). herdr's own --wait gate is not used: it reads
    whether the agent got busy, not whether the prompt landed, and herdr warns against sending again on it.

    The first sending taken after crew's read of it is taken all the same, and never sent again: before the second
    sending, and once more once the agent is ready for it, crew reads the transcript for the first past where it ended
    then (taken_late), as deneb's boomdrive-reviewer, still starting when batch 152 was sent, would have taken a
    sending it held past crew's fifteen seconds (2026-12-09)."""
    pane = pane or Pane(fleet, name)
    taken_within()  # a limit crew can't read refuses before anything is typed
    first = None
    for sending in (1, 2):
        late = first and taken_late(pane, first, text)
        if late:
            return late
        sid, not_ready = ready_for(pane, ready_wait)
        late = first and taken_late(pane, first, text)
        if late:
            return late
        if not_ready:
            return not_ready
        end = pane.end(sid)
        if isinstance(end, str):
            return "unread", end
        if not isinstance(end.get("size"), int):
            return "unread", f"crew's reading of its transcript on {pane.host} gave no answer crew reads"
        first = first or (sid, end["size"])
        r = pane.herdr("prompt", name, text)
        if r.returncode:
            # herdr's own check, at the moment of typing, refuses a question opened since crew read the agent, typing nothing.
            if herdr_error(r.stderr) == "agent_blocked":
                return "never", "as it was waiting on a question in its pane"
            return (
                "unread",
                pane.unanswered(r)
                or f"herdr on {pane.host} did not send it ({((r.stderr or '').strip().splitlines() or [f'exit {r.returncode}'])[-1]})",
            )
        how, why = read_back(pane, sid, end["size"], text)
        if how != "not taken":
            return (how, sending) if how == "taken" else (how, why)
        r = pane.herdr("send-keys", name, "ctrl+c")
        if r.returncode:
            return "unread", pane.unanswered(
                r
            ) or f"crew could not clear its input on {pane.host}, so it may still hold the prompt"
        if sending == 1:
            pane.sleep(CLEARED)
    return "never", "sent twice"


def taken_late(pane, first, text):
    """Whether the agent's session received the text past where its transcript ended at the first sending, first, its
    (session, size), read as read_back reads it: ("taken", 1) when it did, ("unread", what) when crew cannot tell, and
    None when it did not."""
    got = pane.received(first[0], first[1], text)
    if isinstance(got, str):
        return "unread", got
    if got.get("received") is True:
        return "taken", 1
    if got.get("received") is not False:
        return "unread", f"crew's reading of its transcript on {pane.host} gave no answer crew reads"
    return None


def ready_for(pane, wait):
    """Wait, up to wait seconds, until the pane's agent is ready for input: herdr reports it idle or done, it waits on no
    question in its pane, and crew finds its session, herdr's or the one crew recorded in its pane. Returns (its session id, None), or (None, ("never", why)) when
    it is not ready in time, or (None, ("unread", what))."""
    deadline = pane.now() + wait
    while True:
        status, asking, sid, unread = pane.reading()
        if unread:
            return None, ("unread", unread)
        if status in ("idle", "done") and not asking and sid:
            return sid, None
        if pane.now() >= deadline:
            return None, (
                "never",
                "as it was not up"
                if status is None
                else "as it was waiting on a question in its pane"
                if asking
                else "as crew found no session for it"
                if not sid
                else f"as herdr still reported it {status}",
            )
        pane.sleep(1)


def read_back(pane, sid, size, text):
    """Read, about once a second for up to taken_within() seconds, whether the agent's session received the text past
    size bytes into its transcript, or from the start of the transcript of another session, when herdr names another
    now. Returns ("taken", None) when it did; ("not taken", None) when the time passes with the agent idle or done;
    ("unread", what) when crew cannot tell: the agent is blocked, gone, or still working WORKING_GRACE seconds on with
    no record of the prompt, which it may have taken with the record still to come, or a reading failed."""
    deadline, working = pane.now() + taken_within(), False
    while True:
        a, unread = pane.agent()
        sess = (a or {}).get("agent_session")
        now = (
            sess.get("value")
            if isinstance(sess, dict) and isinstance(sess.get("value"), str) and sess["value"]
            else sid
        )
        got = unread or pane.received(now, size if now == sid else 0, text)
        if isinstance(got, str):
            return "unread", got
        if got.get("received") is True:
            return "taken", None
        if got.get("received") is not False:
            return "unread", f"crew's reading of its transcript on {pane.host} gave no answer crew reads"
        if pane.now() >= deadline:
            if working:
                return "unread", (
                    f"it went to work, and its transcript showed no prompt received {WORKING_GRACE} seconds "
                    "on, so it may have taken it"
                )
            status, asking, _, unread = pane.reading()
            if unread:
                return "unread", unread
            if status in ("idle", "done") and not asking:
                return "not taken", None
            if status != "working":
                return "unread", (
                    "it is no longer up"
                    if status is None
                    else "it is waiting on a question in its pane"
                    if asking
                    else f"herdr reports it {status}"
                )
            working, deadline = True, pane.now() + WORKING_GRACE
        pane.sleep(1)


# The greeting of each agent crew starts, by role: the reads its brief already teaches, and what is its own.
GREETINGS = {
    "design": (
        "Read where {label} stands with `crew bolts` and `crew rail`, and the signals waiting for curation, tell me in "
        "a few lines, then carry on with what is yours: curate the signals that have no move."
    ),
    "planner": (
        "Read where {label} stands with `crew bolts` and `crew plan proposed`, tell me in a few lines, then carry on "
        "with what is yours: plan what is queued and see each open proposal through."
    ),
    "ops": (
        "Read where {label} stands with `crew bolts` and `crew rail`, tell me in a few lines, then carry on with what is "
        "yours: a bolt lands only on the user's word, so land nothing until it comes."
    ),
    "operator": (
        "Read where {label} stands with `crew rail` and `crew bolts`, and tell me in a few lines what is moving and "
        "what waits on me."
    ),
}


def greet_agent(fleet, name, text, on, label, why, hint, wait=90):
    """Greet an agent crew started: once it is up and settled, send it the text, marked [crew], taken or sent again
    (teams.15), and record a `greet` entry on the objects `on` in the label's run record. One stopped on a question in
    its pane, such as a first run's consent, is greeted once that is answered, for up to five minutes. Returns whether
    it was greeted; an agent that is not up is reported with the hint, one never ready or that never took the greeting
    with the crew tell that would greet it, one crew can't tell took it with what it could not read, and none is an
    error."""
    deadline, asked = time.monotonic() + wait, False
    while True:
        s, asking, _ = waits_on_question(fleet, name)
        how, said = greet_waits(name, s, asking, asked, time.monotonic() >= deadline, hint, text)
        if said:
            print(said, file=sys.stderr)
        if how == "greet":
            break  # what crew could not read, tell says
        if how == "gave up":
            return False
        if how == "asking":
            asked, deadline = True, time.monotonic() + 300
        time.sleep(2)
    if not tell(
        fleet,
        name,
        text,
        record=False,
        taken=True,
        what="its greeting",
        again=f"once it is ready: crew tell {name} {shlex.quote(text)}",
    ):
        return False
    import record as rec  # record imports this module

    rec.emit(label, "greet", on=on, why=why)
    print(f"{name} greeted")
    return True


def greet_waits(name, status, asking, asked, out_of_time, hint, text):
    """One look of a greeting's wait for its agent (teams.7, teams.11): greet it once it is idle or done with no question
    open ("greet"); say once that it waits on a question, which then gives it five minutes ("asking"); give up when the
    time passes, saying it is not up with the hint, or the crew tell that would greet it ("gave up"); else look again
    (None). Returns (what to do, what to say or None)."""
    if status in ("idle", "done") and not asking:
        return "greet", None
    if asking and not asked:
        return "asking", f"{name} is waiting on a question in its pane; answer it there and it will be greeted"
    if out_of_time:
        return "gave up", (
            f"{name} is not up: {hint}"
            if status is None
            else f"{name} was not ready to greet; once it is: crew tell {name} {shlex.quote(text)}"
        )
    return None, None


def greet_standing(fleet, name, wait=90):
    """Get an agent crew starts going (a main level's design agent, planner, ops or operator): tell it to read where its
    drive stands and carry on with what is its role's. A name crew starts no agent by is refused."""
    label, text, why, hint = standing_greeting(fleet, name)
    return greet_agent(fleet, name, text, [f"agent/{name}"], label, why, hint, wait)


def standing_greeting(fleet, name):
    """The greeting of an agent crew starts, by its role, read from its name alone: its drive, the text, the greet
    entry's why, and how it is started when it is not up. The reviewer, sent its batch as its prompt, and a name crew
    starts no agent by are refused."""
    label = label_of_agent(fleet, name) or fail(f"no agent {name}: crew starts none by that name")
    host, _ = place_of_agent(fleet, name)
    role = name[len(label) + 1 :]  # design, planner, ops, operator or reviewer
    role != "reviewer" or fail(f"{name} is sent its batch as its prompt by crew review, and is not greeted")
    role = role if role in GREETINGS else role.split("-")[0]
    return (
        label,
        GREETINGS[role].format(label=label, host=host),
        f"main({label}): greet {name}",
        f"crew main up {label} starts and greets it",
    )


def named_on(fleet, host):
    """The kept repositories the teams file names for a host, {<owner>/<name>: {"dir", "checkout"}}: the file's where
    the host is the one it is written on (record 0061; Decision 4 of a-kept-repositorys-folder-is-the-runners-container),
    else none, since the file names that host's alone; none for a fleet that holds no `repositories`."""
    r = fleet.get("repositories") or {}
    return (r.get("named") or {}) if r.get("host") == host else {}


def kept_at(fleet, host, drive, repo):
    """Where a host keeps a repository (owner/name) a drive whose machine it is lists in its `repos`, {"dir" (its
    folder), "main" (its checkout)}: the teams file's `dir` and `checkout` where the file names it for that host;
    else, for a cloud drive, the runner's clone, <clones>/<owner>/<name>, and its view, <views>/<owner>/<name> (the
    cloud-drives spec); else <folder>/<name> and <folder>/<name>/main in the drive's folder (record 0064)."""
    e = named_on(fleet, host).get(repo)
    if e:
        return {"dir": e["dir"], "main": e["checkout"]}
    if drive.get("cloud_id"):
        return {"dir": f"{drive['clones']}/{repo}", "main": f"{drive['views']}/{repo}"}
    at = f"{drive['folder']}/{repo.split('/')[-1]}"
    return {"dir": at, "main": f"{at}/main"}


def kept(fleet, host):
    """Every repository a host keeps, {"name", "repo" (owner/name), "dir", "main"}, read from the teams file alone
    (record 0064): those it names for the host it is written on first, at the file's folder and checkout, whether or
    not a drive lists them; then each repository in the `repos` of each drive whose machine is the host, in the file's
    order, that the file does not name by address, in the folder of the first drive that lists it (kept_at). A host
    keeps no other repository."""
    named = named_on(fleet, host)
    out = {r: {"name": r.split("/")[-1], "repo": r, "dir": e["dir"], "main": e["checkout"]} for r, e in named.items()}
    for p in fleet["drives"].values():
        if p.get("machine") != host:
            continue
        for r in p.get("repos") or []:
            if r not in out:
                out[r] = dict({"name": r.split("/")[-1], "repo": r}, **kept_at(fleet, host, p, r))
    return list(out.values())


def kept_on(fleet, host, repo):
    """The main checkout of a repo (owner/name) on a host, as it keeps it (kept): the teams file's checkout where the file
    names it for that host, else the one in the folder of the first drive there whose `repos` lists it; None where
    neither does."""
    return next((k["main"] for k in kept(fleet, host) if k["repo"] == repo), None)


def kit_kept(fleet, host, kit):
    """A kit as a host keeps it, named as a plan names it, by its forge address, <owner>/<name>, or its name alone: the
    repository of that address, or of that name, among those the host keeps (kept), {"name", "repo" (owner/name as the
    file or a drive's `repos` names it), "dir" (its folder), "main" (its main checkout)}; None where the host keeps
    none. Refused for a name alone when the host keeps two repositories by it, counting those its teams file names with
    those its drives' `repos` list, since crew can't tell which is meant (read.1)."""
    same = (lambda r: r == kit) if "/" in kit else (lambda r: r.split("/")[-1] == kit)
    found = [k for k in kept(fleet, host) if same(k["repo"])]
    if len(found) > 1:
        named = named_on(fleet, host)
        filed = [k["repo"] for k in found if k["repo"] in named]
        who = (
            f"the teams file's drives on {host} keep"
            if not filed
            else f"{host}'s teams file names"
            if len(filed) == len(found)
            else f"{host}'s teams file names and its drives keep"
        )
        fail(
            f"{who} "
            + " and ".join(k["repo"] for k in found)
            + f" by the name {kit}, so crew can't tell which is meant"
        )
    return found[0] if found else None


def runners_clone(fleet, host, path):
    """The repository (owner/name) whose clone a path on a host is in, where the host's teams file names it (named_on):
    the path its `dir` or its `checkout`, or a folder under either, a place or a worktree among them; None for any other
    path, and on any other host. On a runner host that clone is the runner's, which the runner alone fetches
    (boomdrivedev/boomdrive core.14), so crew fetches nothing in it (fetches_in)."""
    p = os.path.normpath(path)
    for repo, e in sorted(named_on(fleet, host).items()):
        for root in (os.path.normpath(e["dir"]), os.path.normpath(e["checkout"])):
            if p == root or p.startswith(root.rstrip("/") + "/"):
                return repo
    return None


def fetches_in(fleet, host, path):
    """Whether crew, or a brief it writes, may fetch from origin in a kit's checkout, folder or worktree (path) on a
    host: never in a repository the host's teams file names (runners_clone), the runner's clone, where crew and the
    main level read GitHub's branches at origin's tracking refs as the runner last fetched them, which it does every
    pass and at once on a landing, a read that needs them fresher waiting for its next fetch (boomdrivedev/boomdrive
    core.14; records 0056 and 0061); everywhere else as before."""
    return runners_clone(fleet, host, path) is None


# The guard crew_there runs crew behind on another host, as `sh -c NO_CREW <host> <command...>`: the command run where the
# host's login path finds a crew, else the host named, $0, on standard error and exit 127, the shell's own code for a
# command not found, with nothing run there and no other crew tried (read.1).
NO_CREW = (
    "command -v crew >/dev/null 2>&1 || { printf '%s\\n' \"$0 has no crew on its login path, so crew can't run there\" >&2; "
    'exit 127; }; exec "$@"'
)


def crew_there(host, who, label, session, args):
    """The argv that runs crew on another host as the one asking, given their name, drive and Claude session ("" for
    none) (code.3): `crew` by its name, the crew the host's login path finds, the one that host installed, behind
    NO_CREW, which names the host where its path finds none. No checkout there is looked for, and crew reads no address
    of its own to find one (code.7: a decision on plain facts)."""
    return [
        "sh",
        "-c",
        NO_CREW,
        host,
        "env",
        f"CREW_AGENT={who}",
        f"CREW_LABEL={label}",
        f"CREW_SESSION={session}",
        "crew",
        *args,
    ]


def crew_argv(fleet, host, *args):
    """crew on a host, run as the one asking here: their name, drive and Claude session go with it, so what it
    records names them and not the host that did the work. On this host it is the crew this host installed
    (crew_command); on another the crew that host installed, by its name on its login path (crew_there)."""
    import record as rec  # record imports this module

    who, label, session = rec.who(), caller_label(fleet) or "", rec.session() or ""
    if host != this_host():
        return crew_there(host, who, label, session, args)
    return ["env", f"CREW_AGENT={who}", f"CREW_LABEL={label}", f"CREW_SESSION={session}", "bash", crew_command(), *args]


def own_kit(drive, kit):
    """A kit's name as one drive means it, for a read of what a host keeps (kits_kept): a name alone that exactly one
    repository of the drive's own `repos` has is that repository's address, <owner>/<name>, whatever other drives of the
    host keep by it. An address, and a name that none or several of them have, stay as they are, for kit_kept to answer
    or refuse (read.1). Never for a write of the plan (plan.main_kit), whose short name a runner that keeps two
    repositories by it would refuse."""
    if "/" in kit:
        return kit
    own = {r for r in drive.get("repos") or [] if r.split("/")[-1] == kit}
    return own.pop() if len(own) == 1 else kit


def kits_on(fleet, label, host, fetch=False):
    """The main checkouts on a host of a drive's kits, the repositories its plan and its landings name
    (plan.kits_read), each as the drive means it (own_kit) and the host keeps it (kit_kept), each once, a kit the host keeps no checkout of left
    out: the kit folders its main level reaches on its host (the user's ruling of 2026-11-01). Read from the drive's
    branch as crew's cache holds it, with no fetch (plan.12), as a standing agent's due restart reads it at each stop,
    or fetched first with fetch, as a role's start reads it."""
    import plan  # plan imports this module

    p = drive_of(fleet, label)
    return [k["main"] for k in kits_kept(fleet, host, [own_kit(p, k) for k in plan.kits_read(fleet, label, fetch)])]


def kits_kept(fleet, host, kits):
    """The kits a host keeps of those named (a drive's, plan.drive_kits), each as the host keeps it
    (kit_kept), each once by its main checkout, a kit the host keeps no checkout of left out."""
    out = {}
    for kit in kits:
        k = kit_kept(fleet, host, kit)
        if k:
            out.setdefault(k["main"], k)
    return list(out.values())


def blueprints_on(fleet, label, host):
    """The main checkouts on a host of the drive's blueprints repos, the default first."""
    return [c for c in (kept_on(fleet, host, b) for b in drive_of(fleet, label)["blueprints"]) if c]


def definition(role):
    """roles/<role>.md: an agent definition in Claude Code's format, its frontmatter naming the role's model and effort."""
    path = LIB.parent / "roles" / f"{role}.md"
    path.exists() or fail(f"no definition {path}")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", path.read_text(), re.S) or fail(f"{path} has no frontmatter")
    meta = dict(line.split(": ", 1) for line in m.group(1).splitlines() if line.strip())
    for k in ("name", "description", "model", "effort"):
        meta.get(k) or fail(f"{path}: its frontmatter has no '{k}'")
    meta["effort"] in EFFORTS or fail(
        f"{path}: effort '{meta['effort']}' is no effort level. levels: " + " ".join(EFFORTS)
    )
    return meta, m.group(2)


def launch(fleet, label, role, fetch=False):
    """How crew-role starts a drive's main-level role: its folder, agent name, drive, the definition it comes
    from, the folders it may also reach, its blueprints' and its kits' on its host (kits_on, fetched first with fetch),
    and the model and effort after the teams file's override."""
    p = drive_of(fleet, label)
    roles = p["roles"]
    main = dict(
        cwd=p["checkout"],
        dirs=[d for d in blueprints_on(fleet, label, p["machine"])[1:] + kits_on(fleet, label, p["machine"], fetch)],
    )
    if role in MAIN_STANDING + ("reviewer",):
        spec = dict(main, defn="main-ops" if role == "ops" else role, name=f"{label}-{role}")
    else:
        fail(f"no role '{role}' at {label}'s main level. roles: design planner ops reviewer operator")
    meta, _ = definition(spec["defn"])
    o = roles.get(spec["defn"], {})
    return dict(spec, label=label, model=o.get("model", meta["model"]), effort=o.get("effort", meta["effort"]))


def operator_session(fleet, label, host):
    """The folder a drive's console opens in on a host, where crew console up opens it in the host's herdr session
    named for the label: the folder the teams file's `consoles` gives the drive, which names the consoles of the host
    it is written on alone (record 0064). Refused, naming the drive, the host and `consoles`, where it names none of
    the drive's there, so that no console opens on a host the file does not say opens it (read.1)."""
    drive_of(fleet, label)
    folder = (fleet.get("consoles") or {}).get(label)
    folder and host == this_host() or fail(
        f"{host}'s teams file names no console of {label} in 'consoles', so no console of {label} opens here"
    )
    return folder


def reach(fleet, machine):
    """What bash crew needs to run a command again on the machine it acts on, given with the command's env so that
    forwarding starts no Python of its own: on another host, REMOTE_CREW, the line that runs the crew that host
    installed as the one asking, crew_argv's with no arguments, quoted for the remote shell, bash adding the command's
    own; on this host, nothing."""
    if machine == this_host():
        return {}
    return {"REMOTE_CREW": shlex.join(crew_argv(fleet, machine))}


# How an agent records a finding, the same in every brief that records one.
def signal_how(cmd, label, state):
    return (
        f'`{cmd} signal <slug> "<what it asserts, in a sentence>" --excerpt "<the exact words the user said or the tool '
        f'printed>" --kind constraint|ask|question|commitment|reaction`. Copy the excerpt, never reword it: crew looks for it '
        f"in your own session's transcript, and a refusal means the words were reworded or are a background task's output "
        "you have not read: read the output file its task notification names, then record the signal again. When the words "
        "point at something made elsewhere, such as another conversation, a page or prototype, an artifact, files in another "
        "repo or a spike, "
        "find it and name in the sentence where it lives, in a form another agent can open: `<owner>/<repo>:<path>`, a "
        "branch, an artifact's link. A conversation's id alone is not enough: name what it made. crew writes the signal under "
        f"`signals/` on `{label}/main` of {state}."
    )


# Whom to ask about what, by the role that answers: the one text the briefs' sentence (cards_how) and the `answers` of
# crew's Flume roles file (source.entries) are built from (record 0057, teams.25). The operator and the reviewer are
# asked nothing (briefs.11).
ASKS = {"design": "the design", "planner": "the plan", "ops": "a live system, a deploy or a landing"}


def keep_roles(fleet):
    """crew's Flume roles file and kinds folder kept on this host from the teams file as crew read it (record 0057 as
    amended 2026-12-11, teams.25; source.keep), by the follower at each read, by each start of a main-level role and by
    `crew _source`, which crew's module runs at each activation: each written whole and renamed over the old one only
    when it differs. A file crew cannot write is said on standard error, naming it, and stops nothing. Returns the
    paths source.keep wrote, or None where it could not write."""
    try:
        return source.keep(fleet, this_host(), ASKS)
    except OSError as e:
        print(
            f"crew could not keep its Flume roles file, {source.ROLES_FILE}, and kinds folder, {source.KINDS_DIR}: "
            f"{e.strerror or e}" + (f" ({e.filename})" if e.filename else ""),
            file=sys.stderr,
        )
        return None


def source_cmd(fleet):
    """`crew _source`: crew's Flume source kept on this host from its teams file (keep_roles), each file written named
    on its own line, nothing said where nothing differed; exits 1 where a file could not be written, keep_roles having
    named it. Runs no flume command and locks no kind; this host's alone, never forwarded."""
    wrote = keep_roles(fleet)
    if wrote is None:
        sys.exit(1)
    for path in wrote:
        print(f"crew: kept {path}")


# How an agent asks the user a question of its own, the same in the brief of each of the three that ask: the planner's,
# main-level ops's and the design agent's (record 0031, briefs.11; Decision 6 of the-team-machinery-leaves).
def cards_how(cmd, label, kits):
    return (
        "A question of yours for the user reaches them on a Pending You card you ask yourself; every other card on "
        "the rail is crew's. Three ask the user: the planner, main-level ops and the design agent. A Flume place "
        "that stops short asks the one of you it names, who gets the answer and gives it to the place with "
        f"`{cmd} answer`; the operator and the reviewer ask nothing; and crew refuses a card from any other agent. "
        "Before you ask, answer it from the "
        f"records and the rules already written, or ask the agent whose it is with `{cmd} tell`: "
        + ", ".join(f"`{label}-{r}` for {ASKS[r]}" for r in ("design", "ops", "planner"))
        + ". It is the user's "
        "only when they alone can decide, know or do it, in their name, their money, their plans, public or hard to "
        "undo, and not what is cheap to change later; when the records do not settle it; and when its choices lead "
        "to noticeably different products. Otherwise decide what a careful product designer would, and say so.\n\n"
        "Ask it through Pending You's own tools in your session, shaped as the question needs: its options, with the "
        "one you recommend; `blocking` false and the fallback you take meanwhile when you can go on without it, and "
        "go on; and what you tried, in its `tried`. Post it with the `idempotencyKey` "
        "`ask/<your crew name>/<what it is about>`, a key of your own, so a retry never makes a second card. Never "
        "post again under a key whose card was answered: Pending You gives that card back, and the user is not "
        "asked. What you need after an answer is a new card under a new key, following the one answered. A card "
        "under a row's key, `proposal/`, `batch/`, `land/`, `deploy/`, `op/` or `record/`, is crew's: it raises "
        "each at its event, in its owner's name, changes it in place and closes it at the event that ends it, and "
        "refuses your post, change or close of one. Your brief says which of them are yours to adopt and answer.\n\n"
        "At your start, call `whoami` with your crew name and one line on your role. Then call `list_pending` with "
        "that name, and act on any card the user has answered. Ask every card in your crew name, with this host as "
        "the session's machine and your worktree as its folder. File it in the area of its kit, found with "
        "`match_area` from the kit's git remote. When there is none, create it with `create_area`, named for the "
        f"kit, in the group `{label}`, with the key `create-area:<owner>/<kit>`: crew refuses an area under any other "
        f"key. Never make a group: if `{label}` isn't one of the user's groups, the area is left ungrouped, and you "
        "say so once. You hear an answer by being woken in your pane. Never run `npx pendingyou` or `pendingyou "
        "hold`: the `pendingyou` on the path is the fleet's, and the wake needs neither. Act on the user's answer as "
        "if they had said it in your pane, then close your question's card with `ack_answer` and a one-line "
        "outcome; withdraw one you no longer need with `cancel_request` and the reason. A card of yours Pending You "
        'answers "not found" stayed with the host\'s sign-in before this one, where the user may still answer it, '
        "to nobody: ask it again if it still matters, under the same key, saying in it that an older copy is dead "
        "and to dismiss it in the app. Only your own cards are yours: leave every other card alone. The kits: "
        f"{kits}."
    )


def kits_named(kits):
    """Kits as the card discipline names them, <name>: <owner>/<repo>."""
    return "; ".join(f"{k['name']}: {k['repo']}" for k in sorted(kits, key=lambda k: k["name"])) or "none yet"


# Who is speaking in an agent's pane, beside every brief's roster.
SENDERS = (
    "A message in your pane that begins `[crew tell from <name>]` was sent with crew tell by that agent, or by "
    "the user when the name is `<user>@<host>`; one that begins `[crew tell from <user>@board]` is the user's word "
    "sent from the board about the item it names, and answers no card; one that begins `[crew]` is crew's own; "
    "anything else typed there is the user."
)


# How anything for another drive is sent, beside every brief's roster (briefs.10, record 0068): run on the agent's own
# host and never over ssh, to that drive's operator, its one door, wherever it runs, and to nobody else.
def sends(cmd):
    """How a brief says anything for another drive is sent, by crew's command cmd."""
    return (
        f'`{cmd} send <drive> "<text>"`, run on your own host and never over ssh, which reaches that drive\'s '
        "operator, its one door, wherever it runs, and to nobody else"
    )


# How an agent reports results, the same in every brief that reports them.
RESULTS = (
    "## Test, check and proof results\n\n"
    "Whenever you report how tests, checks or proofs went (a suite you ran, a merge's checks, the bolt's verification, "
    "an `openspec validate`, a verify's checks), list them first, before any prose, "
    "one bullet per suite, check or proof:\n\n"
    "- ✅ <what ran>: passed, with its counts where the tool gave them (`46 passed`)\n"
    '- ❌ <what ran>: failed, with how many failed and one line on why (`2 of 46 failed: t-briefs lacks "open nothing"`)\n'
    "- ⏳ <what ran>: not yet run, or still running, and what it waits on\n\n"
    "Use these three marks and no other. A check skipped on purpose, or one you don't run yourself, is ⏳ with what it "
    "waits on; a check that is red on purpose is still ❌, its line saying so. A verify's checks are the dimensions of "
    "its scorecard: one with a CRITICAL issue is ❌ with how many, one with only warnings or suggestions is ✅ with "
    "those counts, and one it skipped is ⏳ with the reason its report gives.\n\n"
    'Never say a result only in a sentence ("they all passed"), and never fold several suites into one bullet. Take '
    "every count from what the tool printed; where it printed none, give none. What you would do about a failure, and "
    "anything else you have to say, comes after the list. Use the same list wherever the results go: your reply, a "
    "file you write them to, or a message to another agent that will pass them on. When you pass on results another "
    "agent reported, show its list as it is, first."
)


# How a main-level role's work reaches it, the brief's {{TURN}} (design Decision 9, role-runs "A run's brief says how a
# turn goes"), opening with the word its drive's `runs` names it by: for an on-demand role, how a turn goes, with what is
# the role's own in a turn (TURN_OWN); for a standing one, that its work reaches it in its pane.
KIND_TURN = (
    "Your drive's `runs` names you `on-demand`: no agent of you stands, and each run of you is one turn, a place the "
    "host's runner launches while anything waits for you, one at a time. Your turn starts with `{{TEAM_CMD}} role "
    "start`, which takes everything asked of you since your last turn and prints this brief's path, each ask, each "
    "place that waits on you and the cards the user answered in your name; act on what it took, as this brief says, "
    "and end the turn with `{{TEAM_CMD}} role end`, as your turn's prompt says. Wait "
    "in your session on nothing: where this brief says to wait for an answer, a submission, a review or a tell, end your "
    "turn instead, and the thing reaches your next run as an ask. What is asked after your start waits for your next "
    "turn. Ask the user only on a card in your own name, {{SELF}}, never by stopping short."
)
TURN_OWN = {
    "reviewer": " A batch asked of you names the file its summary goes to; once each batch your turn took has its summary "
    "written, run `{{TEAM_CMD}} review delivered`, which records it, raises its card in the planner's name and "
    "asks the planner.",
    "main-ops": " You run nothing for a landing: crew carries the user's send to the runner, and how each landing ends "
    "reaches your next run as an ask when it does not land, and the planner's and the design agent's when it "
    "does.",
    "planner": " `{{TEAM_CMD}} review {{LABEL}}` asks the reviewer a batch where your drive's `runs` names it "
    "`on-demand`, and its delivery reaches you as an ask, with the line that adopts its card.",
}
STANDING_TURN = (
    "Your drive's `runs` names you `standing`: you stand in your pane, an agent crew started and keeps up, "
    "and your work reaches you there, as tells marked `[crew tell from <sender>]` or `[crew]`, and as the "
    "answers to the cards you adopted."
)


def turn_said(p, defn):
    """The brief's {{TURN}} for a drive's main-level role, by its definition, saying the word its drive's `runs` names
    it by: how a turn goes for an on-demand role (on_demand; KIND_TURN, TURN_OWN), else how a standing role's work
    reaches it (STANDING_TURN)."""
    role = "ops" if defn == "main-ops" else defn
    if on_demand(p, role):
        return KIND_TURN + TURN_OWN.get(defn, "")
    return STANDING_TURN


def main_tokens(fleet, p, role, self_name):
    import plan  # plan imports this module

    label, host, cmd = p["label"], this_host(), crew_command()
    # The drive's kits, the repositories its plan and its landings name, as crew's cache holds its branch (plan.12),
    # and those its main level's host keeps a checkout of (Decision 3 of the-team-machinery-leaves), a name alone the
    # drive's own repository's (own_kit).
    named = plan.kits_read(fleet, label, False)
    kept = kits_kept(fleet, p["machine"], [own_kit(p, k) for k in named])
    names = {
        "design": f"{label}-design",
        "planner": f"{label}-planner",
        "main-ops": f"{label}-ops",
        "operator": f"{label}-operator",
        "reviewer": f"{label}-reviewer",
    }
    # Each role's session, with the account the drive's `accounts` gives it (record 0064).
    places = "; ".join(
        f"`{label}-{r}` in session {role_session(p, r)} (account {p['accounts'][r]})"
        for r in MAIN_STANDING + ("reviewer",)
    )

    def mac(h):
        """Whether a host is a Mac, from the teams file's `hosts`; a host it does not name gives no token (teams.10)."""
        m = is_mac(fleet, h)
        m is not None or fail(
            f"{h} is no host {TEAMS}'s 'hosts' names, so crew can't tell whether it is a Mac for {label}'s brief"
        )
        return m

    # Each checkout here in the runner's clone, which the brief has the agent fetch and pull nothing in (fetches_in;
    # agentplot-design's ruling on batch 12, boomdrivedev/boomdrive core.14): the blueprints' and the kits', each named.
    machine = p["machine"]
    runners = [
        r
        for r, at in [(p["blueprints"][0], p["checkout"])] + [(k["repo"], k["main"]) for k in kept]
        if not fetches_in(fleet, machine, at)
    ]
    clone = lambda at: "" if fetches_in(fleet, machine, at) else "; the runner's clone, which only the runner fetches"
    tok = {
        "SELF": self_name or names[role],
        "LABEL": label,
        "HOST": host,
        "TEAM_CMD": cmd,
        "BLUEPRINTS_REPOS": ", ".join(f"`{b}`" for b in p["blueprints"]),
        "SIGNALS_REPO": p["blueprints"][0],
        "PLANS": f"`{label}/main` of {p['state']}",
        "STATE_REPO": p["state"],
        "SIGNAL": signal_how(cmd, label, p["state"]),
        "CARDS": cards_how(cmd, label, kits_named(kept)),
        "RESULTS": RESULTS,
        "CHECKOUT": p["checkout"],
        "FOLDER": kept_at(fleet, p["machine"], p, p["blueprints"][0])["dir"],
        "MAIN_PLACE": f"session {p['session']} on {p['machine']}",
        "MAIN_SESSIONS": places,
        "DESIGN_AGENT": f"{label}-design",
        "PLANNER": f"{label}-planner",
        "MAIN_OPS": f"{label}-ops",
        "REVIEWER": f"{label}-reviewer",
        "REVIEWS": f"~/.local/state/crew/{label}-main/reports",
        "KITS": ", ".join(sorted({k.split("/")[-1] for k in named})) or "none yet",
        "KIT_CHECKOUTS": ", ".join(f"`{k['main']}` (its folder `{k['dir']}`{clone(k['main'])})" for k in kept)
        or "none on this host",
        "FETCHING": (
            f"On {machine} the runner keeps " + " and ".join(dict.fromkeys(runners)) + ": each is the runner's clone, "
            "which the runner alone fetches, every pass and at once on a landing (boomdrivedev/boomdrive `core.14`), "
            "so there you run no `git fetch` and no `git pull`, read GitHub's branches at `origin/<branch>` as the "
            "runner last fetched them, and when you need one fresher, wait for the runner's next fetch."
            if runners
            else f"No checkout on {machine} is a runner's clone, so you fetch from GitHub where this brief says."
        ),
        "BLUEPRINTS_COMMIT": (
            "Until then, its checkout on this host is the runner's view, which only the runner moves: commit on a branch of "
            "your own cut from `origin/main` as the runner last fetched it, in a worktree, `git -C {{CHECKOUT}} worktree add "
            "-b design/<topic> {{FOLDER}}/places/design-<topic> origin/main`, fetching and pulling nothing there, and tell "
            "the user the branch."
            if not fetches_in(fleet, machine, p["checkout"])
            else "Until then its folder stays on `main`, and meetings' signals reach {{SIGNALS_REPO}}'s main from other "
            "checkouts, so pull (`git pull --rebase`) before you commit there."
        ),
        "TURN": turn_said(p, role),
        # How the operator gives the site the user picks (record 0071): as its whole URL in one line, a box's saying where
        # it opens.
        "SHOWING": (
            "Give the user the site they pick as its whole URL, as `crew sites` shows it, in one line."
            if mac(host)
            else f"{host} is a box: give the user the site they pick as its whole URL, as `crew sites` shows it, in one "
            "line, and say it opens from their Mac."
        ),
    }
    if role == "design":  # the design agent's alone, so no other brief reads git for it (teams.10; Decision 4 of
        # crews-design-role-keeps-each-decision-in-boom)
        tok["BOOM_KITS"] = plan.boom_kits_said(plan.boom_kits_read(fleet, label, kept))
    tok["ROSTER"] = (
        f"{label}'s main level runs on {p['machine']}, in the `{label}` workspace of each of its sessions: {places}. "
        f"`{label}-design`, the design agent, keeps the design true on main and curates signals; `{label}-planner` plans the drive's "
        f"bolts and posts its review batches; `{label}-reviewer`, started fresh for each batch, summarizes its changes; `{label}-ops` lands "
        f"proven bolts on the user's send on each kit's landings card; and `{label}-operator`, the drive's door, works for the user. "
        f'Any of these is reached with `{cmd} tell <agent> "<text>"`, wherever it runs; '
        f"anything for another drive is sent with {sends(cmd)}. {SENDERS}"
    )
    return tok


def brief(fleet, label, role, self_name=""):
    """A definition's body, filled from the teams file for a drive's main level."""
    role in MAIN_ROLES or fail(f"no definition '{role}' for a main level. definitions: " + " ".join(MAIN_ROLES))
    tok = main_tokens(fleet, drive_of(fleet, label), role, self_name)

    def fill(m):
        k = m.group(1)
        if k not in tok:
            fail(f"roles/{role}.md needs {{{{{k}}}}} and crew.py builds no such token")
        return tok[k]

    text = definition(role)[1]
    for _ in range(2):  # a token's text may itself carry tokens
        text = re.sub(r"\{\{([A-Z_]+)\}\}", fill, text)
    return text


# What crew's SessionStart hook (plugin/hooks/session-start) records of each session of an agent it started.
SESSIONS = pathlib.Path.home() / ".local/state/crew/sessions"


def transcript_cwd(path):
    """The folder a Claude conversation began in, from the first of its transcript's records that names one."""
    try:
        with open(path) as f:
            for line in itertools.islice(f, 200):
                try:
                    cwd = json.loads(line).get("cwd")
                except (ValueError, AttributeError):
                    continue
                if isinstance(cwd, str) and cwd:
                    return cwd
    except OSError:
        pass
    return None


def last_conversation(name):
    """The agent's last session, as (session id, the folder it began in), when it can be resumed. None when it can't:
    Claude Code keeps a conversation only once it has had a message, and finds it again only from the folder it began
    in, which must still exist. Only the last session counts: one started fresh and never spoken to is not a reason to
    pick up the conversation before it. Records from before the hook kept the folder are read for it from the
    conversation's own transcript."""
    found = []
    for p in SESSIONS.iterdir() if SESSIONS.is_dir() else []:
        try:
            kv = dict(l.split("=", 1) for l in p.read_text().splitlines() if "=" in l)
            if kv.get("CREW_AGENT") == name:
                found.append((p.stat().st_mtime, p.name, kv))
        except OSError:
            continue
    for _, sid, kv in sorted(found, reverse=True)[:1]:
        kept = sorted(pathlib.Path.home().glob(f".claude*/projects/*/{sid}.jsonl"))
        cwd = kept and (kv.get("CREW_CWD") or transcript_cwd(kept[0]))
        if cwd and pathlib.Path(cwd).is_dir():
            return sid, cwd
    return None


def brief_due(source, launched, saved):
    """The agent whose brief crew's SessionStart hook gives a session back as context (teams.6), or None. source is the
    hook's, launched whether CREW_AGENT is in the hook's environment, saved the session's record. Only a compaction
    calls for it, of a crew agent's session whose process crew-role did not start: one herdr resumed with a bare
    `claude --resume`, which keeps its brief from the transcript only until its first compaction. A resume needs none,
    herdr's or crew's, since the transcript still holds the brief; nor does a session crew-role started, which carries
    its brief in its arguments through every compaction."""
    if source != "compact" or launched:
        return None
    return saved.get("CREW_AGENT") or None


def main_named(name, label):
    """The main-level role a session's recorded agent is, from its record alone: its role when the name is
    <label>-design, -planner, -ops, -operator or -reviewer, else None, as for a team's agent or a dispatcher from
    before teams left, or a record with no label. These are every agent crew starts, so a session whose record names
    no such role is given nothing of crew's back (main-level), and its identity, tied to its main level's host, is the
    one that reads the teams file."""
    if not name or not label:
        return None
    return next((r for r in MAIN_STANDING + ("reviewer",) if name == f"{label}-{r}"), None)


def kind_said(label, role):
    """Why crew-role starts no standing agent of a role its drive runs as its kind (main-level "A role that runs as
    its kind is not started by crew-role", design Decision 14): its runs are places the host's runner launches, and the
    user opens one to talk with crew role open."""
    return (
        f"{label}'s {role} runs as its kind, so crew starts no standing agent of it: it is opened with crew role open "
        f"{role} --label {label}"
    )


def main_elsewhere_said(name, label, main, here):
    """Why a main level's agent is not started, nor given its identity back, on this host: crew-role's refusal."""
    return f"{label}'s main level runs on {main}, not {here}, and crew starts {name} only there"


def identity_withheld(name, label, here, main, unread=None):
    """What a session herdr resumed as a main level's agent is told in place of its identity, or None when it gets
    its identity back: on its main level's host, the teams file read. Off that host, or with the teams file unread
    (unread, the refusal's words), it is told it is no agent of crew's here and to do nothing of crew's (read.1)."""
    if unread is None and main == here:
        return None
    why = (
        f"it can't tell where {label}'s main level runs, {unread.rstrip('.')}"
        if unread is not None
        else main_elsewhere_said(name, label, main, here)
    )
    return (
        f"[crew] This session was {name}, and crew gives it no identity here: {why}. In this session you are no "
        "agent of crew's: run no crew command, which crew would record as the user's, write nothing to the plan, "
        "a kit, a card or another agent, and wait for the user."
    )


def brief_role(fleet, name, recorded):
    """The drive and definition an agent's brief is built from: the definition crew-role recorded starting it from
    (recorded), else, for a session recorded before crew-role named it, the one its name gives. Refused for a name crew
    starts no agent by."""
    label = label_of_agent(fleet, name) or fail(f"no agent {name}: crew starts none by that name")
    role = name[len(label) + 1 :]  # design, planner, ops, reviewer, operator
    return label, recorded or {"ops": "main-ops"}.get(role, role)


def brief_back(fleet, name, recorded):
    """What a session is given back after a compaction (brief_back_said), as crew-role gives it at the start: its brief
    (brief_role, brief), then the host's own instructions for its kind (standing_text, host_instructions); where the
    host's Flume configuration can't be read, its brief and a line saying the instructions could not be given back and
    why, so a compaction never loses the brief (read.1)."""
    label, role = brief_role(fleet, name, recorded)
    text = brief(fleet, label, role, name)
    kind = name[len(label) + 1 :]
    try:
        return standing_text(text, host_instructions(flume_values(), label, kind) if kind in KIND_ROLES else None)
    except Refusal as e:
        return f"{text}\n\n[crew] This host's own instructions for your role could not be given back: {e}."


def brief_back_said(name, text):
    """What a session is given back after a compaction: its brief whole, behind a line saying what it is. Claude Code
    keeps to a file one longer than its cap on a hook's context, passing its path and opening words, so the line says to read it."""
    return (
        f"[crew] This is your brief as {name}, which the compaction took out of your context, given back whole as crew "
        "built it when it started you; it binds you as before. If it is cut short below, with the path of a file "
        f"holding the whole of it, read that file whole now, before anything else.\n\n{text}"
    )


# ------------------------------------------------------------------------- a host's hold, and what an agent loaded

# A host's hold (teams.19): while `crew hold` holds it, crew starts no agent there until `crew go`.
HOLD = pathlib.Path.home() / ".local/state/crew/hold"
# What a Claude session loads of crew's plugin once, at its start, besides its brief (teams.19): a change to any of
# these reaches a standing agent only when it starts again. The hooks' own scripts and crew's code run afresh at each
# call, so a change to them alone is live at once.
LOADED = ("plugin/hooks/hooks.json", "plugin/hooks/status.js", "plugin/skills", "plugin/.claude-plugin")


def held():
    """This host's hold, {"by", "why", "at"} and whether it was --now, while crew hold holds it, else None; a hold file
    crew can't read holds the host all the same, its why saying so (read.1)."""
    try:
        text = HOLD.read_text()
    except FileNotFoundError:
        return None
    except OSError as e:
        return {"by": "?", "why": f"crew can't read its hold file {HOLD}: {e.strerror or e}", "at": None}
    try:
        h = json.loads(text)
    except ValueError:
        h = None
    if isinstance(h, dict) and all(isinstance(h.get(k), str) for k in ("by", "why", "at")):
        return h
    return {"by": "?", "why": f"crew can't read its hold file {HOLD}", "at": None}


def held_on(fleet, host):
    """A host's hold, read where it is (held): None when it is not held, or when the host does not answer, whose own
    crew then refuses what would start an agent there."""
    if host == this_host():
        return held()
    r = on_machine(fleet, host, ["cat", ".local/state/crew/hold"])
    if r.returncode:
        return None
    try:
        h = json.loads(r.stdout)
    except ValueError:
        h = None
    return (
        h
        if isinstance(h, dict) and all(isinstance(h.get(k), str) for k in ("by", "why", "at"))
        else {"by": "?", "why": f"crew can't read {host}'s hold file", "at": None}
    )


def held_said(host, h):
    """What crew says of a start a host's hold refuses."""
    since = f" since {h['at']}" if h.get("at") else ""
    return f"{host} is held by {h['by']}{since}: {h['why']}. crew starts no agent there until crew go {host}"


SHA = re.compile(r"[0-9a-f]{40}([0-9a-f]{24})?")


def files_ref(common, name):
    """A ref's commit read from a git folder's files, with no process: its loose file, else its line in packed-refs;
    "" when neither holds it, in a folder whose refs are files; None when the files can't say, a symbolic ref, a
    reftable folder or a file that can't be read, for the caller to ask git (read.1)."""
    common = pathlib.Path(common)
    if (common / "reftable").exists():
        return None
    try:
        text = (common / name).read_text().strip()
        return text if SHA.fullmatch(text) else None
    except (FileNotFoundError, NotADirectoryError):
        pass
    except OSError:
        return None
    try:
        lines = (common / "packed-refs").read_text().splitlines()
    except FileNotFoundError:
        return ""
    except OSError:
        return None
    for line in lines:
        sha, _, ref = line.partition(" ")
        if ref == name and SHA.fullmatch(sha):
            return sha
    return ""


def files_refs(common, prefix):
    """Every ref under a prefix read from a git folder's files, with no process, as files_ref reads one: {name: commit},
    each loose file over its line in packed-refs; None when the files can't say, a reftable folder, a ref that is not
    a commit's name or a file that can't be read, for the caller to ask git (read.1)."""
    common = pathlib.Path(common)
    if (common / "reftable").exists():
        return None
    refs = {}
    try:
        lines = (common / "packed-refs").read_text().splitlines()
    except FileNotFoundError:
        lines = []
    except OSError:
        return None
    for line in lines:
        sha, _, ref = line.partition(" ")
        if ref.startswith(prefix) and SHA.fullmatch(sha):
            refs[ref] = sha
    try:
        for f in (common / prefix).rglob("*"):
            if f.is_file():
                text = f.read_text().strip()
                if not SHA.fullmatch(text):
                    return None
                refs[f.relative_to(common).as_posix()] = text
    except OSError:
        return None
    return refs


def head_here(root=None):
    """crew's checkout's commit, read from its files with no process (files_ref): its .git, a folder or a linked
    worktree's file naming one, its HEAD, and the branch HEAD names in the folder its worktrees share; through git
    rev-parse only when the files can't say. None when neither can read it."""
    root = pathlib.Path(root or HOME)
    try:
        dot = root / ".git"
        if dot.is_dir():
            gitdir = dot
        else:
            line = dot.read_text().strip()
            gitdir = root / line[len("gitdir: ") :] if line.startswith("gitdir: ") else None
        if gitdir:
            head = (gitdir / "HEAD").read_text().strip()
            if SHA.fullmatch(head):
                return head
            common = gitdir / (gitdir / "commondir").read_text().strip() if (gitdir / "commondir").exists() else gitdir
            got = files_ref(common, head[len("ref: ") :]) if head.startswith("ref: ") else None
            if got:
                return got
    except OSError:
        pass
    r = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True)
    return (r.stdout.strip() or None) if r.returncode == 0 else None


# crew's release file, beside the code that reads it in the plugin folder a session loads: crew's tree holds none
# (crew-versioning); a build of crew's flake that knows its commit writes that commit alone, and withVersion writes the
# commit beside the version it is given (crew-flake). An older tag's plugin copied whole holds its version alone.
RELEASE = "plugin/release.json"
COMMIT = re.compile(r"[0-9a-f]{40}")
# A package version that is a release's, as crew's tags name one without their v; an older main's 0.0.0 is none
# (MAIN_VERSION).
RELEASED = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
# The version an older main's tree named, a release's form that no release has.
MAIN_VERSION = "0.0.0"


def a_release(version):
    """Whether a version, without its v, is a release's: x.y.z, and not main's 0.0.0."""
    return isinstance(version, str) and bool(RELEASED.fullmatch(version)) and version != MAIN_VERSION


def release_read(text):
    """crew's release file checked field by field (read.2): ({"commit", "version"}, None), or (None, why) when it is
    not a JSON object naming a full commit. A file naming a full commit and no version, as a build of crew's flake
    writes it, reads with the version None; a file naming a release's version and no commit, as a copy of an older
    release tag's plugin/ holds, reads with the commit None; any other file with no commit names none, and a version
    named but empty or not text reads as no release."""
    try:
        got = json.loads(text)
    except ValueError:
        return None, "the release file is not JSON"
    if not isinstance(got, dict):
        return None, "the release file is not a JSON object"
    commit, version = got.get("commit"), got.get("version")
    if commit is None and a_release(version):
        return {"commit": None, "version": version}, None
    if not isinstance(commit, str) or not COMMIT.fullmatch(commit):
        return None, "the release file names no commit"
    if version is not None and (not isinstance(version, str) or not version):
        return None, "the release file's version is empty or not text"
    return {"commit": commit, "version": version}, None


def release_version(version, commit):
    """The version crew shows for a build: v<x.y.z> where its release file names a release's version, and otherwise,
    no version, an older build's 0-unstable-<date> or main's 0.0.0 among them, the build's revision, its commit's first
    seven characters (host-holds-and-updates "A build's version is its release's or its revision")."""
    return f"v{version}" if a_release(version) else commit[:7]


def tag_source(tag, commit, parents, subject):
    """The commit a release tag was cut from (code.7): where the commit it names is a release commit, its subject
    `chore(release): <tag>`, that commit's first parent, the commit the release job set the version on; otherwise the
    commit itself, as a tag made before crew's release commits names main's own."""
    return parents[0] if subject == f"chore(release): {tag}" and parents else commit


def checkout_version(tag, past):
    """A checkout's version from the release tag it reads and the commits past that tag's source: the tag, or
    tag+<past>."""
    return tag if not past else f"{tag}+{past}"


# A release tag, as timber's publish names one and crew's older CI did (crew-versioning); a prerelease's tag,
# v0.78.1-pre.2, is none.
RELEASE_TAG = re.compile(r"v[0-9]+\.[0-9]+\.[0-9]+")


def git_version(root):
    """A checkout's (commit, version) as git reads them: HEAD's commit, and the newest release tag, by version, whose
    source (tag_source) is HEAD or before it, with `+<n>` for the commits from that source to HEAD (checkout_version),
    the tag alone where HEAD is the tag's own commit. A release tag names a release commit off main's history, which git
    describe never reaches from main, so each tag is read at the commit it was cut from. The version None when no
    release tag's source is HEAD or before it, or git can't read the tags; both None when git can't read the checkout."""

    def git(*args):
        r = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True)
        return r.stdout if r.returncode == 0 else None

    head = (git("rev-parse", "HEAD") or "").strip()
    if not head:
        return None, None
    listed = git(
        "for-each-ref",
        "--sort=-v:refname",
        "--format=%(refname:lstrip=2)%09%(objecttype)%09%(objectname)%09%(*objecttype)%09%(*objectname)",
        "refs/tags/v*",
    )
    tags = []
    for line in (listed or "").splitlines():
        name, kind, sha, peeled_kind, peeled = (line.split("\t") + [""] * 5)[:5]
        commit = peeled if peeled_kind == "commit" else sha if kind == "commit" else None
        if RELEASE_TAG.fullmatch(name) and commit:
            tags.append((name, commit))
    if not tags:
        return head, None
    logged = git("log", "--no-walk=unsorted", "--format=%H%x09%P%x09%s", *dict.fromkeys(c for _, c in tags))
    if logged is None:
        return head, None
    facts = {}
    for line in logged.splitlines():
        sha, parents, subject = (line.split("\t", 2) + ["", ""])[:3]
        facts[sha] = (parents.split(), subject)
    for name, commit in tags:
        if commit == head:
            return head, name
        parents, subject = facts.get(commit, ([], ""))
        source = tag_source(name, commit, parents, subject)
        r = subprocess.run(
            ["git", "-C", root, "merge-base", "--is-ancestor", source, head], capture_output=True, text=True
        )
        if r.returncode == 0:
            past = (git("rev-list", "--count", f"{source}..{head}") or "").strip()
            return (head, checkout_version(name, int(past))) if past.isdigit() else (head, None)
    return head, None


def crew_read(root=None):
    """What a crew root is, as facts: {root, commit, version, from, unread}. A checkout, where root/.git is there, a
    folder or a linked worktree's file, read by git, from "checkout"; else a build or a copy of a release tag's plugin/
    whose release file is there, read from it, from "release", the commit None where a release names none; else
    nothing, from None. Whether root is a checkout is read from root/.git alone, never
    from git's search upward, so a build kept under some repository is never read as it. unread says why nothing was
    read, None when a commit was (read.1)."""
    root = pathlib.Path(root or HOME)
    out = {"root": str(root), "commit": None, "version": None, "from": None, "unread": None}
    if (root / ".git").exists():
        commit, version = git_version(str(root))
        out.update({"commit": commit, "version": version, "from": "checkout"})
        if not commit:
            out["unread"] = f"git can't read the checkout {root}"
        return out
    path = root / RELEASE
    try:
        text = path.read_text()
    except FileNotFoundError:
        out["unread"] = f"{root} has neither git nor a release file, {RELEASE}"
        return out
    except OSError as e:
        out["unread"] = f"crew can't read {path}: {e.strerror or e}"
        return out
    got, why = release_read(text)
    if got is None:
        out["unread"] = f"{why} ({path})"
        return out
    out.update({"commit": got["commit"], "version": release_version(got["version"], got["commit"]), "from": "release"})
    return out


def crew_version(root=None):
    """A crew's (commit, version) as crew_read reads them where it runs: a checkout's from git, a build's from its
    release file; both None where it reads neither."""
    got = crew_read(root)
    return got["commit"], got["version"]


# The Nix store: a folder in it names one build forever, so a crew there is never the one a host has installed.
STORE = "/nix/store/"


def installed_command(home, checkout, found):
    """The command of the crew the host has installed, from facts (code.7): where crew runs from a checkout, its own
    plugin/bin/crew, the checkout being what this host runs and moves; otherwise the crew in the first of found, the
    folders of crew's path in their order that hold an executable crew, that lies outside the Nix store, a profile's
    link each install moves or a host's own link to a checkout; otherwise None."""
    if checkout:
        return str(pathlib.Path(home) / "plugin/bin/crew")
    out = next((d for d in found if not (d.rstrip("/") + "/").startswith(STORE)), None)
    return os.path.join(out, "crew") if out else None


def path_crews(path=None):
    """The folders of a search path, crew's own by default, in their order, that hold a crew it may run: an absolute
    folder whose crew is a file crew may execute."""
    out = []
    for d in (os.environ.get("PATH", "") if path is None else path).split(os.pathsep):
        f = os.path.join(d, "crew")
        if os.path.isabs(d) and os.path.isfile(f) and os.access(f, os.X_OK):
            out.append(d)
    return out


def installed_here():
    """The command of the crew this host has installed (installed_command), read from crew's root and path, or None."""
    return installed_command(HOME, (HOME / ".git").exists(), path_crews())


def crew_command():
    """crew's own command for a later run, wherever crew names it (a brief, a forwarded command, a hand, a notice, a
    tab): the crew the host has installed, or this build's own plugin/bin/crew where crew finds none."""
    return installed_here() or str(HOME / "plugin/bin/crew")


def own_command(cmd):
    """Whether a command is this crew's own: its root's plugin/bin/crew or bin/crew, by their real paths."""
    real = os.path.realpath(cmd)
    return real in (os.path.realpath(HOME / "plugin/bin/crew"), os.path.realpath(HOME / "bin/crew"))


# How long crew waits on another crew's `crew _release` (code.9), inside the Stop hook's ten seconds.
RELEASE_ASKED = 5
# What a process read of each installed command it asked, by the command's real path: asked once each, so a long-lived
# follower asks again only once an install moves the path.
ASKED: dict = {}
NONE_INSTALLED = "no folder of crew's path outside the Nix store has a crew"


def release_said(text):
    """Another crew's `crew _release` line checked field by field (read.2): (its facts in crew_read's shape, None), or
    (None, why) when it is not a JSON object naming a root, a full commit, a version or null, and where they came from.
    A null commit is no lack where the answer is from a release naming a release's version, v<x.y.z> (release_read)."""
    try:
        got = json.loads(text)
    except ValueError:
        return None, "its answer is not JSON"
    if not isinstance(got, dict):
        return None, "its answer is not a JSON object"
    if isinstance(got.get("unread"), str) and got["unread"]:
        return None, f"it reads nothing of itself: {got['unread']}"
    if not isinstance(got.get("root"), str) or not got["root"]:
        return None, "its answer names no root"
    version = got.get("version")
    named = (
        "commit" in got
        and got["commit"] is None
        and got.get("from") == "release"
        and isinstance(version, str)
        and version.startswith("v")
        and a_release(version[1:])
    )
    if not named and (not isinstance(got.get("commit"), str) or not COMMIT.fullmatch(got["commit"])):
        return None, "its answer names no commit"
    if "version" not in got or not (got["version"] is None or isinstance(got["version"], str) and got["version"]):
        return None, "its answer names no version"
    if got.get("from") not in ("checkout", "release"):
        return None, "its answer names no checkout or release it was read from"
    return {k: got[k] for k in ("root", "commit", "version", "from")} | {"unread": None}, None


def unread_crew(why, root=None):
    """An installed crew crew could not read, in crew_read's shape, saying why (read.1)."""
    return {"root": root, "commit": None, "version": None, "from": None, "unread": why}


def installed():
    """The crew this host has installed, as facts of crew_read's shape: crew_read of its own root with no process where
    the installed command is crew's own; unread where there is none; otherwise its answer to `crew _release`, asked
    within RELEASE_ASKED seconds, once for each real path of the command (ASKED), an answer late, failed or missing a
    field unread with its why. Where the command's real path is in the Nix store, which names one build for ever, the
    host keeps its read answer (kept_path) and a process reads it there before it asks (host-holds-and-updates "The host
    keeps each installed build's answer"); an unread answer, or one from outside the store, is never kept."""
    cmd = installed_here()
    if cmd is None:
        return unread_crew(NONE_INSTALLED)
    if own_command(cmd):
        return crew_read()
    real = os.path.realpath(cmd)
    if real not in ASKED:
        kept = kept_answer(real)
        ASKED[real] = kept or ask_release(cmd)
        if kept is None:
            keep_answer(real, ASKED[real])
    return ASKED[real]


# Where the host keeps each installed build's answer to `crew _release`, by its command's real path (kept_path): a
# derived cache of things that never change, thrown away with no loss (state.4).
KEPT = pathlib.Path.home() / ".cache/crew/installed"


def kept_path(real):
    """Where the host keeps the answer of the installed command whose real path is real: None outside the Nix store,
    whose answer can change under the same path; else a file named by the first 32 hexadecimal characters of the path's
    SHA-256."""
    if not real.startswith(STORE):
        return None
    return KEPT / f"{hashlib.sha256(real.encode()).hexdigest()[:32]}.json"


def kept_answer(real):
    """The answer the host keeps for real (kept_path), read field by field as an answer is (release_said), or None where
    it keeps none or what it keeps can't be read, which is asked again."""
    path = kept_path(real)
    try:
        text = path.read_text() if path else None
    except OSError:
        return None
    return release_said(text)[0] if text is not None else None


def keep_answer(real, got):
    """Keep a read answer for real where its path is in the store (kept_path), written whole and renamed into place; a
    file crew can't write keeps nothing and stops nothing, the answer asked again by the next process."""
    path = kept_path(real)
    if path is None or got.get("unread") is not None:
        return
    try:
        write_whole(path, json.dumps(got) + "\n")
    except OSError:
        pass


def write_whole(path, text):
    """A file written whole and renamed into place, its folder made where missing, so no reader sees half of it."""
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    new = path.with_name(f".{path.name}.{os.getpid()}.new")
    try:
        new.write_text(text)
        os.replace(new, path)
    finally:
        new.unlink(missing_ok=True)


def behind(mine, theirs):
    """Whether a process runs a crew other than the one its host has installed (host-holds-and-updates "Each lasting
    process of crew's moves to the installed crew by itself"), from crew_read's facts of each (code.7): True when both
    name a commit and the commits differ, False when they name one, and None when either names none, which starts nothing
    again on a guess (read.1)."""
    if not (mine or {}).get("commit") or not (theirs or {}).get("commit"):
        return None
    return mine["commit"] != theirs["commit"]


# The installed commit a lasting process was started again for (move_here), handed on in its environment so that it
# moves once for each install (move_due).
MOVED_TO = "CREW_MOVED_TO"


def move_due(lag, moved_to, installed):
    """What a lasting process does at its look (host-holds-and-updates "A lasting process moves for an install only on
    what it read"), from behind's answer (lag), the installed commit it was started again for (moved_to, MOVED_TO's, or
    None) and the installed commit now (code.7): None, it runs on as it is, where the lag is not True, either commit
    unread or both the same; "stuck", it says once that it runs on as it is, where it lags and was already started again
    for this installed commit; else "move", started again through the installed command."""
    if lag is not True:
        return None
    return "stuck" if moved_to and moved_to == installed else "move"


def started_commit():
    """The commit of the crew this process started on, read once at a lasting process's start: on a checkout its HEAD,
    read from its files (head_here), so a process follows the checkout as the follower does; on a build its release's
    commit (crew_read), a file read; None where neither names one."""
    if (HOME / ".git").exists():
        return head_here()
    return crew_read()["commit"]


def installed_commit():
    """The commit of the crew this host has installed, read with no process while the install has not moved: where the
    installed command is this crew's own checkout, its HEAD now (head_here); else the installed crew's (installed),
    asked at most once for each real path of its command and kept on the host for a build; None where the host has
    none or it can't be read (read.1)."""
    cmd = installed_here()
    if cmd is None:
        return None
    if (HOME / ".git").exists() and own_command(cmd):
        return head_here()
    return installed()["commit"]


def lasting_look(started):
    """What a lasting process does at its look, from the commit it started on (started_commit): ("move", installed),
    ("stuck", installed) or (None, installed), from move_due over behind and the installed commit it was started again
    for (MOVED_TO), with the installed commit read once (installed_commit)."""
    installed = installed_commit()
    return move_due(behind({"commit": started}, {"commit": installed}), os.environ.get(MOVED_TO), installed), installed


class Lasting:
    """A lasting process's moves to the installed crew (host-holds-and-updates "Each lasting process of crew's moves to
    the installed crew by itself"): the commit it started on, read once at its start (started_commit), and at each look
    (lasting_look) a start again through the installed command with its own arguments (move_here) where one is due, or,
    stuck, its name's line said once on standard error, the process running on as it is."""

    def __init__(self, name):
        self.name, self.started, self.said = name, started_commit(), False

    def look(self, argv, env=None):
        """One look: what it did, "move" (returning only where the start again failed), "stuck" or None. env, a
        callable, gives what the move hands on, asked only for a move."""
        what, installed = lasting_look(self.started)
        if what == "move":
            move_here(argv, installed, env() if env else None)
        elif what == "stuck" and not self.said:
            print(
                f"{self.name} was started again as the crew the host has installed and still runs another, its "
                "release not the one the installed crew names: it runs on as it is",
                file=sys.stderr,
            )
            self.said = True
        return what


# Each session crew offered its restart, by its id, holding the real path of the installed command it was offered for
# (offer_due), so it is offered once for each install.
OFFERS = pathlib.Path.home() / ".local/state/crew/offers"


def offer_due(loaded, installed, offered_for, real):
    """Whether a session that is no crew agent is offered its restart at the end of its turn (host-holds-and-updates "A
    session on an older build of crew is offered a restart at the end of its turn", "A session is offered its restart
    once for each install"), from what it loaded (crew_read of its plugin's root), the installed crew (installed), the
    real path of the installed command it was last offered for (its mark, None where it has none) and that real path
    now (code.7): only where it loaded a build, read from a release, has not been offered for this real path, and runs
    another commit than the installed crew's (behind); an unread fact offers nothing (read.1)."""
    if (loaded or {}).get("from") != "release" or not real or offered_for == real:
        return False
    return behind(loaded, installed) is True


def offer_said(mine, theirs, session):
    """The offer in plain words: the version the session runs and the version installed, each its commit's first seven
    characters where it names none, and that exiting and resuming the conversation, named by its id, runs the installed
    crew there."""

    def named(c):
        return c.get("version") or (c.get("commit") or "")[:7]

    return (
        f"This session runs crew {named(mine)}, and {named(theirs)} is installed. To run {named(theirs)} here, exit "
        f"and resume this conversation (session {session})."
    )


# The installed commits a move could not start again for (move_here), which this process does not try again.
MOVE_FAILED: set = set()


def move_here(argv, moved_to, env=None):
    """Start this lasting process again through the installed command with its own arguments (argv: `_board wrnl`,
    `_rail wrnl`, `events --follow --label wrnl`), in its own process, which keeps its id, so its pane still reads as
    crew's and a signal sent to it still reaches it; its environment carries MOVED_TO, the installed commit it moved
    for (move_due), and env, what it hands on. Where the exec fails it says so once on standard error and returns, the
    process running on as it is, and tries no more for that installed commit."""
    if moved_to in MOVE_FAILED:
        return
    try:
        sys.stdout.flush()
        os.execvpe(
            "bash",
            ["bash", installed_here() or crew_command(), *argv],
            os.environ | {MOVED_TO: moved_to or ""} | (env or {}),
        )
    except OSError as e:
        MOVE_FAILED.add(moved_to)
        print(
            f"crew could not start {' '.join(argv)} again as the installed crew ({e.strerror or e}); it runs on as it is",
            file=sys.stderr,
        )


def ask_release(cmd):
    """Another crew's answer to `crew _release`, read (release_said), or unread saying why."""
    try:
        r = subprocess.run(
            ["bash", cmd, "_release"], capture_output=True, text=True, timeout=RELEASE_ASKED, stdin=subprocess.DEVNULL
        )
    except subprocess.TimeoutExpired:
        return unread_crew(f"{cmd} did not answer crew _release within {RELEASE_ASKED} seconds")
    except OSError as e:
        return unread_crew(f"crew can't run {cmd}: {e.strerror or e}")
    if r.returncode != 0:
        said = (r.stderr or "").strip().splitlines()
        return unread_crew(f"{cmd} _release exited {r.returncode}" + (f": {said[-1]}" if said else ""))
    got, why = release_said((r.stdout or "").strip())
    return got if got else unread_crew(f"{cmd}: {why}")


def loaded_changed(old, new, root=None):
    """Whether what a session loads of crew's plugin at its start (LOADED) differs between two commits of crew: True,
    False, or None when git can't tell, as when the older commit is not in this checkout."""
    r = subprocess.run(
        ["git", "-C", str(root or HOME), "diff", "--quiet", old, new, "--", *LOADED], capture_output=True, text=True
    )
    return {0: False, 1: True}.get(r.returncode)


def launch_digest(l, text, names=None):
    """What an agent's start is made of besides crew's plugin, as one short digest: its model, effort, folders and
    brief (teams.6), so that a change to any of them reads as due (update_due). A brief names crew's command by the
    crew the host has installed (crew_command), or by the root's own plugin/bin/crew where crew finds none, so every
    path in names, those two by default, is read as the one word <crew>, longest first, and any other mention of crew's
    root as <crew-home>: two crews of one host, a build naming the installed command and a checkout naming its own,
    digest the same start alike. A start digested before crew read its command so, its brief's path read as
    <crew>/plugin/bin/crew, digests otherwise, and so reads as due once (update_due)."""
    names = [str(HOME / "plugin/bin/crew"), crew_command()] if names is None else names
    for n in sorted(set(names), key=len, reverse=True):
        text = text.replace(n, "<crew>")
    text = text.replace(str(HOME), "<crew-home>")
    return hashlib.sha256(json.dumps([l["model"], l["effort"], sorted(l["dirs"]), text]).encode()).hexdigest()[:16]


def launch_now(fleet, scope, role):
    """The digest of what crew-role would start a standing role with now (launch_digest), its kits read from the
    drive's branch as crew's cache holds it, with no fetch (kits_on)."""
    l = launch(fleet, scope, role)
    return launch_digest(l, brief(fleet, scope, l["defn"], l["name"]))


def standing_role(fleet, name):
    """The drive and role crew-role starts a standing agent as, from its name alone: (label,
    design|planner|ops|operator); None for the reviewer, or a name crew starts no agent by. Only a standing agent
    outlives a batch, so only it is restarted for an update (teams.19)."""
    label = label_of_agent(fleet, name)
    role = name[len(label) + 1 :] if label else ""
    return (label, role) if role in MAIN_STANDING else None


def agents_here(fleet, label=None):
    """The standing agents crew runs on this host, by name, of one drive or of every one: the main level's roles
    whose machine this is."""
    host, out = this_host(), []
    for l, p in sorted(fleet["drives"].items()):
        if label not in (None, l):
            continue
        out += [f"{l}-{r}" for r in MAIN_STANDING if p["machine"] == host]
    return out


def starts():
    """What each agent's last start on this host recorded (hooks/session-start), by the agent's name: its session, the
    commit and version of crew it loaded and the digest of the launch it was started with, each None when the start did
    not record it, as one before crew kept them."""
    found = {}
    for at, p in dated_starts():
        name, s = start_read(p)
        if name and (name not in found or at > found[name][0]):
            found[name] = (at, s)
    return {name: s for name, (_, s) in found.items()}


def dated_starts():
    """Each record of a session's start on this host, by its file's time and name, newest first; a record crew can't
    stat passed over, as one gone since the folder was listed."""
    out = []
    for p in SESSIONS.iterdir() if SESSIONS.is_dir() else []:
        try:
            out.append(((p.stat().st_mtime, p.name), p))
        except OSError:
            continue
    return sorted(out, reverse=True)


def start_read(p):
    """A start's record read: (the agent it names, None when none, and what it recorded, starts' value for it); (None,
    None) when crew can't read it."""
    try:
        kv = dict(l.split("=", 1) for l in p.read_text().splitlines() if "=" in l)
    except OSError:
        return None, None
    return kv.get("CREW_AGENT") or None, {
        "session": p.name,
        "commit": kv.get("CREW_COMMIT") or None,
        "version": kv.get("CREW_VERSION") or None,
        "launch": kv.get("CREW_LAUNCH") or None,
    }


def start_of(name):
    """What an agent's last start on this host recorded, as starts reads it, or None when it has no record: the records
    read newest first, and only until one names it, so it costs the records written since its start, never all of
    them."""
    for _, p in dated_starts():
        found, s = start_read(p)
        if found == name:
            return s
    return None


def start_mark(started):
    """What moves when an agent may have started again since its last start, started, was read (start_of), by two stats
    and no read: the times of crew's records folder, which a new session's record moves, and of started's own record,
    which a start again in that session rewrites; None for either crew can't stat."""

    def at(p):
        try:
            return p.stat().st_mtime_ns
        except OSError:
            return None

    return at(SESSIONS), at(SESSIONS / started["session"]) if started else None


# What the update check says of each reading (update_due, teams.19).
UNKEPT_SAID = "it started before crew kept what an agent loads"
LAUNCH_SAID = "its brief, model, effort or folders changed"
# A start that recorded its launch but no crew commit, as one from a build that carries no release, or from before crew
# read its release where it runs (record 0050 as amended 2026-10-30 and 2026-11-08).
NO_COMMIT_SAID = (
    "crew can't tell whether its plugin changed since it started, its start having recorded no release of "
    "crew's: crew main down and crew main up restart it on the crew this host has installed"
)
UNREAD_SAID = "crew can't read the crew this host has installed: {}"
UNTOLD_SAID = "crew can't tell whether its plugin changed since {}"
PLUGIN_SAID = "crew's plugin changed"
RELEASE_SAID = "crew's release changed"


def update_due(started, installed, launch, loaded):
    """Whether a standing agent is due a restart for crew's update (teams.19), and why, from facts: what its last start
    recorded (start_of), the crew the host has installed now (installed), whose commands it runs, the digest of the
    launch it would be started with now, and, for an installed checkout, whether what a session loads of crew's plugin
    changed between its start's commit and the checkout's (loaded_changed, None when git can't tell). Returns (due,
    why), in order: no start, not due; a start before crew kept what it loaded, due; its brief, model, effort or
    folders changed, due; a start with no commit, not due (NO_COMMIT_SAID); the installed crew unread, not due, saying
    why (read.1); the same commit, not due; an installed checkout, due when what a session loads changed, never for a
    change to crew's code alone, which every command runs live, and saying it can't tell when git can't; an installed
    build of another release, due, since the session loaded its build's plugin folder whole and its hooks run from it."""
    if started is None:
        return False, None
    if not started["launch"]:
        return True, UNKEPT_SAID
    if started["launch"] != launch:
        return True, LAUNCH_SAID
    if not started["commit"]:
        return False, NO_COMMIT_SAID
    if installed["unread"] or not installed["commit"]:
        return False, UNREAD_SAID.format(installed["unread"] or "it names no commit")
    if started["commit"] == installed["commit"]:
        return False, None
    if installed["from"] == "release":
        return True, RELEASE_SAID
    if loaded is None:
        return False, UNTOLD_SAID.format(started["commit"][:7])
    return (True, PLUGIN_SAID) if loaded else (False, None)


# Why a main level's standing agent is due an end and never a restart once its drive runs its role as its kind
# (end_due; design Decision 14 of roles-run-as-flume-kinds).
KIND_SAID = "its role now runs as its kind, in Flume runs of its own"


def end_due(fleet, name):
    """Why a standing agent is due an end rather than a restart, or None: a main level's design agent, planner, ops or
    operator once its drive runs its role as its kind (kind_role_of; design Decision 14 of
    roles-run-as-flume-kinds), read from the teams file alone, KIND_SAID; never another agent."""
    kind = kind_role_of(fleet, name)
    return KIND_SAID if kind and kind[1] in MAIN_STANDING else None


def due_of(fleet, name, started=None, now=None):
    """Whether a standing agent of this host is due a restart for crew's update, read: (due, why, what its start
    recorded), judged against now, the crew the host has installed, read (installed) where it is not given. A name that
    is no standing agent's is never due. A main level's agent whose role now runs as its kind is due an end, its why
    KIND_SAID (end_due). What a session loads is compared by git only in an installed checkout, in its own root."""
    started = started or start_of(name)
    role = standing_role(fleet, name)
    if started is None or role is None:
        return False, None, started
    ends = end_due(fleet, name)
    if ends:
        return True, ends, started
    now = installed() if now is None else now
    try:
        launch = launch_now(fleet, *role)
    except Refusal as e:
        return False, f"crew can't build its brief: {e}", started
    was, commit = started["commit"], now["commit"]
    loaded = (
        loaded_changed(was, commit, now["root"])
        if now["from"] == "checkout" and was and commit and was != commit
        else None
    )
    return (*update_due(started, now, launch, loaded), started)


def resolve(fleet, scope, role, extra, fetch=False):
    """How a role starts, and with "resume" the session it picks up: its last conversation, in the folder that began
    it, which need not be where the role starts today; its kits read as launch reads them, fetched first with fetch."""
    l = launch(fleet, scope, role, fetch)
    found = last_conversation(l["name"]) if extra == "resume" else None
    return (dict(l, cwd=found[1]), found[0]) if found else (l, None)


# The line crew puts between a standing role's brief and the host's own instructions after it (record 0071).
HOST_SAID = "[crew] This host's own instructions for your role, from its Flume configuration, follow your brief."


def host_instructions(values, label, role):
    """The host's own instructions for a standing role (host-configuration; record 0071; design Decision 3), from the
    values `flume status --json` gives (flume_values), each {key, value, layer} with the value a TOML literal: for its
    kind, crew-<role>, `kinds.crew-<role>.agents.instructions`, else its drive's stream's, `agents.streams.<label>.
    instructions`, else every agent's, `agents.instructions`, the order Flume gives a run with no repository (Flume
    clause 32), each read as Flume reads TOML (tomllib, code.1); None where none is given. A value that does not read as
    a string is refused naming its key (read.2). A decision of the values alone (code.7)."""
    import tomllib

    given = {
        v["key"]: v["value"]
        for v in values
        if isinstance(v, dict) and isinstance(v.get("key"), str) and isinstance(v.get("value"), str)
    }
    for key in (
        f"kinds.crew-{role}.agents.instructions",
        f"agents.streams.{label}.instructions",
        "agents.instructions",
    ):
        if key not in given:
            continue
        try:
            text = tomllib.loads("v = " + given[key])["v"]
        except tomllib.TOMLDecodeError as e:
            fail(
                f"crew can't read this host's Flume configuration: {key} is {given[key][:80]}, which reads as no TOML "
                f"string ({e})"
            )
        isinstance(text, str) or fail(
            f"crew can't read this host's Flume configuration: {key} is {given[key][:80]}, which is no string"
        )
        return text
    return None


def flume_values_of(text):
    """The host's Flume configuration's values from `flume status --json`'s answer (text), as flume 0.41.0 gives them
    under status.host.configuration.values; refused, naming what is missing, where the answer is no JSON or gives none
    (read.1, read.2). A decision of the text alone (code.7)."""
    try:
        got = json.loads(text)["status"]["host"]["configuration"]["values"]
    except (ValueError, KeyError, TypeError):
        got = None
    isinstance(got, list) or fail(
        "crew can't read this host's Flume configuration: flume status --json gives no status.host.configuration.values"
    )
    return got


class FlumeSilent(Refusal):
    """Flume gave no answer to `flume status --json`: it did not answer within its bound, or it refused, as it does
    while flume host restarts, answering on no socket. A role's start waits it out (flume_values_waited)."""


def flume_refusal_of(code, out, err):
    """Flume's words for a `flume status --json` that exited code, from its standard output and error (read.2): the
    reason of its refused answer, `{"refused": {"refusal": {"reason": ...}}}` on standard output as flume 0.41.2 gives
    it with --json, else the last line it said, else its exit. A decision of the text alone (code.7)."""
    try:
        reason = json.loads(out)["refused"]["refusal"]["reason"]
    except (ValueError, KeyError, TypeError):
        reason = None
    if isinstance(reason, str) and reason.strip():
        return reason.strip()
    return ((err or out or "").strip().splitlines() or [f"exit {code}"])[-1]


@functools.lru_cache(maxsize=None)
def flume_values():
    """The host's Flume configuration's values, read once a process by `flume status --json` (flume_values_of), which
    takes some seconds on a host with many places; refused, naming Flume's words, where it is not on the path or its
    answer gives no values, and FlumeSilent where it does not answer within 60 seconds or refuses (flume_refusal_of)."""
    try:
        r = subprocess.run(["flume", "status", "--json"], capture_output=True, text=True, timeout=60)
    except FileNotFoundError:
        fail("crew can't read this host's Flume configuration: flume is not on this host's path")
    except subprocess.TimeoutExpired:
        raise FlumeSilent(
            "crew can't read this host's Flume configuration: flume status --json did not answer in 60 seconds"
        ) from None
    if r.returncode:
        raise FlumeSilent(
            "crew can't read this host's Flume configuration: flume status --json: "
            + flume_refusal_of(r.returncode, r.stdout, r.stderr)
        )
    return tuple(flume_values_of(r.stdout))


# The bounded backoff a role's start asks Flume again on while it gives no answer (flume_values_waited), as the family
# tries an unreachable service again (Boom: an-unreachable-control-plane-is-tried-again-on-a-bounded-backoff): the
# first pause FLUME_FIRST seconds, each next one twice the last, none past FLUME_LIMIT.
FLUME_FIRST, FLUME_LIMIT = 2, 30


def flume_pause(tries, jitter):
    """The seconds a role's start waits before it asks Flume again, after tries that gave no answer (tries >= 1), from
    a jitter in [0, 1): half the step and up to its other half, the step FLUME_FIRST doubled at each try past the first
    and never past FLUME_LIMIT, so it never asks with no pause and never waits longer than the limit. A decision of
    its facts alone (code.7)."""
    step = min(FLUME_LIMIT, FLUME_FIRST * 2 ** min(tries - 1, 16))
    return max(1, round(step / 2 + step / 2 * jitter))


def flume_waited_said(name, why, pause):
    """What a role's start says in its pane each time Flume gives no answer (flume_values_waited)."""
    return f"[crew] {why}; crew asks again in {pause} seconds, and starts {name} once Flume answers"


def flume_values_waited(name):
    """The host's Flume configuration's values for the start of the role whose agent is name (launch_shell): asked
    again on flume_pause's backoff, said on standard error each time (flume_waited_said), for as long as Flume gives no
    answer (FlumeSilent), as while flume host restarts for a deploy, so a slow or restarting Flume delays the role and
    never leaves it down; an answer crew can't read, or a host with no flume, is refused at once (read.1)."""
    import random

    tries = 0
    while True:
        try:
            return flume_values()
        except FlumeSilent as e:
            tries += 1
            pause = flume_pause(tries, random.random())
            print(flume_waited_said(name, e, pause), file=sys.stderr, flush=True)
            nap(pause)


def standing_text(brief_text, said):
    """What a standing role's claude is given after Claude Code's system prompt: its brief, then, where the host gives
    instructions for its kind (said, host_instructions), crew's line and them."""
    return f"{brief_text}\n\n{HOST_SAID}\n\n{said}" if said else brief_text


def launch_shell(fleet, scope, role, extra):
    """crew-role's start, as shell assignments: CWD, NAME, LABEL, ROLE (the definition its brief comes from), LAUNCH
    (what the start is made of besides crew's plugin, launch_digest, of its brief alone) and the claude arguments in
    `args`, its brief followed by the host's own instructions for its kind (standing_text, host_instructions), read
    from Flume once it answers (flume_values_waited) and before the brief is built, refused where Flume's answer can't
    be read or no flume is on the path, so no agent starts. A resume with no conversation to pick up starts the role
    fresh.
    A main level's role, fresh or resumed, is refused on any host but its main level's (main_elsewhere_said), and on
    every host when its drive's `runs` names it on demand (on_demand; kind_said). Its kit folders are the drive's kits as its
    branch stands on GitHub, fetched once for the start (kits_on), which its brief then reads with no fetch of its own.
    BOOM_DRIVE, the drive boom reads and writes for it, is the drive the runner on the drive's machine reports at the tip
    that fetch brought, local where it reports none (plan.start_drive), read before Flume is asked, so a runner crew
    can't read refuses the start with no wait; it is no part of the launch digest, so a change of it reaches the agent
    at its next start and makes it due no restart (crews-main-level-agents-read-boom-from-their-drive, Decisions 4
    and 5)."""
    import plan  # plan imports this module

    if role in MAIN_STANDING + ("reviewer",):
        p, here = drive_of(fleet, scope), this_host()
        not on_demand(p, role) or fail(kind_said(p["label"], role))
        p["machine"] == here or fail(main_elsewhere_said(f"{p['label']}-{role}", p["label"], p["machine"], here))
    l, session = resolve(fleet, scope, role, extra, fetch=True)
    drive = plan.start_drive(fleet, l["label"])
    args = ["--model", l["model"], "--effort", l["effort"], "--permission-mode", "bypassPermissions"]
    for d in l["dirs"]:
        args += ["--add-dir", d]
    args += ["--name", l["name"]]
    if session:
        args += ["--resume", session]
    # The host's own instructions for the role's kind follow its brief (record 0071), read from Flume once it answers,
    # whose answer crew can't read refusing the start; its launch digests the brief alone, so they change no restart
    # (teams.19). The brief is built after the wait, so a long one starts the role on the brief as it then stands.
    said = host_instructions(flume_values_waited(l["name"]), l["label"], role) if role in KIND_ROLES else None
    text = brief(fleet, scope, l["defn"], l["name"])
    args += ["--append-system-prompt", standing_text(text, said)]
    return (
        f"CWD={shlex.quote(l['cwd'])}\nNAME={shlex.quote(l['name'])}\nLABEL={shlex.quote(l['label'])}\n"
        f"ROLE={shlex.quote(l['defn'])}\nLAUNCH={launch_digest(l, text)}\nBOOM_DRIVE={shlex.quote(drive)}\n"
        f"args=({' '.join(shlex.quote(a) for a in args)})"
    )


def here(fleet):
    """What crew runs on this host: the labels of the main levels whose machine is here, each of whose sessions is one
    Agents (mains). A console runs no agent and is not listed."""
    host = this_host()
    return [label for label, p in sorted(fleet["drives"].items()) if p["machine"] == host]


# ------------------------------------------------------------------------------------------ a main level's panes


def nap(seconds):
    """A pause between looks at a pane: the host's sleep, which crew's tests stub to return at once."""
    subprocess.run(["sleep", str(seconds)])


def working_said(agent):
    """What crew says of an agent it will not end because it works (teams.2)."""
    return f"{agent} is working; add --force to end it anyway."


def went_to_work_said(agent):
    """What crew says of an agent its stop's /exit set to work rather than ending (Agents.stop, teams.2)."""
    return (
        f"{agent} went to work on what its input held, taking its /exit as a message, so it did not exit; crew pressed "
        "nothing into it and left it running"
    )


# Claude Code's question at /exit while background work of the session runs: its title, and its first option, which it
# focuses, so Enter takes it. Read in Claude Code 2.1.307's bundle on 2026-10-22: "Background work is running", "The
# following will stop when you exit:", then Exit and stop tasks, Move to background and exit when the session can be
# moved, and Stay (read.2); a give's restart of swc-3's and swc-4's conductors stopped there on their landing-card waits
# (read that day on deneb).
EXIT_ASKS = ("Background work is running", "Exit and stop tasks")


def exit_asks(screen):
    """Whether an agent's pane shows Claude Code's question at its exit while background work of its session runs
    (EXIT_ASKS), from the lines herdr reads of the pane's screen."""
    return bool(screen) and all(w in screen for w in EXIT_ASKS)


# The looks, a second apart, a start gives its agent to come up in its pane before it reads whether its crew-role
# still runs there (Agents.give_name, naming_left).
NAMING = 60


def naming_left(launching, was):
    """How many more looks a start gives its agent to come up once those it had are spent (Agents.give_name), from
    whether its crew-role still runs in its pane (launching) and whether it did at the last such reading (was):
    another NAMING while it runs, as it does while it waits for Flume to answer (flume_values_waited); NAMING once more
    when it ran then and runs no longer, for the claude it handed the pane to; none otherwise, the start said not up.
    A decision of its facts alone (code.7)."""
    return NAMING if launching or was else 0


def started_said(name, pane, stage=None):
    """What crew says of a role it started, fresh at a stage or brought back with its conversation."""
    return (
        f"{name} resumed in {pane}"
        if stage == "resume"
        else f"{name} started {stage} in {pane}"
        if stage
        else f"{name} started in {pane}"
    )


def moved_said(scope, was, session):
    """What crew says when an agents' state folder last named another session than the one its teams file gives now,
    so its pane ids are another session's (teams.2): None when it names this one, or none."""
    if not was or was == session:
        return None
    return f"{scope}'s panes were recorded in session {was}, and it runs in {session} now; their ids name nothing here"


def ws_key(label):
    """A workspace's label as a key of the layout file, which splits on spaces."""
    return "ws:" + label.replace(" ", "_")


class Agents:
    """The agents crew starts in one herdr session of this host and their panes, as one crew command acts on them there
    (code.3): a main level's, or a console's (standing). The panes and layout files of its state folder change only by
    writing a new file over the old (teams.9), and its herdr session is read through the command's Herdr. A working agent is ended only when force is given (teams.2); `ended` names each
    role whose agent this command ended, `fresh` each it started with a new conversation, none picked up, and
    `starting` each whose pane it left to a start still running there."""

    def __init__(self, fleet, kind, scope, label, session, state, standing, cwd, machine, host=None, force=False):
        self.fleet, self.kind, self.scope, self.label, self.force = fleet, kind, scope, label, force
        self.session, self.state, self.standing, self.cwd, self.machine, self.host = (
            session,
            state,
            standing,
            cwd,
            machine,
            host,
        )
        self.herdr = herdr_in(session)
        self.ended, self.fresh, self.starting = [], [], []

    def ensure(self):
        """Its state folder, with the session its panes are in (`where`): panes another session's ids name are set
        aside under the folder's `stale/` and said, since a pane id means nothing in another session, so nothing is
        taken for up that is another agent of this one (moved_said). A folder from before `where` is taken as this
        session's."""
        self.state.mkdir(parents=True, exist_ok=True)
        where = self.state / "where"
        was = where.read_text().strip() if where.exists() else ""
        why = moved_said(self.scope, was, self.session)
        if why:
            stale = self.state / "stale" / f"{was}-{int(time.time())}"
            stale.mkdir(parents=True, exist_ok=True)
            for f in ("panes", "layout"):
                if (self.state / f).exists():
                    os.replace(self.state / f, stale / f)
            print(f"{why}; set aside in {stale}", file=sys.stderr)
        if was != self.session:
            where.write_text(self.session + "\n")
        for f in ("panes", "layout"):
            (self.state / f).touch()

    def lines(self, f):
        p = self.state / f
        return [l.split() for l in (p.read_text().splitlines() if p.exists() else []) if l.strip()]

    def write(self, f, lines):
        p = self.state / f
        new = p.with_name(f"{f}.new")
        new.write_text("".join(" ".join(l) + "\n" for l in lines))
        os.replace(new, p)

    def get(self, f, key):
        return next((l[1] for l in self.lines(f) if l[0] == key and len(l) > 1), "")

    def put(self, f, key, value):
        self.write(f, [l for l in self.lines(f) if l[0] != key] + [[key, value]])

    def drop(self, f, key):
        self.write(f, [l for l in self.lines(f) if l[0] != key])

    def agent_of(self, role):
        return f"{self.scope}-{role}"

    def pane(self, role):
        return self.get("panes", role)

    def status(self, role, fresh=False):
        return self.herdr.status(self.pane(role), fresh)

    def down(self):
        """Whether it was taken down, and stays down through a restart until it is brought up (crew revive leaves it)."""
        return (self.state / "down").exists()

    def mark(self, down):
        (self.state / "down").touch() if down else (self.state / "down").unlink(missing_ok=True)

    def record(self, act, why, roles):
        """One entry for an act on its agents, naming each (record.1); none when it names none."""
        on = [f"agent/{self.agent_of(r)}" for r in roles]
        if on:
            import record as rec  # record imports this module

            rec.emit(self.label, act, on, why=why)

    def answer(self, *args, ids=()):
        """herdr's result for an act that answers with what it made; refused in herdr's words when it fails, or when an
        id of ids it names is missing or empty (herdr_made)."""
        r = self.herdr.run(*args)
        return herdr_made(args[0], args[1], r.returncode, r.stdout, r.stderr, f"in session {self.session}", ids)

    def workspace(self, label, cwd):
        """A new workspace, kept in the layout file: its first tab and its root pane. One herdr makes with no id is
        refused and kept nowhere, so no tab is later made in it."""
        made = self.answer(
            "workspace", "create", "--cwd", cwd, "--label", label, "--no-focus", ids=[("workspace", "workspace_id")]
        )
        self.put("layout", ws_key(label), made["workspace"]["workspace_id"])
        return made["tab"]["tab_id"], made["root_pane"]["pane_id"]

    def tab(self, workspace, label, cwd, role):
        """A tab of a workspace in the layout file, its one pane the role's."""
        made = self.answer(
            "tab",
            "create",
            "--workspace",
            self.get("layout", ws_key(workspace)),
            "--cwd",
            cwd,
            "--label",
            label,
            "--no-focus",
        )
        self.put("panes", role, made["root_pane"]["pane_id"])
        return made

    def first_tab(self, workspace, label, cwd, role):
        """A new workspace whose first tab, so named, holds the role's pane."""
        tab, pane = self.workspace(workspace, cwd)
        self.herdr.run("tab", "rename", tab, label)
        self.put("panes", role, pane)

    def split(self, pane, way, cwd):
        return self.answer("pane", "split", pane, "--direction", way, "--cwd", cwd, "--no-focus")["pane"]["pane_id"]

    def panes(self):
        """Each standing role's pane, opened when it is not there, a dead one closed first (mend): a main level's roles
        in this session one tab each in the <label> workspace, in MAIN_STANDING's order, the first opening the workspace
        when it is not there. A console's tabs are crew console up's."""
        self.mend(self.standing)
        for role in self.standing:
            if not self.herdr.live(self.pane(role)):
                self.opened(self.label, role, self.cwd, role)

    def mend(self, roles):
        """Each of the roles' panes that herdr lists but holds no terminal for (dead_said) closed and dropped from the
        panes file, said on standard error, so that what opens a role's pane when it is not there opens it again in its
        layout (teams.2); a pane an agent holds is never touched (read.4). One herdr does not close is refused."""
        for role in roles:
            pane = self.pane(role)
            why = dead_said(self.scope, role, self.herdr.item(pane), self.herdr.status(pane))
            if why:
                print(f"{why}; crew closes it and opens it again", file=sys.stderr)
                self.answer("pane", "close", pane)
                self.drop("panes", role)

    def opened(self, workspace, label, cwd, role, beside=""):
        """A role's pane opened where opens_at says, given the pane it shares its tab with (beside), if any: split to
        its right while it is open, else a tab of the workspace, so named, while any pane of the workspace the layout
        file keeps is there, else the first tab of a new one."""
        ws = self.get("layout", ws_key(workspace))
        stands = ws and any(p.get("workspace_id") == ws for p in self.herdr.listing("pane"))
        way, at = opens_at(beside if self.herdr.live(beside) else "", ws if stands else "")
        if way == "split":
            self.put("panes", role, self.split(at, "right", cwd))
        elif way == "tab":
            self.tab(workspace, label, cwd, role)
        else:
            self.first_tab(workspace, label, cwd, role)

    def stop(self, role, waits=False):
        """End a role's agent before anything else starts in its pane (teams.2): None once it is ended, or when none was
        up; else what crew says, refused while the agent works unless forced, or failed when it did not exit. waits says
        the agent's only background work is crew's own waits (hold.renew_ready), which its exit then ends: Claude Code's
        question at the exit (exit_asks) answered with its first option, Exit and stop tasks, so the exit never stops
        there (teams.19). An agent herdr reads working after its /exit took it as a message, after whatever its input
        held, and went to work: unless forced, nothing more is pressed into it, and it is left running, saying so
        (went_to_work_said), as deneb's boomdrive-reviewer went to work on batch 152's text left in its input and was
        interrupted by this stop's Ctrl+C thirty seconds on, a second after it wrote the batch's summary (2026-12-09)."""
        pane = self.pane(role)
        st = self.herdr.status(pane)
        if st == "working" and not self.force:
            return working_said(self.agent_of(role))
        if not st:
            return None
        if self.herdr.run("agent", "prompt", pane, "/exit").returncode:
            self.herdr.run("pane", "send-keys", pane, "ctrl+c", "ctrl+c")
        asked = False
        for _ in range(30):
            now = self.herdr.status(pane, fresh=True)
            if not now:
                self.ended.append(role)
                return None
            if now == "working" and not self.force:
                return went_to_work_said(self.agent_of(role))
            if waits and not asked:
                r = self.herdr.run("pane", "read", pane, "--source", "visible", "--lines", "30")
                if r.returncode == 0 and exit_asks(r.stdout):
                    self.herdr.run("agent", "send-keys", pane, "enter")
                    asked = True
            nap(1)
        # Still running means anything started next would be typed into it as a message. Say so and leave it be.
        self.herdr.run("pane", "send-keys", pane, "ctrl+c", "ctrl+c")
        nap(2)
        if self.herdr.status(pane, fresh=True):
            return f"{self.agent_of(role)} did not exit (busy or waiting on the user); it was left running"
        self.ended.append(role)
        return None

    def exited(self, role, looks):
        """Whether a role's agent exits within looks five seconds apart, read from herdr afresh at each, as stop reads
        it: the exit a stop's keys set going after the stop gave up, which a restart for an update watches for
        (teams.19). Once herdr reads it gone it is one this command ended. Nothing is typed into its pane, so an agent
        that never goes runs on as it was (teams.2)."""
        pane = self.pane(role)
        for _ in range(looks):
            nap(5)
            if not self.herdr.status(pane, fresh=True):
                self.ended.append(role)
                return True
        return False

    def start(self, role, stage=None):
        """Start a role in its pane, fresh, or picking up its last conversation with "resume"
        (teams.2, teams.6): never over an agent still running or still starting, so only in a pane whose shell alone is
        in the foreground (start_holds), looked for a few seconds as a new pane's shell comes up. Its shell is cleared and moved to the folder the role
        runs in, which herdr keeps for the pane and Claude finds its conversation from; crew-role starts it there, it is
        given its name, and Claude's folder-trust question alone is answered for it, never the Bypass Permissions
        warning (teams.8). Nothing is started on a host crew hold holds (teams.19), nor in a pane herdr lists with no
        terminal behind it (dead_said): what opens
        a role's pane closes such a pane and opens it again (mend). Returns whether it started, said on standard error
        when not."""
        pane, name = self.pane(role), self.agent_of(role)
        h = held()
        if h:
            print(held_said(this_host(), h), file=sys.stderr)
            return False
        if self.herdr.status(pane):
            print(f"{name} is still running; not starting another over it", file=sys.stderr)
            return False
        dead = dead_said(self.scope, role, self.herdr.item(pane), None)
        if dead:
            print(f"{dead}; crew starts nothing in it", file=sys.stderr)
            return False
        if not self.clear(pane, name, role):
            return False
        try:
            l, session = resolve(self.fleet, self.scope, role, stage)
        except Refusal as e:
            print(e, file=sys.stderr)
            return False
        if stage == "resume" and not session:
            print(f"{l['name']} has no conversation to resume; starting it fresh", file=sys.stderr)
        # A Claude that died badly leaves the pane reporting mouse movement, which types escape codes into the shell
        # and into whatever is run next. Clear the line and switch the reporting off first.
        self.herdr.run("pane", "send-keys", pane, "ctrl+c")
        self.herdr.run(
            "pane",
            "run",
            pane,
            "printf '\\033[?1000l\\033[?1002l\\033[?1003l\\033[?1006l\\033[?1015l\\033[?2004l'; clear",
        )
        nap(1)
        words = [self.scope, role] + ([stage] if stage else [])
        self.herdr.run(
            "pane",
            "run",
            pane,
            f"cd {shlex.quote(l['cwd'])} && bash {shlex.quote(str(HOME / 'plugin/bin/crew-role'))} " + " ".join(words),
        )
        if not self.give_name(pane, name, words):
            return False
        for _ in range(15):
            nap(2)
            r = self.herdr.run("pane", "read", pane, "--source", "visible", "--lines", "30")
            if r.returncode == 0 and "Yes, I trust this folder" in r.stdout:
                self.herdr.run("agent", "send-keys", pane, "down", "enter")
                nap(3)
                break
            if self.herdr.status(pane, fresh=True) == "idle":
                break
        if not (stage == "resume" and session):
            self.fresh.append(role)
        if self.kind == "main":
            keep_roles(
                self.fleet
            )  # its main level's roles declared to the host's Flume once its agent is up (teams.25)
        print(started_said(name, pane, stage))
        return True

    def clear(self, pane, name, role):
        """Whether a role's pane holds its shell alone (start_holds), said on standard error when not. One still
        starting, or that herdr can't tell of (read.1), is kept in `starting`."""
        for look in range(5):
            held, what = start_holds(self.herdr.process_info(pane), self.scope, role)
            if held in ("shell", "starting"):
                break
            if look < 4:
                nap(1)
        if held == "shell":
            return True
        if held == "other":
            print(f"{pane} runs {what}; crew does not start {name} over it", file=sys.stderr)
            return False
        self.starting.append(role)
        print(
            f"{name} is still starting in {pane}; crew types nothing there"
            if held
            else f"crew takes {name} as still starting in {pane} and types nothing there: {what}",
            file=sys.stderr,
        )
        return False

    def give_name(self, pane, name, words):
        """herdr drops an agent's name whenever its session changes: the agent is given it once it is up, looked for
        each second for a minute and for as long as naming_left gives more, its start, crew-role, still running in the
        pane (tab_holds, by the words its command ends with), as one waiting for Flume to answer does."""
        left, launching = NAMING, False
        while True:
            if self.herdr.run("agent", "rename", pane, name).returncode == 0:
                return True
            left -= 1
            if not left:
                was, launching = launching, tab_holds(self.herdr.process_info(pane), words)[0] == "running"
                left = naming_left(launching, was)
                if launching and not was:
                    print(
                        f"{name} is not up in {pane} after a minute: its start still runs there, as one waiting for "
                        "Flume to answer does, and crew names it once it is up",
                        file=sys.stderr,
                    )
                if not left:
                    break
            nap(1)
        print(f"{name} did not come up in {pane}; look at that pane.", file=sys.stderr)
        return False

    def start_standing(self):
        """Each standing role started that is not up, said when one is: the roles started. One still starting counts as
        up; one that can't start stops the command."""
        started = []
        for role in self.standing:
            if self.status(role):
                print(f"{self.agent_of(role)} is already up")
            else:
                if self.start(role):
                    started.append(role)
                elif role not in self.starting:
                    raise Stopped(1)
        return started

    def close_pane(self, role):
        pane = self.pane(role)
        if self.herdr.live(pane):
            self.herdr.run("pane", "close", pane)
        self.drop("panes", role)

    def teardown(self):
        """Every agent of its panes file ended, each pane closed and each workspace of its layout closed. An agent that
        could not be ended is said and left."""
        for role, *_ in self.lines("panes"):
            why = self.stop(role)
            if why:
                print(why, file=sys.stderr)
        for _, pane, *_ in self.lines("panes"):
            if self.herdr.live(pane):
                self.herdr.run("pane", "close", pane)
        for key, ws, *_ in self.lines("layout"):
            if key.startswith("ws:"):
                self.herdr.run("workspace", "close", ws)
        self.write("panes", [])
        self.write("layout", [])


def main_sessions(p):
    """A main level's sessions, the main level's own first, each with its standing roles in MAIN_STANDING's order. A
    role its drive's `runs` names on demand (on_demand) stands in none (design Decision 14), but the session it stood in
    is still one, so a standing agent of it left there is ended."""
    by = {}
    for role in MAIN_STANDING:
        by.setdefault(role_session(p, role), []).extend([] if on_demand(p, role) else [role])
    return [(s, tuple(by[s])) for s in sorted(by, key=lambda s: (s != p["session"], s))]


def main_state(label, p, session):
    """A main level's state folder in one of its sessions: <label>-main for the main level's own session, as it has
    always been, and <label>-main-<session> for a session its drive names for a role apart."""
    return (
        pathlib.Path.home()
        / ".local/state/crew"
        / (f"{label}-main" if session == p["session"] else f"{label}-main-{session}")
    )


def mains(fleet, label, force=False):
    """A drive's main level as the Agents of each of its sessions (record 0035): the main level's own first, then
    each session its drive names for a role apart, each with the roles standing there."""
    p = drive_of(fleet, label)
    return [
        Agents(fleet, "main", label, label, s, main_state(label, p, s), roles, p["checkout"], p["machine"], force=force)
        for s, roles in main_sessions(p)
    ]


def main_holding(fleet, label, role, force=False):
    """The Agents of the main level's session a role runs in: the reviewer's is its own session's, beside the planner
    unless named apart, which need hold no standing role."""
    p = drive_of(fleet, label)
    s = role_session(p, role)
    held = next((m for m in mains(fleet, label, force) if m.session == s), None)
    return held or Agents(
        fleet, "main", label, label, s, main_state(label, p, s), (), p["checkout"], p["machine"], force=force
    )


def standing(fleet, kind, label, force=False):
    """The drive's console on this host (console), as the Agents of its session here: its state folder, standing
    roles and the folder it runs in. A main level is mains."""
    host = this_host()
    state = pathlib.Path.home() / f".local/state/crew/{label}-{kind}"
    kind == "console" or fail(f"crew.standing: no kind {kind}")
    return Agents(
        fleet, "console", label, label, label, state, (), operator_session(fleet, label, host), host, host, force
    )


def release_cmd(argv):
    """crew _release: what this crew is, crew_read of its own root, as one line of JSON, and nothing else; its usage
    for -h or --help (code.11)."""
    import argparse

    ap = argparse.ArgumentParser(
        prog="crew _release",
        description=(
            "What this crew is, as one line of JSON: its root, commit and version, the commit null where a release names "
            'none, where they were read from, "checkout" from git, "release" from a build\'s plugin/release.json, or '
            "null, and why nothing was read where nothing was. It reads nothing else and starts nothing, so one crew reads "
            "another it cannot import by it."
        ),
    )
    answer_usage(ap, argv)
    ap.parse_args(argv)
    print(json.dumps(crew_read()))


def main(a):
    if a[:1] == ["_release"]:
        return release_cmd(a[1:])
    fleet = load()
    if a[:1] == ["labels"]:
        print("\n".join(fleet["drives"]))
    elif a[:1] == ["brief"] and len(a) >= 3:
        sys.stdout.write(brief(fleet, a[1], a[2], a[3] if len(a) > 3 else ""))
    elif a[:1] == ["launch"] and len(a) >= 3:
        print(launch_shell(fleet, a[1], a[2], a[3] if len(a) > 3 else None))
    elif a == ["tell", "--board"]:
        sys.exit(0 if board_tell(fleet, sys.stdin.read()) else 1)
    elif a[:1] == ["tell"] and len(a) in (3, 4) and a[3:] in ([], ["--taken"]):
        import record as rec  # record imports this module

        sys.exit(0 if tell(fleet, a[1], a[2], sender=rec.who(), taken=a[3:] == ["--taken"]) else 1)
    elif a[:1] == ["send"] and len(a) == 3:
        sys.exit(0 if send(fleet, a[1], a[2]) else 1)
    elif a[:1] == ["found"] and len(a) == 2:
        print(json.dumps(found_here(fleet, a[1])))
    elif a == ["run-name"]:
        print(run_exports(run_of(fleet, os.environ.get("FLUME_PLACE"))))
    elif a == ["_source"]:
        source_cmd(fleet)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Refusal as e:
        sys.exit(str(e))

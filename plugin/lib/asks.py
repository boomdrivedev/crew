#!/usr/bin/env python3
"""asks.py: what waits on a drive's main-level roles that run as their kinds (record 0047 move 6), decided from
plain facts (code.7).

A role its drive's `runs` names on demand runs as its kind, in the drive's own stream, named by its label: no agent of it stands, and each of its runs is a
place the host's runner launches while anything is pending for the role, one at a time. What is pending is each ask
of the role on the drive's branch, asks.rec's Ask records, and each place the runner's records show
waiting on the role, that no ended turn took. A turn, asks.rec's Turn records, is a run's taking of everything pending
at its start (crew role start), answered by its end (crew role end); a turn still open when the next run starts was a
lost run's, superseded by the new turn, which takes its asks again, and answers nothing. roles.rec holds the record
the runner launches each role's run from, written to match the teams file.

Every function here decides on what it is given, the files' text and the runner's records as plan.py read them: it
starts no process and reads nothing, and imports only the standard library, crew's fail where it refuses and crew's
on_demand for how a role runs (code.1, code.2). plan.py writes what these decide through land() (state.1)."""

import json
import re

FIELD = re.compile(r"^([A-Za-z][A-Za-z0-9_]*):\s?(.*)$")
# Fields a record may hold more than once, read as lists: each ask or waiting place a turn took.
LISTS = ("Took",)
# Why a place waits on its caller, as Flume's status names it (`waiting_on.why`, flume 0.3.6, read 2026-10-31 at
# boomdrivedev/flume 3a126d4, crates/flume-seams/src/held.rs `Waits`), that makes it wait on the role its launch names as
# its recipient (design Decision 5): a stage that stopped short asking or having found work, one whose agent was lost,
# and a place sent back as often as its kind allows. A submission held for a word is an `on_hold` wait naming no
# stage, and any wait Flume reads stalled, past its bound under no hold's words (`stalled`), is the role's too.
WAITS = ("answer", "lost", "past_bound")


def records(text):
    """recutils text as its records, each (its record set, {field: value}) in file order: a field of LISTS a list where
    it is there, a value continued on `+` lines joined by newlines; descriptors and comments left out."""
    out, kind, cur = [], None, []
    for line in (text or "").split("\n") + [""]:
        if line.strip():
            cur.append(line)
            continue
        if any(l.startswith("%rec:") for l in cur):
            kind = next(l[5:].split()[0] for l in cur if l.startswith("%rec:"))
        elif cur and any(FIELD.match(l) for l in cur if not l.startswith(("#", "%"))):
            f: dict = {}
            last = None
            for l in cur:
                if l.startswith(("#", "%")):
                    continue
                if l.startswith("+") and last:
                    more = l[2:] if l.startswith("+ ") else l[1:]
                    f[last] = f[last][:-1] + [f[last][-1] + "\n" + more] if last in LISTS else f[last] + "\n" + more
                    continue
                m = FIELD.match(l)
                if m:
                    last = m.group(1)
                    if last in LISTS:
                        f.setdefault(last, []).append(m.group(2))
                    else:
                        f.setdefault(last, m.group(2))
            out.append((kind, f))
        cur = []
    return out


def whole(v):
    return isinstance(v, str) and v.isdigit()


def parse(text):
    """asks.rec as (asks, turns), each a dict of its fields: an ask whose Id is no whole number or that names no role,
    and a turn whose number is no whole number or that names no role or run, left out, so a missing value never
    becomes a number or a name (read.2)."""
    asks, turns = [], []
    for kind, f in records(text):
        if kind == "Ask" and whole(f.get("Id")) and f.get("Role"):
            asks.append(f)
        elif kind == "Turn" and whole(f.get("Turn")) and f.get("Role") and f.get("Run"):
            turns.append(dict(f, Took=f.get("Took", [])))
    return asks, turns


def parse_roles(text):
    """roles.rec as its Role records, each a dict of its fields; one naming no role left out."""
    return [f for kind, f in records(text) if kind == "Role" and f.get("Role")]


def took_of(ask):
    """How a turn's Took names an ask it took."""
    return f"ask/{ask['Id']}"


def answered(turns, role):
    """What the role's ended turns took: each ask and waiting place they answered. A superseded turn answers nothing,
    and an open one nothing yet."""
    return {x for t in turns if t["Role"] == role and t.get("Ended") for x in t["Took"]}


def pending(asks, waits, turns, role):
    """What is pending for a role (role-runs "A role has at most one run, wanted while anything is pending"): each of its
    asks, oldest first, and each place that waits on it (waits_on), that no turn ended by crew role end took; as
    (asks, waits)."""
    done = answered(turns, role)
    return (
        sorted((a for a in asks if a["Role"] == role and took_of(a) not in done), key=lambda a: int(a["Id"])),
        [w for w in waits if w[0] not in done],
    )


def wanted(asks, waits, turns, role):
    """Whether the role is wanted: anything is pending for it, so the host's runner keeps a run of it."""
    mine, places = pending(asks, waits, turns, role)
    return bool(mine or places)


def took(asks, waits, ends=()):
    """A new turn's Took lines for what is pending: each ask, then each waiting place by its key, then each end Flume
    owes the role that it takes (taken_ends), by its took key."""
    return [took_of(a) for a in asks] + [w[0] for w in waits] + [e[0] for e in ends]


def deliveries(request):
    """A confirm request's delivery keys, each Delivery line of it: requests.rec's records as dicts give a field held more
    than once as a list; a value that is no string is none (read.2)."""
    d = request.get("Delivery")
    return [x for x in (d if isinstance(d, list) else [d]) if isinstance(x, str) and x]


def confirmed(requests, address):
    """The took keys of every end a confirm of the role at address already names (design Decision 5, role-runs "An end a
    confirm names is not taken again"): end/<Of>/<Delivery> for each Delivery of each such confirm, whatever the runner
    answered it, none, done or refused."""
    return {
        end_key(r.get("Of"), d)
        for r in requests
        if r.get("Act") == "confirm" and r.get("Recipient") == address
        for d in deliveries(r)
    }


def taken_ends(ends, requests, address):
    """The ends a run's start takes of those Flume owes the role at address (ends_owed): each no confirm of the address
    names (confirmed), so a turn's end asks for each once. A lost or superseded turn wrote no confirm, so its ends are
    taken again (role-runs "A lost run confirms nothing"). They make no role wanted (wanted)."""
    done = confirmed(requests, address)
    return [e for e in ends if e[0] not in done]


def open_turns(turns, run):
    """The run's turns neither ended nor superseded, oldest first."""
    return sorted(
        (t for t in turns if t["Run"] == run and not t.get("Ended") and not t.get("Superseded")),
        key=lambda t: int(t["Turn"]),
    )


def open_turn(turns, run):
    """The run's open turn, the one its end answers: the newest neither ended nor superseded; None when there is none."""
    left = open_turns(turns, run)
    return left[-1] if left else None


def superseded(turns, run):
    """The turns a new start of the run marks superseded: each still open, whose run was lost or retried before its end
    (role-runs "A start takes again what a lost run took")."""
    return open_turns(turns, run)


def keyed(asks, key, role=None):
    """The ask of the role already written with this key, or None: an ask with a key the file holds is written once
    (role-runs "An ask with a key is written once"). A key is the role's own, so one event asking two roles, a bolt's
    landing asking the planner and the design agent by landed/<bolt>, writes each its ask; with no role, an ask of any
    role holds the key. An ask with no key is never held."""
    return next((a for a in asks if key and a.get("Key") == key and role in (None, a["Role"])), None)


def next_id(asks):
    """The next ask's number: one past the highest on the branch, 1 for the first."""
    return 1 + max((int(a["Id"]) for a in asks), default=0)


def next_turn(turns):
    """The next turn's number: one past the highest on the branch, 1 for the first."""
    return 1 + max((int(t["Turn"]) for t in turns), default=0)


def definition_of(role):
    """The agent definition a role is started from, roles/<definition>.md, which the teams file's `roles` overrides by
    the same name: main-level ops is main-ops."""
    return "main-ops" if role == "ops" else role


def role_record(drive, role, meta):
    """The role record of a role its drive's `runs` names on demand (crew.on_demand; design Decision 6, role-runs "A
    role record names its run"), from the drive's entry in the teams file as crew reads it and the role's definition's
    frontmatter, meta: its address and run, the main level's host, the drive's first blueprints repo, crew's kinds and
    the role's, the place's name, the stream, the drive's own, named by its label (Decision 2 of
    a-roles-way-of-running-says-what-it-means), priority 0, its intent, and the definition's model and effort after
    the teams file's override (Decision 16). None for a role that stands."""
    from crew import on_demand

    if not on_demand(drive, role):
        return None
    label, o = drive["label"], (drive.get("roles") or {}).get(definition_of(role), {})
    return {
        "Role": role,
        "Address": f"{label}/{role}",
        "Run": f"{label}-{role}",
        "Host": drive["machine"],
        "Repository": drive["blueprints"][0],
        "Kinds": "crew",
        "Kind": f"crew-{role}",
        "Name": label,
        "Stream": label,
        "Priority": "0",
        "Intent": f"{label}-{role}",
        "Model": o.get("model", meta["model"]),
        "Effort": o.get("effort", meta["effort"]),
    }


def roles_due(records, drive, metas):
    """What the drive's roles.rec is due to match the teams file (role-runs "Role records follow the teams file"):
    (each role record to write, missing from records or differing from what is there, in the order the drive names
    its roles; each role whose record is to go, its drive no longer running it as its kind). records, the Role
    records on the branch (parse_roles); metas, {role: its definition's frontmatter} for each role the drive's `runs`
    names on demand (crew.on_demand)."""
    from crew import KIND_ROLES, on_demand

    want = {r: role_record(drive, r, metas[r]) for r in KIND_ROLES if on_demand(drive, r)}
    have = {x["Role"]: x for x in records}
    return [rec for r, rec in want.items() if have.get(r) != rec], [r for r in have if r not in want]


def status_of(status):
    """The place's own facts in Flume's status as the runner carried it, `flume status --json <place>`'s one line, its
    text or as parsed: the one place it holds; None when it holds no one place or is not JSON."""
    if isinstance(status, str):
        try:
            status = json.loads(status)
        except ValueError:
            return None
    if isinstance(status, dict) and isinstance(status.get("status"), dict):
        status = status["status"]
    if isinstance(status, dict) and "places" in status:
        ps = status["places"]
        status = ps[0] if isinstance(ps, list) and len(ps) == 1 else None
    return status if isinstance(status, dict) else None


def waiting(place):
    """How a place waits on its caller, read from its status by the facts of Flume 0.3.6 (read.2): (since when, its
    words) when it waits as WAITS says it waits on the role, else None. A field Flume left out is None, never text."""
    w = place.get("waiting_on")
    if not isinstance(w, dict):
        return None
    why, since, words = w.get("why"), w.get("since"), w.get("words")
    held = why == "on_hold" and w.get("stage") is None  # its submission held for a word
    if why in WAITS or held or place.get("stalled") is True:
        return (
            since if isinstance(since, int) and not isinstance(since, bool) else None,
            words if isinstance(words, str) and words else None,
        )
    return None


def landed(place):
    """The commit a place landed at, read from its phase as Flume 0.3.6 gives it, `{"over": {"over": {"landed":
    {"commit": ...}}}}`, or gone or tidied after it; "" when it landed and its commit can't be read; None when it has not
    landed."""
    phase = place.get("phase")
    if not isinstance(phase, dict) or len(phase) != 1:
        return None
    body = next(iter(phase.values()))
    over = body.get("over") if isinstance(body, dict) else None
    if not isinstance(over, dict) or not isinstance(over.get("landed"), dict):
        return None
    commit = over["landed"].get("commit")
    return commit if isinstance(commit, str) else ""


def waits_on(address, requests, places):
    """The places that wait on the role at address, <label>/<role> (design Decision 5, role-runs "A place that waits on
    a role is pending for the role"), each a plain tuple (key, request, work, place, words), oldest request first: a
    place whose launch request names address as its Recipient, waiting on its caller as waiting() reads it, keyed
    place/<request>@<since when it waits>, or place/<request> where Flume gives no since; and a place crew role land
    launched for the role, its Work role/<role>/<name>, once it has landed, keyed landed/<request>. requests, the
    Request records of requests.rec; places, each host's places.rec records as the runner wrote them, Request, Place
    and Status. A place delivered and going on through its kind waits on nobody, and one whose status can't be read is
    no wait."""
    launches = {
        r["Request"]: r
        for r in requests
        if r.get("Act") == "launch" and r.get("Recipient") == address and whole(r.get("Request"))
    }
    out = []
    for p in places:
        r = launches.get(p.get("Request"))
        st = status_of(p.get("Status")) if r is not None else None
        if r is None or st is None:
            continue
        n, work = r["Request"], r.get("Work")
        where = p.get("Place") or (st.get("place") if isinstance(st.get("place"), str) else None)
        w = waiting(st)
        if w is not None:
            since, words = w
            out.append((f"place/{n}@{since}" if since is not None else f"place/{n}", n, work, where, words))
        elif (work or "").startswith("role/"):
            commit = landed(st)
            if commit is not None:
                out.append((f"landed/{n}", n, work, where, f"landed at {commit[:7]}" if commit else "landed"))
    return sorted(out, key=lambda w: int(w[1]))


def owed_to(place, address):
    """Each end of a place that Flume owes the role at address, <label>/<role>, read from the place's status as status_of
    gives it by the facts of flume record 0061 (boomdrivedev/flume 3573e0f0, `EndStatus`; design Decision 1): (its end key,
    its delivery's key, whether its delivery has expired for the address), in the status's order, for each end whose
    `owed` names the address. Every field is guarded (read.2): an end with no string key or delivery, or whose owed is
    no list of entries each naming its recipient, gives nothing, and expired is true only where Flume gives true; so a
    status from a Flume before record 0061, whose ends give neither, gives none."""
    ends = place.get("ends") if isinstance(place, dict) else None
    out = []
    for e in ends if isinstance(ends, list) else []:
        if not isinstance(e, dict):
            continue
        key, delivery, owed = e.get("key"), e.get("delivery"), e.get("owed")
        if not (
            isinstance(key, str)
            and key
            and isinstance(delivery, str)
            and delivery
            and isinstance(owed, list)
            and all(isinstance(o, dict) and isinstance(o.get("recipient"), str) for o in owed)
        ):
            continue
        mine = next((o for o in owed if o["recipient"] == address), None)
        if mine is not None:
            out.append((key, delivery, mine.get("expired") is True))
    return out


def end_key(request, delivery):
    """How a turn's Took names an end it took (design Decision 6): end/<request>/<delivery key>, the launch whose place's
    end it is and Flume's key, which holds slashes of its own."""
    return f"end/{request}/{delivery}"


def ends_owed(address, requests, places):
    """Every end Flume owes the role at address of a place crew launched (design Decision 1, role-runs "A run's start
    takes every end Flume holds for its role"), each a plain tuple (took key, request, work, place, end key, delivery
    key, expired), by request, oldest first, then in its status's order: the took key end_key's, by which a turn
    records it and its confirm names it. requests, the Request records of requests.rec; places, each host's places.rec
    records as waits_on takes them, Request, Place and Status. Whatever the launch's Recipient: Flume's `owed` is the
    one truth of whom an end is owed to (roles.5). A place whose request is no launch, or whose status can't be read,
    gives nothing."""
    launches = {r["Request"]: r for r in requests if r.get("Act") == "launch" and whole(r.get("Request"))}
    out = []
    for p in places:
        r = launches.get(p.get("Request"))
        st = status_of(p.get("Status")) if r is not None else None
        if r is None or st is None:
            continue
        n, work = r["Request"], r.get("Work")
        where = p.get("Place") or (st.get("place") if isinstance(st.get("place"), str) else None)
        out += [(end_key(n, d), n, work, where, k, d, x) for k, d, x in owed_to(st, address)]
    return sorted(out, key=lambda e: int(e[1]))


def turn_confirms(took, requests):
    """The confirms a turn's end asks of the runners (design Decisions 4 and 6, role-runs "A run's end asks the runners to
    confirm each end its turn took"): from the turn's Took, its end/<request>/<delivery key> lines grouped by request,
    [(request, its launch's work, [delivery key, ...])], oldest request first, each request's keys in the order taken;
    none for a turn that took no end. A key splits at its first two slashes, since Flume's holds slashes of its own.
    requests, the Request records of requests.rec as dicts. A line that does not split so, or whose request is no
    launch, is refused naming it (read.1): nothing in crew writes one."""
    launches = {r["Request"]: r for r in requests if r.get("Act") == "launch" and whole(r.get("Request"))}
    by = {}
    for t in took:
        if not t.startswith("end/"):
            continue
        parts = t.split("/", 2)
        n, key = (parts[1], parts[2]) if len(parts) == 3 else (None, None)
        if not (whole(n) and key):
            from crew import fail

            fail(
                f"the turn took {t}, which is no end/<request>/<delivery key>: crew can't tell which launch's end it is, and asks no confirm"
            )
        if n not in launches:
            from crew import fail

            fail(
                f"the turn took {t}, whose request {n} is no launch in requests.rec: crew can't tell whose place's end it is, and asks no confirm"
            )
        by.setdefault(n, []).append(key)
    return [(n, launches[n].get("Work"), keys) for n, keys in sorted(by.items(), key=lambda x: int(x[0]))]


def indented(words):
    """Words a run reads under the line that names them, each of their lines indented two spaces; nothing for none."""
    return [f"  {l}" for l in (words or "").split("\n")] if words else []


def ask_said(ask):
    """An ask as a run's start prints it (role-runs "A run's start prints its brief's path, then what it took in order"): its number, what
    it is, who asked and the record it names, then its words."""
    return [
        f"ask {ask['Id']}: {ask.get('What')} from {ask.get('From')}"
        + (f" on {ask['Names']}" if ask.get("Names") else "")
    ] + indented(ask.get("Words"))


def wait_said(wait):
    """A place that waits on the role as a run's start prints it (waits_on's tuple): the work it serves, its place and
    the request that launched it, then its words; a role's own landed work says so."""
    key, n, work, place, words = wait
    how = "landed" if key.startswith("landed/") else "waits on you"
    return [
        f"{work or f'request {n}'} {how}: the place {place or 'Flume has not named'}, launched by request {n} ({key})"
    ] + indented(words)


def ends_said(ends):
    """The ends a run's start took that Flume holds for its role (taken_ends), as the start prints them (design Decision
    7, role-runs "A run's start prints a line for each launch whose ends it took"): under a line saying Flume holds them for the role and
    they are confirmed when the turn ends, one line for each launch, its work, its place and its request, then each end's
    key in the order taken, an expired one marked so; nothing for none."""
    by = {}
    for _, n, work, place, key, _, expired in ends:
        by.setdefault(n, (work, place, []))[2].append(key + (" (expired)" if expired else ""))
    if not by:
        return []
    return ["Flume holds these ends for you, each confirmed to it as you when your turn ends (crew role end):"] + [
        f"{work or f'request {n}'} (the place {place or 'Flume has not named'}, request {n}): {', '.join(keys)}"
        for n, (work, place, keys) in by.items()
    ]


def is_end(took):
    """Whether a turn's Took line is an end Flume held for the role (end_key), not an ask or a waiting place."""
    return took.startswith("end/")


def listed(items):
    """Words in a list: a, a and b, a, b and c."""
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def took_said(took, held):
    """What a turn took, as its report names it (design Decision 7): an ask by its number, what it is and who asked, a
    waiting place by its key, one line each; then one line counting the ends it took that Flume held for the role, by
    the requests that launched their places, their confirmation asked of the runners (role-runs "A turn's report counts
    its ends")."""
    by = {took_of(a): a for a in held}
    out = []
    for t in took:
        if is_end(t):
            continue
        a = by.get(t)
        out.append(
            f"- {t}: {a.get('What')} from {a.get('From')}" + (f" on {a['Names']}" if a.get("Names") else "")
            if a
            else f"- {t}"
        )
    ends = [t for t in took if is_end(t)]
    if ends:
        ns = sorted({t.split("/", 2)[1] for t in ends}, key=lambda n: int(n) if n.isdigit() else 0)
        out.append(
            f"- {len(ends)} {'end' if len(ends) == 1 else 'ends'} of {'request' if len(ns) == 1 else 'requests'} {listed(ns)}, "
            "their confirmation asked of the runners"
        )
    return out


def run_view(asks, turns, role):
    """What a role's run's view shows of it (crew-board "A role that runs as its kind has its view"): the role's newest
    turn not superseded, {turn, ended, took, ends}, None while it has none, each ask and waiting place it took as {took,
    what, from, names}, an ask's fields from asks.rec and a waiting place's key alone, and how many ends Flume held for
    the role it took, counted and never listed (design Decision 7); and each ask of the role that waits for its next
    run, oldest first: pending (no ended turn took it) and not taken by that turn while it is open. A waiting place is
    not an ask, and is not counted."""
    mine = [t for t in turns if t["Role"] == role and not t.get("Superseded")]
    t = max(mine, key=lambda t: int(t["Turn"]), default=None)
    by = {took_of(a): a for a in asks}
    taken = set(t["Took"]) if t and not t.get("Ended") else set()
    turn = (
        None
        if t is None
        else {
            "turn": t["Turn"],
            "ended": bool(t.get("Ended")),
            "took": [
                {
                    "took": x,
                    "what": (by.get(x) or {}).get("What"),
                    "from": (by.get(x) or {}).get("From"),
                    "names": (by.get(x) or {}).get("Names"),
                }
                for x in t["Took"]
                if not is_end(x)
            ],
            "ends": sum(1 for x in t["Took"] if is_end(x)),
        }
    )
    return turn, [a for a in pending(asks, [], turns, role)[0] if took_of(a) not in taken]


def report(turn, held, said, ended):
    """The report a run's end writes at its stage's deliverable (role-runs "A run's end answers what it took"): the turn,
    when it began and ended, what it took and what the run said it did."""
    return "\n".join(
        [
            f"# Turn {turn['Turn']} of {turn['Run']}",
            "",
            f"Began {turn['Began']}, ended {ended}, in {turn['Place']} on {turn['Host']}.",
            "",
            "## What it took",
            "",
        ]
        + (took_said(turn["Took"], held) or ["- nothing"])
        + ["", "## What was done", "", said.strip() or "(nothing said)", ""]
    )


def no_turn_report(run, said, ended):
    """The report of a run that found nothing pending, so took no turn: it says so, and what the run said."""
    return "\n".join(
        [
            f"# No turn of {run}",
            "",
            f"Ended {ended}: nothing waited for {run} at its start, so it took no turn "
            "and nothing is recorded on the branch.",
            "",
            "## What was done",
            "",
            said.strip() or "(nothing said)",
            "",
        ]
    )

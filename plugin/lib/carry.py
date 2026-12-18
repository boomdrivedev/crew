"""carry.py: the decisions of crew's carry of a drive's requests into Flume (request-carry; design Decisions 1 to 8 of
crew-drops-the-runner). A pass, `crew _carry <label>` on the drive's machine (plan.carry), answers each request of
requests.rec with the command Boomdrive's runner ran for it at v0.64.1, reads Flume's status of each place that is not
over, and writes <label>/runner/<host> in crew's formats (runner.FILES), the branch every reader reads as before.

Each function here decides on what it is given: the requests, the branch's files' text, Flume's and sluice's answers
and the teams file's facts. None starts a process or reads a file (code.7); plan.py reads the facts, runs the commands
these give, and writes what they decide through land() (state.1). This module imports nothing outside the standard
library and crew's own modules (code.1)."""

import json
import re

import asks
import runner

# The name crew's carry gives itself as a recipient of each place it launches, beside the launch's own, so Flume keeps
# each end of the place until crew confirms it (Decision 6); and the name Boomdrive's runner gave itself, whose ends of
# the places it launched crew confirms in its stead.
CREW = "crew"
RUNNER = "boomdrive"
OWNERS = (CREW, RUNNER)
# What stands in a launch's command line for its brief's file, which the act writes, names there and removes once
# Flume answers (Decision 4).
BRIEF = "<brief-file>"
# The phases after which a place's status no longer changes but by Flume's tidy: a pass reads it no more (Decision 6).
OVER = ("over", "gone", "tidied")
# A tidied place's record, as Flume names it: <location>@<when>.
TIDIED = re.compile(r"^(.*)@([0-9]+)$")


# ---------------------------------------------------------------------------------------------- records


def records(text):
    """recutils text as its records, each (its record set, [(field, value)]) in file order: a value continued on `+`
    lines joined by newlines; descriptors and comments left out; none for no text."""
    out, kind, cur = [], None, []
    for line in (text or "").split("\n") + [""]:
        if line.strip():
            cur.append(line)
            continue
        if not cur:
            continue
        if any(l.startswith("%rec:") for l in cur):
            kind = next(l[5:].split()[0] for l in cur if l.startswith("%rec:"))
        else:
            fields = []
            for l in cur:
                if l.startswith(("#", "%")):
                    continue
                if l.startswith("+") and fields:
                    more = l[2:] if l.startswith("+ ") else l[1:]
                    fields[-1] = (fields[-1][0], fields[-1][1] + "\n" + more)
                    continue
                name, _, value = l.partition(":")
                fields.append((name, value[1:] if value.startswith(" ") else value))
            if fields:
                out.append((kind, fields))
        cur = []
    return out


def field(fields, name):
    """A record's first value of a field, None where it holds none."""
    return next((v for n, v in fields if n == name), None)


def rec_text(fields):
    """A record's text as crew writes one (plan.Rec.lines): each field on its line, a value's later lines after `+`."""
    out = []
    for n, v in fields:
        first, *rest = str(v).split("\n")
        out.append(f"{n}: {first}" if first else f"{n}:")
        out += [f"+ {l}" if l else "+" for l in rest]
    return "\n".join(out) + "\n"


def under(descriptor, recs):
    """The records as recutils text under descriptor, as Boomdrive's runner wrote each of its files (write.rs `under`):
    the descriptor alone for none, else the descriptor, then each record after a blank line."""
    return descriptor if not recs else descriptor + "\n" + "\n".join(rec_text(r) for r in recs)


def keyed(text, kind, key, whole=True):
    """The records of one set in a file's text, by their key, a whole number where whole: {key: fields}, in file order;
    a record whose key is no such value left out."""
    out = {}
    for k, fields in records(text):
        if k != kind:
            continue
        v = field(fields, key)
        if whole:
            v = runner.number(v)
        if v is not None:
            out[v] = fields
    return out


# -------------------------------------------------------------------------------------------- requests


def get(r, f):
    """A request's field, from a plan.Rec or a dict."""
    return r.get(f)


def every(r, f):
    """Every value of a request's field, from a plan.Rec, or a dict holding a value or a list of them."""
    if hasattr(r, "all"):
        return r.all(f)
    v = r.get(f)
    return [] if v is None else list(v) if isinstance(v, (list, tuple)) else [v]


def yes(v):
    """A request's field read as crew writes a bool (Boomdrive's read.rs yes_or_no): yes, true or 1."""
    return v in ("yes", "true", "1")


def mark(label, n):
    """The mark crew's carry gives the place of request n of a drive: crew:<label>/<n> (Decision 4)."""
    return f"{CREW}:{label}/{n}"


def marks(label, n):
    """The marks a place of request n of a drive may carry: crew's, and Boomdrive's runner's before it."""
    return (mark(label, n), f"{RUNNER}:{label}/{n}")


def recipients(given):
    """A launch's recipients: each it names, in order, then crew's own (Decision 4), named once."""
    given = list(given)
    return given + ([CREW] if CREW not in given else [])


def folder(repo, kept):
    """The folder this host keeps a request's Repo in (Decision 4; Boomdrive's read.rs `kept`), from kept, {forge address:
    folder} as crew's teams file keeps each on the host: (folder, None) for an address, matched without case as GitHub
    matches it, or a name alone exactly one kept address has; else (None, why), naming the repository where none keeps
    it, and both addresses where a name alone names two."""
    if not repo:
        return None, "it names no Repo"
    if "/" in repo:
        hit = next((a for a in kept if a.lower() == repo.lower()), None)
        if hit is not None:
            return kept[hit], None
    else:
        named = sorted(a for a in kept if a.rsplit("/", 1)[-1].lower() == repo.lower())
        if len(named) == 1:
            return kept[named[0]], None
        if named:
            return None, (
                f"{repo} is the name of {' and '.join(named)}, which this host each keeps, so crew can't tell which is meant"
            )
    return None, f"this host keeps no {repo}: crew's teams file names no folder of it here, and crew clones nothing"


def place_name(request):
    """The name Flume gives a launch's place in its folder, <kind>--<name>, its kind without its source or version."""
    kind = (get(request, "Kind") or "").split("/")[-1].split("@")[0]
    return f"{kind}--{get(request, 'Name')}"


def newest_priority(request, requests):
    """The priority a launch is launched with: the Priority of the newest priority request that names it, since each
    sets the launch's priority whole, else its own (Boomdrive's carry.rs `priority`)."""
    n, last = get(request, "Request"), None
    for r in requests:
        if get(r, "Act") == "priority" and get(r, "Of") == n:
            last = get(r, "Priority")
    return last if last is not None else get(request, "Priority")


def argv(request, label, kept=None, launch=None, place=None, drive=None, priority=None, force=False, name=None):
    """A request's command (Decision 4, and the table of the design's Context), {argv, cwd, brief}, or why none runs:
    (command, None) or (None, why). A launch is Flume's launch in the folder crew keeps its Repo in (folder), naming the
    drive where one is given (drive_of), its priority (newest_priority, given as priority), its recipients and crew's,
    its brief by BRIEF and its mark; an act on a launch is Flume's command of that act on place, the place its launch
    was answered with, a land being a retry of the submission and a drop forced where force; a confirm names the
    recipient and each Delivery and no place; a preview is sluice's in its Repo's kept folder, a bring-up by its branch
    and revision, a done by name, the preview's name sluice gave the bring-up it puts away. `--json` comes before the
    subcommand, as every call of Boomdrive's runner put it."""
    act, n = get(request, "Act"), get(request, "Request")
    if act == "launch":
        at, why = folder(get(request, "Repo"), kept or {})
        if why:
            return None, why
        out = [
            "flume",
            "--json",
            "launch",
            "--repository",
            at,
            "--kind",
            get(request, "Kind"),
            "--name",
            get(request, "Name"),
        ]
        if drive:
            out += ["--drive", drive]
        for flag, f in (("--base", "Base"), ("--stream", "Stream")):
            if get(request, f):
                out += [flag, get(request, f)]
        p = priority if priority is not None else get(request, "Priority")
        if p is not None:
            out += ["--priority", str(p)]
        if get(request, "Intent"):
            out += ["--intent", get(request, "Intent")]
        for r in recipients(every(request, "Recipient")):
            out += ["--recipient", r]
        if "submission" in every(request, "Hold"):
            out.append("--hold-submission")
        brief = get(request, "Brief")
        if brief is not None:
            out += ["--brief-file", BRIEF]
        out += ["--mark", mark(label, n)]
        return {"argv": out, "cwd": None, "brief": brief}, None
    if act == "preview":
        at, why = folder(get(request, "Repo"), kept or {})
        if why:
            return None, why
        if yes(get(request, "Done")):
            if not name:
                return None, "no preview of it was brought up, so there is none to put away"
            return {"argv": ["sluice", "release", name, "--json"], "cwd": at, "brief": None}, None
        return {
            "argv": ["sluice", "preview", get(request, "Branch"), get(request, "Revision"), "--json"],
            "cwd": at,
            "brief": None,
        }, None
    if act == "confirm":
        return {
            "argv": [
                "flume",
                "--json",
                "confirm",
                f"--recipient={get(request, 'Recipient')}",
                "--",
                *every(request, "Delivery"),
            ],
            "cwd": None,
            "brief": None,
        }, None
    if place is None:
        return None, f"launch {get(request, 'Of')} has no place: it {unplaced_said(launch)}"
    base = ["flume", "--json"]
    if act == "retry":
        out = base + ["retry", place]
        if get(request, "Stage"):
            out += ["--stage", get(request, "Stage")]
        if get(request, "Words") is not None:
            out += ["--words", get(request, "Words")]
        if yes(get(request, "Submission")):
            out.append("--submission")
    elif act == "land":
        out = base + ["retry", place, "--submission"]
    elif act == "drop":
        out = base + ["drop", place] + (["--force"] if force else [])
    elif act == "priority":
        out = base + ["priority", place, str(get(request, "Priority"))]
    elif act == "hold":
        out = base + ["hold", place, "--waiting", f"--for={get(request, 'Bound')}s", "--", get(request, "Words")]
    elif act == "message":
        out = base + ["message", place, get(request, "Words")]
    else:
        return None, f"its Act {act}, which crew's carry does not read"
    return {"argv": out, "cwd": None, "brief": None}, None


def unplaced_said(answer):
    """Where a launch with no place stands, in a refusal of an act on it: unanswered, held, refused or done."""
    if answer is None:
        return "has no answer yet"
    outcome, words = get(answer, "Outcome"), get(answer, "Words")
    return f"is {outcome}" + (f": {words}" if words else "")


def loads(text):
    """JSON text as its value, None where it is none."""
    try:
        return json.loads(text) if text and text.strip() else None
    except ValueError:
        return None


def refusal(stdout):
    """The words of a refusal a tool printed: Flume's `refused.refusal.reason`, or sluice's `error.message`; None for
    neither."""
    doc = loads(stdout)
    for path in (("refused", "refusal", "reason"), ("error", "message")):
        v = runner.at(doc, *path)
        if isinstance(v, str) and v:
            return v
    return None


def not_quiet(reason):
    """Whether Flume refused a drop as its place's agent not quiet, which only a forced drop ends (Boomdrive's flume.rs
    `not_quiet`): its words say so."""
    return "not quiet" in (reason or "")


def answer(act, exit, stdout, stderr):
    """A request's answer from its command's exit (Decision 4; request-carry "Flume's exit decides the answer"):
    ("launched", place, None), the place Flume's answer names at `launched.place.place`, for a launch that exited 0;
    ("done", None, None) for any other act that did; ("refused", None, reason) for an exit of 1, its reason the
    refusal's as printed, else the tool's standard error; None for any other exit, or none at all (exit None), and for
    a drop refused as its agent not quiet, which the next pass asks again forced."""
    if exit == 0:
        if act == "launch":
            place = runner.at(loads(stdout), "launched", "place", "place")
            return ("launched", place if isinstance(place, str) else None, None)
        return ("done", None, None)
    if exit == 1:
        reason = refusal(stdout) or (stderr or "").strip() or "it refused, saying nothing"
        if act == "drop" and not_quiet(reason):
            return None
        return ("refused", None, reason)
    return None


def unanswered_said(argv_, exit, stderr):
    """Why a command gave no answer, in one line: it could not run, or it exited other than 0 or 1."""
    tool = argv_[0] if argv_ else "the tool"
    said = " ".join((stderr or "").split())
    if exit is None:
        return f"{tool} could not be run" + (f": {said}" if said else "")
    return f"{tool} exited {exit}" + (f": {said}" if said else "")


# -------------------------------------------------------------------------------------------- where a launch stands


def entries(status):
    """The places of a Flume status, as `flume --json status` gives them under `status.places`; none for no list."""
    ps = runner.at(status, "status", "places")
    return [p for p in ps if isinstance(p, dict)] if isinstance(ps, list) else []


def location(entry):
    """A place's location as Flume names it, its tidied record's <location>@<when> read as the location it stood at."""
    p = entry.get("place")
    if not isinstance(p, str):
        return None
    m = TIDIED.match(p)
    return m.group(1) if m and isinstance(entry.get("phase"), dict) and "tidied" in entry["phase"] else p


def phase(status, place):
    """A place's phase in its status (runner.flume_facts): live, making, over, gone or tidied; None where crew can't
    read one."""
    f = runner.flume_facts(status, place) if status is not None and place else None
    return f["phase"] if f else None


def is_over(status, place):
    """Whether a place's last status reads it over (OVER), so a pass reads it no more."""
    return phase(status, place) in OVER


def landed(status, place):
    """Whether a place's status reads it landed."""
    f = runner.flume_facts(status, place) if status is not None and place else None
    return bool(f) and f["over"] == "landed"


def standing(answer_, status):
    """Where a launch stands, in Boomdrive's runner's words (carry.rs `Standing`): from its answer and its place's last
    status."""
    if answer_ is None or get(answer_, "Outcome") == "held":
        return "not yet launched"
    outcome, words, place = get(answer_, "Outcome"), get(answer_, "Words"), get(answer_, "Place")
    if outcome == "refused":
        return f"refused: {words}" if words else "refused"
    if outcome == "done":
        return "dropped, so its place will never land"
    if landed(status, place):
        return "landed"
    return f"launched at {place}, not landed" if place else "launched, not landed"


def held(request, answers, statuses, label):
    """The words a launch is answered held with while a launch its After names has not landed (Decision 4; request-
    carry "A launch waits on the launches it names to land first"): `waits on <label>/<n> (where it stands), ...`; None
    where every one has landed. answers, {request's number: its answer}; statuses, {request's number: its place's last
    status, parsed}."""
    waiting = []
    for a in every(request, "After"):
        n = runner.number(a)
        s = standing(answers.get(n), statuses.get(n))
        if s != "landed":
            waiting.append(f"{label}/{a} ({s})")
    return f"waits on {', '.join(waiting)}" if waiting else None


def marked(status, label, n):
    """A launch's place as Flume's status of the place of its kind and name in its folder shows it (Decision 4):
    (location, None) where its mark is crew's for request n, or Boomdrive's runner's; (None, why) where a place stands
    there under another mark, which crew does not take (read.4); (None, None) where Flume holds no such place."""
    found = entries(status)
    own = marks(label, n)
    for e in found:
        if e.get("mark") in own:
            return location(e), None
    if not found:
        return None, None
    e = found[0]
    by = f"the mark {e['mark']}" if isinstance(e.get("mark"), str) else "no mark"
    return None, (
        f"Flume holds {location(e) or 'a place'} under {by}, not {own[0]}: crew takes no place it did not launch for "
        f"request {n}"
    )


# -------------------------------------------------------------------------------------------- the drive a launch goes to


def drive_of(teams_drive, files):
    """The cloud drive a launch of a drive goes to (Decision 5; Boom a-launch-goes-to-the-cloud-drive-its-repositorys-
    drive-names@0d79d007b3e0), from the drive as crew's teams file holds it and the host's host.toml files as
    crew.host_tomls answers them, [(path, data or None, why or None)]: its `cloud_id` where a file names it among its
    `drives`; else the drive those files name that registers the most of the drive's repositories, each file's
    `registered_repositories` read as crew.registered reads it; None where two tie or none registers one. A file that
    does not read names nothing."""
    named = {}
    for _, data, why in files:
        if why is not None or not isinstance(data, dict) or not isinstance(data.get("drives"), list):
            continue
        table = data.get("registered_repositories")
        table = table if isinstance(table, dict) else {}
        for d in data["drives"]:
            i = d.get("id") if isinstance(d, dict) else None
            if not isinstance(i, str) or not i:
                continue
            regs = named.setdefault(i, set())
            v = table.get(i)
            if isinstance(v, list):
                regs |= {x.lower() for x in v if isinstance(x, str)}
    cid = teams_drive.get("cloud_id")
    if cid and cid in named:
        return cid
    repos = {r.lower() for r in teams_drive.get("repos") or []}
    counts = {i: len(regs & repos) for i, regs in named.items()}
    best = max(counts.values(), default=0)
    top = sorted(i for i, c in counts.items() if c == best)
    return top[0] if best and len(top) == 1 else None


# -------------------------------------------------------------------------------------------- the report


def status_line(text):
    """A status as places.rec holds it, on one line: Flume's text as given, made compact only where it spans lines."""
    text = (text or "").strip()
    if "\n" not in text:
        return text
    doc = loads(text)
    return json.dumps(doc, separators=(",", ":")) if doc is not None else " ".join(text.split())


def same_places(a, b):
    """Whether two statuses' texts give the same places, read as JSON (Boomdrive's carry.rs `same_places`), so a status
    whose members Flume printed in another order is the same status still."""
    da, db = loads(a), loads(b)
    return da is not None and db is not None and entries(da) == entries(db)


def plans(work, units, bolts):
    """Whether the work a request serves is still in crew's plan (runner.plans)."""
    return runner.plans(work, units, bolts)


def let_go(answers, places, previews, requests, units, bolts):
    """What a report lets go (Boomdrive's write.rs `let_go` at v0.64.1): (requests whose answer goes, whose place goes,
    whose preview goes), each a set of numbers. A launch goes, with its place, where a drop names it and it was never
    launched, or where it is over, not launched or its place's last status over, and its work has left the plan; an act
    goes where its launch has gone, or was never answered here, and its work has left the plan. A preview's done goes,
    with each bring-up before it of the same Host, Repo and Revision; a bring-up goes once its work has left the plan
    and it is not up, refused or no longer listed."""
    by = {runner.number(get(r, "Request")): r for r in requests}
    dropped = {runner.number(get(r, "Of")) for r in requests if get(r, "Act") == "drop"}
    launches = set()
    for n, a in answers.items():
        r = by.get(n)
        if r is None or get(r, "Act") != "launch":
            continue
        outcome = field(a, "Outcome")
        p = places.get(n)
        over = outcome != "launched" or (p is not None and is_over(loads(field(p, "Status")), field(p, "Place")))
        if (n in dropped and outcome != "launched") or (over and not plans(get(r, "Work"), units, bolts)):
            launches.add(n)
    acts = set()
    for n in answers:
        r = by.get(n)
        if r is None or get(r, "Act") in ("launch", "preview"):
            continue
        of = runner.number(get(r, "Of"))
        if (of in launches or of not in answers) and not plans(get(r, "Work"), units, bolts):
            acts.add(n)
    gone_previews = set()
    key = lambda r: (get(r, "Host"), get(r, "Repo"), get(r, "Revision"))  # noqa: E731
    for n, p in previews.items():
        r = by.get(n)
        if r is None or not yes(get(r, "Done")):
            continue
        gone_previews.add(n)
        gone_previews |= {m for m in previews if m < n and by.get(m) is not None and key(by[m]) == key(r)}
    for n, p in previews.items():
        r = by.get(n)
        if r is None or n in gone_previews:
            continue
        up = field(p, "Outcome") in ("done", "held") and field(p, "Listed") != "no"
        if not up and not plans(get(r, "Work"), units, bolts):
            gone_previews.add(n)
    return launches | acts, launches, gone_previews


def runner_text(host, version, since):
    """runner.rec: the host, crew's version and when crew's first pass on the host wrote it."""
    return under(runner.RUNNER, [[("Host", host), ("Version", version), ("Since", since)]])


def report(old, carried, label, host, version, now, repositories, target, requests, units, bolts):
    """The new text of each file of <label>/runner/<host> a pass changed (Decisions 1 and 6; Boomdrive's write.rs
    `texts` at v0.64.1), each under runner.py's descriptor byte for byte; None where none changed. old, {file: its text
    at the branch's tip, None for one it lacks}; carried, what the pass carried, {"answers": {n: fields}, "places": {n:
    fields}, "runs": {address: fields}, "previews": {n: fields}}, each over the tip's records of the same key. runner.rec
    names the host and crew's version, its Since kept from a runner.rec crew wrote (its Version crew's) and else now;
    answers.rec and places.rec, each place by request then each role's run, with what the report lets go (let_go) left
    out, a place no read this pass reached keeping its last status; repositories.rec, each repository of the drive the
    host keeps, (address, folder), in order; drive.rec, the drive and its target, `local` where it is none, at every
    write, as Boomdrive's runner wrote it; previews.rec where it holds a preview or the tip holds the file. Any other
    file of no record is not written where the tip lacks it, so a first pass with nothing to carry writes runner.rec
    and drive.rec alone."""
    answers = {**keyed(old.get("answers.rec"), "Answer", "Request"), **carried.get("answers", {})}
    places = {**keyed(old.get("places.rec"), "Place", "Request"), **carried.get("places", {})}
    runs = {**keyed(old.get("places.rec"), "Run", "Address", whole=False), **carried.get("runs", {})}
    previews = {**keyed(old.get("previews.rec"), "Preview", "Request"), **carried.get("previews", {})}
    gone_answers, gone_places, gone_previews = let_go(answers, places, previews, requests, units, bolts)
    was = records(old.get("runner.rec"))
    since = next(
        (
            field(f, "Since")
            for k, f in was
            if k == "Runner" and field(f, "Host") == host and (field(f, "Version") or "").startswith(f"{CREW} ")
        ),
        None,
    )
    texts = {"runner.rec": runner_text(host, version, since or now)}
    kept_answers = [answers[n] for n in sorted(answers) if n not in gone_answers]
    kept_places = [places[n] for n in sorted(places) if n not in gone_places]
    kept_runs = [runs[a] for a in sorted(runs)]
    if kept_answers or old.get("answers.rec") is not None:
        texts["answers.rec"] = under(runner.ANSWERS, kept_answers)
    if kept_places or kept_runs or old.get("places.rec") is not None:
        texts["places.rec"] = under(runner.PLACES, kept_places) + "\n" + under(runner.RUNS, kept_runs)
    if repositories or old.get("repositories.rec") is not None:
        texts["repositories.rec"] = under(
            runner.REPOSITORIES, [[("Repository", a), ("Folder", f)] for a, f in repositories]
        )
    texts["drive.rec"] = under(runner.DRIVE, [[("Drive", label), ("Target", target or "local")]])
    kept_previews = [previews[n] for n in sorted(previews) if n not in gone_previews]
    if kept_previews or old.get("previews.rec") is not None:
        texts["previews.rec"] = under(runner.PREVIEWS, kept_previews)
    changed = {p: t for p, t in texts.items() if old.get(p) != t}
    return changed or None


def what(old, new):
    """What a pass's commit changed, as its subject names it (Boomdrive's write.rs `what`): runner, then answers,
    places, runs, repositories, drive and previews, each naming the records added, changed or removed; files where only
    a file's text moved. new, {file: text} of the files it writes."""
    parts = []
    if "runner.rec" in new:
        parts.append("runner")
    for path, kind, key, name, whole in (
        ("answers.rec", "Answer", "Request", "answers", True),
        ("places.rec", "Place", "Request", "places", True),
        ("places.rec", "Run", "Address", "runs", False),
        ("repositories.rec", "Repository", "Repository", "repositories", False),
        ("drive.rec", "Drive", "Drive", "drive", False),
        ("previews.rec", "Preview", "Request", "previews", True),
    ):
        if path not in new:
            continue
        before, after = keyed(old.get(path), kind, key, whole), keyed(new[path], kind, key, whole)
        moved = sorted(
            (k for k in set(before) | set(after) if before.get(k) != after.get(k)), key=lambda k: (str(type(k)), k)
        )
        if moved:
            parts.append(f"{name} {' '.join(str(k) for k in moved)}")
    return ", ".join(parts) or "files"


def places_changed(old, new):
    """Whether a commit adds, changes or removes a Place of places.rec (Boomdrive's write.rs `places_changed`): the
    change after which the pass raises the landings due (Decision 8). A role's Run is no place."""
    if "places.rec" not in new:
        return False
    return keyed(old.get("places.rec"), "Place", "Request") != keyed(new["places.rec"], "Place", "Request")


def raise_due(changed, owed):
    """Whether a pass raises the landings due (Decision 8): after a push that changed a place, or while a raise an
    earlier pass made was refused and is owed."""
    return bool(changed or owed)


# -------------------------------------------------------------------------------------------- confirms


def owed_ends(statuses):
    """Each end owed to crew and to Boomdrive's runner of the places whose status the host's branch holds (statuses,
    {request number: status parsed}), as asks.owed_to reads it: {recipient: [delivery key]}, each key once, in the
    order of the host's feed, by each end's `number` where Flume gives every one, else by request and in the order each
    status gives them."""
    out = {name: [] for name in OWNERS}
    feed = {name: [] for name in OWNERS}
    for n in sorted(statuses):
        place = asks.status_of(statuses.get(n))
        if place is None:
            continue
        numbers = {
            e.get("delivery"): e.get("number")
            for e in place.get("ends") or []
            if isinstance(e, dict) and isinstance(e.get("delivery"), str)
        }
        for name in OWNERS:
            for _, delivery, _ in asks.owed_to(place, name):
                if delivery not in out[name]:
                    out[name].append(delivery)
                    feed[name].append(numbers.get(delivery))
    for name in OWNERS:
        nums = feed[name]
        if out[name] and all(isinstance(x, int) and not isinstance(x, bool) for x in nums):
            out[name] = [k for _, k in sorted(zip(nums, out[name]))]
    return out


def confirms(statuses, confirmed=None):
    """The ends a pass confirms after its write (Decision 6; request-carry "A pass confirms each end it has recorded"):
    [(recipient, [delivery key])], crew's then Boomdrive's runner's, each end owed to that name of every place whose
    status the host's branch holds (owed_ends), less each a pass has confirmed or settled (confirmed, {recipient:
    keys}), in the order of the host's feed; a name owed none left out. So an end a pass could not confirm, Flume
    refusing it or not running, is given again at the next, an over place's among them, and an end Boomdrive's runner
    recorded is given at crew's first pass on the host, which reads its place again and settles it where Flume owes it
    no more (settle)."""
    confirmed = confirmed or {}
    out = []
    for name, keys in owed_ends(statuses).items():
        keys = [k for k in keys if k not in (confirmed.get(name) or ())]
        if keys:
            out.append((name, keys))
    return out


def owing(held, confirmed=None):
    """The places whose ends a pass has still to confirm or settle (confirms): {request number: {recipient: [key]}},
    each end a status the host's branch holds (held, {number: status parsed}) owes crew or Boomdrive's runner that no
    pass has confirmed or settled (confirmed). The pass reads each such place's status again before it confirms."""
    out = {}
    for n in sorted(held):
        for name, keys in confirms({n: held[n]}, confirmed):
            out.setdefault(n, {})[name] = keys
    return out


def settle(held, confirmed, fresh, gone):
    """What a pass does with each end owing gives, by Flume's status of its place read again (Decision 6): held, the
    statuses the host's branch holds; fresh, {number: status parsed} as Flume gave each this pass; gone, the numbers
    whose place Flume answered it holds no more. Returns (confirm, settled): confirm, [(recipient, [key])], each end
    the branch records and Flume's fresh status still owes, in the fresh feed's order; settled, {recipient: set of
    keys}, each end whose place Flume holds no more, or whose fresh status owes it no more, counted as confirmed with
    no confirm, since Flume refuses a confirm of a key it no longer holds. An end of a place in neither, or whose fresh
    status crew can't read or gives no `ends`, is neither, and a later pass reads it again."""
    owe = owing(held, confirmed)
    settled = {}
    want = {name: set() for name in OWNERS}
    readable = {}
    for n, by in owe.items():
        if n in gone:
            for name, keys in by.items():
                settled.setdefault(name, set()).update(keys)
            continue
        place = asks.status_of(fresh.get(n)) if n in fresh else None
        if place is None or not isinstance(place.get("ends"), list):
            continue
        readable[n] = fresh[n]
        for name, keys in by.items():
            now = {d for _, d, _ in asks.owed_to(place, name)}
            for k in keys:
                if k in now:
                    want[name].add(k)
                else:
                    settled.setdefault(name, set()).add(k)
    order = owed_ends(readable)
    confirm = [(name, [k for k in order[name] if k in want[name]]) for name in OWNERS]
    return [(name, keys) for name, keys in confirm if keys], settled


def still_confirmed(statuses, confirmed):
    """What a pass keeps of the ends confirmed or settled (confirmed, {recipient: keys}) for the next: each key still
    owed to its recipient in a status the host's branch holds (owed_ends), {recipient: [key]} in the feed's order, a
    name of none left out; so the keys of a place whose status moved on, or that the branch let go, are kept no
    longer."""
    out = {}
    for name, keys in owed_ends(statuses).items():
        kept = [k for k in keys if k in (confirmed.get(name) or ())]
        if kept:
            out[name] = kept
    return out


def confirmed_of(text):
    """The ends a pass kept as confirmed, from the text of the drive's carry file (still_confirmed's, as JSON):
    {recipient: set of keys}; nothing where the file is absent or can't be read, so every end owed is confirmed again,
    which Flume takes as confirmed already."""
    doc = loads(text) if text else None
    if not isinstance(doc, dict):
        return {}
    return {
        name: {k for k in keys if isinstance(k, str)}
        for name, keys in doc.items()
        if name in OWNERS and isinstance(keys, list)
    }


# -------------------------------------------------------------------------------------------- role runs


def run_k(status):
    """The number of a role's run its place's mark gives, <owner>:<label>/<role>/<k>; None where it gives none."""
    for e in entries(status):
        m = re.fullmatch(r"[a-z]+:[a-z0-9-]+/[a-z]+/([0-9]+)", e.get("mark") or "")
        if m:
            return int(m.group(1))
    return None


def run_stands(run):
    """Whether a role's run stands (Boomdrive's roles.rs `Run::stands`): launched at a place whose status is not yet
    carried, or reads live or making."""
    if run is None or not field(run, "Place"):
        return False
    text = field(run, "Status")
    if text is None:
        return True
    return phase(loads(text), field(run, "Place")) in ("live", "making")


def run_delivered(run):
    """Whether a role's run's turn has delivered (roles.rs `Run::delivered`): it stands, and its place is live and
    waits on its caller as delivered."""
    if not run_stands(run) or field(run, "Status") is None:
        return False
    f = runner.flume_facts(loads(field(run, "Status")), field(run, "Place"))
    return bool(f) and f["phase"] == "live" and f["waiting"] == "delivered"


def role_runs(roles, asks_text, requests, places, runs, label, host, on_demand, kept, drive):
    """What a pass does for each role a drive runs on demand (Decision 7; Boomdrive's roles.rs at v0.64.1): roles,
    roles.rec's Role records (asks.parse_roles), those naming this host and a role of on_demand acted on; asks_text,
    asks.rec's text; requests, requests.rec's records; places, the host's Place records {n: fields}; runs, its Run
    records {address: fields}. A run whose turn has delivered is declared done, {act: "done", address, place}; a role
    wanted (asks.wanted, over its asks and the places waiting on it, asks.waits_on) whose run does not stand is
    launched, {act: "launch", address, k, command}, of the role's kind <Kinds>/<Kind> in its Stream, its model an agent
    setting, marked crew:<label>/<role>/<k>, k one past its last run's; one that can't be launched is {act: "refused",
    address, why}. A role neither wanted nor delivered is left."""
    out = []
    the_asks, turns = asks.parse(asks_text or "")
    reqs = [
        {f: (every(r, f) if f == "After" else get(r, f)) for f in ("Request", "Act", "Recipient", "Work")}
        for r in requests
    ]
    rows = [
        {"Request": field(p, "Request"), "Place": field(p, "Place"), "Status": field(p, "Status")}
        for p in places.values()
    ]
    for role in roles:
        name = role.get("Role")
        if role.get("Host") != host or name not in on_demand:
            continue
        address = role.get("Address") or f"{label}/{name}"
        run = runs.get(address)
        if run_delivered(run):
            out.append({"act": "done", "address": address, "place": field(run, "Place")})
            continue
        if run_stands(run):
            continue
        if not asks.wanted(the_asks, asks.waits_on(address, reqs, rows), turns, name):
            continue
        last = run_k(loads(field(run, "Status"))) if run is not None else None
        k = (last or 0) + 1
        missing = [f for f in ("Repository", "Kinds", "Kind", "Name") if not role.get(f)]
        if missing:
            out.append(
                {"act": "refused", "address": address, "why": f"its role record names no {' and no '.join(missing)}"}
            )
            continue
        at, why = folder(role["Repository"], kept)
        if why:
            out.append({"act": "refused", "address": address, "why": why})
            continue
        cmd = [
            "flume",
            "--json",
            "launch",
            "--repository",
            at,
            "--kind",
            f"{role['Kinds']}/{role['Kind']}",
            "--name",
            role["Name"],
        ]
        if drive:
            cmd += ["--drive", drive]
        for flag, f in (("--stream", "Stream"), ("--priority", "Priority"), ("--intent", "Intent")):
            if role.get(f):
                cmd += [flag, role[f]]
        if role.get("Model"):
            cmd += ["--agent", f"model={role['Model']}"]
        cmd += ["--mark", f"{CREW}:{label}/{name}/{k}"]
        out.append({"act": "launch", "address": address, "k": k, "command": {"argv": cmd, "cwd": None, "brief": None}})
    return out


def run_record(address, place, at, status=None, words=None):
    """A role's Run record of places.rec: its address, its place, when, Flume's status of it and the carry's words."""
    fields = [("Address", address)]
    if place:
        fields.append(("Place", place))
    fields.append(("At", at))
    if status is not None:
        fields.append(("Status", status))
    if words:
        fields.append(("Words", words))
    return fields


def answer_record(n, outcome, at, place=None, words=None):
    """An Answer record of answers.rec (Boomdrive's write.rs `answer_record`)."""
    fields = [("Request", str(n)), ("Outcome", outcome)]
    if place:
        fields.append(("Place", place))
    if words:
        fields.append(("Words", " ".join(words.split()) if "\n" in words else words))
    return fields + [("At", at)]


def place_record(n, place, at, status):
    """A Place record of places.rec: the request, its place, when the status was read, and the status on one line."""
    return [("Request", str(n)), ("Place", place), ("At", at), ("Status", status_line(status))]


def preview_record(n, outcome, at, text=None, status=None, listed=None, words=None):
    """A Preview record of previews.rec (Boomdrive's write.rs `preview_record`): sluice's answer as Text, its listing
    as Status with Listed, the carry's words, and when."""
    fields = [("Request", str(n)), ("Outcome", outcome)]
    if text is not None:
        fields.append(("Text", text))
    if status is not None:
        fields += [("Status", status), ("Listed", "yes" if listed else "no")]
    if words:
        fields.append(("Words", words))
    return fields + [("At", at)]


PREVIEW_FIELDS = ("name", "branch", "revision", "state", "made", "addresses")
RELEASE_FIELDS = ("preview", "released")


def carried_json(doc, names):
    """What a carry keeps of a sluice document (Boomdrive's sluice.rs `preview_carried`, `release_carried`): the fields
    named, in that order, each where sluice gave it, on one line; None where doc is no object."""
    if not isinstance(doc, dict):
        return None
    return json.dumps({k: doc[k] for k in names if k in doc}, separators=(",", ":"))


def preview_name(fields):
    """The name sluice gave a preview, from its Preview record's listing, else its answer; None where neither gives
    one."""
    for f in ("Status", "Text"):
        v = runner.at(loads(field(fields, f) or ""), "name")
        if isinstance(v, str) and v:
            return v
    return None

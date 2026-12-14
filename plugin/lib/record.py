#!/usr/bin/env python3
"""record.py: crew's run record, what crew did, written where it did it.

Every crew command that moves work appends one entry per act, after the act is done, to a recutils file on the host
where it ran: ~/.local/state/crew/<label>/runs/<host>/<YYYY-MM-DD>.rec, one file per UTC day. An entry names who asked
and the Claude session behind them, the act, the objects acted on (On) and those they came from (From), the commit
written if any, and the subject crew composed from the names of things: never text anyone typed. A failed append is
said on standard error and never changes what the command does or how it exits.

crew's PostToolUse hook (plugin/hooks/cards) appends three acts of its own, one for each Pending You card a crew agent
posts (card.post), updates (card.update), or withdraws or closes (card.close): each names the rail row's object in On,
the card's id in Card and the row's key in Key, and nothing written on the card. crew appends the same three for the
cards it raises itself, with why a card's reading could not be opened in Unread, and a fourth, card.reading, for each
try of a batch's or a long proposal's reading made after its card was raised, by crew card session, the batch's wait or
the rail's read: done when it started the reading, refused with crew's own message when it could not. A fifth,
card.answer, is the user's answer on one of crew's own cards, recorded once per card by the first act of crew's that
reads it answered (the rail's sweep, a landings card's raise, crew card read), in the card owner's name on the row's
object or agent/<asker>: its Card and Key, its Answer in crew's words made from names alone (cards.answer_said), and
for a kit's landings card the bolts ticked in Heads, each <bolt>@<the head the card showed>. A sixth, card.preview, is
the plan write of a preview request of a thing a card carries (Decision 6 of a-cards-preview-is-asked-of-the-runner):
the owner's ask on the user's words (crew card preview), or the done of one, the user's or crew's own as a row or card
ends, on the work it serves, bolt/<bolt> or unit/<unit>, its Key the card's and its State asked or done, and no words.

A team's crossing to Flume (record 0050 part 3), which an older crew recorded as team.cross on team/<team>, its State
the Flume stream the team's work then ran in, is read by crew trace team/<team> as written; crew writes it no more
(Decision 8 of the-team-machinery-leaves).

Each entry reaches the drive's branch of its state repository as it is written: the command that appended it
pushes it there, to the same path under runs/<host>/, as a commit of its own from this host, before it goes on, where
no other command of the host holds the branch's turn, and that command pushes it once its turn ends where one does, so
an act whose work is done, a tell delivered, never waits on its entry; or, where it appends one before the branch can
take it, as crew drive set appends its drive.set before the drive's state is made, by a later act of the same command,
which pushes every entry the branch lacks. One push carries fifty entries at most, its chain checked once. The branch's file becomes the union by Id of what it had and what the host has, so a host only ever adds to its own files
and a host that is asleep or rebuilt loses nothing it pushed. A push that is refused is said once and changes nothing
the command does; the entry waits in the host's file and goes first with the host's next. Every read, crew events,
crew trace, the batches, the rail, the board and the page, reads the branch alone and asks no host (read.5).

  record.py emit --label L --act A [--on X]... [--from X]... [--commit C]... [--why W] [--refused R] [--field K=V]...
                [--id I]                  append one entry, with the id a commit already names if given; prints its id
  record.py session                       the caller's Claude session as <host>:<id>, what a forwarded command carries
  record.py events [--label L] [--about <object>] [--since <time>] [--follow] [--json]
                                          the entries on the drive's branch, in time order; --follow reads the
                                          branch as this host's cache holds it each time its tip moves, which this
                                          host's writes move at once, and fetches it once a minute where the host's
                                          follower does not, so another host's entries show within the minute
  record.py events --push [--label L]     push what of this host's entries a refused push left, each a commit of its own
  record.py trace <object> [--label L]    one bolt's, unit's, chore's or signal's history, read from the entries alone

A main-level role that runs as its kind has an `ask` entry for each ask of it, naming the record the ask names and the
length of its words, a `turn.begin` for each start of its run, how many things pending it took, and a `turn.end` for
each end, all on agent/<label>-<role>, so crew trace agent/<label>-<role> lists them; none holds an ask's words.

An object is a typed name: unit/<unit>, chore/<chore>, bolt/<bolt>, queue/<kit>, signals/<id>, agenda/<n>, team/<team>,
agent/<name>, stage/<unit or chore>/<stage>, fix/<bolt>/<name>, fix/main/<kit>/<name> (a fix of a kit's red main, a Flume
place on main), plan/<label>, proposal/<n>, batch/<n> (a review batch of the drive), and
what a stage delivered in a file of the team's reports folder: report/<file name> and proof/<file name>. A signal is
named by its full id, <capture>/<NN>-<slug>, or its short one, <capture>/<NN>, which is the one signal of that capture
numbered NN."""

import argparse, datetime, itertools, json, os, pathlib, re, signal, sys
# getpass, tempfile and time are imported where they are used, so a command that writes one entry starts without
# them.

LIB = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(LIB))
import crew  # noqa: E402
from crew import Refusal, fail  # noqa: E402

ROOT = pathlib.Path.home() / ".local/state/crew"
# The clock the host's follower (board.py) and crew events --follow fetch a drive's branch on, never faster
# (plan.12's reading of 2026-10-28); crew's tests set CREW_TEST_PERIOD, so no tick of it falls inside a step (tests.8).
PERIOD = 60
DESCRIPTOR = """\
# crew's run record: one entry per act of crew's that moved work, appended by crew on this host and never
# rewritten. Read it with recsel, or with crew events and crew trace.

%rec: Entry
%key: Id
%mandatory: Id At Host By Act
%allowed: Id At Host By Session Act On From Commit Why Refused Result Tasks Head Ended Delivered Observed Chars Amended Took Heads Paths Reached Forecast Batch Units Count Card Key Unread Base Phase Step Outcome Log Rows State Doer Agent When Text Changes Note Repo After Lifted Settle Form Answer Age Split Submission Request Does Revision

"""
# Fields beyond the common ones: a stage.end's Result, Tasks, Head, Ended (delivered, short or stopped), Delivered (what
# it delivered, as an object) and Observed, a tell's or a send's Chars, the Amended of a construct's start that marked
# its unit amended, the After units' heads a construct's place Took and a dependent's rebase left out (a forecast's Took), a
# forecast's Heads (the later unit's and the other's, <name>@<sha>; a bolt's against main, bolt/<bolt>@<sha> main@<sha>
# and #<id> for each submission queued on main it meets, or bolt/<bolt>@<sha> alone when sluice gave none), its
# conflicting Paths and how it Reached the later unit (told, prompt or settle) or the conductor (wait), a slot.free's Paths (the
# place of its slot's work the tidy in its command removed, plan.9), a stage start's Forecast (the forecast entries its prompt carries), a review batch's
# Batch (its number) and Units (each unit as <unit>:<team>@<the commit its change was read at>), a batch due's Count, a
# kit.rename's Repo (the repository's new name, its On kit/<name> and its From the kit/<old> it had) and Count (every
# record it renamed, the plan's sources, requests.rec's and the run record's together), a
# card act's Card (the Pending You card's id), Key (the rail row's card key), a card.post's Revision (the revision of
# its key it asked, given back or not, cards.key_revision) and Unread (why its reading could not open,
# crew's own message, on a card's post or change raised without it), a card's close's and a card.answer's Answer (what the
# user answered on it, in crew's words made from names alone, cards.answer_said), a card.answer's Heads (the bolts the
# user ticked on a kit's landings card, <bolt>@<the head it showed>), a landing's Repo (the kit it landed on),
# Head (the commit that kit's main holds afterwards, plan.14), and, for a bolt a team held, its Age (whole minutes from
# its newest give to its landing) and Split (those minutes by holder, `team 200, kit 12, team-or-kit 13, user 125,
# hold 0, nobody 20`, team-or-kit a submission's stay in sluice crew can't split between queued and under test,
# plan.20), a landing's submission's Submission (the merge queue's entry for it, on its bolt.submit once the runner's
# report names one, plan.21), a land's Request (the number of the land request crew posted on the user's send, on its
# bolt.submit or fix.merge marked Outcome asked; crew-lands-each-bolt-through-flumes-base-place, Decision 4; and on the
# bolt.submit marked Outcome waiting of a land refused while Flume named a place on its bolt's branch,
# a-land-waits-while-a-place-on-its-bolts-branch-is-live, Decision 3) and a land's
# Form (proof, on the bolt.submit of a land crew posted on proof, which names no Card; a-proven-bolt-lands-on-proof,
# Decision 1), a bolt.hold's Request (the number of the hold crew posted of a waiting bolt's base place), Head (the
# bolt's head the rail's read found) and Form (what the bolt waits on the user for, send, hold or batch, or end for the
# hold of bound 0 that ends crew's own), and none of the hold's words, which may hold the user's (record.3;
# a-bolt-waiting-on-the-user-waits-under-words, Decision 6), a branch.kept's Head (the commit a unit's, chore's or
# fix's branch the tidy kept is at) and Count (its commits whose patch its bolt, or main, lacks, plan.10), crew's own
# order of two units a forecast found in conflict, a turn.begin's Took (how many asks and waiting places a role's run
# took at its start), the unit.after that puts one After the other or the one that Lifted
# it, with the Settle whose end decided it (plan.13), a team.cross's State (the Flume stream its team's work now runs in), a record.proposed's State (settled in the pane) and Form
# (alternatives, when its card offered them, none of the file's words), a deploy card's post or change's Form (boxes,
# on a card posted before record 0070, which crew reads only to withdraw it or follow it, cards.form_asked), a step
# card's post or change's Heads (each step it names, <env>@<to> or <env> for one that names no deploy, its key the
# card's own step's, ops.card_steps, names and commits alone), and an operation's (ops.py): a deploy's commit
# as Head and the one it comes from as Base, its Phase (start, step or end), a step's Step and Outcome, its Log and the
# suite's Rows, and the words of what the user does about a failure the deployer handed it, Does; a step's Key, State,
# Doer, Agent, When (before among its words for a step the deploy waits on), Text, Changes and Note;
# and a unit.drop's or chore.drop's Note, for work whose launch stood: that Flume keeps its place's branch while it holds
# work and the name stays taken while that branch stands, crew's words made from names alone (runner.drop_kept_said).
EXTRA = (
    "Result",
    "Tasks",
    "Head",
    "Ended",
    "Delivered",
    "Observed",
    "Chars",
    "Amended",
    "Took",
    "Heads",
    "Paths",
    "Reached",
    "Forecast",
    "Batch",
    "Units",
    "Count",
    "Card",
    "Key",
    "Unread",
    "Base",
    "Phase",
    "Step",
    "Outcome",
    "Log",
    "Rows",
    "State",
    "Doer",
    "Agent",
    "When",
    "Text",
    "Changes",
    "Note",
    "Repo",
    "After",
    "Lifted",
    "Settle",
    "Form",
    "Answer",
    "Age",
    "Split",
    "Submission",
    "Request",
    "Does",
    "Revision",
)
LISTS = ("On", "From", "Commit")
# Objects a trace prints but never follows: following them would pull in everything a team or a kit ever did.
UNFOLLOWED = ("agent/", "team/", "queue/", "plan/")
KINDS = (
    "unit/",
    "chore/",
    "bolt/",
    "queue/",
    "signals/",
    "agenda/",
    "team/",
    "agent/",
    "stage/",
    "fix/",
    "plan/",
    "proposal/",
    "report/",
    "proof/",
    "batch/",
    "env/",
    "host/",
    "role/",
)

_ids = itertools.count(1)  # each entry's count in this process, safe from threads
_session = ...  # resolved once per process


def who():
    """Who asked: the agent crew started, or the role's run the command's place is (crew.caller), else the user at
    this host."""
    import getpass

    return crew.caller() or f"{getpass.getuser()}@{crew.this_host()}"


def session():
    """The caller's Claude session as <host>:<id>, once per process. A command run again on another host carries it
    in CREW_SESSION, set even when empty; an agent crew started on this host is asked of herdr; the user has none."""
    global _session
    if _session is not ...:
        return _session
    _session = None
    if "CREW_SESSION" in os.environ:
        _session = os.environ["CREW_SESSION"] or None
        return _session
    name = os.environ.get("CREW_AGENT")
    if not name:
        return None
    try:
        fleet = crew.load()
        host, _ = crew.place_of_agent(fleet, name)
    except Refusal:
        return None
    if host != crew.this_host():
        return None
    try:  # from the listing of its session this command reads (crew.Herdr)
        sid = (crew.agent_get(fleet, name, fresh=False) or {}).get("agent_session", {}).get("value")
    except (OSError, AttributeError):
        sid = None
    sid = sid if isinstance(sid, str) else None
    _session = f"{host}:{sid}" if sid else None
    return _session


def path_for(label, host=None, day=None):
    day = day or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    return ROOT / label / "runs" / (host or crew.this_host()) / f"{day}.rec"


def subject(text):
    """A commit's subject as an entry's Why: its first line, without the trailing (agent) every write adds."""
    first = (text or "").strip().split("\n")[0]
    return re.sub(r"\s*\([^()]*\)$", "", first)


def one_line(v):
    return " ".join(str(v).split())


def entry_id(now, host, pid, n):
    """An entry's id: its second, its microsecond, the host, the process and a count, unique without a lock. The
    microsecond orders the entries of one second as they were made, which the process cannot: a process id says
    nothing of when, and wraps (99891, then 352, on mac-studio on 2026-10-19)."""
    return f"{now.strftime('%Y%m%dT%H%M%SZ')}-{now.microsecond:06d}-{host}-{pid}-{n}"


def new_id():
    """A new entry's id, made now (entry_id). A write makes its entry's id before its commit, so the commit can name
    the entry its message describes."""
    return entry_id(datetime.datetime.now(datetime.timezone.utc), crew.this_host(), os.getpid(), next(_ids))


def ask_entry(run, what, names=None, words=None):
    """An ask's entry, as emit takes it (the run-record spec, An ask and a turn are entries): an `ask` on the asked
    role's run, agent/<run>, and the record the ask names, its Why made from names, and the length of its words, never
    their text (record.3)."""
    return dict(
        act="ask",
        on=[f"agent/{run}"] + ([names] if names else []),
        why=f"ask {run}: {what}",
        Chars=len(words) if words else None,
    )


def turn_begin_entry(run, n, took):
    """A run's start's entry, as emit takes it: a `turn.begin` on the run, agent/<run>, of turn n, with how many asks
    and waiting places it took (Took)."""
    return dict(act="turn.begin", on=[f"agent/{run}"], why=f"turn {n} of {run}", Took=str(took))


def turn_end_entry(run, n):
    """A run's end's entry, as emit takes it: a `turn.end` on the run, agent/<run>, of turn n; what the run said it did
    stays in asks.rec (record.3)."""
    return dict(act="turn.end", on=[f"agent/{run}"], why=f"turn {n} of {run} ended")


def fields_of(eid, now, act, on=(), frm=(), commit=(), why=None, refused=None, by=None, **extra):
    """An entry's fields, [(key, value)], in the order every entry is written: its id, its time (now), this host, who
    asked (by, else who), the caller's session, the act, what it acted on and came from, the commits it names, its Why,
    its refusal and its own fields (EXTRA), each value given. emit and a write's own entries are made by it alike."""
    fields = [("Id", eid), ("At", now.strftime("%Y-%m-%dT%H:%M:%SZ")), ("Host", crew.this_host()), ("By", by or who())]
    if session():
        fields.append(("Session", session()))
    fields.append(("Act", act))
    fields += [("On", o) for o in on if o] + [("From", f) for f in frm if f] + [("Commit", c) for c in commit if c]
    if why:
        fields.append(("Why", why))
    if refused:
        fields.append(("Refused", refused))
    return fields + [(k, extra[k]) for k in EXTRA if extra.get(k) not in (None, "")]


def entry_text(fields):
    """An entry's lines from its fields, [(key, value)], one line each in the order given (fields_of's), each value on
    one line: the text emit appends and a write's commit carries (code.7)."""
    return "".join(f"{k}: {one_line(v)}\n" for k, v in fields)


def with_entries(text, entries):
    """A day file's text with entries ({Id: lines}) added (record.4; code.7): the union by Id of what text holds
    (blocks) and the entries, in Id order, under crew's descriptor, an entry text already holds kept as it was; text
    None, a file not there yet, becomes the descriptor and the entries. unpushed composes each step of its chain by it,
    and a write its commit's day file."""
    have = blocks(text or "")
    for eid, lines in entries.items():
        have.setdefault(eid, lines)
    return DESCRIPTOR + "\n".join(have[k] for k in sorted(have))


def emit(label, act, on=(), frm=(), commit=(), why=None, refused=None, eid=None, by=None, push=True, **extra):
    """Append one entry to the label's run record on this host, in one write; its id, or None when it could not be
    written, which is said on standard error and nothing more. eid is an id made ahead with new_id; by, the role an
    act of crew's own is in the name of, a card of crew's asked as its row's owner (briefs.16), else who asked. With
    push, the entry is then pushed to the drive's branch (reach); without it, it is appended alone and the command
    pushes it by a later act, as crew drive set does its drive.set, written before the drive's branch exists."""
    if not label:
        return None
    now = datetime.datetime.now(datetime.timezone.utc)
    eid = eid or new_id()
    if not append(
        label, now.date().isoformat(), entry_text(fields_of(eid, now, act, on, frm, commit, why, refused, by, **extra))
    ):
        return None
    if push:
        reach(label, eid)
    return eid


def append(label, day, lines):
    """An entry's lines (entry_text) appended to this host's file of the label for that UTC day, in one write after
    the descriptor (record.4): emit's, and a write's for each entry its commit carried, once its push is accepted.
    Whether it was written; one that could not be is said on standard error and nothing more (record.2)."""
    text = lines + "\n"
    path = path_for(label, crew.this_host(), day)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            # The descriptor goes in by a link, so a second process can never append before it: link fails on a
            # file that is there, and the file only ever appears whole.
            import tempfile

            fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".new-")
            try:
                os.write(fd, DESCRIPTOR.encode())
                os.close(fd)
                os.link(tmp, path)
            except FileExistsError:
                pass
            finally:
                os.unlink(tmp)
        fd = os.open(path, os.O_WRONLY | os.O_APPEND)
        try:
            os.write(fd, text.encode())
        finally:
            os.close(fd)
    except OSError as e:
        print(f"crew: the run record at {path} could not be written: {e.strerror or e}", file=sys.stderr)
        return False
    return True


# ------------------------------------------------------------------------------------- pushed to the branch


def blocks(text):
    """The entries of run-record text as written, {Id: the entry's lines}, descriptors and comments left out."""
    out, cur = {}, []
    for line in text.split("\n") + [""]:
        if line.strip():
            cur.append(line)
            continue
        if cur and not any(l.startswith(("%", "#")) for l in cur):
            eid = next((l[3:].strip() for l in cur if l.startswith("Id:")), None)
            if eid:
                out[eid] = "\n".join(cur) + "\n"
        cur = []
    return out


def mark(label):
    """Where this host notes the newest entry of the label its branch holds from here."""
    return ROOT / label / "runs" / ".carried"


def unpushed(label, at_branch):
    """The host's entries of the label that its branch lacks, oldest first, each (its id, its lines, its day's path on
    the branch, that file's text once it is added), and the newest id looked at. A day's file on the branch becomes the
    union by Id of the branch's entries and the host's, in Id order (record.4), each entry's file holding the entries
    before it in the chain, so each is a commit of its own on the one before. Days before the newest pushed one are not
    looked at. at_branch(path) reads a file at the branch's tip, or None."""
    host = crew.this_host()
    d = ROOT / label / "runs" / host
    try:
        done = mark(label).read_text().strip()
    except OSError:
        done = ""
    since = f"{done[0:4]}-{done[4:6]}-{done[6:8]}" if len(done) >= 8 else ""
    chain, newest = [], None
    for f in sorted(d.glob("*.rec")) if d.is_dir() else []:
        if f.stem < since:
            continue
        mine = blocks(f.read_text())
        if not mine:
            continue
        newest = max([newest or "", *mine])
        path = f"runs/{host}/{f.name}"
        base = at_branch(path)
        added = {}
        for eid in sorted(set(mine) - set(blocks(base or ""))):
            added[eid] = mine[eid]
            chain.append((eid, mine[eid], path, with_entries(base, added)))
    return sorted(chain, key=lambda c: c[0]), newest


def entry_message(text, agent):
    """The message of an entry's own commit on the branch, from its lines: runs(<host>): <act> <first On>, refused
    when it records a refusal, then (<agent>), and the Crew-Entry trailer naming it (plan.2). A field the entry lacks
    is left out."""
    f = {}
    for l in text.splitlines():
        m = FIELD.match(l)
        if m:
            f.setdefault(m.group(1), m.group(2).strip())
    words = " ".join(w for w in (f.get("Act"), f.get("On"), "refused" if f.get("Refused") else None, f"({agent})") if w)
    return "runs" + (f"({f['Host']})" if f.get("Host") else "") + f": {words}\n\nCrew-Entry: {f.get('Id')}\n"


# The most entries one push of a host's run record carries, oldest first: a host that kept many, its pushes refused or
# the branch out of reach a while, pushes them over its next acts, each act's push ending in moments (code.9).
REACH_MOST = 50
# How many pushes a push of the host's entries makes at most, one after another, while the host holds entries its
# branch lacks: those another command appended while this one held the branch's turn, which found the turn taken and
# left their entries to it (plan.one_writer), and what REACH_MOST left.
REACH_ROUNDS = 3


def reach_chain(chain, newest, most=REACH_MOST):
    """What one push of the host's entries carries (unpushed's chain, oldest first), and the newest entry the branch
    then holds from here: at most most entries, the newest of them where some are left for the next push, else the newest
    the host holds (newest). A decision on plain facts (code.7)."""
    return (chain[:most], chain[most - 1][0]) if len(chain) > most else (chain, newest)


def reach(label, eid=None, said=False):
    """Push each entry of this host's record of the label that its branch lacks, oldest first, normally the one just
    written, each a commit of its own and all in one push, by the write every state write takes (read.5, state.1), on
    this host before the command goes on; then note the newest the branch holds from here. Returns how many were
    pushed. One push carries REACH_MOST at most, and one whose chain left some, or which held the branch's turn while
    another command appended its own, pushes again, REACH_ROUNDS pushes in all at most; what is left goes with the host's
    next push. With eid, the entry just written, or said, the push takes the branch's turn only where no other command of
    the host holds it, and otherwise ends at once, pushing nothing, since that command looks again once its turn ends
    and carries the entry; so an act whose work is done, a tell delivered, ends in moments (plan.one_writer, plan.land).
    With eid, a push that is refused is said once on standard error, naming it, and changes nothing else the command
    does (record.2): the entry stays in the host's file, and its next push takes it first. With said and no eid, as crew
    drive set's last act runs it, a refused push is said once the same way, naming the branch, and returns None. With
    neither, as crew events --push runs it, the push waits its turn and a refusal is the command's."""
    import plan  # plan.py imports this module; its git layer is only needed here

    where, pushed, wait, done = f"{label}/main", 0, eid is None and not said, set()
    try:
        repo, ref = plan.state_of(crew.load(), label)
        where = f"{ref} of {repo}"
        for _ in range(REACH_ROUNDS):
            seen = {"ids": []}

            def make(tip):
                tip or fail(f"{repo} has no {ref} yet: crew state init {label}")
                chain, newest = unpushed(label, lambda path: plan.show(repo, tip, path))
                chain, seen["newest"] = reach_chain([c for c in chain if c[0] not in done], newest)
                seen["ids"] = [i for i, *_ in chain]
                return [({path: text}, entry_message(lines, who())) for _, lines, path, text in chain]

            # crew events --push looks before it waits its turn; an act's own entry takes the turn only where it is free,
            # and reads the branch once it has it (plan.land without wait)
            if (wait and not make(plan.tip_of(repo, ref))) or plan.land(repo, ref, None, make, wait=wait) is None:
                mark_carried(label, seen.get("newest"))
                break  # nothing left, or the turn is another command's, which carries the entry once its turn ends
            mark_carried(label, seen.get("newest"))
            if not seen["ids"]:
                break
            done.update(seen["ids"])
            pushed += len(seen["ids"])
    except (Refusal, OSError) as e:
        why = " ".join(str(e).split())  # one line, though git's and recfix's own words may span several
        if eid is None and not said:
            fail(f"nothing reached {where}: {why}")
        if eid is None:
            print(
                f"crew: nothing reached {where}: {why}; {crew.this_host()} keeps what it holds and pushes it with its next entry",
                file=sys.stderr,
            )
        else:
            print(
                f"crew: entry {eid} did not reach {where}: {why}; {crew.this_host()} keeps it and pushes it with its next entry",
                file=sys.stderr,
            )
        return None
    return pushed


def mark_carried(label, newest):
    """Once the branch holds every entry up to newest, start the next push from that day."""
    if not newest:
        return
    try:
        mark(label).parent.mkdir(parents=True, exist_ok=True)
        mark(label).write_text(newest + "\n")
    except OSError as e:
        print(f"crew: could not note what was pushed at {mark(label)}: {e.strerror or e}", file=sys.stderr)


# ----------------------------------------------------------------------------------------------- reading

FIELD = re.compile(r"^([A-Za-z][A-Za-z0-9_]*):\s?(.*)$")


def parse(text):
    """Entries from run-record text, each a dict: On, From and Commit as lists, the other fields as strings.
    Descriptors and comments are skipped."""
    return [e for e in map(entry_of, records_of(text)) if e is not None]


def records_of(text):
    """Each paragraph of run-record text, its run of lines that are not blank joined, in order: one record, descriptor
    or comment each, as parse reads them. A decision on plain text (code.7)."""
    out, cur = [], []
    for line in text.split("\n"):
        if line.strip():
            cur.append(line)
        elif cur:
            out.append("\n".join(cur))
            cur = []
    if cur:
        out.append("\n".join(cur))
    return out


def entry_of(para):
    """One paragraph of run-record text (records_of) as its entry, a dict as parse gives it; None for a descriptor, a
    comment, or a record with no Id or At. A decision on plain text (code.7)."""
    lines = para.split("\n")
    if any(l.startswith(("%", "#")) for l in lines):
        return None
    e = {k: [] for k in LISTS}
    for l in lines:
        m = FIELD.match(l)
        if m:
            if m.group(1) in LISTS:
                e[m.group(1)].append(m.group(2))
            else:
                e[m.group(1)] = m.group(2)
    return e if e.get("Id") and e.get("At") else None


# This host's run record day files read (day_entries), by path: (their size and time when read, how many bytes of
# them its whole records reach, the entries of those records, each record's entry by its text).
DAYS_READ: dict = {}


def day_entries(path):
    """The entries of one of this host's run record day files (record.4), oldest first, read as a reader that keeps them
    reads them (the host's follower, plan.12): unchanged since its last read, by its size and time, the entries as read,
    the file not read; grown, as a host's file grows by whole entries appended, only the bytes after its last whole
    record are read and only their records parsed; shrunk or gone, read whole again or none. The entries are those
    parse gives of the whole file."""
    try:
        st = path.stat()
    except FileNotFoundError:
        DAYS_READ.pop(path, None)
        return []
    held = DAYS_READ.get(path)
    if held is not None and held[0] == (st.st_size, st.st_mtime_ns):
        return held[2] + held[4]
    start, whole, records = (held[1], held[2], held[3]) if held is not None and st.st_size >= held[1] else (0, [], {})
    with open(path, "rb") as f:
        f.seek(start)
        data = f.read()
    end = data.rfind(b"\n\n") + 2 if b"\n\n" in data else 0  # past its last whole record; the rest read again next time

    def entries(text):  # each record parsed once, though the bytes after the last whole one are read again
        return [
            e
            for e in (records[p] if p in records else records.setdefault(p, entry_of(p)) for p in records_of(text))
            if e is not None
        ]

    whole = whole + entries(data[:end].decode(errors="replace"))
    rest = entries(data[end:].decode(errors="replace"))
    DAYS_READ[path] = ((st.st_size, st.st_mtime_ns), start + end, whole, records, rest)
    return whole + rest


# This host's run record entries kept (host_days), by (its folder, the day from): (each day's file with its size and
# time when read, the entries).
HOST_DAYS: dict = {}


def host_days(label, host, since):
    """This host's run record entries of the label from since on, each day's file read as day_entries reads it, in the
    files' order: one list while no day's file has moved, by its size and time (Gathered), no file read."""
    d = ROOT / label / "runs" / host
    files, stats = [f for f in (sorted(d.glob("*.rec")) if d.is_dir() else []) if f.stem >= since], []
    for f in files:
        try:
            st = f.stat()
        except FileNotFoundError:
            continue
        stats.append((f.name, st.st_size, st.st_mtime_ns))
    held = HOST_DAYS.get((str(d), since))
    if held is not None and held[0] == stats:
        return held[1]
    out = Gathered(e for f in files for e in day_entries(f))
    HOST_DAYS[(str(d), since)] = (stats, out)
    return out


def key_entries(label, host, key):
    """This host's run record entries of the label that name a card's key, every day's file read, oldest first, past
    the days a card's reader keeps (cards.DAYS): each file searched for the key's line before any record of it is parsed,
    as acts_in finds an act's, since a drive's record is megabytes and one key's entries a few of it."""
    d, line, out = ROOT / label / "runs" / host, f"\nKey: {key}\n".encode(), []
    for f in sorted(d.glob("*.rec")) if d.is_dir() else []:
        try:
            data = f.read_bytes()
        except FileNotFoundError:
            continue
        i = 0
        while (i := data.find(line, i)) >= 0:
            start, end = data.rfind(b"\n\n", 0, i), data.find(b"\n\n", i)
            end = len(data) if end < 0 else end
            e = entry_of(data[start + 2 if start >= 0 else 0 : end].decode(errors="replace").strip("\n"))
            if e is not None and e.get("Key") == key:
                out.append(e)
            i = end
    return out


def acts_in(text, act):
    """The entries of one act in run-record text (parse), each found by its Act line before it is parsed, since a
    drive's record is megabytes and an act like bolt.land a few entries of it."""
    out, i, line = [], 0, f"\nAct: {act}"
    while (i := text.find(line, i)) >= 0:
        j = i + len(line)
        if j == len(text) or text[j] == "\n":
            start, end = text.rfind("\n\n", 0, i), text.find("\n\n", i + 1)
            out += [
                e
                for e in parse(text[start + 2 if start >= 0 else 0 : end if end >= 0 else len(text)])
                if e.get("Act") == act
            ]
        i = j
    return out


class Gathered(list):
    """Run record entries as a reader keeps them, which no caller changes: a branch's at a commit, each once and sorted
    (once_each), as on_branch keeps them, which gather hands on as it stands; and this host's own, in its files' order,
    as host_days keeps them while no day's file has moved."""


# What a decision over a run record's entries worked out (once_over), {(decision, id of the list, its length, words):
# (the list, the answer, the kept lists among the words)}: kept while the list is, and at most ONCE_KEPT answers, the
# oldest dropped first.
ONCE: dict = {}
ONCE_KEPT = 1 << 16


def once_over(decide=None, keyed=None):
    """A decision over a run record's entries, oldest first, that reads nothing else but the plain words after them,
    worked out once for each list it is given: asked again of the same list, the same length, with the same words, it
    answers as it did, so a read that asks it for every bolt, card or kit scans the entries once, and the host's
    follower, whose list stands while its branch's commit does (on_branch, plan.gathered_at), works it out again
    only once the branch moves (plan.12). Only a kept list is worked out once (Gathered), which no
    caller changes; any other list, one a caller made or may change, is worked out each time it is asked. A kept list
    among the words is keyed as the entries are. With keyed, only that many words after the entries make the key, the
    rest handed on as they stand. No caller changes what it answers. A decision on plain facts (code.7)."""
    import functools  # here, as the module's rarer imports are

    if decide is None:
        return lambda d: once_over(d, keyed)

    name = f"{decide.__module__}.{decide.__qualname__}"

    @functools.wraps(decide)
    def once(entries, *args):
        if not isinstance(entries, Gathered):
            return decide(entries, *args)
        words = args if keyed is None else args[:keyed]
        lists = [w for w in words if isinstance(w, Gathered)]  # a kept list among the words, keyed as the entries are
        key = (
            name,
            id(entries),
            len(entries),
            tuple(("kept", id(w), len(w)) if isinstance(w, Gathered) else w for w in words),
        )
        hit = ONCE.get(key)
        if hit is not None and hit[0] is entries and all(a is b for a, b in zip(hit[2], lists)):
            return hit[1]
        out = decide(entries, *args)
        if len(ONCE) >= ONCE_KEPT:
            for k in list(ONCE)[: ONCE_KEPT // 2]:
                del ONCE[k]
        ONCE[key] = (entries, out, lists)
        return out

    return once


def on_branch(fleet, label, since_day, tips=None):
    """The entries the label's branch of its state repository holds, from since_day on, each once and sorted
    (once_each): one list for each commit read, kept for the command, and by the host's follower across its refreshes
    while the commit stands (plan.gathered_at), so whatever is worked out from it is worked out once (once_over).
    tips, when given, is told the commit they were read at, {label: sha}, None for a branch not started."""
    import plan  # plan.py imports this module; its git layer is only needed here

    repo, ref = plan.state_of(fleet, label)
    tip = plan.tip_of(repo, ref)
    if tips is not None:
        tips[label] = tip
    return (
        plan.gathered_at(repo, tip, since_day, lambda: Gathered(once_each(at(repo, tip, since_day))))
        if tip
        else Gathered()
    )


def at(repo, tip, since_day):
    """The entries a state repository's branch holds at the commit tip, from since_day on, as on_branch reads them: a
    day's file the host's follower parsed before served as it parsed it, and of one it has not, only the records it has
    not parsed (plan.kept_entries)."""
    import plan

    out = []
    for path in plan.paths_at(repo, tip, "runs/"):
        if path.endswith(".rec") and pathlib.PurePath(path).stem >= since_day:
            kept = plan.kept_entries(repo, tip, path)
            out += kept if kept is not None else parse(plan.show(repo, tip, path) or "")
    return out


def once_each(entries):
    """Entries each once by its Id, the first read kept, sorted by time then Id. A decision on plain facts (code.7)."""
    seen = {}
    for e in entries:
        seen.setdefault(e["Id"], e)
    return sorted(seen.values(), key=lambda e: (e["At"], e["Id"]))


def gather(fleet, labels, since_day, tips=None):
    """Every entry of the labels' run records from since_day on, read from each label's branch alone, sorted by time
    then Id; and each branch that could not be read, {<label>/main: why}. No host is asked for the record (read.5).
    tips, when given, is told the commit each branch was read at, as on_branch tells it. One label's entries are the
    one list its branch's commit gives (on_branch, Gathered), which no caller changes."""
    lists, missing = [], {}
    for l in labels:
        try:
            lists.append(on_branch(fleet, l, since_day, tips))
        except Refusal as err:
            missing[f"{l}/main"] = str(err)
    if len(lists) == 1 and isinstance(lists[0], Gathered):
        return lists[0], missing
    return once_each(e for es in lists for e in es), missing


def when(text):
    """--since as (day, stamp): a date, an ISO time, 'today', or a number of days ('3d'); seven days by default."""
    now = datetime.datetime.now(datetime.timezone.utc)
    if not text:
        t = now - datetime.timedelta(days=7)
    elif text == "today":
        t = now.replace(hour=0, minute=0, second=0, microsecond=0)
    elif re.fullmatch(r"[0-9]+d", text):
        t = now - datetime.timedelta(days=int(text[:-1]))
    else:
        try:
            t = datetime.datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError:
            fail(
                f"--since takes a date (2026-10-06), a time (2026-10-06T14:00:00Z), 'today' or days ('3d'), not {text}"
            )
        t = t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)
        t = t.astimezone(datetime.timezone.utc)
    return t.date().isoformat(), t.strftime("%Y-%m-%dT%H:%M:%SZ")


def line(e, zoe=False):
    """One entry as one line: time, act, who, host, commit, what it acted on and what that came from; a landing's
    bolt.submit or fix.merge with its Outcome, Request and Submission as written."""
    at = e["At"]
    commit = ",".join(c.rsplit("@", 1)[-1][:7] for c in e["Commit"]) or "-"
    s = (
        f"{at[5:10]} {at[11:19]}  {e.get('Act', '?'):<13} {e.get('By', '?'):<20} {e.get('Host', '?'):<17}  {commit:<7}  "
        + " ".join(e["On"])
    )
    if e["From"]:
        s += " ← " + " ".join(e["From"])
    # A stage's end: what the kit read, then how it ended; what it delivered names the head, so the head is not said twice.
    if e.get("Result"):
        s += f" → {e['Result']}" + (f" {e['Tasks']}" if e.get("Tasks") not in (None, "", "-") else "")
        s += f" at {e['Head']}" if e.get("Head") and not e.get("Delivered") else ""
    if e.get("Ended"):
        s += (
            ("," if e.get("Result") else " →") + f" {e['Ended']}" + (f" {e['Delivered']}" if e.get("Delivered") else "")
        )
    if e.get("Repo") and e.get("Head"):
        s += f" → {e['Repo']} main at {e['Head'][:7]}"
    if e.get("Act") == "team.cross" and e.get("State"):
        s += f" → Flume stream {e['State']}"
    if e.get("Observed"):
        s += f" (observed {e['Observed']})"
    if e.get("Chars"):
        s += f" ({e['Chars']} characters)"
    if e.get("Act") == "turn.begin" and e.get("Took"):
        s += f" (took {e['Took']})"
    if e.get("Amended"):
        s += " (amended)"
    if e.get("Paths") and e.get("Act") == "forecast":
        s += f" (conflict on {e['Paths']}" + (f", {e['Reached']}" if e.get("Reached") else "") + ")"
    elif e.get("Paths"):
        s += f" (removed {e['Paths']})"
    if e.get("Forecast"):
        s += f" (carrying {e['Forecast']})"
    if e.get("Count") and e.get("Act") == "kit.rename":
        s += f" ({e['Count']} renamed)"
    elif e.get("Count"):
        s += f" ({e['Count']} due)"
    if e.get("Note") and e.get("Act") in ("unit.drop", "chore.drop"):
        s += f" ({e['Note']})"
    if e.get("Key") or e.get("Card"):
        s += " (card " + " ".join(x for x in (e.get("Key"), e.get("Card")) if x) + ")"
    if e.get("Act") in ("bolt.submit", "fix.merge") and (e.get("Outcome") or e.get("Request") or e.get("Submission")):
        # a landing's entry as written, an older crew's queued Submission among it (run-record "An entry an older crew wrote")
        s += "  " + ", ".join(f"{k}: {e[k]}" for k in ("Outcome", "Request", "Submission") if e.get(k))
    if e.get("Refused"):
        s += f"  refused: {e['Refused']}"
    if zoe and e.get("Session") and ":" in e["Session"]:
        host, sid = e["Session"].split(":", 1)
        s += f"  zoe {sid} on {host}"
    return s


def labels_for(fleet, label):
    """The drives a read covers: the one named, else the caller's own, else all of them."""
    if label:
        crew.drive_of(fleet, label)
        return [label]
    own = crew.caller_label(fleet)
    return [own] if own in fleet["drives"] else list(fleet["drives"])


# A signal's object by its short id, signals/<capture>/<NN>, which names the one signal of that capture numbered NN.
SHORT_SIGNAL = re.compile(r"^signals/[^/]+/[0-9]{2}$")


def objects(e):
    """The objects an entry names: in On or From, or as what a stage delivered."""
    return e["On"] + e["From"] + ([e["Delivered"]] if e.get("Delivered") else [])


def meant(o, obj):
    """Whether o is the object obj names: itself, or for a signal's short id, the signal it numbers."""
    return o == obj or (SHORT_SIGNAL.match(obj) is not None and o.startswith(f"{obj}-"))


def names(e, obj):
    """Whether an entry names the object: in On or From, or as what a stage delivered."""
    return any(meant(o, obj) for o in objects(e))


def events(fleet, a):
    labels = labels_for(fleet, a.label)
    if a.push:
        import plan

        for l in labels:
            plan.push_now(fleet, l)
        return
    if a.follow:
        return follow(fleet, labels, a.about)
    day, stamp = when(a.since)
    found, missing = gather(fleet, labels, day)
    out = events_text(found, missing, stamp, a.about, a.json)
    if out:
        print(out)


def events_text(found, missing, stamp, about=None, as_json=False):
    """crew events: the entries gathered at or after stamp, those naming about alone when given, one line each, then
    each branch that could not be read; or the same as JSON."""
    found = [e for e in found if e["At"] >= stamp and (not about or names(e, about))]
    if as_json:
        return json.dumps({"entries": found, "unreachable": missing}, indent=1)
    return "\n".join([line(e) for e in found] + [f"{h} did not answer: {why}" for h, why in missing.items()])


def fresh(seen, entries):
    """What crew events --follow prints next: the entries read whose Id it has not seen, in time order."""
    return sorted((e for e in entries if e["Id"] not in seen), key=lambda e: (e["At"], e["Id"]))


def follow_fetches(label, followed_here, follower, last, now, period=PERIOD):
    """Whether crew events --follow fetches a drive's branch now (plan.12's reading of 2026-10-28): never while the
    host's follower fetches it, the drive being one it follows (followed_here, board.labels_here) while someone
    holds the host's follower lock (follower, board.follower_here: job, tab, or unknown, a holder whose line is not
    written yet), at its start too; else once its own clock is due, period seconds after its last fetch (last, None
    when it has made none, at its start or since a SIGUSR1). A decision on plain facts (code.7)."""
    if label in followed_here and follower != "none":
        return False
    return last is None or now - last >= period


def changed_files(was, now, day):
    """The run-record files a follow reads again at a moved tip: each of the day the follow began or later whose blob is
    not the one it last read ({path: blob} then and now), in order."""
    return sorted(
        p for p, b in now.items() if p.endswith(".rec") and pathlib.PurePath(p).stem >= day and was.get(p) != b
    )


# What a followed record hands its new self when it moves to the installed crew (follow): the day its follow began and
# the tip of each drive's branch it last printed to, as JSON (handed).
FOLLOWED = "CREW_FOLLOWED"
DAY = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
TIP = re.compile(r"[0-9a-f]{40}")


def handed(text):
    """What a followed record was handed by the follow it moved from (FOLLOWED), read field by field (read.2): {"day",
    "tips": {label: commit}}, or None for a value missing or of any other shape."""
    try:
        got = json.loads(text) if text else None
    except ValueError:
        return None
    if not isinstance(got, dict) or not isinstance(got.get("day"), str) or not DAY.fullmatch(got["day"]):
        return None
    tips = got.get("tips")
    if not isinstance(tips, dict) or not all(
        isinstance(l, str) and isinstance(t, str) and TIP.fullmatch(t) for l, t in tips.items()
    ):
        return None
    return {"day": got["day"], "tips": dict(tips)}


def first_read(plan, repo, tip, day):
    """A branch's run-record files at tip of the day a follow began or later, {path: blob}, and the entries they hold."""
    listing = plan.blobs_at(repo, tip, "runs/") if tip else {}
    changed = changed_files({}, listing, day)
    return listing, [e for t in plan.cat_file(repo, [listing[p] for p in changed]) for e in parse(t or "")]


def follow(fleet, labels, about):
    """Each entry of the labels as it reaches their branches, one line each, until interrupted. Each second it reads
    each branch's tip as this host's cache holds it, with no process (plan.tip_here), and when the tip moved, reads
    again only the run-record files of the day the follow began or later whose blob changed (changed_files), printing
    what it has not printed (fresh). It fetches a branch only for a drive the host's follower does not fetch, which
    moves the cache itself, as a write on this host does: at its start and then once a minute (follow_fetches); SIGUSR1
    makes its next fetch now. A branch's first read prints nothing, being what was there before. A branch that
    cannot be read is said once, until it reads again. It asks no host for anything (read.5). After each round's
    printing it starts again through the installed command once the installed crew names another commit than the one
    it started on (crew.Lasting), handing its new self the day its follow began and the tip of each branch it printed
    to (FOLLOWED), whose entries the new follow takes as printed, so it prints each entry once (run-record "A followed
    record that moves prints each entry once"); a handed tip crew can't read is said once, its drive followed from its
    branch as it stands."""
    import time
    import board  # board.py imports this module; the host's follower's lock and drives are its
    import plan  # plan.py imports this module; its git layer is only needed here

    def stop(*_):
        raise SystemExit(0)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGHUP, stop)
    tick = {"now": False}
    signal.signal(signal.SIGUSR1, lambda *_: tick.update(now=True))
    period, here = int(os.environ.get("CREW_TEST_PERIOD") or PERIOD), crew.this_host()
    was = handed(os.environ.pop(FOLLOWED, None)) or {"day": None, "tips": {}}
    lasting = crew.Lasting("crew events --follow")
    day = was["day"] or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    seen, said, tips, files, last = {}, {}, {}, {}, {}
    for l in labels:
        if l not in was["tips"]:
            continue
        repo, _ = plan.state_of(fleet, l)
        try:
            files[l], got = first_read(plan, repo, was["tips"][l], day)
        except Refusal as refused:
            why = " ".join(str(refused).split())
            print(
                f"{l}/main: crew can't read where the follow was before it moved ({why}); it follows from the branch as "
                "it stands",
                file=sys.stderr,
                flush=True,
            )
            files.pop(l, None)
            continue
        seen[l], tips[l] = {e["Id"] for e in got}, was["tips"][l]
    try:
        while True:
            again, tick["now"] = tick["now"], False
            followed, follower, new = set(board.labels_here(fleet, here)), None, []
            for l in labels:
                repo, ref = plan.state_of(fleet, l)
                try:
                    if l in followed:
                        follower = follower or board.follower_here()
                    if follow_fetches(l, followed, follower, None if again else last.get(l), time.monotonic(), period):
                        last[l] = time.monotonic()
                        plan.tip_of(repo, ref, fresh=True)
                    tip = plan.tip_here(repo, ref)
                    tip is not None or fail(f"its tip in crew's cache of {repo} can't be read")
                    if l in seen and tip == tips.get(l):
                        continue
                    listing = plan.blobs_at(repo, tip, "runs/") if tip else {}
                    changed = changed_files(files.get(l, {}), listing, day)
                    got = [e for t in plan.cat_file(repo, [listing[p] for p in changed]) for e in parse(t or "")]
                except Refusal as refused:
                    why = " ".join(str(refused).split())
                    if said.get(l) != why:
                        print(f"{l}/main did not answer: {why}", file=sys.stderr, flush=True)
                    said[l] = why
                    continue
                said.pop(l, None)
                if l in seen:
                    new += fresh(seen[l], got)
                seen[l], tips[l], files[l] = seen.get(l, set()) | {e["Id"] for e in got}, tip, listing
            for e in fresh((), new):
                if not about or names(e, about):
                    print(line(e), flush=True)
            lasting.look(
                sys.argv[1:], lambda: {FOLLOWED: json.dumps({"day": day, "tips": {l: t for l, t in tips.items() if t}})}
            )
            time.sleep(1)
    except KeyboardInterrupt:
        pass


def followed(obj):
    return not obj.startswith(UNFOLLOWED)


def named_by(entries):
    """The entries naming each object, {object: [entry]}, as names() reads them: one index for many lineages."""
    out = {}
    for e in entries:
        for o in dict.fromkeys(objects(e)):
            out.setdefault(o, []).append(e)
    return out


def lineage(entries, start, index=None):
    """One object's history, the walk crew trace prints and the lineage page shows: every entry naming it, the entries
    of what it came from (an entry's From) and of what came from it (the On of an entry whose From names it), until
    nothing is added; sorted by time, then Id. index, when given, is named_by(entries), made once for many starts."""
    index = named_by(entries) if index is None else index
    objs, chosen = {start}, {}
    while True:
        before = (len(objs), len(chosen))
        for o in list(objs):
            for e in index.get(o, ()):
                chosen[e["Id"]] = e
        for e in list(chosen.values()):
            # What it came from. Where a unit or chore moved from says where it was, not what it came from.
            objs.update(
                f
                for f in e["From"]
                if followed(f) and not (e.get("Act") in ("unit.move", "chore.move") and f.startswith("bolt/"))
            )
            # What came from it. A proposal reached from one of its changes is that change's origin: the rest of what
            # it applied is its siblings' history, so a proposal is followed forward only when the trace starts there.
            if any(f in objs and (not f.startswith("proposal/") or f == start) for f in e["From"]):
                objs.update(o for o in e["On"] if followed(o))
        if (len(objs), len(chosen)) == before:
            break
    return sorted(chosen.values(), key=lambda e: (e["At"], e["Id"]))


def trace(fleet, a):
    """One object's history, as lineage() walks it. A bare name is tried as a unit, then a chore, then a bolt, then a
    signal."""
    found, missing = gather(fleet, labels_for(fleet, a.label), "0000-00-00")
    start, candidates = trace_start(found, a.object)
    if start is None:
        for h, why in missing.items():
            print(f"{h} did not answer: {why}", file=sys.stderr)
        sys.exit(
            f"no entry names {' or '.join(candidates)}"
            + (f" ({' and '.join(missing)} could not be read)" if missing else "")
        )
    for e in lineage(found, start):
        print(line(e, zoe=True))
    for h, why in missing.items():
        print(f"{h} did not answer: {why}")


def trace_start(found, obj):
    """The object a trace starts from, or None, and the names it was looked for by: a typed one as it is, a bare name
    as a unit, then a chore, then a bolt, then a signal, the first that an entry names; a signal's short id starts from
    the signal it numbers, refused when the entries name more than one."""
    candidates = [obj] if obj.startswith(KINDS) else [f"{k}{obj}" for k in ("unit/", "chore/", "bolt/", "signals/")]
    for c in candidates:
        hits = sorted({o for e in found for o in objects(e) if meant(o, c)})
        len(hits) < 2 or fail(f"{c} names {len(hits)} signals: {', '.join(hits)}; give the full id of one")
        if hits:
            return hits[0], candidates
    return None, candidates


# ------------------------------------------------------------------------------------------------- command

OBJECT = (
    "a typed name, unit/<unit>, bolt/<bolt>, signals/<id> and the rest, where a signal's <id> is its full id, "
    "<capture>/<NN>-<slug>, or its short one, <capture>/<NN>"
)


def parser():
    ap = argparse.ArgumentParser(prog="crew", add_help=False)
    sub = ap.add_subparsers(dest="cmd", required=True)
    x = sub.add_parser("emit")
    x.add_argument("--label", required=True)
    x.add_argument("--act", required=True)
    x.add_argument("--on", action="append", default=[])
    x.add_argument("--from", dest="frm", action="append", default=[])
    x.add_argument("--commit", action="append", default=[])
    x.add_argument("--why")
    x.add_argument("--refused")
    x.add_argument("--field", action="append", default=[], help="K=V, one of " + " ".join(EXTRA))
    x.add_argument("--id")
    sub.add_parser("session")
    x = sub.add_parser("events")
    x.add_argument("--label")
    x.add_argument("--about", metavar="object", help=OBJECT)
    x.add_argument("--since")
    x.add_argument("--follow", action="store_true")
    x.add_argument("--push", action="store_true")
    x.add_argument("--json", action="store_true")
    x = sub.add_parser("trace")
    x.add_argument("object", help=OBJECT + "; a bare name is tried as a unit, then a chore, a bolt and a signal")
    x.add_argument("--label")
    return ap


def main(argv):
    ap = parser()
    crew.answer_usage(ap, argv)
    a = ap.parse_args(argv)
    if a.cmd == "emit":
        extra = dict(f.split("=", 1) for f in a.field if "=" in f)
        eid = emit(
            a.label,
            a.act,
            a.on,
            a.frm,
            a.commit,
            a.why,
            a.refused,
            eid=a.id,
            **{k: v for k, v in extra.items() if k in EXTRA},
        )
        if eid:
            print(eid)
        return
    if a.cmd == "session":
        print(session() or "")
        return
    fleet = crew.load()
    (events if a.cmd == "events" else trace)(fleet, a)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Refusal as e:
        sys.exit(str(e))

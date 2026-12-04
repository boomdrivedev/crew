"""Crew calls never pile up (drive-state "Crew calls never pile up"; concurrent-crew-calls-never-pile-up), against git,
recutils and flock run for real in a scratch directory, each case naming what assumes it. Read on chuck-herdr-alpha on
2026-12-03 at 23:39Z, crew 0.41.11 and 0.41.12: load 137 on 16 cores, 36 `crew tell`, 12 `crew fix`, 10 `crew unit`
and 8 `crew chore` running, many past an hour, and 62 `recfix --check` children, every write checking each file it
committed whole, a day of the run record and requests.rec among them, and every refused push checking them again.

Twelve processes on one host each push a run-record entry, as `crew tell` does (record.emit, record.reach, plan.land),
to a branch whose day file holds three thousand entries: every one ends within the bound and its entry lands, no push
of theirs is refused, since a host's writes to one branch take their turns (plan.one_writer) each on the tip the one
before pushed (plan.newest_here), and recfix is given only the entries each write added, never the day (plan.checked,
plan.file_check). A command that holds the branch's turn keeps every other write of the host waiting at most
plan.WRITE_WAIT, then refused naming it, nothing written, while a read of the drive's plan answers at once
(plan.tip_of, plan.read). A blob of the drive's plan or a runner's file is checked once on the host, whoever reads it
first, the other readers waiting for its verdict, by the records changed since the newest of that file that passed, and
never again by any read (plan.read_checked, plan.first_reader, plan.read, plan.runners). A recfix that does not end is ended
at plan.RECFIX_FOR and its file refused as unread (plan.recfix). And, read by wldn-design on the same host the same day,
a `crew tell` whose message had arrived ran one recfix after another for 4 to 92 minutes, its entry's push carrying
every entry the host kept, each commit checking the day whole: a delivered tell now ends in moments, the kept entries
and its own checked once (plan.chained), or at once where another command holds the turn, which carries its entry
(record.reach, plan.one_writer without wait)."""
import datetime
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time

import pytest

import crew
import plan
import record
from crew import Refusal

REPO, LABEL, HOST = "WilldanGroup/crew-state", "wldn", "chuck-herdr-alpha"
LIB = pathlib.Path(plan.__file__).resolve().parent
CALLS = 12
SEEDED = 3000
# The bound each call ends within, in seconds: a host under heavy load still holds it (tests.8), where a write checking
# the day whole, two seconds of recfix each try on this file, and replayed on every push its neighbours refused, does not.
BOUND = 120


def git(where, *args, input=None):
    r = subprocess.run(["git", "-C", str(where), *args], capture_output=True, text=True, input=input)
    assert r.returncode == 0, f"git {' '.join(args)}: {r.stderr.strip()}"
    return r.stdout.strip()


def today():
    return datetime.datetime.now(datetime.timezone.utc).date().isoformat()


def entry(n, at):
    return (f"Id: {at.replace('-', '')}T000000Z-{n:06d}-{HOST}-1-{n}\nAt: {at}T00:00:00Z\nHost: {HOST}\nBy: wldn-ops\n"
            f"Act: tell\nOn: agent/wldn-planner\nWhy: tell wldn-planner\nChars: {n}\n")


@pytest.fixture
def recfix_log(tmp_path, monkeypatch):
    """recfix on the path as a shim that notes how many bytes each check is given, then runs the real one on them."""
    real = shutil.which("recfix") or ""
    assert real, "recfix is on crew's shell's path"
    shim = tmp_path / "shim"
    shim.mkdir()
    log = tmp_path / "recfix.log"
    (shim / "recfix").write_text(f'#!/bin/sh\nf=$(mktemp)\ncat > "$f"\nwc -c < "$f" >> "{log}"\n"{real}" "$@" < "$f"\n'
                                 's=$?\nrm -f "$f"\nexit $s\n')
    (shim / "recfix").chmod(0o755)
    monkeypatch.setenv("PATH", f"{shim}{os.pathsep}{os.environ['PATH']}")
    log.write_text("")
    return lambda: [int(l) for l in log.read_text().split()]


@pytest.fixture
def branch(tmp_path, monkeypatch):
    """A bare repository standing for WilldanGroup/crew-state on GitHub, its wldn/main holding a plan and this host's day
    of the run record with three thousand entries; crew's cache, the run record and this command's reading in scratch."""
    bare = tmp_path / "crew-state.git"
    git(tmp_path, "init", "-q", "--bare", str(bare))
    seed = tmp_path / "seed"
    git(tmp_path, "init", "-q", str(seed))
    (seed / "plan.rec").write_text(plan.HEADER)
    days = seed / "runs" / HOST  # the day this host's entries go in, as it stands by evening
    days.mkdir(parents=True)
    (days / f"{today()}.rec").write_text(record.DESCRIPTOR + "\n".join(entry(n, today()) for n in range(SEEDED)))
    git(seed, "add", "plan.rec", "runs")
    git(seed, "commit", "-q", "-m", "seed (chuck@deneb)")
    git(seed, "push", "-q", str(bare), f"HEAD:refs/heads/{LABEL}/main")
    cfg = {"bare": str(bare), "cache": str(tmp_path / "cache"), "root": str(tmp_path / "crew")}
    monkeypatch.setattr(plan, "url", lambda repo: cfg["bare"])
    monkeypatch.setattr(plan, "CACHE", pathlib.Path(cfg["cache"]))
    monkeypatch.setattr(plan, "READ", plan.Reading())
    monkeypatch.setattr(record, "ROOT", pathlib.Path(cfg["root"]))
    monkeypatch.setattr(crew, "this_host", lambda: HOST)
    return cfg


# One crew command of the host's, as a process of its own: crew's modules pointed at the scratch branch, an entry
# written and pushed as `crew tell` writes and pushes its tell's, and what it did printed: its entry's id and how many
# times a push of its was refused and replayed.
CALL = """
import json, pathlib, sys
cfg = json.loads(sys.argv[1])
sys.path.insert(0, cfg["lib"])
import crew, plan, record
plan.url = lambda repo: cfg["bare"]
plan.CACHE = pathlib.Path(cfg["cache"])
record.ROOT = pathlib.Path(cfg["root"])
crew.this_host = lambda: cfg["host"]
crew.load = lambda: {"drives": {cfg["label"]: {"label": cfg["label"], "state": cfg["repo"]}}}
plan.state_of = lambda fleet, label: (cfg["repo"], label + "/main")
replays, wait = [], plan.replay_wait
plan.replay_wait = lambda n, draw: replays.append(n) or wait(n, draw)
eid = record.emit(cfg["label"], "tell", ["agent/wldn-planner"], why="tell wldn-planner", Chars=int(sys.argv[2]))
print(json.dumps({"eid": eid, "replays": len(replays)}))
"""


def test_twelve_calls_at_once_each_end_within_the_bound_their_entries_landed_none_refused_and_none_checking_the_day(branch, recfix_log, tmp_path):
    """drive-state "Many calls at once on one host": record.emit, record.reach and plan.land as crew tell runs them,
    side by side on one host (state.1, plan.1 as this fix departs from it, code.9)."""
    cfg = dict(branch, lib=str(LIB), host=HOST, label=LABEL, repo=REPO)
    env = dict(os.environ, CREW_SESSION="", CREW_AGENT="wldn-ops")
    started = time.monotonic()
    calls = [subprocess.Popen([sys.executable, "-c", CALL, json.dumps(cfg), str(n)], env=env, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, text=True) for n in range(CALLS)]
    ended, said = [], []
    for c in calls:
        out, err = c.communicate(timeout=BOUND)
        ended.append(time.monotonic() - started)
        assert c.returncode == 0 and not err.strip(), err
        said.append(json.loads(out))
    assert max(ended) < BOUND
    assert [s["replays"] for s in said] == [0] * CALLS
    tip = git(branch["bare"], "rev-parse", f"{LABEL}/main")
    day = git(branch["bare"], "show", f"{tip}:runs/{HOST}/{today()}.rec")
    assert all(s["eid"] and f"Id: {s['eid']}" in day for s in said)
    assert git(branch["bare"], "rev-list", "--count", f"{LABEL}/main") == str(1 + CALLS)  # one commit an entry, nothing twice
    seeded = len(record.DESCRIPTOR) + SEEDED * len(entry(0, today()))
    given = recfix_log()
    assert given and max(given) < seeded // 100  # each check is a part of an entry's size, never the day's
    assert subprocess.run(["recfix", "--check"], input=day, text=True, capture_output=True).returncode == 0


HOLD = """
import json, pathlib, sys
cfg = json.loads(sys.argv[-1])  # after the command's words, which the lock names its holder by
sys.path.insert(0, cfg["lib"])
import plan
plan.CACHE = pathlib.Path(cfg["cache"])
with plan.one_writer(cfg["repo"], cfg["label"] + "/main"):
    print("held", flush=True)
    sys.stdin.read()
"""


def test_a_write_behind_one_that_does_not_end_is_refused_naming_it_while_a_read_answers_at_once(branch, monkeypatch):
    """drive-state "A write behind one that does not end" and "A read while a write holds its turn": plan.one_writer,
    plan.land, plan.tip_of and plan.read (state.1, read.1, code.9)."""
    cfg = dict(branch, lib=str(LIB), label=LABEL, repo=REPO)
    holder = subprocess.Popen([sys.executable, "-c", HOLD, "unit", "add", json.dumps(cfg)], stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, text=True)
    try:
        assert holder.stdout.readline().strip() == "held"
        started = time.monotonic()
        tip = plan.tip_of(REPO, f"{LABEL}/main", fresh=True)
        assert plan.read(REPO, f"{LABEL}/main", tip).bolts() == []
        assert time.monotonic() - started < 10  # a read takes no turn: well inside even the shortened wait below
        monkeypatch.setattr(plan, "WRITE_WAIT", 1.0)
        made = []
        started = time.monotonic()
        with pytest.raises(Refusal) as e:
            plan.land(REPO, f"{LABEL}/main", "plan.rec", lambda t: made.append(t) or (plan.HEADER, "plan: x (wldn-ops)"))
        assert 1.0 <= time.monotonic() - started < 10
        assert made == []
        said = str(e.value)
        assert said.startswith(f"another crew command on this host is writing {LABEL}/main of {REPO}, process {holder.pid} "
                               "(crew unit add) writing since ")
        assert said.endswith(", and this write waited 1 s for its turn, the most a write waits: nothing was written")
        assert git(branch["bare"], "rev-parse", f"{LABEL}/main") == tip
    finally:
        holder.stdin.close()
        holder.wait(timeout=BOUND)
    sha = plan.land(REPO, f"{LABEL}/main", "plan.rec", lambda t: (plan.HEADER + "\nUnit: b\nRepo: k\nIntent: i\n", "plan: b (wldn-ops)"))
    assert git(branch["bare"], "rev-parse", f"{LABEL}/main") == sha


def test_a_write_that_waited_its_turn_is_made_on_the_tip_the_one_before_pushed(branch):
    """plan.newest_here: a command holding a tip from before another write of the host pushed takes its turn on the
    cache's mark of that push, so its own push is not refused (state.1)."""
    old = plan.tip_of(REPO, f"{LABEL}/main")
    plan.READ = plan.Reading()
    first = plan.land(REPO, f"{LABEL}/main", "plan.rec", lambda t: (plan.HEADER + "\nUnit: a\nRepo: k\nIntent: i\n", "plan: a (wldn-ops)"))
    plan.READ = plan.Reading()
    plan.READ.keep_tip(REPO, f"{LABEL}/main", old)  # this command read the branch before the first write pushed
    tips = []
    second = plan.land(REPO, f"{LABEL}/main", "plan.rec",
                       lambda t: tips.append(t) or (plan.HEADER + "\nUnit: a\nRepo: k\nIntent: i\n\nUnit: b\nRepo: k\nIntent: j\n", "plan: b (wldn-ops)"))
    assert tips == [first]
    assert git(branch["bare"], "rev-parse", f"{second}^") == first


def places(n):
    return ("%rec: Place\n%key: Request\n%type: Request int\n%type: At date\n%mandatory: Request Place At Status\n"
            "%allowed: Request Place At Status\n\n" + "\n".join(f"Request: {i}\nPlace: change--u{i}\nAt: 2026-12-03T00:00:00Z\n"
                                                                 f"Status: running\n" for i in range(1, n + 1)))


def test_a_runners_file_read_again_is_checked_by_what_changed_since_it_last_passed(branch, recfix_log):
    """drive-state "A runner's file read again": plan.read_checked, as plan.runners reads each host's files (read.1,
    state.4: what passed is a derived cache, remade whenever it is missing)."""
    ref = f"{LABEL}/runner/{HOST}"
    text = places(450)
    plan.cat_file(REPO, [])  # crew's cache of the repository, which a read of the runner's branch has made
    git(plan.cache(REPO), "hash-object", "-w", "--stdin", input=text)
    plan.read_checked(REPO, ref, "places.rec", text)
    first = recfix_log()
    assert len(first) == 3  # read whole the first time, in parts of plan.RECFIX_RECORDS
    plan.read_checked(REPO, ref, "places.rec", text)
    assert recfix_log() == first  # the text that passed is not checked again
    more = text + "\nRequest: 451\nPlace: change--u451\nAt: 2026-12-03T00:00:00Z\nStatus: done\n"
    git(plan.cache(REPO), "hash-object", "-w", "--stdin", input=more)
    plan.read_checked(REPO, ref, "places.rec", more)
    given = recfix_log()[len(first):]
    assert len(given) == 1 and given[0] < 400  # the descriptor and the one record that changed
    bad = more + "\nRequest: 452\nPlace: change--u452\nAt: 2026-12-03T00:00:00Z\n"
    with pytest.raises(Refusal, match="^places.rec fails recfix --check: places.rec: ?[0-9]+: error: mandatory field 'Status'"):
        plan.read_checked(REPO, ref, "places.rec", bad)
    line = int(re.search(r"places.rec: ?([0-9]+):", str(pytest.raises(Refusal, plan.read_checked, REPO, ref, "places.rec", bad).value)).group(1))
    assert bad.split("\n")[line - 1] == "Request: 452"


def test_a_check_that_does_not_end_is_ended_and_its_file_refused_as_unread(tmp_path, monkeypatch):
    """drive-state "A check that does not end": plan.recfix, bounded by plan.RECFIX_FOR (read.1, code.9)."""
    shim = tmp_path / "slow"
    shim.mkdir()
    (shim / "recfix").write_text("#!/bin/sh\nexec sleep 30\n")
    (shim / "recfix").chmod(0o755)
    monkeypatch.setenv("PATH", f"{shim}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setattr(plan, "RECFIX_FOR", 1.0)
    assert plan.RECFIX_FOR < 30
    started = time.monotonic()
    with pytest.raises(Refusal) as e:
        plan.checked({"plan.rec": plan.HEADER + "\nUnit: u\nRepo: k\nIntent: i\n"}, {"plan.rec": plan.HEADER})
    assert time.monotonic() - started < 10
    assert str(e.value) == "plan.rec could not be checked: recfix --check did not end within 1 s, and was ended"


FLEET = {"drives": {LABEL: {"label": LABEL, "state": REPO, "machine": HOST, "session": LABEL}}}


@pytest.fixture
def delivered(monkeypatch):
    """crew tell to wldn-planner on this host, its reading of the agent and its typing into the pane standing in for
    herdr: the agent idle with no question open, and every prompt typed, so the tell's message is delivered. What was
    typed is kept."""
    typed = []
    monkeypatch.setattr(crew, "load", lambda: FLEET)
    monkeypatch.setattr(plan, "state_of", lambda fleet, label: (REPO, f"{label}/main"))
    monkeypatch.setattr(crew, "waits_on_question", lambda fleet, name: ("idle", False, None))
    monkeypatch.setattr(crew, "kind_role_of", lambda fleet, name: None)
    monkeypatch.setattr(crew, "on_machine", lambda fleet, host, argv, input=None: typed.append(argv) or
                        subprocess.CompletedProcess(argv, 0, "", ""))
    monkeypatch.setenv("CREW_SESSION", "")
    monkeypatch.setenv("CREW_AGENT", "wldn-ops")
    return typed


def test_a_delivered_tell_ends_in_moments_carrying_the_hosts_kept_entries_in_one_check(branch, recfix_log, delivered):
    """drive-state "A delivered tell ends at once": wldn-design's reading on chuck-herdr-alpha of 2026-12-03, each
    stuck `crew tell` with its message already arrived and one recfix child at a time for 4 to 92 minutes: on main, a
    tell's entry push (crew.tell, record.emit, record.reach, plan.land) carried every entry the host had kept from
    refused pushes, one commit each, each checking the day whole, the whole chain again on every replay. Here forty kept
    entries and the tell's own go up as a chain checked once, in one recfix (plan.chained, record.REACH_MOST)."""
    day = record.path_for(LABEL, HOST, today())
    day.parent.mkdir(parents=True)
    day.write_text(record.DESCRIPTOR + "".join(entry(n, today()) + "\n" for n in range(SEEDED, SEEDED + 40)))  # as append writes
    started = time.monotonic()
    assert crew.tell(FLEET, f"{LABEL}-planner", "the planner's words", sender="wldn-ops")
    assert time.monotonic() - started < BOUND / 2
    assert len(delivered) == 1 and delivered[0][-1] == "[crew tell from wldn-ops] the planner's words"
    assert len(recfix_log()) == 1  # the chain's one check, never one a commit or a replay
    tip = git(branch["bare"], "rev-parse", f"{LABEL}/main")
    pushed = record.parse(git(branch["bare"], "show", f"{tip}:runs/{HOST}/{today()}.rec"))
    assert len(pushed) == SEEDED + 41 and [e["Chars"] for e in pushed if "T000000Z-" not in e["Id"]] == ["19"]  # the tell's own, beside those seeded and kept
    assert git(branch["bare"], "rev-list", "--count", f"{LABEL}/main") == str(1 + 41)


HOLD_THEN_REACH = """
import json, pathlib, sys
cfg = json.loads(sys.argv[-1])
sys.path.insert(0, cfg["lib"])
import crew, plan, record
plan.url = lambda repo: cfg["bare"]
plan.CACHE = pathlib.Path(cfg["cache"])
record.ROOT = pathlib.Path(cfg["root"])
crew.this_host = lambda: cfg["host"]
crew.load = lambda: {"drives": {cfg["label"]: {"label": cfg["label"], "state": cfg["repo"]}}}
plan.state_of = lambda fleet, label: (cfg["repo"], label + "/main")
with plan.one_writer(cfg["repo"], cfg["label"] + "/main"):
    print("held", flush=True)
    sys.stdin.read()
print(json.dumps({"pushed": record.reach(cfg["label"], said=True)}), flush=True)  # as plan.write does after its push
"""


def test_a_delivered_tell_whose_turn_another_holds_ends_at_once_and_the_holder_carries_its_entry(branch, recfix_log, delivered,
                                                                                                    monkeypatch):
    """drive-state "A delivered tell ends at once": a tell whose entry's push finds the branch's turn held by another
    command of the host ends without waiting and runs no recfix, its entry in the host's file, and the holder pushes it
    once its turn ends (plan.one_writer without wait, record.reach)."""
    cfg = dict(branch, lib=str(LIB), host=HOST, label=LABEL, repo=REPO)
    env = dict(os.environ, CREW_SESSION="", CREW_AGENT="wldn-planner")
    holder = subprocess.Popen([sys.executable, "-c", HOLD_THEN_REACH, "plan", "approve", json.dumps(cfg)], stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, text=True, env=env)
    try:
        assert holder.stdout.readline().strip() == "held"
        before = git(branch["bare"], "rev-parse", f"{LABEL}/main")
        gits, git_of = [], plan.git
        monkeypatch.setattr(plan, "git", lambda repo, *args, **kw: gits.append(args[0]) or git_of(repo, *args, **kw))
        started = time.monotonic()
        assert crew.tell(FLEET, f"{LABEL}-planner", "words", sender="wldn-ops")
        assert time.monotonic() - started < 10  # no wait for the turn: well inside plan.WRITE_WAIT
        assert recfix_log() == [] and gits == []  # no check, and no fetch or push: the branch is read only with the turn
        assert git(branch["bare"], "rev-parse", f"{LABEL}/main") == before
        (mine,) = [e for e in record.parse(record.path_for(LABEL, HOST, today()).read_text()) if e["Act"] == "tell"]
    finally:
        holder.stdin.close()
    out, _ = holder.communicate(timeout=BOUND)
    assert holder.returncode == 0 and json.loads(out.splitlines()[-1]) == {"pushed": 1}
    tip = git(branch["bare"], "rev-parse", f"{LABEL}/main")
    assert f"Id: {mine['Id']}" in git(branch["bare"], "show", f"{tip}:runs/{HOST}/{today()}.rec")


READ_PLAN = """
import json, pathlib, sys
cfg = json.loads(sys.argv[-1])
sys.path.insert(0, cfg["lib"])
import plan
plan.url = lambda repo: cfg["bare"]
plan.CACHE = pathlib.Path(cfg["cache"])
print(len(plan.read(cfg["repo"], cfg["label"] + "/main", sys.argv[-2]).work()), flush=True)
"""


def plan_pushed(bare, tmp_path, text):
    """Another host's write of the drive's plan, pushed to the branch as it stands; the commit it made."""
    w = tmp_path / f"writer-{len(text)}"
    git(tmp_path, "clone", "-q", "-b", f"{LABEL}/main", str(bare), str(w))
    (w / "plan.rec").write_text(text)
    git(w, "-c", "user.name=w", "-c", "user.email=w@crew.invalid", "commit", "-q", "-am", "plan: units (planner)")
    git(w, "push", "-q", "origin", f"HEAD:{LABEL}/main")
    return git(w, "rev-parse", "HEAD")


def test_a_plan_is_checked_once_on_the_host_whoever_reads_it_first(branch, recfix_log, tmp_path):
    """drive-state "A blob read on the host is checked once": afterthought-design's reading of chuck-herdr-alpha on
    2026-12-03, about 37 recfix at once near load 100, every call checking the drive's files whole wherever the
    follower had not kept their blobs (plan.read, plan.runners): eight commands reading the plan at a tip none has read
    run one check between them, the first reader's, the others reading its verdict; a later tip is checked by the
    records it changed; and the earlier tip is never checked again (plan.read_checked, plan.first_reader; plan.12,
    state.4)."""
    units = "".join(f"\nUnit: u{n}\nRepo: k\nIntent: build u{n}\n" for n in range(400))
    plan_pushed(branch["bare"], tmp_path, plan.HEADER + units)
    tip = plan.tip_of(REPO, f"{LABEL}/main", fresh=True)  # this host's cache holds the tip, as a fetch leaves it
    cfg = dict(branch, lib=str(LIB), label=LABEL, repo=REPO)
    readers = [subprocess.Popen([sys.executable, "-c", READ_PLAN, tip, json.dumps(cfg)], stdout=subprocess.PIPE, text=True)
               for _ in range(8)]
    assert [r.communicate(timeout=BOUND)[0].strip() for r in readers] == ["400"] * 8
    first = recfix_log()
    assert len(first) == 2  # the first reader's check, whole in two parts of 200 units; no other reader's
    assert len(plan.read(REPO, f"{LABEL}/main", tip).work()) == 400 and recfix_log() == first
    plan_pushed(branch["bare"], tmp_path, plan.HEADER + units + "\nUnit: u400\nRepo: k\nIntent: build u400\n")
    later = plan.tip_of(REPO, f"{LABEL}/main", fresh=True)
    assert len(plan.read(REPO, f"{LABEL}/main", later).work()) == 401
    given = recfix_log()[len(first):]
    assert len(given) == 1 and given[0] < len(plan.HEADER) + 200  # the descriptors and the one unit that changed
    assert len(plan.read(REPO, f"{LABEL}/main", tip).work()) == 400 and len(recfix_log()) == len(first) + 1

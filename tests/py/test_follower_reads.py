"""The follower costs nothing while nothing changes (crew-board "A refresh whose sources have not moved reads no file",
"A refresh after a change parses and checks only the records that changed"; main--the-follower-costs-nothing-while-
nothing-changes): the host's follower's reads of a drive's branch and its runners' branches, through what it keeps
between refreshes (plan.Kept), against a state repository held in memory, so each file it reads, each blob it lists and
each record it checks or parses is counted. No process is started; git and recfix stand in here (plan.blobs_at,
plan.cat_file, plan.recfix), recfix's own verdicts being the contract tier's."""
import builtins
import json
import pathlib

import pytest

import plan
import record
import runner

REPO, LABEL, HOST, SINCE = "o/state", "wldn", "deneb", "2026-01-01"
FLEET = {"drives": {LABEL: {"label": LABEL, "state": REPO, "machine": HOST}}, "hosts": {}, "consoles": {}}
ENTRY = "Id: {n}\nAt: 2026-12-03T23:{m:02d}:00Z\nHost: deneb\nBy: wldn-ops\nAct: tell\nOn: agent/wldn-planner\n"


def day(*ns):
    """A day of the run record holding the entries numbered ns."""
    return record.DESCRIPTOR + "\n".join(ENTRY.format(n=f"e{n:05d}", m=n % 60) for n in ns)


def place(n, phase):
    return f"Request: {n}\nPlace: /places/p{n}\nAt: 2026-12-03T17:00:{n:02d}Z\nStatus: {json.dumps({'phase': phase, 'n': n})}\n"


def places(*phases):
    """A runner's places.rec, one place for each phase given, numbered from 1."""
    return runner.PLACES + "\n" + "\n".join(place(n, p) for n, p in enumerate(phases, 1))


class Repo:
    """A state repository in memory: each commit's files by blob, each blob's text; what is read of it counted."""

    def __init__(self):
        self.trees, self.texts, self.listed, self.read, self.checked = {}, {}, [], [], []

    def commit(self, name, files):
        tree = {}
        for path, text in files.items():
            blob = plan.blob_of(text)
            self.texts[blob], tree[path] = text, blob
        self.trees[name * 40] = tree
        return name * 40

    def blobs_at(self, repo, tip, prefix=None):
        self.listed.append(tip)
        return dict(self.trees[tip])

    def cat_file(self, repo, names):
        self.read += names
        return [self.texts.get(n) if ":" not in n else self.texts.get(self.trees[n.split(":")[0]].get(n.split(":", 1)[1]))
                for n in names]

    def recfix(self, text, what):
        self.checked.append((what, text))

    def counted(self):
        return self.listed, self.read, self.checked

    def clear(self):
        self.listed.clear(), self.read.clear(), self.checked.clear()


@pytest.fixture
def repo(monkeypatch, tmp_path):
    r = Repo()
    monkeypatch.setattr(plan, "blobs_at", r.blobs_at)
    monkeypatch.setattr(plan, "cat_file", r.cat_file)
    monkeypatch.setattr(plan, "recfix", r.recfix)
    monkeypatch.setattr(plan, "CACHE", tmp_path / "cache" / "git")  # read_checked's marks of what passed, beside it
    monkeypatch.setattr(plan.READ, "follower", None)
    return r


class Follower:
    """The reads one refresh of the host's follower makes of a drive whose branch and runner's branch are at the tips
    given, as board.Follower.read hands them in (no fetch): its plan, its run record and its runners."""

    def __init__(self, monkeypatch):
        self.kept, self.runner = plan.Kept(), {}
        monkeypatch.setattr(plan, "runner_tips", lambda repo, label, fetch=True: dict(self.runner))

    def refresh(self, state, runner_tip, guard=False):
        plan.READ.memory.clear()
        plan.READ.keep_tip(REPO, f"{LABEL}/main", state)
        self.runner = {HOST: runner_tip}
        plan.READ.follower = self.kept
        saved = builtins.open, pathlib.Path.read_text, pathlib.Path.read_bytes
        if guard:  # nothing is opened: no file of crew's cache, its marks or the run record

            def opened(*a, **k):
                raise AssertionError(f"a refresh whose sources did not move opened {a[0] if a else k}")
            builtins.open = pathlib.Path.read_text = pathlib.Path.read_bytes = opened
        try:
            return (plan.read(REPO, f"{LABEL}/main", state), record.gather(FLEET, [LABEL], SINCE)[0],
                    plan.runners(REPO, LABEL))
        finally:
            builtins.open, pathlib.Path.read_text, pathlib.Path.read_bytes = saved
            plan.READ.follower = None
            self.kept.settle()


def runner_branch(r, name, *phases):
    return r.commit(name, {"runner.rec": runner.RUNNER + f"\nHost: {HOST}\nVersion: 0.6.0\nSince: 2026-12-01T00:00:00Z\n",
                           "places.rec": places(*phases)})


def state_branch(r, name, *ns):
    return r.commit(name, {"plan.rec": plan.HEADER, f"runs/{HOST}/2026-12-03.rec": day(*ns)})


class TestAnUnchangedRefresh:
    def test_a_refresh_whose_branch_and_runners_have_not_moved_reads_no_file_and_checks_nothing(self, repo, monkeypatch):
        f = Follower(monkeypatch)
        state, run = state_branch(repo, "a", *range(50)), runner_branch(repo, "c", "live", "live", "making")
        _, entries, reads = f.refresh(state, run)
        assert reads[HOST]["why"] is None and len(entries) == 50 and len(reads[HOST]["places"]) == 3
        repo.clear()
        _, again, read_again = f.refresh(state, run, guard=True)
        assert repo.counted() == ([], [], []), "a refresh whose sources did not move listed, read or checked a file"
        assert again is entries and read_again[HOST] is reads[HOST], "what the last refresh read was read again"


class TestARunnersReport:
    def test_a_report_that_changes_one_place_reads_only_its_new_blob_and_checks_and_parses_that_place_alone(self, repo, monkeypatch):
        f = Follower(monkeypatch)
        state = state_branch(repo, "a", *range(50))
        _, entries, reads = f.refresh(state, runner_branch(repo, "c", "live", "live", "making"))
        held = f.kept.runner_files[(REPO, f"{LABEL}/runner/{HOST}", "places.rec")]["plan"].recs("Place")
        repo.clear()
        moved = runner_branch(repo, "d", "live", "over", "making")
        _, again, now = f.refresh(state, moved)
        listed, read, checked = repo.counted()
        assert listed == [moved], "a tip that did not move was listed again"
        assert read == [repo.trees[moved]["places.rec"]], "a blob already read was read again, or the old text re-read to check against"
        assert [w for w, _ in checked] == ["places.rec"] and "Request: 2\n" in checked[0][1]
        assert "Request: 1\n" not in checked[0][1] and "Request: 3\n" not in checked[0][1], "an unchanged place was checked again"
        recs = f.kept.runner_files[(REPO, f"{LABEL}/runner/{HOST}", "places.rec")]["plan"].recs("Place")
        assert recs[0] is held[0] and recs[2] is held[2] and recs[1] is not held[1], "an unchanged place was parsed again"
        assert now[HOST]["places"][1]["status"] is reads[HOST]["places"][1]["status"], "an unchanged status was decoded again"
        assert now[HOST]["places"][2]["status"] == {"phase": "over", "n": 2}
        assert again is entries, "the run record was read again though the drive's branch did not move"

    def test_a_report_whose_new_place_fails_its_check_leaves_the_last_text_that_passed_to_check_against(self, repo, monkeypatch):
        f = Follower(monkeypatch)
        state = state_branch(repo, "a", 1)
        f.refresh(state, runner_branch(repo, "c", "live"))
        passed = f.kept.runner_files[(REPO, f"{LABEL}/runner/{HOST}", "places.rec")]["blob"]

        def refuses(text, what):
            if "Request: 2" in text:
                raise plan.Refusal(f"{what} fails recfix --check: no")
        monkeypatch.setattr(plan, "recfix", refuses)
        _, _, now = f.refresh(state, runner_branch(repo, "d", "live", "live"))
        assert "places.rec fails recfix --check" in now[HOST]["why"]
        assert f.kept.runner_files[(REPO, f"{LABEL}/runner/{HOST}", "places.rec")]["blob"] == passed


class TestADriveMove:
    def test_a_day_that_gained_an_entry_parses_that_entry_alone(self, repo, monkeypatch):
        f = Follower(monkeypatch)
        run = runner_branch(repo, "c", "live")
        f.refresh(state_branch(repo, "a", *range(50)), run)
        parsed = []
        entry_of = record.entry_of
        monkeypatch.setattr(record, "entry_of", lambda p: parsed.append(p) or entry_of(p))
        repo.clear()
        moved = state_branch(repo, "b", *range(51))
        _, entries, _ = f.refresh(moved, run)
        assert len(entries) == 51 and [entry_of(p)["Id"] for p in parsed if "Id:" in p] == ["e00050"]
        assert repo.read == [repo.trees[moved][f"runs/{HOST}/2026-12-03.rec"]], "an unmoved file was read again"
        assert repo.checked == [], "a plan whose blob did not move was checked again"


class TestOnceOver:
    def test_a_decision_over_a_kept_list_is_worked_out_once_and_over_any_other_list_each_time(self):
        calls = []

        @record.once_over
        def bolts(entries, act):
            calls.append(len(entries))
            return [e for e in entries if e["Act"] == act]
        kept = record.Gathered([{"Act": "tell"}, {"Act": "bolt.land"}])
        assert bolts(kept, "bolt.land") is bolts(kept, "bolt.land") and calls == [2]
        bolts(kept, "tell")
        assert calls == [2, 2], "the same list asked other words was answered from the first"
        plain = list(kept)
        bolts(plain, "tell"), bolts(plain, "tell")
        assert calls == [2, 2, 2, 2], "a list a caller made was answered from a kept answer"
        kept.append({"Act": "bolt.land"})
        assert len(bolts(kept, "bolt.land")) == 2 and calls[-1] == 3, "a list that grew was answered as it stood"


class TestThisHostsRecord:
    def test_a_day_file_unchanged_is_not_opened_and_one_that_grew_parses_only_what_was_appended(self, tmp_path, monkeypatch):
        f = tmp_path / "2026-12-03.rec"
        f.write_text(day(*range(20)))
        assert [e["Id"] for e in record.day_entries(f)][-1] == "e00019"
        real = builtins.open
        monkeypatch.setattr(builtins, "open", lambda *a, **k: pytest.fail(f"an unchanged day file was opened: {a[0]}"))
        assert len(record.day_entries(f)) == 20
        monkeypatch.setattr(builtins, "open", real)
        with real(f, "a") as out:
            out.write("\n" + ENTRY.format(n="e00020", m=20))
        parsed = []
        entry_of = record.entry_of
        monkeypatch.setattr(record, "entry_of", lambda p: parsed.append(p) or entry_of(p))
        got = record.day_entries(f)
        assert [e["Id"] for e in got] == [f"e{n:05d}" for n in range(21)]
        assert len(parsed) == 1 and "e00020" in parsed[0], "records read before were parsed again"
        assert got == record.parse(f.read_text()), "the kept entries differ from the file parsed whole"

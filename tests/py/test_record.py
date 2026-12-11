"""The run record (record.1 to record.4, the run-record spec): record.emit appending an entry to the host's file of the
day and asking for its push, record.reach saying a push that is refused, record.unpushed giving the entries the branch
lacks with each day's file as the union by Id and record.entry_message each one's commit, record.parse and line reading
and printing entries, the events crew events shows, read from the branch alone, the history crew trace walks, and
the act and objects each plan command's entry names. That a write's commit carries its entry, that a refused push goes
with the host's next, that crew events and crew trace read the branch and ask no host, and that --follow follows the
branch are the state journey's (t-journey-state). A file written is no process, so these are logic cases."""
import json
import os

import pytest

from facts import FLEET, FactsWrite, known, plan_text

import board
import crew
import plan
import record

KIT = "switchboard-kit"
TE = "tenant-environments"
BOX = "chuck-herdr-alpha"
REACH = record.reach  # the push itself, which conftest stands in for in every case


@pytest.fixture
def here(tmp_path, monkeypatch):
    """This host, mac-studio, its run record under tmp_path, and no session unless a case sets one."""
    monkeypatch.setattr(record, "ROOT", tmp_path / "crew")
    monkeypatch.setattr(record, "_session", ...)
    monkeypatch.setattr(crew, "this_host", lambda: "mac-studio")
    monkeypatch.setenv("CREW_SESSION", "")
    monkeypatch.delenv("CREW_AGENT", raising=False)
    return tmp_path / "crew" / "wldn" / "runs" / "mac-studio"


def entry(eid, at, act, on=(), frm=(), **f):
    return dict(dict(Id=eid, At=at, Act=act, On=list(on), From=list(frm), Commit=[]), **f)


class TestEmit:
    def test_an_entry_goes_in_the_hosts_file_of_the_day_after_the_descriptor_naming_who_asked(self, here, monkeypatch):
        monkeypatch.setenv("CREW_AGENT", "wldn-planner")
        monkeypatch.setenv("CREW_SESSION", "chuck-herdr-alpha:sid-1")
        eid = record.emit("wldn", "unit.add", ["unit/a", "queue/switchboard-kit"], frm=["signals/x/01-y"], commit=["r@abc"], why="plan(queue): add a")
        f, = here.glob("*.rec")
        text = f.read_text()
        assert text.startswith(record.DESCRIPTOR) and f.name == f"{eid[:4]}-{eid[4:6]}-{eid[6:8]}.rec" and "-mac-studio-" in eid
        e, = record.parse(text)
        assert (e["By"], e["Session"], e["Host"], e["Act"], e["On"], e["From"], e["Commit"], e["Why"]) == (
            "wldn-planner", "chuck-herdr-alpha:sid-1", "mac-studio", "unit.add", ["unit/a", "queue/switchboard-kit"], ["signals/x/01-y"], ["r@abc"],
            "plan(queue): add a")

    def test_a_landings_submission_number_is_kept_on_its_entry_and_read_back(self, here):
        record.emit("wldn", "bolt.submit", ["bolt/z"], Outcome="queued", Submission="412", Head="a" * 40, Base="b" * 40)
        text = next(here.glob("*.rec")).read_text()
        e, = record.parse(text)
        assert (e["Outcome"], e["Submission"], e["Head"], e["Base"]) == ("queued", "412", "a" * 40, "b" * 40)
        assert "Submission" in text.split("%allowed:", 1)[1].splitlines()[0].split()

    def test_a_lands_request_is_kept_on_its_entry_and_read_back(self, here):
        """run-record "A land crew posts is one entry naming its request"
        (crew-lands-each-bolt-through-flumes-base-place, Decision 4): the land crew posted on the user's send, on its
        bolt.submit marked asked with the card and the head it ticked."""
        record.emit("wldn", "bolt.submit", ["bolt/z"], Outcome="asked", Request="57", Card="req_1", Head="a" * 7)
        text = next(here.glob("*.rec")).read_text()
        e, = record.parse(text)
        assert (e["Outcome"], e["Request"], e["Card"], e["Head"]) == ("asked", "57", "req_1", "a" * 7)
        assert "Request" in text.split("%allowed:", 1)[1].splitlines()[0].split()

    def test_a_card_posts_revision_is_kept_on_its_entry_and_its_keys_entries_are_read_from_every_day(self, here):
        """rail-cards "A card's key is never asked at a revision crew knows spent": a card.post keeps the revision of
        its key it asked, and the host's whole record of one key is read past the days a card's reader keeps
        (cards.DAYS), oldest first, every other key's entries left out, land/b10's among them."""
        here.mkdir(parents=True)
        (here / "2026-09-01.rec").write_text(record.DESCRIPTOR + "\n\n".join([
            "Id: 1\nAt: 2026-09-01T00:00:00Z\nHost: mac-studio\nBy: wldn-ops\nAct: card.post\nKey: land/b1\nCard: req_1",
            "Id: 2\nAt: 2026-09-01T00:01:00Z\nHost: mac-studio\nBy: wldn-ops\nAct: card.post\nKey: land/b10\nCard: req_x",
            "Id: 3\nAt: 2026-09-01T00:02:00Z\nHost: mac-studio\nBy: wldn-ops\nAct: card.close\nCard: req_1\nKey: land/b1\n"]))
        record.emit("wldn", "card.post", ["bolt/b1"], by="wldn-ops", Card="req_2", Key="land/b1", Revision=2)
        assert [(e["Act"], e["Card"], e.get("Revision")) for e in record.key_entries("wldn", "mac-studio", "land/b1")] == [
            ("card.post", "req_1", None), ("card.close", "req_1", None), ("card.post", "req_2", "2")]
        assert "Revision" in next(here.glob("2026-1*.rec")).read_text().split("%allowed:", 1)[1].splitlines()[0].split()
        assert record.key_entries("wldn", "deneb", "land/b1") == []

    def test_a_failed_deploys_words_of_what_the_user_does_are_kept_on_its_entry_and_read_back(self, here):
        record.emit("wldn", "ops.deploy", ["env/srv"], Head="a" * 40, Phase="end", Outcome="failed", Does="read the log; ask ops to offer it again")
        text = next(here.glob("*.rec")).read_text()
        e, = record.parse(text)
        assert (e["Phase"], e["Outcome"], e["Does"]) == ("end", "failed", "read the log; ask ops to offer it again")
        assert "Does" in text.split("%allowed:", 1)[1].splitlines()[0].split()

    def test_a_teams_crossing_names_its_stream_and_its_trace_reads_it_after_the_landing_that_crossed_it(self, here):
        """team.cross, once crw-4's conductor and ops are ended for its crossing (the change
        teams-cross-to-flume-as-their-bolts-land, Decision 3): on team/crw-4, its State the stream."""
        record.emit("madswan", "team.cross", ["team/crw-4"], why="team(crw-4): cross to flume", State="madswan")
        text = next(here.parent.parent.parent.glob("madswan/runs/mac-studio/*.rec")).read_text()
        cross, = record.parse(text)
        assert (cross["Act"], cross["On"], cross["State"]) == ("team.cross", ["team/crw-4"], "madswan")
        assert record.line(cross).endswith("team/crw-4 → Flume stream madswan")
        given = entry("20260101T100000Z-deneb-1-1", "2026-01-01T10:00:00Z", "bolt.give", ["bolt/x", "team/crw-4"])
        assert [e["Act"] for e in record.lineage([cross, given], "team/crw-4")] == ["bolt.give", "team.cross"]

    def test_the_users_entry_names_them_at_this_host_with_no_session(self, here):
        import getpass
        record.emit("wldn", "test.user")
        e, = record.parse(next(here.glob("*.rec")).read_text())
        assert e["By"] == f"{getpass.getuser()}@mac-studio" and "Session" not in e

    def test_a_record_that_cannot_be_written_is_said_once_and_changes_nothing_else(self, here, tmp_path, capsys):
        (tmp_path / "crew").mkdir()
        (tmp_path / "crew").chmod(0o555)
        try:
            assert record.emit("wldn", "state.init", ["plan/wldn"]) is None
        finally:
            (tmp_path / "crew").chmod(0o755)
        err = capsys.readouterr().err.strip().splitlines()
        assert len(err) == 1 and err[0].startswith(f"crew: the run record at {tmp_path}/crew/wldn/runs/mac-studio/") and "could not be written" in err[0]

    def test_an_entry_is_pushed_to_its_branch_before_emit_returns(self, here, pushed):
        assert record.emit("wldn", "tell", ["agent/wldn-planner"], Chars="5") and pushed == ["wldn"]
        assert record.emit(None, "tell") is None and pushed == ["wldn"]

    def test_a_push_that_is_refused_is_said_once_and_emit_still_returns_its_id(self, here, monkeypatch, capsys):
        monkeypatch.setattr(record, "reach", REACH)
        monkeypatch.setattr(crew, "load", lambda: FLEET)
        monkeypatch.setattr(plan, "state_of", lambda fleet, label: ("WilldanGroup/crew-state", f"{label}/main"))

        def unreachable(repo, ref, fresh=False):
            raise crew.Refusal(f"could not fetch {ref} of {repo} over https: fatal: unable to access\n'https://github.com/': timed out")
        monkeypatch.setattr(plan, "tip_of", unreachable)
        eid = record.emit("wldn", "stage.start", ["stage/a/construct"])
        assert eid and [e["Id"] for e in record.parse(next(here.glob("*.rec")).read_text())] == [eid]
        assert capsys.readouterr().err.splitlines() == [
            f"crew: entry {eid} did not reach wldn/main of WilldanGroup/crew-state: could not fetch wldn/main of WilldanGroup/crew-state "
            "over https: fatal: unable to access 'https://github.com/': timed out; mac-studio keeps it and pushes it with its next entry"]

    def test_an_entry_emitted_without_its_push_is_in_the_hosts_file_and_nothing_is_pushed(self, here, pushed):
        """crew drive set's drive.set, appended before the drive's branch exists (a-drive-set-loses-no-drive-and-no-record,
        Decision 3): the entry is written and its id returned, and no push is asked."""
        eid = record.emit("wldn", "drive.set", ["drive/wldn"], why="set drives.wldn", push=False)
        assert eid and [e["Id"] for e in record.parse(next(here.glob("*.rec")).read_text())] == [eid]
        assert pushed == []

    def test_a_push_said_and_refused_is_said_once_and_goes_on(self, here, monkeypatch, capsys):
        """crew drive set's last push (Decision 5): with said and no entry just written, a refused push is said once on
        standard error, naming the branch and that the host keeps what it holds, and returns None, raising nothing."""
        monkeypatch.setattr(record, "reach", REACH)
        monkeypatch.setattr(crew, "load", lambda: FLEET)
        monkeypatch.setattr(plan, "state_of", lambda fleet, label: ("WilldanGroup/crew-state", f"{label}/main"))

        def unreachable(repo, ref, fresh=False):
            raise crew.Refusal(f"could not fetch {ref} of {repo} over https: fatal: unable to access\n'https://github.com/': timed out")
        monkeypatch.setattr(plan, "tip_of", unreachable)
        assert record.reach("wldn", None, said=True) is None
        assert capsys.readouterr().err.splitlines() == [
            "crew: nothing reached wldn/main of WilldanGroup/crew-state: could not fetch wldn/main of WilldanGroup/crew-state "
            "over https: fatal: unable to access 'https://github.com/': timed out; mac-studio keeps what it holds and pushes it "
            "with its next entry"]

    def test_a_push_by_hand_that_is_refused_is_the_commands_refusal(self, here, monkeypatch):
        monkeypatch.setattr(record, "reach", REACH)

        def missing():
            raise crew.Refusal("/x/teams.json is missing; the machine's configuration writes it")
        monkeypatch.setattr(crew, "load", missing)
        with pytest.raises(crew.Refusal, match="^nothing reached wldn/main: /x/teams.json is missing"):
            record.reach("wldn")

    def test_a_refused_writes_waits_grow_from_half_a_second_and_stay_within_their_bound(self):
        """plan.replay_wait (state.1, code.9): each replay waits at least as long as the one before, from half a second
        up to eight, each wait drawn over its upper half so writers refused at one moment replay apart, and the whole
        wait is 23.5 s at most whatever is drawn."""
        waits = plan.REPLAY_WAITS
        assert plan.REPLAYS == len(waits) == 6 and waits[0] == 0.5 and max(waits) == 8
        assert all(a <= b for a, b in zip(waits, waits[1:])) and waits[0] < waits[-1] and sum(waits) == 23.5
        assert [plan.replay_wait(n, 0.0) for n in range(plan.REPLAYS)] == [0.25, 0.5, 1.0, 2.0, 4.0, 4.0]
        highs = [plan.replay_wait(n, 0.999999) for n in range(plan.REPLAYS)]
        assert all(w * 0.99 < h < w for w, h in zip(waits, highs)) and sum(highs) < 23.5

    def test_a_branch_that_keeps_moving_is_outwaited_then_its_entry_is_kept_for_the_hosts_next_push(self, here, monkeypatch, capsys):
        """plan.land on madswan/main of 2026-10-27, nineteen commits in two minutes (state.1, record.2): each refused
        push waits a growing moment before the branch is fetched afresh, the last refusal waiting for nothing, and a
        branch that moved before every push refuses the write naming the wait; record.reach says so once and keeps the
        entry, and the next push, once the branch takes it, carries it."""
        import types
        monkeypatch.setattr(record, "reach", REACH)
        monkeypatch.setattr(crew, "load", lambda: FLEET)
        monkeypatch.setattr(plan, "state_of", lambda fleet, label: ("WilldanGroup/crew-state", f"{label}/main"))
        monkeypatch.setattr(plan, "READ", plan.Reading())
        events, branch, made = [], {"tip": "t0", "busy": True}, []

        def tip_of(repo, ref, fresh=False):
            events.append("fetch" if fresh else "read")
            if fresh and branch["busy"]:  # another writer's commit landed while this one waited
                branch["tip"] = f"t{int(branch['tip'][1:]) + 1}"
            return branch["tip"]

        def git(repo, *args, input=None, env=None, check=True):
            if args[0] == "push":
                events.append("push")
                return types.SimpleNamespace(returncode=1 if branch["busy"] else 0, stdout="",
                                             stderr="! [rejected] wldn/main (fetch first)" if branch["busy"] else "")
            return ""
        monkeypatch.setattr(plan, "tip_of", tip_of)
        monkeypatch.setattr(plan, "git", git)
        monkeypatch.setattr(plan, "show", lambda repo, tip, path: None)
        monkeypatch.setattr(plan, "checked", lambda files, was=None: None)
        monkeypatch.setattr(plan, "commit", lambda repo, parent, files, message: made.append(files) or f"c-{parent}")
        monkeypatch.setattr(plan.time, "sleep", lambda s: events.append(s))
        monkeypatch.setattr("random.random", lambda: 0.5)
        eid = record.emit("wldn", "card.close", ["proposal/170"])
        waits = [w * 0.75 for w in plan.REPLAY_WAITS]
        # the entry's push reads the branch once it has its turn (plan.land without wait), then pushes
        assert events == ["read", *[e for w in waits for e in ("push", w, "fetch")], "push", "fetch"]
        assert capsys.readouterr().err.splitlines() == [
            f"crew: entry {eid} did not reach wldn/main of WilldanGroup/crew-state: wldn/main of WilldanGroup/crew-state kept moving: "
            f"the write was applied 7 times, waiting {sum(waits):.1f} s in all between them, and each push was refused; mac-studio keeps "
            "it and pushes it with its next entry"]
        assert [e["Id"] for e in record.parse(next(here.glob("*.rec")).read_text())] == [eid]
        branch["busy"], events[:], made[:] = False, [], []
        # after its push, the push looks once more, at the tip it pushed, for entries appended meanwhile (record.reach)
        assert record.reach("wldn") == 1 and events == ["read", "read", "push", "read"]
        (files,) = made
        assert [e["Id"] for e in record.parse(next(iter(files.values())))] == [eid]

    def test_a_fetchs_tip_is_read_from_the_caches_files_with_no_git_after_the_fetch(self, monkeypatch, tmp_path):
        """The host's follower fetches on its clock, and the tip a fetch moved is read from the cache's files
        (plan.tip_here), so the clock's fetch starts nothing beside git's fetch (plan.12's reading of 2026-10-28)."""
        import types
        calls = []
        (tmp_path / "WilldanGroup/crew-state.git/refs/crew/wldn").mkdir(parents=True)
        (tmp_path / "WilldanGroup/crew-state.git/HEAD").write_text("ref: refs/heads/main\n")
        (tmp_path / "WilldanGroup/crew-state.git/refs/crew/wldn/main").write_text("d" * 40 + "\n")
        monkeypatch.setattr(plan, "CACHE", tmp_path)
        monkeypatch.setattr(plan, "git", lambda repo, *args, input=None, env=None, check=True: calls.append(args[0]) or types.SimpleNamespace(
            returncode=0, stdout="", stderr=""))
        monkeypatch.setattr(plan, "READ", plan.Reading())
        assert plan.tip_of("WilldanGroup/crew-state", "wldn/main") == "d" * 40 and calls == ["fetch"]

    def test_a_fetch_that_lost_the_caches_ref_to_another_command_on_this_host_is_made_again(self, monkeypatch, tmp_path):
        """Every act pushes its entry, so two commands on one host fetch the branch into crew's cache side by side, and
        git refuses the one whose ref the other moved meanwhile: it fetches again, and refuses only what is no race."""
        import types
        calls = []
        monkeypatch.setattr(plan, "CACHE", tmp_path)  # no cache's files hold the ref, so its tip is asked of git

        def git(repo, *args, input=None, env=None, check=True):
            calls.append(args[0])
            if args[0] == "rev-parse":
                return "c" * 40
            lost = calls.count("fetch") < 3
            return types.SimpleNamespace(returncode=1 if lost else 0, stdout="", stderr=(
                "error: cannot lock ref 'refs/crew/wldn/main': is at aaaa but expected bbbb" if lost else ""))
        monkeypatch.setattr(plan, "git", git)
        monkeypatch.setattr(plan, "READ", plan.Reading())
        monkeypatch.setattr(plan.time, "sleep", lambda s: None)
        assert plan.tip_of("WilldanGroup/crew-state", "wldn/main") == "c" * 40 and calls == ["fetch", "fetch", "fetch", "rev-parse"]

        def refused(repo, *args, input=None, env=None, check=True):
            calls.append(args[0])
            return types.SimpleNamespace(returncode=128, stdout="", stderr="fatal: unable to access 'https://github.com/': timed out")
        calls.clear()
        monkeypatch.setattr(plan, "git", refused)
        with pytest.raises(crew.Refusal, match="^could not fetch wldn/main of WilldanGroup/crew-state over https: fatal: unable"):
            plan.tip_of("WilldanGroup/crew-state", "wldn/main", fresh=True)
        assert calls == ["fetch"]

    def test_the_entries_of_one_second_sort_as_they_were_made_whichever_process_made_each(self):
        import datetime
        t = datetime.datetime(2026, 10, 19, 1, 49, 46, 120000, tzinfo=datetime.timezone.utc)
        post = entry(record.entry_id(t, BOX, 99891, 1), "2026-10-19T01:49:46Z", "card.post", Card="req_1", Key="batch/2", By="wldn-planner")
        close = entry(record.entry_id(t + datetime.timedelta(milliseconds=400), BOX, 352, 1), "2026-10-19T01:49:46Z", "card.close",
                      Card="req_1", Key="batch/2", By="wldn-planner")
        assert post["Id"].startswith("20261019T014946Z-120000-")
        assert [e["Act"] for e in sorted([close, post], key=lambda e: (e["At"], e["Id"]))] == ["card.post", "card.close"]

    def test_a_commits_subject_is_its_entrys_why_without_the_agent(self):
        assert record.subject("plan(b): add x (chuck@mac-studio)\n\nbody") == "plan(b): add x"


class TestUnpushed:
    A, B, C = "20261012T100000Z-mac-studio-1-1", "20261012T100000Z-mac-studio-1-2", "20261012T100000Z-mac-studio-1-3"

    def write(self, here, day, *ids):
        here.mkdir(parents=True, exist_ok=True)
        (here / f"{day}.rec").write_text(record.DESCRIPTOR + "".join(f"\nId: {i}\nAt: {day}T10:00:00Z\nAct: x\n" for i in ids))

    def test_the_entries_the_branch_lacks_come_oldest_first_each_file_holding_those_before_it(self, here):
        self.write(here, "2026-10-12", self.C, self.A, self.B)
        branch = record.DESCRIPTOR + f"\nId: {self.A}\nAt: 2026-10-12T10:00:00Z\nAct: x\n"
        chain, newest = record.unpushed("wldn", lambda path: branch if path == "runs/mac-studio/2026-10-12.rec" else None)
        assert [(eid, path) for eid, _, path, _ in chain] == [(self.B, "runs/mac-studio/2026-10-12.rec"), (self.C, "runs/mac-studio/2026-10-12.rec")]
        assert newest == self.C and chain[0][1].startswith(f"Id: {self.B}\n")
        assert [[e["Id"] for e in record.parse(text)] for *_, text in chain] == [[self.A, self.B], [self.A, self.B, self.C]]
        assert all(text.startswith(record.DESCRIPTOR) for *_, text in chain)

    def test_nothing_is_left_when_the_branch_holds_every_entry(self, here):
        self.write(here, "2026-10-12", self.A, self.B)
        assert record.unpushed("wldn", lambda path: (here / "2026-10-12.rec").read_text())[0] == []

    def test_days_before_the_newest_pushed_are_not_looked_at(self, here):
        self.write(here, "2026-10-10", "20261010T100000Z-mac-studio-1-1")
        self.write(here, "2026-10-12", self.A)
        record.mark_carried("wldn", "20261011T000000Z-mac-studio-9-9")
        assert [eid for eid, *_ in record.unpushed("wldn", lambda path: None)[0]] == [self.A]

    def test_a_host_that_lost_its_record_keeps_the_branchs_entries_beside_its_new_ones(self, here):
        branch = record.DESCRIPTOR + "".join(f"\nId: 20261012T09000{i}Z-mac-studio-1-1\nAt: 2026-10-12T09:00:00Z\nAct: x\n" for i in range(3))
        self.write(here, "2026-10-12", "20261012T100000Z-mac-studio-2-1")
        (_, _, _, text), = record.unpushed("wldn", lambda path: branch)[0]
        assert len(record.parse(text)) == 4

    def test_an_entrys_text_is_emits(self, here, monkeypatch):
        """an-act-carries-its-entry-in-its-own-commit, Decision 2: a write's commit and emit make one shape of entry."""
        import datetime
        monkeypatch.setenv("CREW_AGENT", "wldn-planner")
        eid = record.emit("wldn", "unit.add", ["unit/a", "queue/switchboard-kit"], frm=["signals/x/01-y"], why="plan(queue): add a",
                          Chars="5")
        e, = record.parse(next(here.glob("*.rec")).read_text())
        now = datetime.datetime.strptime(e["At"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
        lines = record.entry_text(record.fields_of(eid, now, "unit.add", ["unit/a", "queue/switchboard-kit"], ["signals/x/01-y"],
                                                   why="plan(queue): add a", Chars="5"))
        assert next(here.glob("*.rec")).read_text() == record.DESCRIPTOR + lines + "\n"
        assert lines == (f"Id: {eid}\nAt: {e['At']}\nHost: mac-studio\nBy: wldn-planner\nAct: unit.add\nOn: unit/a\n"
                         "On: queue/switchboard-kit\nFrom: signals/x/01-y\nWhy: plan(queue): add a\nChars: 5\n")
        assert record.entry_text([("Why", "two\n  lines")]) == "Why: two lines\n"

    def test_a_file_with_an_entry_added_keeps_every_entry_it_held_as_it_was_in_id_order(self):
        held = record.DESCRIPTOR + f"Id: {self.C}\nAt: 2026-10-12T10:00:00Z\nAct: x\nNote: as it was\n\nId: {self.A}\nAt: 2026-10-12T10:00:00Z\nAct: x\n"
        text = record.with_entries(held, {self.B: f"Id: {self.B}\nAt: 2026-10-12T10:00:00Z\nAct: y\n"})
        assert text.startswith(record.DESCRIPTOR) and [e["Id"] for e in record.parse(text)] == [self.A, self.B, self.C]
        assert f"Id: {self.C}\nAt: 2026-10-12T10:00:00Z\nAct: x\nNote: as it was\n" in text

    def test_adding_an_entry_the_file_holds_changes_nothing(self):
        held = record.with_entries(None, {self.A: f"Id: {self.A}\nAt: 2026-10-12T10:00:00Z\nAct: x\n"})
        assert record.with_entries(held, {self.A: f"Id: {self.A}\nAt: 2026-10-12T10:00:00Z\nAct: other\n"}) == held

    def test_a_file_not_there_becomes_the_descriptor_and_the_entry(self):
        lines = f"Id: {self.A}\nAt: 2026-10-12T10:00:00Z\nAct: x\n"
        assert record.with_entries(None, {self.A: lines}) == record.DESCRIPTOR + lines

    def test_an_entrys_own_commit_names_it_its_act_and_what_it_acted_on(self):
        text = f"Id: {self.A}\nAt: 2026-10-12T10:00:00Z\nHost: mac-studio\nBy: wldn-planner\nAct: tell\nOn: agent/wldn-planner\nOn: unit/a\nChars: 5\n"
        assert record.entry_message(text, "wldn-planner") == f"runs(mac-studio): tell agent/wldn-planner (wldn-planner)\n\nCrew-Entry: {self.A}\n"
        assert plan.message("runs(mac-studio): tell agent/wldn-planner (wldn-planner)", "", self.A) == record.entry_message(text, "wldn-planner")

    def test_an_entry_with_no_object_and_a_refusal_say_so_in_their_subject(self):
        bare = f"Id: {self.A}\nAt: 2026-10-12T10:00:00Z\nHost: mac-studio\nBy: chuck@mac-studio\nAct: state.init\n"
        assert record.entry_message(bare, "chuck@mac-studio").split("\n")[0] == "runs(mac-studio): state.init (chuck@mac-studio)"
        refused = bare.replace("Act: state.init\n", "Act: unit.drop\nOn: unit/a\nRefused: no unit a in the plans of wldn\n")
        assert record.entry_message(refused, "x").split("\n")[0] == "runs(mac-studio): unit.drop unit/a refused (x)"


E = [entry("20261005T100000Z-box-1-1", "2026-10-05T10:00:00Z", "capture", ["signals/s/01-c"], Session="chuck-herdr-alpha:sid-c2",
           Commit=["WilldanGroup/willdan-blueprints@aaaaaaaa11"], By="swb-2-conductor", Host=BOX),
     entry("20261005T100500Z-box-1-2", "2026-10-05T10:05:00Z", "capture", ["signals/s/02-other"]),
     entry("20261005T103000Z-mac-1-1", "2026-10-05T10:30:00Z", "unit.add", ["unit/u", "queue/switchboard-kit"], ["signals/s/01-c"]),
     entry("20261005T103001Z-mac-1-2", "2026-10-05T10:30:01Z", "signal.move", ["signals/s/01-c", "unit/u"]),
     entry("20261005T104000Z-mac-2-1", "2026-10-05T10:40:00Z", "unit.move", ["unit/u", "bolt/b1"], ["queue/switchboard-kit"]),
     entry("20261005T104100Z-mac-3-1", "2026-10-05T10:41:00Z", "unit.add", ["unit/other", "bolt/b1"]),
     entry("20261005T104200Z-mac-4-1", "2026-10-05T10:42:00Z", "bolt.give", ["bolt/b1", "team/swb-1"]),
     entry("20261005T110000Z-box-2-1", "2026-10-05T11:00:00Z", "stage.start", ["stage/u/construct", "unit/u", "agent/swb-1-unit-1"],
           Session="chuck-herdr-alpha:sid-9", By="swb-1-conductor", Host=BOX),
     entry("20261005T113000Z-box-3-1", "2026-10-05T11:30:00Z", "stage.end", ["stage/u/construct", "unit/u", "agent/swb-1-unit-1"], Result="review", Head="bbbbbbb"),
     entry("20261005T123000Z-box-6-1", "2026-10-05T12:30:00Z", "stage.start", ["stage/other/construct", "unit/other", "agent/swb-1-unit-2"])]


class TestTrace:
    def test_a_signals_trace_and_its_units_are_one_chain_and_nothing_else_comes_in(self):
        acts = lambda start: [e["Act"] for e in record.lineage(E, start)]
        assert acts("signals/s/01-c") == ["capture", "unit.add", "signal.move", "unit.move", "stage.start", "stage.end"]
        assert record.lineage(E, "unit/u") == record.lineage(E, "signals/s/01-c")

    def test_a_bare_name_is_tried_as_a_unit_then_a_chore_then_a_bolt_then_a_signal(self):
        assert record.trace_start(E, "u") == ("unit/u", ["unit/u", "chore/u", "bolt/u", "signals/u"])
        assert record.trace_start(E, "b1")[0] == "bolt/b1"
        assert record.trace_start(E, "agenda/8") == (None, ["agenda/8"])
        chore = [entry("20261005T120000Z-mac-5-1", "2026-10-05T12:00:00Z", "chore.add", ["chore/bump", "bolt/b1"])]
        assert record.trace_start(E + chore, "bump")[0] == "chore/bump"

    def test_a_signals_short_id_is_the_signal_it_numbers_for_a_trace_and_for_events(self):
        assert record.trace_start(E, "signals/s/01") == ("signals/s/01-c", ["signals/s/01"])
        assert record.trace_start(E, "s/02")[0] == "signals/s/02-other"
        assert record.trace_start(E, "signals/s/03") == (None, ["signals/s/03"])
        assert [l.split()[2] for l in record.events_text(E, {}, "0000", "signals/s/01").splitlines()] == ["capture", "unit.add", "signal.move"]
        two = E + [entry("20261005T120000Z-mac-5-1", "2026-10-05T12:00:00Z", "capture", ["signals/s/01-d"])]
        with pytest.raises(crew.Refusal, match=r"^signals/s/01 names 2 signals: signals/s/01-c, signals/s/01-d; give the full id of one$"):
            record.trace_start(two, "signals/s/01")

    def test_trace_and_events_say_in_their_usage_that_a_signal_is_named_by_its_short_id_too(self, capsys):
        for cmd in ("trace", "events"):
            with pytest.raises(SystemExit):
                record.parser().parse_args([cmd, "--help"])
            assert "<capture>/<NN>-<slug>, or its short one, <capture>/<NN>" in " ".join(capsys.readouterr().out.split())

    def test_where_a_chore_moved_from_is_not_what_it_came_from(self):
        moved = [entry("20261005T120000Z-mac-5-1", "2026-10-05T12:00:00Z", "chore.add", ["chore/bump", "queue/switchboard-kit"]),
                 entry("20261005T120100Z-mac-5-2", "2026-10-05T12:01:00Z", "chore.move", ["chore/bump", "bolt/b1"], ["queue/switchboard-kit"])]
        assert [e["Act"] for e in record.lineage(E + moved, "chore/bump")] == ["chore.add", "chore.move"]

    def test_a_landings_line_says_its_outcome_request_and_submission_as_written(self):
        """run-record "An entry an older crew wrote": crew events prints a bolt.submit an older crew queued with its
        Submission, and one crew writes now with its Outcome and Request."""
        old = entry("x", "2026-10-05T10:00:00Z", "bolt.submit", ["bolt/x"], Outcome="queued", Submission="355")
        assert record.line(old).endswith("bolt/x  Outcome: queued, Submission: 355")
        asked = entry("y", "2026-11-08T10:00:00Z", "bolt.submit", ["bolt/y"], Outcome="asked", Request="57", Card="req_1")
        assert record.line(asked).endswith("bolt/y (card req_1)  Outcome: asked, Request: 57")
        landed = entry("z", "2026-11-08T11:00:00Z", "bolt.submit", ["bolt/z"], Outcome="landed", Request="57", Submission="412")
        assert record.line(landed).endswith("bolt/z  Outcome: landed, Request: 57, Submission: 412")

    def test_a_line_names_its_time_act_who_host_commit_objects_and_session_to_open(self):
        assert record.line(E[0], zoe=True) == ("10-05 10:00:00  capture       swb-2-conductor      chuck-herdr-alpha  aaaaaaa  signals/s/01-c"
                                              "  zoe sid-c2 on chuck-herdr-alpha")
        assert record.line(E[2]).endswith("unit/u queue/switchboard-kit ← signals/s/01-c")
        assert record.line(E[8]).endswith(" → review at bbbbbbb")
        assert record.line(entry("x", "2026-10-05T10:00:00Z", "tell", ["agent/wldn-planner"], Chars="12")).endswith("(12 characters)")
        assert record.line(entry("x", "2026-10-05T10:00:00Z", "unit.drop", ["unit/a"], Refused="no unit a")).endswith("  refused: no unit a")
        assert record.line(entry("x", "2026-10-05T10:00:00Z", "bolt.land", ["bolt/b", "unit/a"], Repo="switchboard-kit", Head="c" * 40)).endswith(
            "bolt/b unit/a → switchboard-kit main at ccccccc")

    def test_a_stage_end_and_a_slot_free_from_before_crew_stopped_driving_stages_print_as_written(self):
        """crew writes no stage.* entry and no slot.free now (design Decision 8 of the-team-machinery-leaves), and crew
        trace prints the ones on the branch as written, with what each recorded."""
        end = entry("20261005T120000Z-box-4-1", "2026-10-05T12:00:00Z", "stage.end", ["stage/u/code", "unit/u", "agent/swb-1-unit-1"],
                    Result="ticked", Tasks="2/2", Head="ccccccc", Ended="delivered", Delivered="unit/u@ccccccc")
        free = entry("20261005T121000Z-box-5-1", "2026-10-05T12:10:00Z", "slot.free", ["unit/u", "agent/swb-1-unit-1"], Paths="/kit/places/u")
        assert [e["Act"] for e in record.lineage(E + [end, free], "unit/u")][-3:] == ["stage.end", "stage.end", "slot.free"]
        assert record.line(end).endswith("stage/u/code unit/u agent/swb-1-unit-1 → ticked 2/2, delivered unit/u@ccccccc")
        assert record.line(free).endswith("unit/u agent/swb-1-unit-1 (removed /kit/places/u)")


class TestRoleRuns:
    """The run-record spec, An ask and a turn are entries: a role that runs as its kind has an ask entry for each ask
    of it and a turn.begin and turn.end for each turn, all on its run, none holding an ask's words (record.3)."""

    def test_a_tell_that_is_an_ask_records_its_length_and_never_its_text(self, here):
        """run-record, A tell that is an ask."""
        words = "the forty characters of a tell, as typed"
        record.emit("wldn", **record.ask_entry("wldn-planner", "tell", None, words))
        text = next(here.glob("*.rec")).read_text()
        e, = record.parse(text)
        assert (e["Act"], e["On"], e["Chars"], e["Why"]) == ("ask", ["agent/wldn-planner"], "40", "ask wldn-planner: tell")
        assert words not in text and "Words" not in e

    def test_a_turn_traced_lists_its_asks_its_begin_taking_them_and_its_end(self, here):
        """run-record, A turn traced: the planner's run took two asks and ended. The record an ask names keeps the ask
        in its own trace, and brings nothing of its history into the run's."""
        for e in (record.ask_entry("wldn-planner", "tell", None, "Go."), record.ask_entry("wldn-planner", "card", "proposal/12"),
                  record.turn_begin_entry("wldn-planner", 1, 2), record.turn_end_entry("wldn-planner", 1)):
            record.emit("wldn", **e)
        found = record.parse(next(here.glob("*.rec")).read_text()) + [
            entry("20261005T090000Z-mac-9-1", "2026-10-05T09:00:00Z", "plan.propose", ["proposal/12"])]
        start, _ = record.trace_start(found, "agent/wldn-planner")
        traced = record.lineage(found, start)
        assert [(e["Act"], e.get("Took"), e["Why"]) for e in traced] == [
            ("ask", None, "ask wldn-planner: tell"), ("ask", None, "ask wldn-planner: card"), ("turn.begin", "2", "turn 1 of wldn-planner"),
            ("turn.end", None, "turn 1 of wldn-planner ended")]
        assert record.line(traced[2]).endswith(" agent/wldn-planner (took 2)") and record.line(traced[0]).endswith("(3 characters)")
        assert [e["Act"] for e in record.lineage(found, "proposal/12")] == ["plan.propose", "ask"]


class TestEvents:
    def test_events_are_shown_from_a_time_narrowed_to_one_object_and_a_branch_not_read_named(self):
        out = record.events_text(E, {"wldn/main": "could not fetch wldn/main"}, "2026-10-05T10:40:00Z", "unit/u").splitlines()
        assert [l.split()[2] for l in out[:-1]] == ["unit.move", "stage.start", "stage.end"]
        assert out[-1] == "wldn/main did not answer: could not fetch wldn/main"

    def test_a_follow_prints_what_it_has_not_printed_in_time_order(self):
        assert [e["Id"] for e in record.fresh({E[0]["Id"], E[2]["Id"]}, [E[3], E[2], E[1], E[0]])] == [E[1]["Id"], E[3]["Id"]]
        assert record.fresh({e["Id"] for e in E}, E) == []

    @pytest.mark.parametrize("label, follower, last, now, fetches", [
        ("wldn", "job", None, 0.0, False), ("wldn", "tab", 0.0, 600.0, False), ("wldn", "unknown", 0.0, 600.0, False),
        ("wldn", "none", 0.0, 59.0, False), ("wldn", "none", 0.0, 60.0, True), ("wldn", "none", None, 1.0, True),
        ("madswan", "job", 0.0, 60.0, True), ("madswan", "job", 0.0, 30.0, False), ("madswan", "job", None, 30.0, True)])
    def test_a_follow_fetches_once_a_minute_only_where_the_hosts_follower_does_not_and_at_once_when_told(self, label, follower, last, now, fetches):
        """The run-record spec, Entries can be followed as they are written: the host's follower follows wldn here; last
        None is a follow told to tick (SIGUSR1)."""
        assert record.follow_fetches(label, {"wldn", "swancloud"}, follower, last, now) is fetches

    @pytest.mark.parametrize("follower, fetched", [("job", []), ("tab", []), ("unknown", []), ("none", ["wldn/main"])])
    def test_a_follows_start_fetches_nothing_the_hosts_follower_fetches(self, monkeypatch, follower, fetched, moves):
        """The run-record spec, The host's follower fetches: the follow's first round, the host's follower following wldn
        and not madswan, reads wldn from the cache as it stands and fetches madswan, as it does wldn when none follows."""
        got = []
        monkeypatch.setattr(record.signal, "signal", lambda *a: None)
        monkeypatch.setattr(crew, "this_host", lambda: "mac-studio")
        monkeypatch.setattr(board, "labels_here", lambda fleet, host: ["wldn"])
        monkeypatch.setattr(board, "follower_here", lambda: follower)
        monkeypatch.setattr(plan, "state_of", lambda fleet, label: ("madswan/swancloud-state", f"{label}/main"))
        monkeypatch.setattr(plan, "tip_of", lambda repo, ref, fresh=False: got.append(ref))
        monkeypatch.setattr(plan, "tip_here", lambda repo, ref: "")

        def stop(_):
            raise KeyboardInterrupt
        monkeypatch.setattr("time.sleep", stop)
        record.follow(FLEET, ["wldn", "madswan"], None)
        assert got == fetched + ["madswan/main"]

    OLD, NEW, T, U = "a" * 40, "b" * 40, "1" * 40, "2" * 40
    DAY = "2026-11-18"

    @pytest.fixture
    def moves(self, monkeypatch):
        """The crew a follow started on and the installed crew, both OLD unless a case installs another (self.now), and
        the follow's start again through the installed command, recorded and not made."""
        self.now, self.started = self.OLD, []
        monkeypatch.setattr(crew, "started_commit", lambda: self.OLD)
        monkeypatch.setattr(crew, "installed_commit", lambda: self.now)
        monkeypatch.setattr(crew, "MOVE_FAILED", set())
        monkeypatch.delenv(crew.MOVED_TO, raising=False)
        monkeypatch.setattr(crew.os, "execvpe", lambda file, argv, env: self.started.append((argv, env)))

    @staticmethod
    def rec(*ids):
        return "".join(f"Id: {i}\nAt: 2026-11-18T10:00:0{n}Z\nAct: capture\nBy: wldn-ops\nHost: deneb\nOn: signals/s/0{n}-x\n\n"
                       for n, i in enumerate(ids))

    @pytest.fixture
    def branch(self, monkeypatch, moves):
        """wldn's branch in crew's cache at U, where the host's follower does not follow it: its day's file at T holds
        entries a and b, and at U a, b and c; any other tip crew's cache can't read. The follow's clock stops after the
        rounds a case gives (self.rounds)."""
        listings = {self.T: {f"runs/deneb/{self.DAY}.rec": "blob-t"}, self.U: {f"runs/deneb/{self.DAY}.rec": "blob-u"}}
        texts = {"blob-t": self.rec("a", "b"), "blob-u": self.rec("a", "b", "c")}

        def blobs_at(repo, tip, prefix=None):
            tip in listings or crew.fail(f"git ls-tree {tip[:7]} in crew's cache of {repo} failed: not a tree object")
            return listings[tip]
        monkeypatch.setattr(plan, "blobs_at", blobs_at)
        monkeypatch.setattr(plan, "cat_file", lambda repo, names: [texts.get(n) for n in names])
        monkeypatch.setattr(record.signal, "signal", lambda *a: None)
        monkeypatch.setattr(crew, "this_host", lambda: "deneb")
        monkeypatch.setattr(board, "labels_here", lambda fleet, host: [])
        monkeypatch.setattr(board, "follower_here", lambda: "none")
        monkeypatch.setattr(plan, "state_of", lambda fleet, label: ("o/state", f"{label}/main"))
        monkeypatch.setattr(plan, "tip_of", lambda repo, ref, fresh=False: None)
        monkeypatch.setattr(plan, "tip_here", lambda repo, ref: self.U)
        self.rounds, slept = 1, []

        def sleep(_):
            slept.append(_)
            if len(slept) >= self.rounds:
                raise KeyboardInterrupt
        monkeypatch.setattr("time.sleep", sleep)

    def handing(self, monkeypatch, tips, day=None):
        monkeypatch.setenv(record.FOLLOWED, json.dumps({"day": day or self.DAY, "tips": tips}))

    @pytest.mark.parametrize("text, got", [
        ('{"day": "2026-11-18", "tips": {"wldn": "' + "1" * 40 + '"}}', {"day": "2026-11-18", "tips": {"wldn": "1" * 40}}),
        ('{"day": "2026-11-18", "tips": {}}', {"day": "2026-11-18", "tips": {}}),
        (None, None), ("", None), ("not json", None), ("[]", None), ('{"tips": {}}', None),
        ('{"day": "18 November", "tips": {}}', None), ('{"day": "2026-11-18"}', None), ('{"day": "2026-11-18", "tips": []}', None),
        ('{"day": "2026-11-18", "tips": {"wldn": "1234567"}}', None), ('{"day": "2026-11-18", "tips": {"wldn": null}}', None)])
    def test_what_a_follow_is_handed_is_read_field_by_field(self, text, got):
        assert record.handed(text) == got

    def test_a_follow_handed_a_tip_prints_each_entry_after_it_once(self, monkeypatch, capsys, branch):
        """run-record "A followed record that moves prints each entry once", Scenario: An entry arrives while the follow
        moves: handed wldn's tip T, it prints at the branch's tip U the entry U holds that T does not, and nothing T
        holds."""
        self.handing(monkeypatch, {"wldn": self.T})
        record.follow(FLEET, ["wldn"], None)
        out = capsys.readouterr().out.splitlines()
        assert len(out) == 1 and "signals/s/02-x" in out[0], out
        assert record.FOLLOWED not in os.environ

    def test_a_follow_handed_a_tip_it_cant_read_says_so_once_and_follows_from_the_branch_as_it_stands(self, monkeypatch, capsys, branch):
        """Scenario: A handed tip crew can't read."""
        self.handing(monkeypatch, {"wldn": "3" * 40})
        self.rounds = 3
        record.follow(FLEET, ["wldn"], None)
        got = capsys.readouterr()
        assert got.out == "", "a follow that could not read its handed tip printed what the branch held"
        assert got.err.count("wldn/main: crew can't read where the follow was before it moved") == 1
        assert "it follows from the branch as it stands" in got.err

    def test_a_follow_with_nothing_handed_prints_nothing_at_its_first_read(self, capsys, branch):
        """Scenario: A follow with nothing handed."""
        record.follow(FLEET, ["wldn"], None)
        assert capsys.readouterr().out == "" and self.started == []

    def test_a_follow_that_moves_hands_on_its_day_and_the_tips_it_printed_to(self, monkeypatch, capsys, branch):
        """host-holds-and-updates "Each lasting process of crew's moves to the installed crew by itself": after its round's
        printing, the follow starts again through the installed command with its own words, handing on the day its follow
        began and the tip it printed to."""
        self.handing(monkeypatch, {"wldn": self.T})
        self.now = self.NEW
        monkeypatch.setattr(record.sys, "argv", ["record.py", "events", "--follow", "--label", "wldn"])
        record.follow(FLEET, ["wldn"], None)
        assert len(capsys.readouterr().out.splitlines()) == 1, "the follow moved before it printed what it read"
        [(argv, env)] = self.started
        assert argv[2:] == ["events", "--follow", "--label", "wldn"] and env[crew.MOVED_TO] == self.NEW
        assert json.loads(env[record.FOLLOWED]) == {"day": self.DAY, "tips": {"wldn": self.U}}

    def test_a_follow_reads_again_only_the_days_files_whose_blob_changed_since_it_began(self):
        was = {"runs/mac-studio/2026-10-27.rec": "a", "runs/mac-studio/2026-10-28.rec": "b", "runs/box/2026-10-28.rec": "c"}
        now = dict(was, **{"runs/mac-studio/2026-10-28.rec": "b2", "runs/box/2026-10-27.rec": "d", "runs/box/2026-10-29.rec": "e",
                           "runs/box/2026-10-28.rec": "c", "runs/README": "f"})
        assert record.changed_files(was, now, "2026-10-28") == ["runs/box/2026-10-29.rec", "runs/mac-studio/2026-10-28.rec"]
        assert record.changed_files(now, now, "2026-10-28") == []
        assert record.changed_files({}, now, "2026-10-28") == ["runs/box/2026-10-28.rec", "runs/box/2026-10-29.rec", "runs/mac-studio/2026-10-28.rec"]

    def test_as_json_the_entries_and_what_did_not_answer(self):
        got = json.loads(record.events_text(E, {}, "0000", None, as_json=True))
        assert [e["Act"] for e in got["entries"]][:2] == ["capture", "capture"] and got["unreachable"] == {}

    def test_the_record_is_read_from_the_branch_alone_and_no_host_is_asked(self, monkeypatch):
        def asked(*a, **k):
            raise AssertionError(f"a host was asked for the run record: {a}")
        monkeypatch.setattr(crew, "on_machine", asked)
        tips = {}

        def branch(fleet, label, since_day, tips=None):
            tips[label] = "c" * 40
            return [E[3], E[0], dict(E[0])]
        monkeypatch.setattr(record, "on_branch", branch)
        found, missing = record.gather(FLEET, ["wldn"], "2026-10-05", tips)
        assert [e["Id"] for e in found] == [E[0]["Id"], E[3]["Id"]] and missing == {} and tips == {"wldn": "c" * 40}

    def test_a_branch_that_cannot_be_fetched_is_the_one_thing_named(self, monkeypatch):
        def refused(fleet, label, since_day, tips=None):
            raise crew.Refusal(f"could not fetch {label}/main of WilldanGroup/crew-state over https: timed out")
        monkeypatch.setattr(record, "on_branch", refused)
        assert record.gather(FLEET, ["wldn"], "2026-10-05") == (
            [], {"wldn/main": "could not fetch wldn/main of WilldanGroup/crew-state over https: timed out"})


class TestPlanEntries:
    W = plan_text(bolts=[(TE, KIT, None), ("apex-zones", KIT, None)], units=[("a", KIT, TE, []), ("b", KIT, TE, []), ("q", KIT, None, [])])

    def op(self, do):
        w = FactsWrite(self.W)
        a = plan.do_args("wldn", do)
        op = plan.OPS[(a.cmd, a.sub)](known(w), a)
        op.change(w)
        return op.act, op.on + w.on, op.frm + w.frm, op.subject

    @pytest.mark.parametrize("do, act, on, frm", [
        (f'bolt new consoles "Consoles." --repo {KIT}', "bolt.new", ["bolt/consoles"], []),
        ("bolt order apex-zones --first", "bolt.order", ["bolt/apex-zones"], []),
        ('bolt drop apex-zones "Not now."', "bolt.drop", ["bolt/apex-zones"], []),
        (f'unit add c "Unit c." --bolt {TE}', "unit.add", ["unit/c", f"bolt/{TE}"], []),
        (f'unit add r "Queued." --repo {KIT}', "unit.add", ["unit/r", f"queue/{KIT}"], []),
        ('unit split q "Narrowed." --into q2 "The rest."', "unit.split", ["unit/q", "unit/q2"], ["unit/q"]),
        ("unit order b --first", "unit.order", ["unit/b", f"bolt/{TE}"], []),
        ("unit after a b", "unit.after", ["unit/a", f"bolt/{TE}"], []),
        (f"unit move q {TE}", "unit.move", ["unit/q", f"bolt/{TE}"], [f"queue/{KIT}"]),
        ('unit drop b "No longer wanted."', "unit.drop", ["unit/b", f"bolt/{TE}"], []),
    ], ids=lambda x: x if isinstance(x, str) and " " not in x else None)
    def test_each_plan_write_is_one_entry_naming_its_act_and_objects_and_none_of_its_typed_text(self, do, act, on, frm):
        got_act, got_on, got_frm, subject = self.op(do)
        assert (got_act, got_on, got_frm) == (act, on, frm)
        for typed in ("Consoles.", "Not now.", "Unit c.", "Queued.", "Narrowed.", "The rest.", "No longer wanted."):
            assert typed not in subject

    def test_a_bolts_add_and_drop_say_so_in_their_why(self):
        assert self.op(f'bolt new consoles "Consoles." --repo {KIT}')[3] == "plan(consoles): add the bolt"
        assert self.op('bolt drop apex-zones "Not now."')[3] == "plan(apex-zones): drop the bolt"

    def test_a_refused_command_names_what_its_command_line_names(self):
        assert plan.named(plan.parser().parse_args(["unit", "drop", "a", "Gone."])) == ["unit/a"]
        assert plan.named(plan.parser().parse_args(["bolt", "start", TE])) == [f"bolt/{TE}"]
        assert plan.named(plan.parser().parse_args(["state", "init", "wldn"])) == ["plan/wldn"]


class TestStateInit:
    def plan_of(self, *recs):
        return plan.Plan(plan_text(bolts=[r for r in recs if len(r) == 3], units=[r for r in recs if len(r) == 4]))

    def test_two_plans_sharing_a_name_refuse_the_init_before_anything_is_pushed(self):
        a = self.plan_of(("site-refresh", "swancloud", None), ("the-home-page-loads-fast", "swancloud", "site-refresh", []))
        b = self.plan_of(("drive-loop", "flywheel-next", None), ("the-home-page-loads-fast", "flywheel-next", None, []))
        assert plan.shared_name("madswan", [("afterthought/blueprints", a), ("agentplot/blueprints", b)]) == (
            "plan/madswan of afterthought/blueprints and plan/madswan of agentplot/blueprints both hold unit the-home-page-loads-fast: "
            "rename one in its plan first; nothing was written")
        assert plan.shared_name("madswan", [("afterthought/blueprints", a)]) is None

    def test_a_joined_plans_records_follow_the_branchs_their_sources_naming_where_they_came_from(self):
        have = plan.Plan(plan_text(bolts=[("site-refresh", "swancloud", None)]))
        other = plan.Plan(plan_text(bolts=[("drive-loop", "flywheel-next", None)], units=[("the-loop-turns", "flywheel-next", None, [])])
                          .replace("Goal of drive-loop.\n", "Goal of drive-loop.\nSource: design/loop.md\nSource: x/y:z.md\n"))
        plan.joined_into(have, other, "agentplot/blueprints", "madswan/main of afterthought/crew-state", "madswan")
        assert [b.name() for b in have.bolts()] == ["site-refresh", "drive-loop"] and have.unit("the-loop-turns")
        assert have.bolt("drive-loop").all("Source") == ["agentplot/blueprints:design/loop.md", "x/y:z.md"]
        with pytest.raises(plan.Refusal, match="^madswan/main of afterthought/crew-state already holds bolt drive-loop, which plan/madswan of agentplot"):
            plan.joined_into(have, other, "agentplot/blueprints", "madswan/main of afterthought/crew-state", "madswan")

    def test_a_new_moves_file_starts_with_crews_descriptor_and_the_moves_it_adopts(self):
        m = plan.Rec("Move", [("Signal", "2026-10-01-standup/01-noise"), ("Move", "drop"), ("Reason", "a greeting"), ("Date", "2026-10-01"), ("By", "d")])
        text = plan.moves_file([m])
        assert text.startswith(plan.MOVES) and [r.get("Signal") for r in plan.Plan(text).recs("Move")] == ["2026-10-01-standup/01-noise"]
        assert plan.moves_file([]) == plan.MOVES

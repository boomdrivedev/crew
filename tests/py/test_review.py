"""A batch's review and a tell (briefs.12, teams.7, teams.11): plan.review_prompt and reading_command for what the
reviewer is sent, plan.batch_due_said for what the planner is told, and crew.tell_refusal for a tell that types
nothing. Which changes are due, and when a batch is, are test_batches'; starting the reviewer, recording the batch and
the tells themselves, the review journey's (t-journey-review). crew.agent_reading for the session a tell reads an
agent's question mark of, herdr's or the one crew recorded in its pane, on herdr's answer and questions.py's as plain
facts."""
import types

import pytest

import crew
import plan

BOX = "chuck-herdr-alpha"
FLEET = {"drives": {"wldn": {"label": "wldn", "machine": BOX}}, "hosts": {"mac-studio": {"ssh": "chuck@mac-studio"}}}
# Where each bolt's work ran, as the runner that took it reported (plan.batch_unit_at)
AT = {"b1": {"label": "wldn", "machine": BOX, "stream": "wldn", "kit": {"name": "switchboard-kit", "main": "/kit/main", "dir": "/kit/main"}},
      "b2": {"label": "wldn", "machine": "mac-studio", "stream": "wldn", "kit": {"name": "atlas-kit", "main": "/atlas/main", "dir": "/atlas/main"}}}


def test_the_reviewer_is_sent_each_change_due_and_how_to_read_it_at_its_commit_from_the_main_levels_host(monkeypatch):
    """Each change named with its bolt, read where the runner that took its bolt's work reported its kit."""
    monkeypatch.setattr(plan, "batch_unit_at", lambda fleet, label, bolt, unit: AT[bolt])
    said = plan.review_prompt(FLEET, "wldn", 1, "/h/reports/batch-wldn-1.md", [("x1", "b1", "abc1234", None), ("z1", "b2", "def5678", None)])
    assert said.startswith("Review batch 1 of wldn, 2 changes, and write its summary to /h/reports/batch-wldn-1.md. ")
    assert ("x1 (b1, switchboard-kit on chuck-herdr-alpha, at abc1234): list its files with `git -C /kit/main ls-tree -r --name-only "
            "abc1234 openspec/changes/x1/` and read each with `git -C /kit/main show abc1234:<path>`.") in said
    assert "z1 (b2, atlas-kit on mac-studio, at def5678): list its files with `ssh -o BatchMode=yes chuck@mac-studio git -C /atlas/main ls-tree" in said
    assert "[crew]" not in said


def test_the_planner_is_told_which_changes_are_due_and_why():
    assert plan.batch_due_said("wldn", [("x1", "b1", "a", None), ("y1", "b2", "b", None)], ["2 changes are due, and a batch is due after 2"]) == (
        "A batch of wldn's changes is due: x1 (b1), y1 (b2); 2 changes are due, and a batch is due after 2. Start its reviewer with crew "
        "review wldn, and wait for the summary with crew review wldn --wait, which raises the batch's card and its reading "
        "session in your name.")


class TestTell:
    WAIT = "swb-1-conductor is waiting on a question in its pane: nothing was sent; tell it again once the question is answered"

    @pytest.mark.parametrize("status, asking, unread, said", [
        ("blocked", True, None, WAIT), ("idle", True, None, WAIT),
        (None, False, None, f"could not tell swb-1-conductor on {BOX}: it is not up"),
        ("idle", False, f"no host {BOX}",
         f"could not tell swb-1-conductor on {BOX}: no host {BOX}, so crew can't tell whether it is waiting on a question; nothing was sent"),
        ("idle", False, None, None)])
    def test_a_tell_reaches_its_agent_as_a_prompt_or_not_at_all(self, status, asking, unread, said):
        assert crew.tell_refusal("swb-1-conductor", BOX, status, asking, unread) == said

    def read(self, monkeypatch, item, answers):
        """agent_reading of wldn-planner, in wldn-2, on herdr's item and questions.py's answers by their arguments,
        with the arguments it asked."""
        asked = []
        monkeypatch.setattr(crew, "read_agent", lambda fleet, name: (item, None))
        monkeypatch.setattr(crew, "piped", lambda fleet, host, script, what, *args: asked.append(args) or answers[args])
        monkeypatch.setattr(crew, "place_of_agent", lambda fleet, name: (BOX, "wldn-2"))
        return crew.agent_reading({}, "wldn-planner"), asked

    PANE = ("--pane", "wldn-2", "w1:p2", "wldn-planner")

    def test_an_agent_herdr_names_no_session_for_is_read_by_the_session_crew_recorded_in_its_pane(self, monkeypatch):
        got, asked = self.read(monkeypatch, {"agent_status": "idle", "pane_id": "w1:p2"},
                               {self.PANE: {"session": "sid-1", "question": "open", "id": "toolu_01"}})
        assert (got, asked) == (("idle", True, "sid-1", None), [self.PANE])
        got, _ = self.read(monkeypatch, {"agent_status": "idle", "pane_id": "w1:p2"},
                           {self.PANE: {"session": "sid-1", "question": "answered", "id": "toolu_01"}})
        assert got == ("idle", False, "sid-1", None)

    def test_a_session_herdr_names_is_read_as_it_was_and_crews_record_is_not_asked(self, monkeypatch):
        got, asked = self.read(monkeypatch, {"agent_status": "idle", "pane_id": "w1:p2", "agent_session": {"value": "sid-9"}},
                               {("sid-9",): {"question": None}})
        assert (got, asked) == (("idle", False, "sid-9", None), [("sid-9",)])

    @pytest.mark.parametrize("item", [{"agent_status": "idle", "pane_id": "w1:p2"}, {"agent_status": "idle"}])
    def test_an_idle_agent_neither_herdr_nor_crew_names_a_session_for_is_told(self, monkeypatch, item):
        got, _ = self.read(monkeypatch, item, {self.PANE: {"session": None, "question": None}})
        assert got == ("idle", False, None, None)
        monkeypatch.setattr(crew, "agent_reading", lambda fleet, name: got)
        assert crew.tell_refusal("wldn-planner", BOX, *crew.waits_on_question({}, "wldn-planner")) is None

    @pytest.mark.parametrize("answer, unread", [
        (f"crew's reading of its questions on {BOX} failed (boom)", f"crew's reading of its questions on {BOX} failed (boom)"),
        ({"session": 7, "question": None}, f"crew's reading of its questions on {BOX} gave no answer crew reads"),
        ({"session": "sid-1", "question": "maybe"}, f"crew's reading of its questions on {BOX} gave no answer crew reads")])
    def test_a_record_crew_cannot_read_refuses_the_tell_naming_what(self, monkeypatch, answer, unread):
        got, _ = self.read(monkeypatch, {"agent_status": "idle", "pane_id": "w1:p2"}, {self.PANE: answer})
        assert got[1:] in ((False, None, unread), (False, "sid-1", unread))
        assert crew.tell_refusal("wldn-planner", BOX, got[0], got[1], got[3]).startswith(f"could not tell wldn-planner on {BOX}: {unread}")


def test_a_tell_herdr_refused_to_type_says_why_in_crews_words():
    blocked = '{"error": {"code": "agent_blocked", "message": "blocked"}}'
    assert crew.typed_refusal("swb-1-conductor", BOX, blocked) == TestTell.WAIT
    assert crew.typed_refusal("swb-1-conductor", BOX, "") == f"could not tell swb-1-conductor on {BOX}: it is not up"


def test_an_agent_crew_starts_none_by_that_name_is_refused():
    fleet = {"drives": {"wldn": {"label": "wldn", "machine": BOX, "session": "wldn-3"}}}
    assert crew.place_of_agent(fleet, "wldn-planner") == (BOX, "wldn-3")
    with pytest.raises(crew.Refusal, match="no agent somebody: crew starts none by that name"):
        crew.place_of_agent(fleet, "somebody")


class TestAReviewerUp:
    """What crew review does with a standing reviewer herdr reads up (teams.2, teams.15; review-batches "A review
    ends an idle reviewer that took no batch and refuses one still reviewing"): plan.reviewer_up_said on herdr's status, a question open, whether its session
    received a batch and whether a summary was written since its last start. madswan's batch 28, 2026-10-26: a reviewer
    idle with an empty input box and crew review refusing it twice as still reviewing. That the command ends it, starts
    the batch's reviewer afresh and records the end, and that --wait refuses, is t-journey-review's."""
    STILL = "wldn-reviewer is still reviewing a batch: crew review wldn --wait waits for its summary"
    QUESTION = "wldn-reviewer is waiting on a question in its pane: answer it there; crew ends no reviewer at a question"

    @pytest.mark.parametrize("status", ["idle", "done"])
    def test_an_idle_reviewer_that_took_no_batch_and_wrote_no_summary_is_ended_and_started_afresh(self, status):
        assert plan.reviewer_up_said("wldn", "wldn-reviewer", status, False, False, False) == (
            "afresh", f"wldn-reviewer sat {status} having taken no batch and written no summary: crew ends it and starts the "
                      "batch's reviewer afresh")

    @pytest.mark.parametrize("status, took, written", [
        ("working", False, False),  # at work with no batch received: ended only with --force, which crew review takes none of
        ("working", True, False), ("idle", True, False),  # it took its batch: --wait ends it at its summary
        ("idle", False, True), ("idle", "the transcript can't be read", True)])  # a summary is written: --wait records it
    def test_a_reviewer_at_work_or_that_took_its_batch_or_wrote_its_summary_is_still_reviewing(self, status, took, written):
        assert plan.reviewer_up_said("wldn", "wldn-reviewer", status, False, took, written) == ("refuse", self.STILL)

    @pytest.mark.parametrize("status, asking", [("blocked", False), ("blocked", True), ("idle", True), ("done", True)])
    def test_a_reviewer_at_a_question_is_left_for_the_user(self, status, asking):
        assert plan.reviewer_up_said("wldn", "wldn-reviewer", status, asking, False, False) == ("refuse", self.QUESTION)

    def test_a_reviewer_crew_cannot_read_the_taking_of_is_left_as_it_is(self):
        """read.1: whether it took a batch unread is never taken as not."""
        assert plan.reviewer_up_said("wldn", "wldn-reviewer", "idle", False, "crew found no session for it", False) == (
            "refuse", "crew can't tell whether wldn-reviewer took a batch: crew found no session for it; it is left as it is")

    def test_what_the_reviewer_is_sent_opens_with_the_words_its_transcript_is_read_for(self, monkeypatch):
        monkeypatch.setattr(plan, "batch_unit_at", lambda fleet, label, bolt, unit: AT[bolt])
        assert plan.review_prompt(FLEET, "wldn", 7, "/f.md", [("x1", "b1", "abc1234", None)]).startswith(f"{plan.REVIEW_OPENS} 7 of wldn, ")


class TestAReviewerThatRunsAsItsKind:
    """A drive that runs its reviewer as its kind is asked a batch by crew review and handed it back by crew review
    delivered (design Decision 11; review-batches "A reviewer its drive runs as its kind gets its batch as an ask" and "A reviewer's run
    hands its batch back"): the batch ask's words, the --wait refusal, the batches a turn took, whether a summary is
    written, and what the delivery records, raises and asks. That the command does it on the stubs is
    t-journey-review's."""
    START = {"Act": "review.start", "Batch": "21", "At": "2026-10-31T10:00:00Z", "Units": "x1:swb-1@abc1234"}

    def fleet(self, **runs):
        return {"drives": {"wldn": {"label": "wldn", "machine": BOX, "blueprints": ["WilldanGroup/willdan-blueprints"], "roles": {},
                                        "runs": dict(dict.fromkeys(crew.KIND_ROLES, "standing"), **runs)}},
                "hosts": {}}

    def test_the_batches_a_turn_took_are_its_batch_asks_in_the_order_taken(self):
        held = [{"Id": "1", "Role": "reviewer", "What": "batch", "Names": "batch/21"}, {"Id": "2", "Role": "reviewer", "What": "tell"},
                {"Id": "3", "Role": "reviewer", "What": "batch", "Names": "batch/22"}, {"Id": "4", "Role": "reviewer", "What": "batch", "Names": "x"}]
        turn = {"Took": ["ask/3", "ask/2", "ask/1", "ask/4", "place/7@5", "ask/9"]}
        assert plan.batches_taken(turn, held) == [22, 21]

    def test_a_summary_is_written_once_its_file_is_as_new_as_its_start(self):
        t = plan.utc(self.START["At"]).timestamp()
        assert plan.batch_written(self.START, t) and plan.batch_written(self.START, t + 60)
        assert not plan.batch_written(self.START, t - 1) and not plan.batch_written(self.START, None) and not plan.batch_written(None, t)

    @pytest.fixture
    def asked(self, monkeypatch):
        got = {"asks": [], "emitted": []}
        monkeypatch.setattr(plan, "arrived", lambda fleet, machine: None)
        monkeypatch.setattr(plan, "review_start", lambda fleet, a: dict(N=21, FILE="/h/reports/batch-wldn-21.md", UNITS="x1:swb-1@abc1234",
                                                                        NAMES="x1", PROMPT="Review batch 21 of wldn, 1 change, ..."))
        monkeypatch.setattr(plan, "ask_write", lambda fleet, label, role, what, frm, names=None, key=None, words=None:
                            got["asks"].append((label, role, what, frm, names, key, words)))
        monkeypatch.setattr(plan.record, "emit", lambda label, act, on=(), **f: got["emitted"].append((act, list(on), f.get("Batch"))))
        monkeypatch.setattr(plan, "agent", lambda: "wldn-planner")
        monkeypatch.setattr(plan.crew, "main_holding", lambda *a: pytest.fail("a reviewer that runs as its kind is given no tab"))
        return got

    def test_crew_review_asks_the_reviewer_the_batch_and_opens_no_tab(self, asked, capsys):
        """review-batches, A reviewer that runs as its kind: the ask holds the batch's changes, how to read each and the
        file to write, no tab is opened and no reviewer started by crew."""
        import argparse
        plan.review_cmd(self.fleet(reviewer="on-demand"), argparse.Namespace(label="wldn", wait=False, timeout=0))
        assert asked["asks"] == [("wldn", "reviewer", "batch", "wldn-planner", "batch/21", "batch/21", "Review batch 21 of wldn, 1 change, ...")]
        assert asked["emitted"] == [("review.start", ["batch/21", "agent/wldn-reviewer", "unit/x1"], 21)]
        assert "wldn-reviewer is asked batch 21 of wldn, into /h/reports/batch-wldn-21.md" in capsys.readouterr().out

    def test_waiting_on_a_reviewer_that_runs_as_its_kind_is_refused(self, asked):
        """review-batches, Waiting on a reviewer that runs as its kind."""
        import argparse
        with pytest.raises(crew.Refusal, match="wldn runs its reviewer as its kind, so crew review --wait waits on nothing: the batch's "
                                               "delivery reaches wldn-planner as an ask"):
            plan.review_cmd(self.fleet(reviewer="on-demand"), argparse.Namespace(label="wldn", wait=True, timeout=0))
        assert asked["asks"] == [] and asked["emitted"] == []

    ASKS = ("%rec: Ask\n%key: Id\n\nId: 1\nRole: reviewer\nFrom: wldn-planner\nWhat: batch\nNames: batch/21\nKey: batch/21\nAt: 2026-10-31T10:00:00Z\n\n"
            "Id: 2\nRole: reviewer\nFrom: wldn-planner\nWhat: batch\nNames: batch/22\nKey: batch/22\nAt: 2026-10-31T10:00:00Z\n\n"
            "%rec: Turn\n%key: Turn\n\nTurn: 1\nRole: reviewer\nRun: wldn-reviewer\nPlace: crew-reviewer--wldn\nHost: " + BOX +
            "\nTook: ask/1\nTook: ask/2\nBegan: 2026-10-31T10:01:00Z\n")

    @pytest.fixture
    def run(self, monkeypatch, tmp_path):
        """wldn's reviewer's run on its main level's host, its turn having taken batches 21 and 22, each started; the
        delivery's acts kept."""
        import os
        got = {"asks": [], "emitted": [], "raised": [], "told": []}
        monkeypatch.setenv("FLUME_PLACE", "/flume/places/crew-reviewer--wldn")
        monkeypatch.setattr(plan.crew, "this_host", lambda: BOX)
        monkeypatch.setattr(plan, "state_of", lambda fleet, label: ("o/state", f"{label}/main"))
        monkeypatch.setattr(plan, "tip_of", lambda repo, ref, fresh=False: "tip")
        monkeypatch.setattr(plan, "show", lambda repo, tip, path: self.ASKS if path == "asks.rec" else None)
        monkeypatch.setattr(plan, "local_entries", lambda label, days=30: [self.START, dict(self.START, Batch="22")])
        monkeypatch.setattr(plan, "batch_file", lambda label, n: tmp_path / f"batch-{label}-{n}.md")
        monkeypatch.setattr(plan.cards, "host_entries", lambda record, label, host: [])
        monkeypatch.setattr(plan.crew, "tell", lambda fleet, name, text, **k: got["told"].append((name, text)) or True)

        def raised(fleet, row, acts=None, note=None):  # as card_heard tells the owner the line that adopts the card
            got["raised"].append(row["key"])
            acts.tell("wldn-planner", f"Your card {row['key']} is up for the user: call get_request (requestId req_1, name wldn-planner), "
                                      "to hear their answer.")
            return "req_1"
        monkeypatch.setattr(plan, "raise_batch", raised)
        monkeypatch.setattr(plan, "ask_write", lambda fleet, label, role, what, frm, names=None, key=None, words=None:
                            got["asks"].append((role, what, frm, names, key, words)))
        monkeypatch.setattr(plan.record, "emit", lambda label, act, on=(), **f: got["emitted"].append((act, list(on), f.get("Batch"))))
        written = tmp_path / "batch-wldn-21.md"
        written.write_text("# Batch 21\n")
        os.utime(written, (plan.utc(self.START["At"]).timestamp() + 60,) * 2)
        return got

    def delivered(self, fleet, label=None):
        import argparse
        plan.review_delivered(fleet, argparse.Namespace(label=label))

    def test_a_batch_delivered_is_recorded_its_card_raised_and_the_planner_asked_and_one_not_written_refused(self, run, tmp_path, capsys):
        """review-batches, A batch delivered and A summary not written."""
        with pytest.raises(crew.Refusal, match=rf"batch 22's summary {tmp_path}/batch-wldn-22.md is not written since its start, so it is not delivered"):
            self.delivered(self.fleet(reviewer="on-demand", planner="on-demand"))
        assert run["emitted"] == [("review.batch", ["batch/21", "unit/x1"], 21)]
        assert run["raised"] == ["batch/21"] and run["told"] == []
        (ask,) = run["asks"]
        assert ask[:5] == ("planner", "delivered", "wldn-reviewer", "batch/21", "delivered/21")
        assert ask[5] == (f"Batch 21 of wldn is reviewed, its summary {tmp_path}/batch-wldn-21.md. Your card batch/21 is up for the user: "
                          "call get_request (requestId req_1, name wldn-planner), to hear their answer.")
        assert f"batch 21 of wldn is delivered: {tmp_path}/batch-wldn-21.md" in capsys.readouterr().out

    def test_a_planner_that_stands_is_told_the_card_as_today_and_asked_nothing(self, run, tmp_path):
        (tmp_path / "batch-wldn-22.md").write_text("# Batch 22\n")
        self.delivered(self.fleet(reviewer="on-demand"))
        assert run["raised"] == ["batch/21", "batch/22"] and run["asks"] == []
        assert [n for n, _ in run["told"]] == ["wldn-planner", "wldn-planner"]

    def test_it_is_refused_anywhere_but_the_reviewers_run(self, run, monkeypatch):
        monkeypatch.setenv("FLUME_PLACE", "/flume/places/crew-planner--wldn")
        with pytest.raises(crew.Refusal, match="crew review delivered runs in a run of a drive's reviewer"):
            self.delivered(self.fleet(reviewer="on-demand", planner="on-demand"))
        monkeypatch.delenv("FLUME_PLACE")
        with pytest.raises(crew.Refusal, match="crew review delivered runs in a run of a drive's reviewer"):
            self.delivered(self.fleet(reviewer="on-demand"))
        assert run["emitted"] == [] and run["asks"] == []

    def test_a_run_with_no_open_turn_has_nothing_to_hand_back(self, run, monkeypatch):
        monkeypatch.setattr(plan, "show", lambda repo, tip, path: self.ASKS.replace("Began:", "Ended: 2026-10-31T10:30:00Z\nSaid: done\nBegan:"))
        with pytest.raises(crew.Refusal, match="wldn-reviewer has no open turn: crew role start takes the batches asked of it first"):
            self.delivered(self.fleet(reviewer="on-demand"))


class AtWork:
    """herdr's side of a Claude whose input still holds a batch crew read as not taken, told /exit: Claude takes the
    text and the /exit typed after it as one message and goes to work, as boomdrive-reviewer took batch 152."""

    def __init__(self):
        self.state, self.acts = "idle", []

    def status(self, pane, fresh=False):
        return self.state

    def run(self, *args):
        self.acts.append(args)
        if args[:2] == ("agent", "prompt") and args[3] == "/exit":
            self.state = "working"
        return types.SimpleNamespace(returncode=0, stdout="", stderr="")


class Main:
    """The main level's Agents as crew review reads and ends its reviewer, keeping what it was asked."""

    def __init__(self):
        self.stopped, self.closed, self.herdr, self.session = [], [], None, "boomdrive"

    def ensure(self):
        pass

    def agent_of(self, role):
        return f"boomdrive-{role}"

    def stop(self, role):
        self.stopped.append(role)

    def close_pane(self, role):
        self.closed.append(role)

    def get(self, kind, key):
        return None


class TestAReviewersWrittenSummaryMovesItsBatchOn:
    """deneb, 2026-12-09, crew v0.72.1, boomdrive's batch 152 (review-batches "A summary written to a batch's report path
    is the reviewer's work" and "A start whose batch the reviewer does not take is refused"; teams.2, teams.15): crew
    review started boomdrive-reviewer and sent it the batch twice while it was still starting, read neither sending as
    taken and recorded the start refused, the batch's text still in its input. The planner's next crew review read it
    idle having taken none and ended it: its /exit was typed after that text, and Claude took both as one message and
    went to work on the batch. The stop pressed Ctrl+C into it thirty seconds on, a second after it wrote the batch's
    whole summary, and refused; crew review then said the reviewer was still reviewing, and crew review --wait that the
    batch was never started, each naming the other, so the batch's card was never raised and its bolt waited."""
    REFUSED = "boomdrive-reviewer did not take batch 152, sent twice; nothing is left typed"
    START = {"Act": "review.start", "Batch": "152", "At": "2026-12-09T07:22:14Z", "Refused": REFUSED,
             "Units": "millpond-takes-a-sent-note-that-no-place-can-answer-as-a-signal:millpond-takes-sent-notes-no-place-answers@a7e442e"}
    TAKEN = {k: v for k, v in START.items() if k != "Refused"}
    STILL = ("refuse", "boomdrive-reviewer is still reviewing a batch: crew review boomdrive --wait waits for its summary")
    AFRESH = ("afresh", "boomdrive-reviewer sat idle having taken no batch and written no summary: crew ends it and starts the "
                        "batch's reviewer afresh")
    QUESTION = ("refuse", "boomdrive-reviewer is waiting on a question in its pane: answer it there; crew ends no reviewer at a question")
    UNREAD = ("refuse", "crew can't tell whether boomdrive-reviewer took a batch: crew found no session for it; it is left as it is")

    def next(self, wait, start, recorded, written, up):
        return plan.review_next("boomdrive", "boomdrive-reviewer", wait, start, recorded, written, up)

    def test_an_agent_its_exit_set_to_work_is_left_at_work_with_nothing_pressed_into_it(self, tmp_path, monkeypatch):
        """teams.2: a working agent is ended only with --force, so a stop whose /exit the agent took as a message, its
        input holding text, presses nothing more into it, where it pressed Ctrl+C twice thirty seconds on."""
        monkeypatch.setattr(crew, "nap", lambda seconds: None)
        agents = crew.Agents(None, "main", "boomdrive", "boomdrive", "boomdrive", tmp_path, ("reviewer",), "/w", None)
        agents.herdr = AtWork()
        agents.ensure()
        agents.put("panes", "reviewer", "w2:pB8")
        assert agents.stop("reviewer") == ("boomdrive-reviewer went to work on what its input held, taking its /exit as a "
                                           "message, so it did not exit; crew pressed nothing into it and left it running")
        assert agents.herdr.acts == [("agent", "prompt", "w2:pB8", "/exit")] and agents.ended == []

    def test_a_summary_written_after_a_refused_start_is_recorded_by_the_wait_while_crew_review_waits_on_it(self):
        assert self.next(False, self.START, False, True, self.STILL) == self.STILL
        assert self.next(True, self.START, False, True, self.STILL) == ("record", None)
        assert self.next(True, self.START, False, True, None) == ("record", None)  # the reviewer gone, its summary stands

    def test_a_refused_start_the_reviewer_took_after_all_is_waited_on(self):
        """Read as its transcript and herdr read it, as any agent crew sends a prompt to, never by the refusal alone."""
        assert self.next(True, self.START, False, False, self.STILL) == ("wait", None)
        assert self.next(True, self.START, False, False, self.UNREAD) == ("wait", None)

    def test_a_refused_start_no_reviewer_took_is_started_again_by_crew_review(self):
        assert self.next(True, self.START, False, False, None) == (
            "refuse", f"batch 152 of boomdrive was not started: {self.REFUSED}; crew review boomdrive starts it again")
        assert self.next(False, self.START, False, False, None) == ("start", None)
        assert self.next(True, self.START, False, False, self.AFRESH) == (
            "refuse", "boomdrive-reviewer took no batch, so no summary is coming: crew review boomdrive ends it and starts the "
                      "batch's reviewer afresh")
        assert self.next(False, self.START, False, False, self.AFRESH) == self.AFRESH

    def test_crew_review_starts_no_batch_over_a_summary_written_and_not_yet_recorded(self):
        """Its next batch would review the same changes again, or a refused one's number write over the summary."""
        for start in (self.START, self.TAKEN):
            assert self.next(False, start, False, True, None) == (
                "refuse", "batch 152's summary is written: crew review boomdrive --wait records it and raises its card")

    def test_review_and_its_wait_never_refuse_each_other_from_any_state_of_a_batch(self):
        """From any state of a started batch one of the two moves it on, but a question in the reviewer's pane, which
        waits on the user; a reviewer reads afresh only with nothing of a batch written (reviewer_up_said)."""
        for start in (self.START, self.TAKEN):
            for recorded in (False, True):
                for written in (False, True):
                    for up in (None, self.STILL, self.UNREAD) + (() if written else (self.AFRESH,)):
                        review, wait = self.next(False, start, recorded, written, up), self.next(True, start, recorded, written, up)
                        assert "refuse" not in (review[0], wait[0]) or review[0] != wait[0], (start, recorded, written, up, review, wait)
        assert self.next(False, None, False, False, None) == ("start", None)
        assert self.next(True, None, False, False, None) == (
            "refuse", "no batch of boomdrive has been started: crew review boomdrive starts one")

    @pytest.fixture
    def review(self, monkeypatch, tmp_path):
        """boomdrive's main level on deneb, its last batch 152's start refused; the acts crew review takes kept."""
        import os
        got = {"emitted": [], "raised": [], "main": Main(), "up": self.STILL, "status": "working"}
        monkeypatch.delenv("CLAUDE_PID", raising=False)
        monkeypatch.setattr(plan, "arrived", lambda fleet, machine: None)
        monkeypatch.setattr(plan, "not_held", lambda: None)
        monkeypatch.setattr(plan.crew, "this_host", lambda: "deneb")
        monkeypatch.setattr(plan.crew, "main_holding", lambda fleet, label, role: got["main"])
        monkeypatch.setattr(plan.crew, "agent_status", lambda fleet, name: got["status"])
        monkeypatch.setattr(plan, "reviewer_up", lambda fleet, label, m: got["up"])
        monkeypatch.setattr(plan, "local_entries", lambda label, days=30: [self.START])
        monkeypatch.setattr(plan, "batch_file", lambda label, n: tmp_path / f"batch-{label}-{n}.md")
        monkeypatch.setattr(plan, "review_start", lambda fleet, a: pytest.fail("crew review started a batch"))
        monkeypatch.setattr(plan.cards, "host_entries", lambda record, label, host: [])
        monkeypatch.setattr(plan, "raise_batch", lambda fleet, row, acts=None, note=None: got["raised"].append(row["key"]))
        monkeypatch.setattr(plan.record, "emit", lambda label, act, on=(), **f: got["emitted"].append((act, list(on), f.get("Batch"), f.get("Units"))))
        got["summary"] = tmp_path / "batch-boomdrive-152.md"
        got["write"] = lambda: (got["summary"].write_text("# Batch 152\n"),
                                os.utime(got["summary"], (plan.utc(self.START["At"]).timestamp() + 48,) * 2))
        return got

    def run(self, wait):
        import argparse
        fleet = {"drives": {"boomdrive": {"label": "boomdrive", "machine": "deneb", "runs": dict.fromkeys(crew.KIND_ROLES, "standing")}},
                 "hosts": {}}
        plan.review_cmd(fleet, argparse.Namespace(label="boomdrive", wait=wait, timeout=0))

    def test_the_wait_refuses_a_recorded_batch_while_a_change_is_due_one_never_started(self, review, monkeypatch, capsys):
        """review-batches "The due batch was never started" and "Nothing due"."""
        review["write"]()
        monkeypatch.setattr(plan, "local_entries", lambda label, days=30: [self.TAKEN, {"Act": "review.batch", "Batch": "152"}])
        due = [("x1", "b1", "abc1234", "2026-12-09T08:00:00Z")]
        monkeypatch.setattr(plan, "batch_due_now", lambda fleet, label: (due, [], {}), raising=False)
        with pytest.raises(crew.Refusal, match="no batch is started for what is due since, x1: crew review boomdrive starts it"):
            self.run(True)
        assert "batch summary" not in capsys.readouterr().out and review["main"].stopped == []
        due.clear()
        self.run(True)
        assert f"batch summary: {review['summary']}" in capsys.readouterr().out

    def test_the_wait_records_a_refused_starts_written_summary_and_raises_its_card(self, review, capsys):
        review["write"]()
        with pytest.raises(crew.Refusal, match="batch 152's summary is written: crew review boomdrive --wait records it"):
            review["up"] = None
            self.run(False)
        review["up"] = self.STILL
        with pytest.raises(crew.Refusal, match="boomdrive-reviewer is still reviewing a batch"):
            self.run(False)
        self.run(True)
        assert review["emitted"] == [("review.batch", ["batch/152", "unit/millpond-takes-a-sent-note-that-no-place-can-answer-as-a-signal"],
                                      152, self.START["Units"])]
        assert review["raised"] == ["batch/152"]
        assert review["main"].stopped == ["reviewer"] and review["main"].closed == ["reviewer"]
        assert f"batch summary: {review['summary']}" in capsys.readouterr().out

    def test_the_wait_waits_on_a_refused_start_its_reviewer_is_at_work_on(self, review):
        with pytest.raises(plan.Stopped):
            self.run(True)
        assert review["emitted"] == [] and review["raised"] == [] and review["main"].stopped == []

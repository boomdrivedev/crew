"""An amendment never drops a live place (the change an-amendment-never-drops-a-live-place; the accepted decision
a-changed-claim-reaches-work-in-flight-as-an-amendment@c86ebdebdab2): an amendment of a started bolt's unit whose
launch stands is recorded with it and told to its place by a message, nothing dropped (runner.amending,
plan.amend_place); words as they were change nothing; a unit no place of which can stand is launched anew with its new
words; a proposal's drop of work whose launch stands marks it Cancel and drops nothing (runner.cancelling,
plan.op_unit_drop); its card, cancel/<name>, is raised from the rail's row (cards.cancel_card, plan.cancel_rows) and
its answer carried in the planner's name (plan.cancels_due, plan.cancels_change, plan.sweep_cancels), the card closed
with which (plan.row_gone). Each on plain facts (code.7). The regression is boomdrive's proposal 510 of 2026-12-14:
approved at 20:14:02Z while deneb's runner, which launched boomdrive/4678's place at 19:54:56Z, still answered it held,
so crew dropped the place mid-apply (boomdrive/4807) and Flume refused its launch anew (boomdrive/4808)."""
import json

import pytest

from facts import FactsWrite, apply, flume_fixture, flume_plan, known, madswan_fleet

import cards
import plan
import runner

FLEET = madswan_fleet()


@pytest.fixture(autouse=True)
def writer(monkeypatch):
    """A write to a started bolt's places appends requests, which name their writer."""
    monkeypatch.setenv("CREW_AGENT", "chuck@mac-studio")


def reading(outcome=None, fixture=None, why=None):
    """deneb's runner as crew read it: request 1, a's launch, answered as given, its place's status a Flume status
    fixture (flume_fixture)."""
    if why:
        return {"deneb": {"host": "deneb", "branch": "madswan/runner/deneb", "tip": "a" * 40, "why": why}}
    status = json.loads(flume_fixture(fixture).read_text()) if fixture else None
    where = status["status"]["places"][0]["place"].split("@")[0] if status else "/crew/places/change--a"
    answers = (
        {1: plan.Rec("Answer", [("Request", "1"), ("Outcome", outcome), ("Place", where), ("At", "2026-10-31T12:01:00Z")])}
        if outcome
        else {}
    )
    places = {1: {"place": where, "at": "2026-10-31T12:02:00Z", "status": status, "why": None}} if status else {}
    return {"deneb": {"host": "deneb", "branch": "madswan/runner/deneb", "tip": "a" * 40, "why": None,
                      "runner": None, "answers": answers, "places": places}}


def started(runners, proposals=None):
    """a and b after it, launched on started x as the start launched them (requests 1 and 2)."""
    w = FactsWrite(flume_plan([("x", None, None)], [("a", "x", [], "unit", ["README.md"]), ("b", "x", ["a"], "unit", [])]),
                   runners=runners, label="madswan")
    w.plan.bolt("x").set("Path", "flume")
    plan.reach_places(FLEET, w, "x", priority=1000000000000)
    if proposals:
        w.files["proposals.rec"] = proposals
    return w


def new_requests(w):
    return [{f: v for f, v in r.fields if f not in ("Date", "By")} for r in plan.Plan(w.files["requests.rec"]).recs("Request")[2:]]


def amend(runners, words="Build a another way.", n=None, proposals=None):
    w = started(runners, proposals)
    apply(w, f'unit amend a "{words}"', ctx=known(w, n=n, fleet=FLEET))
    return w, new_requests(w)


CASE = plan.PROPOSALS + "\nProposal: 4\nState: open\nDo: unit amend a \"Build a another way.\"\nCase: The rail reads it.\n"


class TestAnAmendmentIsAMessage:
    """bolt-plan "A unit's intent is amended through crew, and its place is told": a unit whose launch stands keeps its
    place; the plan records the amendment and a message tells its place (Decision 2)."""

    @pytest.mark.parametrize("outcome, fixture", [
        ("launched", "flume-0.52.0/apply"), ("launched", "code"), ("launched", None), ("held", None), (None, None)])
    def test_a_unit_whose_launch_stands_is_told_and_nothing_dropped(self, outcome, fixture):
        """Launched in apply or code, launched with no status carried yet, held by the runner or not yet answered: one
        message, no drop, no launch anew, its dependent left as it stands."""
        w, new = amend(reading(outcome, fixture))
        assert [(r["Act"], r["Work"], r["Of"]) for r in new] == [("message", "unit/a", "1")]
        u = w.plan.unit("a")
        assert (u.get("Intent"), u.get("Was"), u.get("Amended")) == ("Build a another way.", "Build a.", "intent")

    def test_the_regression_a_held_answer_while_the_place_stands(self):
        """boomdrive/4678: launched at 19:54:56Z, still answered held at proposal 510's approval; crew dropped it
        (4807) and launched it anew (4808). Now the approval tells it, and drops nothing."""
        _, new = amend(reading("held"), n=4, proposals=CASE)
        assert [r["Act"] for r in new] == ["message"]
        assert not any(r["Act"] in ("drop", "launch", "retry") for r in new)

    def test_the_message_carries_the_new_words_what_they_replace_and_the_case(self):
        w, new = amend(reading("launched", "flume-0.52.0/apply"), n=4, proposals=CASE)
        assert new[0]["Words"] == (
            "[crew] This unit's words were amended by proposal 4. Its words are now: Build a another way. They were: "
            "Build a. Your place keeps the brief it launched with: carry on, revising your change to the new words. "
            "The planner's case, as the user approved it: The rail reads it. The plan records the amendment on unit a, "
            "Intent and Was, in madswan/main's plan.rec.")
        assert w.plan.unit("a").get("Amended") == "proposal/4"

    def test_words_as_they_were_change_nothing(self):
        """Decision 1: the same words reach no place, mark nothing and record no Was."""
        w, new = amend(reading("launched", "code"), words="Build a.")
        assert new == []
        u = w.plan.unit("a")
        assert (u.get("Intent"), u.get("Was"), u.get("Amended")) == ("Build a.", None, None)

    def test_words_as_they_were_are_not_refused_for_a_merged_unit(self):
        w = FactsWrite(flume_plan([("x", None, None)], [("a", None, [], "unit", [])]), label="madswan")
        apply(w, 'unit amend a "Build a."', ctx=known(w, stages={"a": "merged"}))
        assert w.plan.unit("a").get("Intent") == "Build a."

    @pytest.mark.parametrize("outcome", ["refused"])
    def test_a_unit_no_place_of_which_can_stand_is_launched_anew_with_its_words(self, outcome):
        """Decision 4: its newest launch refused by the runner, so no place of it stands: launched anew carrying the new
        words, unmarked, its dependent launched again after it, and no message."""
        w, new = amend(reading(outcome))
        assert w.plan.unit("a").get("Amended") is None and w.plan.unit("a").get("Was") is None
        assert [(r["Act"], r["Work"], r.get("Of"), r.get("After"), r.get("Brief")) for r in new] == [
            ("drop", "unit/a", "1", None, None), ("drop", "unit/b", "2", None, None),
            ("launch", "unit/a", None, None, "Build a another way. Sources: README.md."),
            ("launch", "unit/b", None, "5", "Build b.")]

    def test_a_runner_crew_cannot_read_refuses_the_amendment(self):
        with pytest.raises(plan.Refusal, match="^can't tell how far unit/a's place has got, so the amendment can't reach it: "):
            amend({})

    def test_a_place_that_has_merged_is_not_amended(self):
        with pytest.raises(plan.Refusal, match=r"^unit/a's place .* has merged into its bolt, so it is not amended"):
            amend(reading("launched", "landed"))


class TestAmending:
    """runner.amending, the decision alone."""

    def test_its_answers(self):
        launch = plan.Rec("Request", [("Request", "1"), ("Act", "launch"), ("Work", "unit/a")])
        held = plan.Rec("Answer", [("Request", "1"), ("Outcome", "held")])
        refused = plan.Rec("Answer", [("Request", "1"), ("Outcome", "refused")])
        assert runner.amending("unit/a", None, None, None, True) == ("again", None)
        assert runner.amending("unit/a", launch, refused, None, True) == ("again", None)
        assert runner.amending("unit/a", launch, held, None, True) == ("message", None)
        assert runner.amending("unit/a", launch, None, None, True) == ("message", None)
        how, why = runner.amending("unit/a", launch, None, None, "deneb's runner can't be read")
        assert how == "refused" and why.endswith("deneb's runner can't be read")


class TestTheMessageRequest:
    """runner.request_refusal of a message: it names a unit's launch and its words."""

    def requests(self):
        return [plan.Rec("Request", runner.request_fields(1, "launch", "unit/a", dict(
            Repo="crew", Kind="change", Name="a", Base="bolt/x", Priority=1, Intent="madswan/x",
            Recipient="madswan/planner", Brief="Build a."), "2026-10-31T12:00:00Z", "madswan-planner"))]

    def new(self, **given):
        return plan.Rec("Request", runner.request_fields(2, "message", given.pop("work", "unit/a"), given,
                                                         "2026-10-31T12:00:00Z", "madswan-planner"))

    def test_a_message_of_a_units_launch_passes(self):
        assert runner.request_refusal(self.requests(), self.new(Of=1, Words="The words.")) is None

    def test_it_names_its_launch_and_words(self):
        assert runner.request_refusal(self.requests(), self.new(Of=1)) == (
            "message 2 for unit/a names no Words: a message carries Request, Act, Work, Date, By, Of, Words")
        assert runner.request_refusal(self.requests(), self.new(Of=3, Words="w")).startswith(
            "message 2 for unit/a names request 3, which is no launch")

    def test_the_schema_takes_it(self):
        assert "message" in runner.REQUESTS.split("%type: Act enum ", 1)[1].splitlines()[0].split()


def drop(runners, n=4, stage=None):
    w = started(runners)
    apply(w, 'unit drop a "Not needed now."', ctx=known(w, n=n, fleet=FLEET, stages={"a": stage} if stage else None))
    return w, new_requests(w)


class TestAProposalsDropOfAPlaceThatStands:
    """bolt-plan "A proposal's drop of work whose place stands drops nothing until the user answers its card"
    (Decision 3)."""

    @pytest.mark.parametrize("outcome, fixture", [
        ("launched", "flume-0.52.0/apply"), ("launched", None), ("held", None), (None, None)])
    def test_it_stays_marked_cancel_and_nothing_is_dropped(self, outcome, fixture):
        w, new = drop(reading(outcome, fixture))
        assert new == []
        assert w.plan.unit("a").get("Cancel") == "proposal/4"
        assert w.plan.unit("b").all("After") == ["a"]

    def test_its_entry_is_held_and_says_why(self):
        w = started(reading("launched", "flume-0.52.0/apply"))
        ctx = known(w, n=4, fleet=FLEET)
        op = plan.OPS[("unit", "drop")](ctx, plan.do_args("madswan", 'unit drop a "Not needed now."'))
        op.change(w)
        assert op.fields == {"State": "held", "Note": (
            "unit a's place stands, so proposal 4 drops nothing of it yet: it stays in the plan marked Cancel, and its "
            "card, cancel/a, asks the user whether to cancel its place or keep it")}

    def test_the_users_own_drop_drops_at_once(self):
        w = started(reading("launched", "flume-0.52.0/apply"))
        apply(w, 'unit drop a "Not needed now."', ctx=known(w, fleet=FLEET))
        assert w.plan.unit("a") is None
        assert [(r["Act"], r["Work"], r.get("Of")) for r in new_requests(w)][0] == ("drop", "unit/a", "1")

    @pytest.mark.parametrize("outcome", ["refused"])
    def test_work_no_place_of_which_stands_is_dropped(self, outcome):
        w, new = drop(reading(outcome))
        assert w.plan.unit("a") is None
        assert ("drop", "unit/a", "1") in [(r["Act"], r["Work"], r.get("Of")) for r in new]

    def test_cancelling_the_decision_alone(self):
        launch = plan.Rec("Request", [("Request", "1"), ("Act", "launch"), ("Work", "unit/a")])
        refused = plan.Rec("Answer", [("Request", "1"), ("Outcome", "refused")])
        assert runner.cancelling("unit/a", None, None, None, True) == "drop"
        assert runner.cancelling("unit/a", launch, refused, None, True) == "drop"
        assert runner.cancelling("unit/a", launch, None, None, True) == "card"
        assert runner.cancelling("unit/a", launch, None, None, "deneb's runner can't be read") == "card"


def marked(answer=None, at="2026-10-31T12:10:00Z"):
    """madswan's plan with a marked Cancel by proposal 4 in started x, its held drop recorded at 12:05, and the user's
    answer on cancel/a when given."""
    w = started(reading("launched", "flume-0.52.0/apply"))
    w.plan.unit("a").set("Cancel", "proposal/4")
    es = [dict(Act="unit.drop", State="held", On=["unit/a", "bolt/x"], At="2026-10-31T12:05:00Z", Id="1")]
    if answer:
        es.append(dict(Act="card.answer", Key="cancel/a", Card="req_1", Answer=answer, On=["unit/a"], At=at, Id="2"))
    return w, es


class TestTheCancelCard:
    """The card a proposal's drop of a place that stands raises, and its row (Decision 3)."""

    def test_its_row(self):
        w, es = marked()
        rows = plan.cancel_rows([("madswan", "repo", "tip", w.plan)], {"madswan": es})
        assert [(r["group"], r["key"], r["cancel"]) for r in rows] == [("cancels", "cancel/a", dict(
            unit="a", kind="unit", bolt="x", repo="crew", proposal="4", intent="Build a."))]
        assert plan.row_owner_name(rows[0]) == "madswan-planner"
        assert plan.utc("2026-10-31T12:05:00Z") == rows[0]["at"]

    def test_the_card(self):
        b = cards.cancel_card(dict(unit="a", kind="unit", bolt="x", proposal="4", intent="Build a."))
        assert b["key"] == "cancel/a"
        c = b["card"]
        assert c["title"] == "Cancel unit a's place?" and c["kind"] == "choice"
        assert [o["id"] for o in c["options"]] == ["cancel", "keep"]
        assert c["summary"].startswith("Proposal 4, which you approved, drops unit a from bolt x, and its place stands")

    def test_it_is_crews_own_and_the_units_row(self):
        assert plan.crews_key("cancel/a") == "cancel" and cards.row_object("cancel/a") == "unit/a"
        assert plan.RAISES["cancel"] == "raise_cancel" and "cancels" in plan.RAIL

    @pytest.mark.parametrize("answer, how", [
        ("picked cancel", "cancel"), ("picked keep", "keep"), ("picked cancel, with a note", "cancel"),
        ("answered with a note", None)])
    def test_its_answer_is_due(self, answer, how):
        w, es = marked(answer)
        assert plan.cancels_due(w.plan, es, plan.cancel_answers(es, [], {})) == [("a", how, answer)]

    def test_an_answer_from_before_its_held_drop_is_none(self):
        w, es = marked("picked cancel", at="2026-10-31T12:00:00Z")
        assert plan.cancels_due(w.plan, es, plan.cancel_answers(es, [], {})) == []

    def test_this_reads_answer_counts(self):
        w, es = marked()
        answers = plan.cancel_answers(es, [{"card": "req_1", "key": "cancel/a"}],
                                      {"req_1": {"at": plan.utc("2026-10-31T12:10:00Z"), "answer": "picked keep"}})
        assert plan.cancels_due(w.plan, es, answers) == [("a", "keep", "picked keep")]


class TestTheAnswerCarried:
    """plan.cancels_change: cancel drops the place, keep lifts the mark (Decision 3)."""

    def test_cancel_removes_it_and_drops_its_place(self):
        w, _ = marked()
        out = plan.cancels_change(FLEET, w, "madswan", [("a", "cancel", "picked cancel")])
        assert out == [dict(label="madswan", work="unit/a", how="cancel")]
        assert w.plan.unit("a") is None and w.plan.unit("b").all("After") == []
        assert ("drop", "unit/a", "1") in [(r["Act"], r["Work"], r.get("Of")) for r in new_requests(w)]
        assert (w.act, w.fields["Key"], w.fields["Answer"]) == ("unit.cancel", "cancel/a", "picked cancel")
        assert w.fields["Note"] == runner.drop_kept_said("unit", "a", "bolt/x")

    def test_keep_lifts_the_mark_and_drops_nothing(self):
        w, _ = marked()
        plan.cancels_change(FLEET, w, "madswan", [("a", "keep", "picked keep")])
        assert w.plan.unit("a").get("Cancel") is None and new_requests(w) == []
        assert w.act == "unit.keep"

    def test_a_place_merged_since_is_kept(self):
        w = started(reading("launched", "landed"))
        w.plan.unit("a").set("Cancel", "proposal/4")
        out = plan.cancels_change(FLEET, w, "madswan", [("a", "cancel", "picked cancel")])
        assert out[0]["how"] == "keep" and w.plan.unit("a").get("Cancel") is None

    def test_nothing_due_at_the_tip_writes_nothing(self):
        w, _ = marked()
        w.plan.unit("a").drop("Cancel")
        with pytest.raises(plan.Unposted):
            plan.cancels_change(FLEET, w, "madswan", [("a", "cancel", "picked cancel")])

    @pytest.mark.parametrize("act, said", [
        ("unit.cancel", ("its place was dropped, on your word", None)),
        ("unit.keep", ("it was kept, on your word, and its place goes on", None)),
        ("unit.drop", (None, "it was dropped by your own hand")),
        (None, (None, "it no longer waits on your word"))])
    def test_its_card_closes_with_which(self, act, said):
        es = [dict(Act="unit.drop", State="held", On=["unit/a"], At="2026-10-31T12:05:00Z")]
        es += [dict(Act=act, On=["unit/a", "bolt/x"], At="2026-10-31T12:10:00Z")] if act else []
        assert plan.row_gone("cancel/a", es) == said


class SweepActs:
    """A stand-in for what sweep_cancels reaches (plan.SweepActs): this host and the write, each post recorded."""

    def __init__(self, here="deneb", refused=None):
        self.here, self.refused, self.posts = here, refused, []

    def host(self):
        return self.here

    def post_cancels(self, label, owner, due):
        from crew import Refusal
        self.posts.append((label, owner, due))
        if self.refused:
            raise Refusal(self.refused)
        return [dict(label=label, work="unit/a", how=due[0][1])]


class TestTheSweep:
    """plan.sweep_cancels: on the main level's host, the answers carried by one write in the planner's name."""

    def read(self, answer):
        w, es = marked(answer)
        return dict(found=[("madswan", "repo", "tip", w.plan)], logs={"madswan": es}, cards=[], swept={})

    def test_the_main_level_hosts_read_carries_it_in_the_planners_name(self):
        acts = SweepActs()
        assert plan.sweep_cancels(FLEET, self.read("picked cancel"), acts) == {
            "done": [dict(label="madswan", work="unit/a", how="cancel")], "undone": []}
        assert acts.posts == [("madswan", "madswan-planner", [("a", "cancel", "picked cancel")])]

    def test_another_host_or_no_pick_writes_nothing(self):
        acts = SweepActs(here="mac-studio")
        assert plan.sweep_cancels(FLEET, self.read("picked cancel"), acts) == {"done": [], "undone": []}
        acts = SweepActs()
        assert plan.sweep_cancels(FLEET, self.read("answered with a note"), acts) == {"done": [], "undone": []}
        assert acts.posts == []

    def test_a_write_refused_is_said_and_the_rails_text_names_each(self):
        acts = SweepActs(refused="madswan/main could not be pushed")
        out = plan.sweep_cancels(FLEET, self.read("picked keep"), acts)
        assert out == {"done": [], "undone": [dict(label="madswan", why="madswan/main could not be pushed")]}
        assert plan.cancels_said({"done": [dict(label="madswan", work="unit/a", how="cancel")], "undone": out["undone"]}) == [
            "", "cancel cards carried, on the user's word:", "  unit/a (madswan): its place dropped", "",
            "cancel cards not carried:", "  madswan: madswan/main could not be pushed"]
        assert plan.cancels_said(None) == []


def test_flume_holds_an_agent_running_in_each_stage_it_names_so():
    """runner.flume_facts' running, which RUNNING names (flume crates/flume-seams/src/held.rs StageState::running)."""
    def running(fixture):
        status = json.loads(flume_fixture(fixture).read_text())
        return runner.flume_facts(status, status["status"]["places"][0]["place"])["running"]
    assert (running("code"), running("sent-back"), running("submitted"), running("on-hold")) == (("code",), ("code",), (), ())

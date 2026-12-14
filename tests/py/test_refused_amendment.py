"""An amendment's retry Flume refused while its place's stage was live is asked again once it is not (the change
a-refused-amendment-retry-is-posted-again; bolt-teams "An amendment's retry refused while its place's stage is live is
asked again once it is not" and "The rail's read asks a refused amendment's retry again by one plan write in the
planner's name"; run-record "An amendment's retry crew asks again is one entry naming its request"): which retries are
due again, from crew's requests and the runner's answers and its carry of Flume's status of the place
(runner.amendment_retries_due), on flume 0.3.6's shapes (tests/py/flume-0.3.6/); the plan write that asks them in the
planner's name (plan.retries_change); and the rail read's sweep that finds them (plan.sweep_retries), on a stand-in for
what it reaches. Each on plain facts (code.7). The regression is boomdrive's proposal 165 of 2026-12-04: its amendment's
retry, request 2598, refused at 23:22:46Z while the unit's code ran, and asked of nobody again."""
import pytest

from facts import FactsWrite, apply, flume_plan, known, madswan_fleet, ran
import crew
import plan
import runner

AT, BY = "2026-10-31T12:00:00Z", "madswan-planner"
# The unit's launch, request 1, as a start appends it (runner.reach).
LAUNCH = dict(Repo="crew", Kind="change", Name="a", Base="bolt/x", Priority=1000000000000, Intent="madswan/x",
              Recipient="madswan/planner", Brief="Build a. Sources: README.md.")
# An amendment's retry of its place's stage, here construct, as plan.amend_place asks it with plan.again_words.
WORDS = ("Build a another way. Sources: README.md. This unit's intent was amended by proposal 4; revise the existing "
         "change to it. The planner's case, as the user approved it: The rail reads it.")
# Flume's refusal of request 2598 on 2026-12-04, as deneb's runner answered it, its place named a.
WORKING = ("the agent flume:4665e7dad81e:change--a:code:1 of the stage code is live and has begun, and a retry never ends "
           "a working session; end it first with flume stop /crew/places/change--a, --force where it is not quiet, then retry")
QUIET = "the agent flume:4665e7dad81e:change--a:code:1 is not quiet; ask again forced to end it"


def rec(n, act, work="unit/a", **given):
    return plan.Rec("Request", runner.request_fields(n, act, work, dict(LAUNCH, **given) if act == "launch" else given, AT, BY))


def retry(words=WORDS, stage="construct"):
    return ("retry", dict(Of=1, Stage=stage, Words=words))


def requests(*more):
    """requests.rec's records: request 1 the launch of unit/a, then each given (act, {fields}), numbered in turn."""
    return [rec(1, "launch")] + [rec(n, act, **given) for n, (act, given) in enumerate(more, start=2)]


def reads(fixture, refused=None, done=(), carried="2026-10-31T12:02:00Z"):
    """deneb's runner as crew reads it: request 1 launched at the place the flume 0.3.6 fixture stands at, carried at
    carried, and each request in refused, {number: words}, answered refused at 12:01:00Z, and each in done answered
    done."""
    r = ran({1: fixture}, refused=refused, done=done)
    r["deneb"]["places"][1]["at"] = carried
    return r


def due(rs, rd):
    return runner.amendment_retries_due(rs, rd)


ASKED_AGAIN = ("retry", "unit/a", {"Of": "1", "Stage": "construct", "Words": WORDS})


class TestDue:
    """runner.amendment_retries_due: an amendment's retry refused for the place's live agent alone is due again once
    Flume's status, carried after the refusal, reads no stage running, once for each refusal (design Decision 2)."""

    def test_refused_while_code_runs_and_asked_again_once_its_stages_have_ended(self):
        """bolt-teams, Refused while code runs: proposal 165's retry, refused while the unit's code had begun, asks
        nothing while code still runs, and is asked again, with its stage and words, once every stage has delivered."""
        rs = requests(retry())
        assert due(rs, reads("code", refused={2: WORKING})) == []
        assert due(rs, reads("submitted", refused={2: WORKING})) == [ASKED_AGAIN]

    @pytest.mark.parametrize("fixture", ["stopped-short", "on-hold", "stalled", "queued"])
    def test_a_place_that_waits_is_asked_again(self, fixture):
        """bolt-teams, The place waits: stopped short asking, held, its agent lost, or waiting for room, no stage runs."""
        assert due(requests(retry()), reads(fixture, refused={2: WORKING})) == [ASKED_AGAIN]

    def test_an_agent_that_was_not_quiet_is_a_live_refusal_too(self):
        assert due(requests(retry()), reads("code", refused={2: QUIET})) == []
        assert due(requests(retry()), reads("submitted", refused={2: QUIET})) == [ASKED_AGAIN]

    def test_once_for_each_refusal(self):
        """bolt-teams, Asked again once: the retry asked again and unanswered asks none; refused again while code runs,
        it is asked again once code has ended again; taken, it asks none."""
        rs = requests(retry(), retry())
        assert due(rs, reads("submitted", refused={2: WORKING})) == []
        assert due(rs, reads("sent-back", refused={2: WORKING, 3: WORKING})) == []
        assert due(rs, reads("submitted", refused={2: WORKING, 3: WORKING})) == [ASKED_AGAIN]
        assert due(rs, reads("submitted", refused={2: WORKING}, done=[3])) == []

    def test_a_status_carried_no_later_than_the_refusal_asks_nothing(self):
        """A carry from before Flume refused it says nothing of the stage since."""
        rs = requests(retry())
        assert due(rs, reads("submitted", refused={2: WORKING}, carried="2026-10-31T12:01:00Z")) == []
        assert due(rs, reads("submitted", refused={2: WORKING}, carried="2026-10-31T12:00:59Z")) == []
        assert due(rs, reads("submitted", refused={2: WORKING}, carried="soon")) == []

    def test_a_refusal_of_other_words_asks_nothing(self):
        """bolt-teams, Refused for anything else: Flume refuses a place whose work is over, or a stage it lacks, for
        good."""
        for words in ("the work of the place /crew/places/change--a is over", "the place /crew/places/change--a has no stage construct"):
            assert due(requests(retry()), reads("submitted", refused={2: words})) == []

    def test_a_retry_that_is_no_amendments_is_left(self):
        """bolt-teams, An answer's retry: a retry crew answer asked, refused while its stage ran, is not asked again."""
        assert due(requests(retry(words="Use the runner's words.", stage="code")), reads("submitted", refused={2: WORKING})) == []
        assert due(requests(retry(words="Build a another way. Sources: README.md.")), reads("submitted", refused={2: WORKING})) == []

    @pytest.mark.parametrize("stage", ["code", "main.apply#1/1", None])
    def test_an_amendments_retry_of_any_stage_is_asked_again_with_its_stage(self, stage):
        """An amendment's retry names the place's own stage, construct, code, a statechart kind's session or none
        (Decision 2 of an-amendment-retries-the-places-own-stage): each is asked again as it was asked."""
        rs = requests(retry(stage=stage))
        assert runner.amendment_retry(rs[-1])
        assert due(rs, reads("submitted", refused={2: WORKING})) == [("retry", "unit/a", dict(ASKED_AGAIN[2], Stage=stage))]

    def test_a_retry_of_the_submission_is_no_amendments(self):
        r = rec(2, "retry", Of=1, Submission=True, Words=WORDS)
        assert not runner.amendment_retry(r)

    def test_the_newest_amendment_is_the_one_asked(self):
        """Two amendments in turn, the second's retry refused while code ran: the second's words are asked again."""
        later = WORDS.replace("another way", "a third way").replace("proposal 4", "proposal 5")
        rs = requests(retry(), retry(words=later))
        assert due(rs, reads("submitted", refused={2: WORKING, 3: WORKING})) == [("retry", "unit/a", dict(ASKED_AGAIN[2], Words=later))]

    @pytest.mark.parametrize("fixture", ["landed", "dropped"])
    def test_a_place_over_asks_nothing(self, fixture):
        """A place that has merged or been dropped is not amended (plan.6)."""
        assert due(requests(retry()), reads(fixture, refused={2: WORKING})) == []

    def test_a_dropped_launch_or_what_crew_cant_read_asks_nothing(self):
        assert due(requests(retry(), ("drop", dict(Of=1))), reads("submitted", refused={2: WORKING})) == []
        assert due(requests(retry()), {}) == []
        unread = {"deneb": {"host": "deneb", "branch": "madswan/runner/deneb", "tip": "a" * 40,
                            "why": "deneb's runner can't be read: madswan/runner/deneb at aaaaaaa: it holds no runner.rec"}}
        assert due(requests(retry()), unread) == []
        r = reads("submitted", refused={2: WORKING})
        r["deneb"]["places"][1].update(status=None, why="places.rec's status of the place of request 1 is no JSON")
        assert due(requests(retry()), r) == []

    def test_the_status_lists_no_stages(self):
        """Flume's status giving no stages can't say none runs (read.1)."""
        r = reads("submitted", refused={2: WORKING})
        del r["deneb"]["places"][1]["status"]["status"]["places"][0]["stages"]
        assert runner.flume_facts(r["deneb"]["places"][1]["status"], r["deneb"]["places"][1]["place"])["running"] is None
        assert due(requests(retry()), r) == []

    def test_running_names_each_stage_flume_holds_its_agent_running_in(self):
        def running(fixture):
            r = reads(fixture)
            return runner.flume_facts(r["deneb"]["places"][1]["status"], r["deneb"]["places"][1]["place"])["running"]
        assert (running("code"), running("sent-back"), running("submitted"), running("on-hold")) == (("code",), ("code",), (), ())


class TestTheAmendmentReachesItsPlace:
    """The regression whole: the user approves proposal 4 amending a while its place is in code; the approval asks a
    retry of a's code, the stage its place runs, with the amendment's words (bolt-teams, An amendment of a unit in code);
    the runner answers it refused as Flume refused proposal 165's; and once the place's stages have ended, the planner's
    write asks the same retry again, with no word of the user's."""
    FLEET = madswan_fleet()

    @pytest.fixture(autouse=True)
    def writer(self, monkeypatch):
        monkeypatch.setenv("CREW_AGENT", "madswan-planner")
        monkeypatch.setattr(crew, "this_host", lambda: "deneb")

    def test_the_refused_retry_is_asked_again_with_its_words(self):
        w = FactsWrite(flume_plan([("x", None, None)], [("a", "x", [], "unit", ["README.md"])]), runners=ran({1: "code"}), label="madswan")
        w.plan.bolt("x").set("Path", "flume")
        plan.reach_places(self.FLEET, w, "x", priority=1000000000000)
        w.files["proposals.rec"] = plan.PROPOSALS + "\nProposal: 4\nState: open\nDo: unit amend a \"Build a another way.\"\nCase: The rail reads it.\n"
        apply(w, 'unit amend a "Build a another way."', ctx=known(w, n=4, fleet=self.FLEET))
        first = plan.Plan(w.files["requests.rec"]).recs("Request")[-1]
        assert (first.get("Request"), first.get("Act"), first.get("Stage")) == ("2", "retry", "code")
        assert runner.amendment_retry(first)

        refused = ran({1: "code"}, refused={2: WORKING})
        again = FactsWrite(w.plan.text(), files=dict(w.files), label="madswan")
        with pytest.raises(plan.Unposted):  # code still runs: nothing asked
            plan.retries_change(again, "madswan", refused)
        assert again.files["requests.rec"] == w.files["requests.rec"]

        ended = ran({1: "submitted"}, refused={2: WORKING})
        got = plan.retries_change(again, "madswan", ended)
        assert got == [dict(label="madswan", work="unit/a", request=3, of="1")]
        asked = plan.Plan(again.files["requests.rec"]).recs("Request")[-1]
        assert [(f, v) for f, v in asked.fields if f != "Date"] == [
            ("Request", "3"), ("Act", "retry"), ("Work", "unit/a"), ("Of", "1"), ("Stage", "code"),
            ("Words", first.get("Words")), ("By", "madswan-planner")]
        assert runner.amendment_retries_due(plan.Plan(again.files["requests.rec"]).recs("Request"), ended) == []


class TestRetriesWrite:
    """plan.retries_change: the retries due asked by one plan write, judged again at its tip, each recorded as a
    unit.retry naming its request and its bolt, and none of its words (design Decision 3; run-record "An amendment's
    retry crew asks again is one entry naming its request")."""

    @pytest.fixture(autouse=True)
    def writer(self, monkeypatch):
        monkeypatch.setenv("CREW_AGENT", "madswan-planner")
        monkeypatch.setattr(crew, "this_host", lambda: "deneb")

    def write(self, *more):
        rs = requests(retry(), *more)
        return FactsWrite(flume_plan([("x", None, "flume")], [("a", "x", [], "unit", ["README.md"])]),
                          files={"requests.rec": runner.REQUESTS + "".join("\n" + "\n".join(r.lines()) + "\n" for r in rs)},
                          label="madswan")

    def test_one_retry_is_the_writes_act(self):
        w = self.write()
        assert plan.retries_change(w, "madswan", reads("submitted", refused={2: WORKING})) == [
            dict(label="madswan", work="unit/a", request=3, of="1")]
        assert (w.act, w.on, w.fields, w.also) == ("unit.retry", ["unit/a", "bolt/x"], dict(Request="3"), [])
        assert WORDS not in str(w.fields)
        assert w.subject == "plan(madswan): ask again the amendment of a, its place's stage no longer live"

    def test_a_retry_asked_since_the_read_asks_none(self):
        """bolt-teams, Asked again once: another read's write asked it again first."""
        w = self.write(retry())
        text = w.files["requests.rec"]
        with pytest.raises(plan.Unposted):
            plan.retries_change(w, "madswan", reads("submitted", refused={2: WORKING}))
        assert w.files["requests.rec"] == text and (w.act, w.also, w.on) == (None, [], [])

    def test_two_units_are_one_write_each_with_its_entry(self):
        b_launch = rec(3, "launch", work="unit/b", **dict(LAUNCH, Name="b", Brief="Build b."))
        b_retry = rec(4, "retry", work="unit/b", Of=3, Stage="construct", Words=WORDS.replace("Build a", "Build b"))
        w = self.write()
        rq = plan.Plan(w.files["requests.rec"])
        for r in (b_launch, b_retry):
            rq.insert(r)
        w.files["requests.rec"] = rq.text()
        rd = ran({1: "submitted", 3: "submitted"}, refused={2: WORKING, 4: WORKING})
        for n in (1, 3):
            rd["deneb"]["places"][n]["at"] = "2026-10-31T12:02:00Z"
        got = plan.retries_change(w, "madswan", rd)
        assert [(g["work"], g["request"], g["of"]) for g in got] == [("unit/a", 5, "1"), ("unit/b", 6, "3")]
        (_, act, on, fields), = w.also
        assert (w.act, act, on, fields) == ("unit.retry", "unit.retry", ["unit/b", "bolt/x"], dict(Request="6"))
        assert w.subject == "plan(madswan): ask again the amendment of a and b, its place's stage no longer live"


FLEET = {"drives": {"madswan": {"label": "madswan", "machine": "deneb"}}}


class SweepActs:
    """A stand-in for what sweep_retries reaches (plan.SweepActs): this host and the retries' write, each post recorded
    in posts and answered as retries_post answers, numbered after the read's requests; or refused, with refused."""

    def __init__(self, here="deneb", refused=None):
        self.here, self.refused, self.posts = here, refused, []

    def host(self):
        return self.here

    def post_retries(self, label, owner, reads):
        from crew import Refusal
        self.posts.append((label, owner, reads))
        if self.refused:
            raise Refusal(self.refused)
        return [dict(label=label, work="unit/a", request=3, of="1")]


def sweep_read(rs, rd):
    return dict(found=[("madswan", "afterthought/crew-state", "tip", plan.Plan(flume_plan([("x", None, "flume")], [])))],
                rows=[], runs={"madswan": (rs, rd)})


class TestSweepRetries:
    """plan.sweep_retries: each rail read on the main level's host asks the retries due again by one write per drive in
    the planner's name, none on another host and none where none is due (design Decision 3; bolt-teams "The rail's read
    asks a refused amendment's retry again by one plan write in the planner's name")."""

    def test_the_main_level_hosts_read_asks_it_in_the_planners_name(self):
        acts = SweepActs()
        rd = reads("submitted", refused={2: WORKING})
        assert plan.sweep_retries(FLEET, sweep_read(requests(retry()), rd), acts) == {
            "asked": [dict(label="madswan", work="unit/a", request=3, of="1")], "unasked": []}
        assert acts.posts == [("madswan", "madswan-planner", rd)]

    def test_another_hosts_read_or_none_due_writes_nothing(self):
        acts = SweepActs(here="mac-studio")
        assert plan.sweep_retries(FLEET, sweep_read(requests(retry()), reads("submitted", refused={2: WORKING})), acts) == {
            "asked": [], "unasked": []} and acts.posts == []
        acts = SweepActs()
        assert plan.sweep_retries(FLEET, sweep_read(requests(retry()), reads("code", refused={2: WORKING})), acts) == {
            "asked": [], "unasked": []} and acts.posts == []

    def test_a_write_refused_is_said(self):
        acts = SweepActs(refused="madswan/main could not be pushed")
        assert plan.sweep_retries(FLEET, sweep_read(requests(retry()), reads("submitted", refused={2: WORKING})), acts) == {
            "asked": [], "unasked": [dict(label="madswan", why="madswan/main could not be pushed")]}

    def test_the_rails_text_names_each_retry_asked_and_each_drive_unasked(self):
        lines = plan.retries_said({"asked": [dict(label="madswan", work="unit/a", request=3, of="1")],
                                   "unasked": [dict(label="swancloud", why="swancloud/main could not be pushed")]})
        assert lines == ["", "amendments asked of their places again, their stage no longer live:",
                         "  a (madswan): retry 3 of launch 1", "", "amendments not asked again:",
                         "  swancloud: swancloud/main could not be pushed"]
        assert plan.retries_said(None) == []

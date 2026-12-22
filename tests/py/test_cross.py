"""A team's work through Flume (record 0050 parts 2 and 3, the change teams-cross-to-flume-as-their-bolts-land; Decisions 1
and 14 of the-team-machinery-leaves): a team runs no standing agent, every standing-agent or slot command of it refused; a
start launches its bolt whole; plan writes reach its places; a place is answered by a retry. The commands that act on it are
the cross journey's (t-journey-cross)."""
import re

import pytest

from facts import flume_plan, madswan_fleet
import plan
import runner

CREW = "crew"


def team(flume, name="crw-4"):
    return {"name": name, "flume": flume, "label": "madswan", "machine": "deneb"}


# ------------------------------------------------------------------------------------- a crossed team's bolt launched

FLEET = madswan_fleet()
# madswan's fleet with its units of boomdrive-alpha's change kind (bolt-teams "A unit launches as the kind its drive's
# entry names").
ALPHA = {"drives": {"madswan": dict(FLEET["drives"]["madswan"], unit_kind="boomdrive-alpha/change@1")}, "hosts": {}}
# madswan's fleet whose entry names no unit_kind.
UNKINDED = {"drives": {"madswan": {"label": "madswan", "machine": "deneb"}}, "hosts": {}}


def unit(name, bolt="x", after=(), kind="unit", sources=()):
    return (name, bolt, list(after), kind, list(sources))


@pytest.fixture(autouse=True)
def writer(monkeypatch):
    monkeypatch.setenv("CREW_AGENT", "madswan-dispatch-deneb")


def requests(w):
    """requests.rec as the write leaves it: each request's fields but its Date and By, as {field: value or [values]}."""
    out = []
    for r in plan.Plan(w.files.get("requests.rec") or runner.REQUESTS).recs("Request"):
        d = {}
        for f, v in r.fields:
            if f not in ("Date", "By"):
                d[f] = d[f] + [v] if f == "After" and f in d else [v] if f == "After" else v
        out.append(d)
    return out


def launch(n, work, name, after=(), kind="change", bolt="x", priority=str(runner.FIRST), brief=None):
    """A launch request as a start writes it, in crew's repository as the plan names it and naming no host or stream,
    for a runner whose configuration names it to take (the user's ruling of 2026-11-01)."""
    d = {"Request": str(n), "Act": "launch", "Work": work, "Repo": CREW, "Kind": kind, "Name": name,
         "Base": f"bolt/{bolt}", "Priority": priority, "Intent": f"madswan/{bolt}", "Recipient": "madswan/planner"}
    if after:
        d["After"] = [str(a) for a in after]
    d["Brief"] = brief or f"Build {name}."
    return d


def given(*bolts, work=(), files=None, runners=None):
    """A write over madswan's plan, each bolt as (name, started, Path or None) (facts.flume_plan)."""
    from facts import FactsWrite
    return FactsWrite(flume_plan(bolts, work), files=files, runners=runners, label="madswan")


def start(w, bolt, fleet=FLEET):
    """What a start's change function does for the bolt's pieces (plan.op_bolt_start; runner.bolt_launch, test_runner.py's
    TestBoltLaunch), its base place's launch left out: Path: flume set, no Team, and the bolt's work launched in its
    repository at the number the start gives it (runner.numbering; plan.reach_places)."""
    from facts import numbered
    w.plan.bolt(bolt).set("Path", "flume")
    return plan.reach_places(fleet, w, bolt, priority=numbered(w, bolt))


class TestStart:
    """A start launches its bolt whole (Decision 5 of teams-cross-to-flume-as-their-bolts-land, Decision 14 of
    the-team-machinery-leaves): a launch per unit and chore, in the file's order, each after the launches of its After
    work, with no team on the bolt and no bound for the bolts already started."""

    def test_a_bolt_of_three(self):
        """crew bolt start x, x holding units a and b, b after a, and chore c: three launches of change, change and
        chore on bolt/x, b's naming a's as its After, and the bolt marked started with no Team."""
        w = given(("x", None, None), work=[unit("a", sources=["signals/s1", "README.md"]), unit("b", after=["a"]), unit("c", kind="chore")])
        assert start(w, "x") == [(1, "unit/a"), (2, "unit/b"), (3, "chore/c")]
        assert requests(w) == [launch(1, "unit/a", "a", brief="Build a. Sources: signals/s1; README.md."),
                               launch(2, "unit/b", "b", after=[1]), launch(3, "chore/c", "c", kind="chore")]
        assert (w.plan.bolt("x").get("Team"), w.plan.bolt("x").get("Path")) == (None, "flume")
        assert plan.started(w.plan.bolt("x"))

    def test_a_drive_whose_units_are_boomdrive_alphas_change_kind(self):
        """madswan's entry names boomdrive-alpha/change@1 and x holds unit a and chore c: a launches as that kind, c as
        chore (bolt-teams "A unit launches as the kind its drive's entry names")."""
        w = given(("x", None, None), work=[unit("a"), unit("c", kind="chore")])
        assert start(w, "x", ALPHA) == [(1, "unit/a"), (2, "chore/c")]
        assert requests(w) == [launch(1, "unit/a", "a", kind="boomdrive-alpha/change@1"), launch(2, "chore/c", "c", kind="chore")]

    def test_a_unit_added_to_a_started_bolt_launches_as_its_drives_kind(self):
        w = launched("x", work=[unit("a")], fleet=ALPHA)
        ops(w, 'unit add d "Build d." --bolt x', fleet=ALPHA)
        assert requests(w)[1] == launch(2, "unit/d", "d", kind="boomdrive-alpha/change@1")

    def test_a_start_in_a_drive_that_names_no_unit_kind_is_refused_and_appends_nothing(self):
        """bolt-teams "A drive whose entry names no unit kind launches no new unit"."""
        w = given(("x", None, None), work=[unit("c", kind="chore"), unit("a")])
        with pytest.raises(plan.Refusal, match=r"^crew can't launch unit/a: drive madswan's entry .* names no 'unit_kind'"):
            start(w, "x", UNKINDED)
        assert requests(w) == []

    def test_a_drop_in_a_drive_that_names_no_unit_kind_launches_the_dependent_again_as_it_was(self):
        w = launched("x", work=[unit("a"), unit("b", after=["a"])])
        ops(w, 'unit drop a "Not needed."', fleet=UNKINDED)
        assert [(r["Act"], r["Work"], r.get("Of"), r.get("Kind"), r.get("After")) for r in requests(w)[2:]] == [
            ("drop", "unit/a", "1", None, None), ("drop", "unit/b", "2", None, None), ("launch", "unit/b", None, "change", None)]

    def test_a_chore_added_in_a_drive_that_names_no_unit_kind_is_launched(self):
        w = launched("x", work=[unit("a")])
        ops(w, 'chore add c "Tidy c." --bolt x', fleet=UNKINDED)
        assert [(r["Work"], r["Kind"]) for r in requests(w)[1:]] == [("chore/c", "chore")]

    def test_a_dependent_listed_first_is_launched_after_its_after_work(self):
        w = given(("x", None, None), work=[unit("b", after=["a"]), unit("a")])
        assert start(w, "x") == [(1, "unit/a"), (2, "unit/b")]
        assert requests(w)[1]["After"] == ["1"]

    def test_a_chores_brief_is_its_words_alone(self):
        w = given(("x", None, None), work=[unit("c", kind="chore", sources=["signals/s1"])])
        start(w, "x")
        assert requests(w)[0]["Brief"] == "Build c."

    def test_a_third_bolt_started_has_its_launches_follow_the_requests_already_written(self):
        """x and y are started, each with work launched, and z is started: z is launched below them, nothing refused for x
        and y and no priority of theirs re-set."""
        w = given(("x", None, None), ("y", None, None), ("z", None, None),
                  work=[unit("a"), unit("b", bolt="y"), unit("c", bolt="z")])
        start(w, "x")
        start(w, "y")
        assert start(w, "z") == [(3, "unit/c")]
        assert [r["Act"] for r in requests(w)] == ["launch", "launch", "launch"]
        assert [r["Priority"] for r in requests(w)] == ["1000000000000", "999999000000", "999998000000"]

    def test_a_start_with_no_runner_for_the_drive_is_refused_naming_it(self):
        """The state repository holds no madswan/runner/<host> at all: nothing would take the bolt's work."""
        assert runner.runnerless("madswan", {}) == (
            "no runner answers for madswan: its state repository holds no madswan/runner/<host>, so nothing would take the bolt's "
            "work; a start waits for a runner (Boomdrive) to serve the drive")
        assert runner.runnerless("madswan", {"alpha": "a" * 40}) is None

    def test_what_the_start_says_names_each_launch_and_that_no_agent_starts(self):
        assert plan.launched_said("crew", "x", [(1, "unit/a"), (2, "chore/c")]) == (
            "no agent starts: unit/a (request 1), chore/c (request 2) is launched in crew, for a runner whose configuration "
            "names it to take, in the stream its host maps it to, and crew bolts shows their places")


def ops(w, *dos, stages=None, n=None, fleet=FLEET):
    """Plan commands applied to the write as a proposal holds them, in madswan's drive (facts.apply)."""
    from facts import apply, known
    return apply(w, *dos, ctx=known(w, stages=stages, n=n, fleet=fleet))


def launched(*bolts, work=(), runners=None, fleet=FLEET):
    """A write at a tip whose bolts are each started, their work launched as the start launches it by an earlier write,
    so the launches stand on the branch and none is the write's own (plan.Write.requested)."""
    w = given(*[(b, None, None) for b in bolts], work=work, runners=runners)
    for b in bolts:
        start(w, b, fleet)
    from facts import FactsWrite
    return FactsWrite(w.plan.text(), files=w.files, runners=runners, label="madswan")


class TestReach:
    """A plan write reaches a crossed team's places as its own act (Decision 7): added or moved-in work launched, dropped
    work and a dropped bolt's places dropped, and a move out, a split or a change of After of launched work refused."""

    def test_a_unit_added_to_a_crossed_bolt_is_launched_after_the_launch_of_its_after_work(self):
        w = launched("x", work=[unit("a")])
        ops(w, 'unit add b "Build b." --bolt x --after a', 'chore add c "Build c." --bolt x')
        assert requests(w)[1:] == [launch(2, "unit/b", "b", after=[1]), launch(3, "chore/c", "c", kind="chore")]

    def test_work_added_to_a_bolt_not_started_or_the_queue_is_not_launched(self):
        w = given(("x", None, None), work=[unit("a")])
        ops(w, 'unit add b "Build b." --bolt x', f'unit add q "Build q." --repo {CREW}')
        assert "requests.rec" not in w.files

    def test_a_unit_moved_in_from_the_queue_is_launched(self):
        w = launched("x", work=[unit("a"), unit("q", bolt=None)])
        ops(w, "unit move q x")
        assert requests(w)[1] == launch(2, "unit/q", "q")

    def test_launched_work_moved_out_is_refused_naming_its_place_and_drop_then_add(self):
        """A proposal moves a, launched on started x, to bolt y: bolt-teams "A move of launched work", and plan-proposals
        "A unit with a worktree is moved", refused with nothing rebased."""
        w = launched("x", work=[unit("a")])
        w.plan.insert(plan.Rec("Bolt", [("Bolt", "y"), ("Repo", CREW), ("Goal", "Goal of y.")]))
        with pytest.raises(plan.Refusal, match=r"^unit a is launched as Flume place a on bolt/x \(request 1\), whose base and order are fixed "
                                               r"at its launch, so it is not moved to y: drop it \(crew unit drop a\) and add it again as it "
                                               r"should be \(crew unit add\)$"):
            ops(w, "unit move a y")

    def test_a_split_of_launched_work_is_refused(self):
        w = launched("x", work=[unit("a")])
        with pytest.raises(plan.Refusal, match=r"^unit a is launched as Flume place a .* so it is not split: drop it"):
            ops(w, 'unit split a "Half of a." --into a2 "The other half."')

    def test_a_change_of_after_of_launched_work_is_refused_and_one_that_changes_nothing_passes(self):
        def bolt():
            return launched("x", work=[unit("a"), unit("b", after=["a"]), unit("c")])
        with pytest.raises(plan.Refusal, match=r"^unit b is launched as Flume place b .* so it is not put after a, c: drop it"):
            ops(bolt(), "unit after b a c")
        with pytest.raises(plan.Refusal, match=r"so it is not put after nothing"):
            ops(bolt(), "unit after b --none")
        w = bolt()
        before = w.files["requests.rec"]
        ops(w, "unit after b a")
        assert w.files["requests.rec"] == before

    def test_a_unit_dropped_drops_its_launch_and_a_dependent_held_for_it_is_launched_again_without_it(self):
        """The user approves dropping c, launched on crossed crw-4's x."""
        w = launched("x", work=[unit("a"), unit("c"), unit("b", after=["a", "c"])])
        ops(w, 'unit drop c "Not needed."')
        assert [(r["Request"], r["Act"], r["Work"], r.get("Of"), r.get("After")) for r in requests(w)[3:]] == [
            ("4", "drop", "unit/c", "2", None), ("5", "drop", "unit/b", "3", None), ("6", "launch", "unit/b", None, ["1"])]

    def test_a_dropped_bolt_drops_every_place_it_launched_and_requeued_too(self):
        w = launched("x", work=[unit("a"), unit("c", kind="chore")])
        w.files["requests.rec"] += "\n" + "\n".join(plan.Rec("Request", runner.request_fields(
            3, "launch", "fix/x/tidy", dict(launch(3, "fix/x/tidy", "x--tidy"), Kind="fix"), "2026-10-31T12:00:00Z", "madswan-planner")).lines()) + "\n"
        ops(w, 'bolt drop x "Not needed."')
        assert [(r["Act"], r["Work"], r.get("Of")) for r in requests(w)[3:]] == [
            ("drop", "unit/a", "1"), ("drop", "chore/c", "2"), ("drop", "fix/x/tidy", "3")]
        w = launched("x", work=[unit("a")])
        ops(w, 'bolt drop x "Later." --requeue')  # bolt-plan "Requeuing a unit that has a place": its launch dropped, not refused
        assert [(r["Act"], r.get("Of")) for r in requests(w)[1:]] == [("drop", "1")]
        assert w.plan.item("a").get("Bolt") is None and w.plan.bolt("x") is None

    def test_a_requeue_drops_the_units_launch_and_then_the_base_place(self):
        """bolt-plan "Requeuing a unit that has a place": started x with its base place, unit a launched; the requeue's
        commit drops a's launch and then bolt/x's, a queued with no bolt, so it is launched afresh once a bolt it is
        placed in is started."""
        w = launched("x", work=[unit("a")])
        act, work, given = runner.bolt_launch(w.plan, "x", "madswan", runner.FIRST)
        plan.request(w, act, work, **given)
        ops(w, 'bolt drop x "Later." --requeue')
        assert [(r["Act"], r["Work"], r.get("Of")) for r in requests(w)] == [
            ("launch", "unit/a", None), ("launch", "bolt/x", None), ("drop", "unit/a", "1"), ("drop", "bolt/x", "2")]
        assert w.plan.bolt("x") is None and w.plan.item("a").get("Bolt") is None and w.plan.item("a").get("After") is None

    def test_a_drop_asks_no_host_and_a_bolt_with_no_base_place_keeps_its_branch_the_users(self, monkeypatch, capsys):
        """bolt-plan "The drop's host does not answer" and bolt-teams "A drop of it": started x, its unit a's launch
        standing and no launch of bolt/x, since x was started before bolts were base places, while every host is
        refused: the drop's commit drops a's launch and asks nothing for bolt/x, and the drop says bolt/x stays, the
        user's (crew-lands-each-bolt-through-flumes-base-place, Decisions 8 and 9)."""
        from facts import known
        import crew
        monkeypatch.setattr(crew, "on_machine", lambda *a, **k: pytest.fail(f"the drop reached a host: {a[1:]}"))
        monkeypatch.setattr(plan, "host_run", lambda *a, **k: pytest.fail(f"the drop reached a host: {a[1:]}"))
        w = launched("x", work=[unit("a")])
        op = plan.op_bolt_drop(known(w, fleet=FLEET), plan.do_args("madswan", 'bolt drop x "Not needed."'))
        op.change(w)
        assert [(r["Act"], r["Work"], r.get("Of")) for r in requests(w)[1:]] == [("drop", "unit/a", "1")]
        assert w.plan.bolt("x") is None and w.plan.item("a") is None
        op.after("afterthought/madswan-state", "a" * 40)
        assert capsys.readouterr().out.strip() == (
            "bolt/x stays: x was started before bolts were base places, so it has no base place and crew asks nothing for "
            "its branch, which is the user's to keep or delete")

    def test_a_bolt_not_started_is_refused(self):
        w = given(("x", None, None), work=[unit("a")])
        with pytest.raises(plan.Refusal, match="^bolt x is not started, so nothing of its work is launched$"):
            plan.reach_places(FLEET, w, "x")


class TestAMovedUnitKeepsItsAfter:
    """bolt-teams "A unit moved into a started bolt keeps its After" (a-moved-unit-keeps-its-after): boomdrive's proposal
    279, approved 2026-12-08, put a queued unit after a unit launched on a started bolt and moved it into that bolt, and
    the unit was launched with no After beside the unit it builds on. Whichever order a proposal names the two in, the
    unit keeps its After and its launch names the launch of its After work, so the runner holds it until that place has
    landed on the bolt (bolt-teams "A dependent launches once its After work has landed")."""

    def started(self):
        """x started with a launched as request 1, and b in crew's queue."""
        return launched("x", work=[unit("a"), unit("b", bolt=None)])

    def held(self, w):
        """b's standing launch, and its stage with a's place in code and the runner holding b's launch."""
        from facts import ran
        rs = plan.Plan(w.files["requests.rec"]).recs("Request")
        l = runner.launch_of(rs, "unit/b")
        s = runner.piece_stage(rs, ran({1: "code"}, held=[runner.number(l.get("Request"))]), l)
        return l, (s["stage"], s["after"])

    def test_after_then_move_keeps_the_after_and_launches_it_held_for_its_after_work(self):
        w = self.started()
        ops(w, "unit after b a", "unit move b x")
        assert w.plan.item("b").all("After") == ["a"]
        assert requests(w)[1:] == [launch(2, "unit/b", "b", after=[1])]
        assert self.held(w)[1] == ("waiting", ["unit/a"])

    def test_move_then_after_launches_it_again_held_for_its_after_work(self):
        """The move's launch of b, which no runner has read, is dropped in the same commit and b launched again after a's."""
        w = self.started()
        ops(w, "unit move b x", "unit after b a")
        assert w.plan.item("b").all("After") == ["a"]
        assert [(r["Request"], r["Act"], r["Work"], r.get("Of"), r.get("After")) for r in requests(w)[1:]] == [
            ("2", "launch", "unit/b", None, None), ("3", "drop", "unit/b", "2", None), ("4", "launch", "unit/b", None, ["1"])]
        l, st = self.held(w)
        assert (l.get("Request"), st) == ("4", ("waiting", ["unit/a"]))

    def test_a_move_drops_only_an_after_naming_work_the_bolt_it_moves_to_lacks(self):
        """b moves from y, where it came after c, into started x: its After on c goes, as a move always dropped it."""
        w = launched("x", work=[unit("a"), unit("c", bolt="y"), unit("b", bolt="y", after=["c"])])
        w.plan.insert(plan.Rec("Bolt", [("Bolt", "y"), ("Repo", CREW), ("Goal", "Goal of y.")]), before=w.plan.bolt("x"))
        ops(w, "unit move b x")
        assert w.plan.item("b").all("After") == []
        assert requests(w)[1:] == [launch(2, "unit/b", "b")]


def submitted(*states):
    """The run record of x's landing, oldest first, each state (Outcome queued, a refusal with its head, or landed) as
    crew bolt submit and the landing's read record them."""
    out = []
    for i, s in enumerate(states):
        n, head = str(412 + i // 2), "abc1234" + str(i // 2) * 33
        f = dict(Outcome="queued") if s == "queued" else dict(Outcome="landed") if s == "landed" else dict(Refused="#%s conflict: README.md" % n)
        out.append(dict(Act="bolt.submit", On=["bolt/x"], Submission=n, Head=head, **f))
    return out


class TestALandingQueuedHoldsTheBoltsWork:
    """bolt-teams "Work into a bolt whose landing is queued is refused" (plan.8): while the run record has x's landing queued, or
    landing again, with no outcome, a unit or chore added to x or moved into it is refused naming the landing, at the tip
    the write is applied to, and nothing is launched; once sluice has rejected it, the bolt is open for work again."""

    def test_a_unit_or_chore_added_while_the_landing_is_queued_is_refused_and_nothing_launched(self):
        for do, what in (('unit add b "Build b." --bolt x', "unit b"), ('chore add c "Build c." --bolt x', "chore c")):
            w = launched("x", work=[unit("a")])
            w.logged = submitted("queued")
            before = w.files["requests.rec"]
            with pytest.raises(plan.Refusal, match=rf"^bolt x has its landing queued on main as #412, so {what} does not join it until "
                                                   r"sluice decides: .* once sluice has rejected the landing$"):
                ops(w, do)
            assert w.files["requests.rec"] == before

    def test_work_moved_in_from_the_queue_while_the_landing_is_queued_is_refused(self):
        w = launched("x", work=[unit("a"), unit("q", bolt=None)])
        w.logged = submitted("queued")
        with pytest.raises(plan.Refusal, match=r"^bolt x has its landing queued on main as #412, so unit q does not join it"):
            ops(w, "unit move q x")

    def test_once_sluice_has_rejected_the_landing_work_joins_the_bolt_and_is_launched(self):
        w = launched("x", work=[unit("a"), unit("q", bolt=None)])
        w.logged = submitted("queued", "rejected")
        ops(w, 'unit add b "Build b." --bolt x', "unit move q x")
        assert [r["Work"] for r in requests(w)[1:]] == ["unit/b", "unit/q"]

    def test_landing_again_holds_the_work_again_naming_the_rejection(self):
        w = launched("x", work=[unit("a")])
        w.logged = submitted("queued", "rejected", "queued")
        with pytest.raises(plan.Refusal, match=r"^bolt x is landing again as #413, after #412 was rejected, so unit b does not join it"):
            ops(w, 'unit add b "Build b." --bolt x')

    def test_another_bolts_landing_holds_nothing_of_this_one(self):
        w = launched("x", "y", work=[unit("a"), unit("z", bolt="y")])
        w.logged = [dict(e, On=["bolt/y"]) for e in submitted("queued")]
        ops(w, 'unit add b "Build b." --bolt x')
        assert requests(w)[-1]["Work"] == "unit/b"

    def test_a_proposals_card_drawn_refuses_nothing_for_it_and_its_approval_does(self):
        """A card is drawn with no read beyond the plan (Drawn); the approval applies at the tip and refuses."""
        w = launched("x", work=[unit("a")])
        w.logged = submitted("queued")
        from facts import apply
        apply(w, 'unit add b "Build b." --bolt x', ctx=plan.Drawn(FLEET, "madswan", w, 1))
        w = launched("x", work=[unit("a")])
        w.logged = submitted("queued")
        with pytest.raises(plan.Refusal, match=r"^bolt x has its landing queued on main as #412"):
            ops(w, 'unit add b "Build b." --bolt x', n=1)


def path_at(name):
    """The place a Flume status fixture stands at (facts.ran, facts.flume_fixture), without a tidied place's @<when>."""
    import json
    from facts import flume_fixture
    return json.loads(flume_fixture(name).read_text())["status"]["places"][0]["place"].split("@")[0]


class TestAnswer:
    """crew answer <work> "<words>" is the retry that answers a place that stopped short or waits on its caller
    (Decision 9), refused naming the place's stage otherwise."""

    def answered(self, at, work=(unit("a"),), named="a", words="madswan's"):
        """crw-4's x launched with its work, request 1's place standing at the status fixture named, answered."""
        from facts import ran
        w = launched("x", work=list(work), runners=ran({1: at}))
        return w, plan.answer_place(w, named, words)

    def test_a_stage_that_stopped_short_asking_is_retried_with_the_answer(self):
        """The runner's record shows a's code stopped short asking, and the planner runs crew answer a "madswan's"."""
        w, got = self.answered("stopped-short")
        assert requests(w)[1] == {"Request": "2", "Act": "retry", "Work": "unit/a", "Of": "1", "Stage": "code", "Words": "madswan's"}
        assert got == dict(n=2, work="unit/a", host="deneb", place=path_at("stopped-short"), what="code")
        assert (w.subject, w.on) == ("plan(x): answer unit/a's code", ["unit/a", "bolt/x"])

    @pytest.mark.parametrize("at", ["on-hold", "stalled"])
    def test_a_place_waiting_on_its_caller_to_retry_a_stage_is_retried_at_that_stage(self, at):
        """on-hold's code waits on its caller while construct is current; stalled's code was lost past Flume's bound."""
        w, _ = self.answered(at)
        assert (requests(w)[1]["Stage"], requests(w)[1]["Words"]) == ("code", "madswan's")

    def test_a_place_past_its_bound_is_retried_at_the_stage_it_waits_to_retry(self):
        """bolt-teams "A place past its bound": the runner carries flume 0.17.0's status of a's place waiting on its
        caller to retry code past its bound, its verify delivered (tests/py/flume-0.17.0/past-bound.json), and the
        planner runs crew answer a: the retry of code with the answer's words is appended."""
        w, got = self.answered("flume-0.17.0/past-bound", words="Take the bolt in and resolve the conflict.")
        assert requests(w)[1] == {"Request": "2", "Act": "retry", "Work": "unit/a", "Of": "1", "Stage": "code",
                                  "Words": "Take the bolt in and resolve the conflict."}
        assert got == dict(n=2, work="unit/a", host="deneb", place=path_at("flume-0.17.0/past-bound"), what="code")

    def test_a_place_waiting_on_a_retry_of_its_submission_is_submitted_again(self):
        """bolt-teams "A submission that waits on its retry": the runner carries flume 0.17.0's status of a's place
        waiting on its caller to retry its submission, which the merge queue refused (tests/py/flume-0.17.0/
        submission-refused.json), and the planner runs crew answer a: a retry of its submission, naming no stage."""
        w, got = self.answered("flume-0.17.0/submission-refused", words="Submit it again.")
        assert requests(w)[1] == {"Request": "2", "Act": "retry", "Work": "unit/a", "Of": "1", "Submission": "yes", "Words": "Submit it again."}
        assert got["what"] == "submission"

    def test_nothing_to_answer_is_refused_as_of_the_runners_carry(self):
        """bolt-teams "Nothing to answer": deneb's runner last carried a's place in code with no question at 12:02Z, Flume
        may since have told the planner it waits on its caller, and crew answer a "yes" runs: it is refused naming the
        stage as that runner carried it, its host and when, never that there is nothing to answer, and nothing is
        appended (Decision 2 of a-place-waiting-on-its-caller-reads-waiting; read.1)."""
        with pytest.raises(plan.Refusal, match=rf"^unit/a's place {re.escape(path_at('code'))} was at code when deneb's runner carried "
                                               r"it, at 2026-10-31T12:02:00Z, with no question and nothing it waited on its caller "
                                               r"for: a wait Flume has told of since reaches crew with that runner's next carry, so "
                                               r"answer again once crew bolts shows the place waiting$") as e:
            self.answered("code", words="yes")
        assert "nothing to answer" not in str(e.value)

    @pytest.mark.parametrize("at, said", [("submitted", "submitted to sluice (413)"), ("queued", "queued for room at construct")])
    def test_a_place_further_on_is_refused_naming_where_it_is(self, at, said):
        with pytest.raises(plan.Refusal, match=rf"^unit/a's place .* was {re.escape(said)} when deneb's runner carried it, at "
                                               r"2026-10-31T12:02:00Z, with no question and nothing it waited on its caller for: ") as e:
            self.answered(at)
        assert "nothing to answer" not in str(e.value)
        with pytest.raises(plan.Refusal, match=r"^unit/a's place .* is merged, with no question and nothing it waits on its caller "
                                               r"for, so there is nothing to answer: crew bolts shows its stage$"):
            self.answered("landed")

    def test_a_fix_is_answered_by_its_places_name(self):
        from facts import ran
        w = launched("x", work=[unit("a")], runners=ran({2: "stopped-short"}))
        fields = {k: v for k, v in launch(2, "fix/x/rail-word", "x--rail-word").items() if k not in ("Request", "Act", "Work")}
        plan.request(w, "launch", "fix/x/rail-word", **dict(fields, Kind="fix"))
        plan.answer_place(w, "x--rail-word", "Say land.")
        assert (requests(w)[2]["Work"], requests(w)[2]["Of"], requests(w)[2]["Stage"]) == ("fix/x/rail-word", "2", "code")

    def test_work_with_no_launch_standing_is_refused(self):
        """b is planned on crw-5's bolt, on today's path."""
        w = given(("t", "crw-5", None), work=[unit("b", bolt="t")])
        with pytest.raises(plan.Refusal, match=r"^no launch of b stands in requests.rec, so no Flume place of it waits on an answer"):
            plan.answer_place(w, "b", "yes")

    @pytest.fixture
    def drives(self, monkeypatch):
        """Each drive's state read as given, {label: requests.rec's text, or a refusal's words for a branch crew could not
        fetch}, for crew answer's choice of drive (plan.launch_label)."""
        def given_(states):
            def state_of(fleet, label):
                isinstance(states[label], Exception) and plan.fail(str(states[label]))
                return "afterthought/crew-state", f"{label}/main"
            monkeypatch.setattr(plan, "state_of", state_of)
            monkeypatch.setattr(plan, "tip_of", lambda repo, ref, fresh=False: "tip-" + ref.split("/")[0])
            monkeypatch.setattr(plan, "show", lambda repo, tip, path: states[tip.removeprefix("tip-")])
            return {"drives": {l: {"label": l} for l in states}}
        return given_

    def test_work_no_request_launched_is_refused_naming_that_no_launch_stands(self, drives):
        """crew answer b, b no launch of madswan's requests names: refused in named_launch's words, never a traceback."""
        fleet = drives({"madswan": runner.REQUESTS})
        for label in ("madswan", None):
            with pytest.raises(plan.Refusal, match=r"^no launch of b stands in requests.rec, so no Flume place of it waits on an answer"):
                plan.launch_label(fleet, "b", label)

    def test_a_drive_crew_could_not_read_is_named_never_a_traceback(self, drives):
        """The fix main--an-answer-to-unlaunched-work-is-refused: madswan, the one drive, could not be fetched, so crew
        answer b raised a TypeError (why None with one label and no hit); it is refused saying crew can't tell, naming
        what it could not read, never that no launch stands (read.1, code.2)."""
        fleet = drives({"madswan": Exception("could not fetch madswan/main of afterthought/crew-state over https: timed out")})
        for label in ("madswan", None):
            with pytest.raises(plan.Refusal) as e:
                plan.launch_label(fleet, "b", label)
            assert str(e.value) == ("can't tell whether a launch of b stands: madswan/main could not be read: could not fetch "
                                    "madswan/main of afterthought/crew-state over https: timed out")

    def test_several_drives_none_of_which_holds_a_launch_are_each_named_as_read(self, drives):
        """wldn holds none, atl has two works answering to x--n, and swc could not be read: each said as it is."""
        two = "".join("\n" + "\n".join(plan.Rec("Request", runner.request_fields(n, "launch", w, dict(launch(n, w, "x--n"), Kind=k),
                                                                              "2026-10-31T12:00:00Z", "u")).lines()) + "\n"
                      for n, w, k in ((1, "unit/x--n", "change"), (2, "fix/x/n", "fix")))
        fleet = drives({"wldn": runner.REQUESTS, "atl": runner.REQUESTS + two, "swc": Exception("timed out")})
        with pytest.raises(plan.Refusal) as e:
            plan.launch_label(fleet, "x--n", None)
        assert str(e.value) == ("no launch of x--n stands in the requests of wldn; in atl, x--n names fix/x/n and unit/x--n: "
                                "name the one meant as requests.rec does; swc/main could not be read: timed out")
        assert runner.unfound_launch("b", {}, {"wldn": "timed out", "swc": "refused"}) == (
            "can't tell whether a launch of b stands: wldn/main could not be read: timed out; swc/main could not be read: refused")

    def test_a_drive_no_runner_answers_for_refuses_naming_why(self):
        w = launched("x", work=[unit("a")])
        with pytest.raises(plan.Refusal, match=r"^can't tell whether unit/a's place waits on an answer: no runner answers for the "
                                               r"drive: no <label>/runner/<host> branch exists, so nothing takes request 1$"):
            plan.answer_place(w, "a", "yes")

    def test_a_place_held_for_its_after_work_has_nothing_to_answer(self):
        from facts import ran
        w = launched("x", work=[unit("a"), unit("b", after=["a"])], runners=ran({1: "code"}, held=[2]))
        with pytest.raises(plan.Refusal, match=r"^unit/b's place is held for its After work, with no question"):
            plan.answer_place(w, "b", "yes")

    def test_a_stop_short_whose_agent_flume_0_17_keeps_open_takes_the_answer(self):
        """bolt-teams "A stop-short whose agent is kept open": the runner carries flume 0.17.0's status of a's place, its
        code ended short needing an answer and its agent kept open for it (tests/py/flume-0.17.0/kept-open.json), and the
        planner runs crew answer a: the retry of code with the answer's words is appended, refused for nothing, which
        Flume hands the session kept open as `flume tell --answers` does (flume 42, 49, 198)."""
        w, got = self.answered("flume-0.17.0/kept-open", words="Wait for the releases; retry once they land.")
        assert requests(w)[1] == {"Request": "2", "Act": "retry", "Work": "unit/a", "Of": "1", "Stage": "code",
                                  "Words": "Wait for the releases; retry once they land."}
        assert got == dict(n=2, work="unit/a", host="deneb", place=path_at("flume-0.17.0/kept-open"), what="code")

    def test_a_launch_the_runner_holds_with_no_after_is_not_held_for_after_work_and_crew_cant_tell_its_question(self):
        """bolt-teams "A place the runner has not carried": a, with no After, is answered held with the runner's claim
        (the signal of 2026-11-07, request 88 of afterthought), or launched at a place whose status the runner has not
        carried yet; crew answer is refused saying crew can't tell whether the place waits on an answer and why, never
        that it is held for its After work (read.1)."""
        from facts import ran
        claim = "claimed by deneb's runner; launching once no other runner has claimed it"
        w = launched("x", work=[unit("a")], runners=ran(held={1: claim}))
        with pytest.raises(plan.Refusal) as e:
            plan.answer_place(w, "a", "yes")
        assert str(e.value) == f"can't tell whether unit/a's place waits on an answer: the runner holds its launch, in its words: {claim}"
        w = launched("x", work=[unit("a")], runners=ran(unplaced={1: "/places/change--a"}))
        with pytest.raises(plan.Refusal, match=r"^can't tell whether unit/a's place /places/change--a waits on an answer: the runner "
                                               r"that took it has carried none of Flume's status of it yet$"):
            plan.answer_place(w, "a", "yes")
        w = launched("x", work=[unit("a")], runners=ran())
        with pytest.raises(plan.Refusal, match=r"^can't tell whether unit/a's place waits on an answer: no runner has answered its launch yet$"):
            plan.answer_place(w, "a", "yes")

    def bolt_answered(self, entries):
        """crw-4's x launched with its unit a and its base place, request 2, whose landing the merge queue refused in
        conflict and a fix has landed on since, waiting on its caller for a retry of its submission
        (tests/py/flume-0.19.0/bolt-fixed-landed.json), the run record at the tip holding entries; crew answer bolt/x."""
        from facts import FactsWrite, ran
        w = launched("x", work=[unit("a")])
        have = plan.Plan(w.files["requests.rec"]).recs("Request")
        act, work, fields = runner.bolt_launch(w.plan, "x", "madswan", runner.priority_of(have, "x"))
        n = plan.request(w, act, work, **fields)
        w = FactsWrite(w.plan.text(), files=w.files, runners=ran({n: "flume-0.19.0/bolt-fixed-landed"}), label="madswan",
                       entries=entries)
        text = w.files["requests.rec"]
        try:
            plan.answer_place(w, "bolt/x", "Submit it again.")
        except plan.Refusal as e:
            assert w.files["requests.rec"] == text  # a refusal appends nothing
            return str(e)
        return None

    def test_a_bolts_submission_is_refused_while_a_batch_of_its_work_waits_on_the_user(self):
        """bolt-teams "An answer to a bolt's base place is refused while a batch of its work waits" (the fix
        a-bolt-waiting-on-a-batch-holds-its-submission): a's change is in batch 219, whose card the user has not
        answered, and crew answer bolt/x is refused naming the batch and how the user answers it, appending nothing;
        once the user's answer closed batch/219 the batch refuses nothing, and the answer is read by its place's stage as
        before."""
        from facts import card_closed, reviewed
        batch = reviewed(219, [("a", "x", "abc1234")])
        said = self.bolt_answered([batch])
        assert said == ("bolt/x's submission is retried by no answer while review batch 219 waits on the user's answer: the bolt "
                        "lands only once each change of it has been in a batch the user has answered, and crew lifts its hold of "
                        "the bolt's place then. The user answers it on its card, batch/219, or in their own words in the "
                        "planner's or the operator's pane, which that agent records with crew card answer batch/219 --excerpt "
                        "\"<their words>\" --label madswan")
        said = self.bolt_answered([batch, card_closed("batch/219", "req_1", minutes=5)])
        assert said.startswith("bolt/x's place ") and "batch" not in said  # its stage's refusal, as before the batch

    def test_a_batch_of_other_work_or_one_that_waits_on_nothing_refuses_no_bolts_submission(self):
        """Batch 220 holds only another bolt's unit, and batch 219's a has landed since, so it waits on nothing."""
        from facts import reviewed
        landed = {"Act": "bolt.land", "On": ["bolt/x", "unit/a"], "At": "2026-10-12T10:30:00Z"}
        for entries in ([reviewed(220, [("b", "y", "def5678")])], [reviewed(219, [("a", "x", "abc1234")]), landed]):
            said = self.bolt_answered(entries)
            assert said.startswith("bolt/x's place ") and "batch" not in said
        assert plan.batches_waiting([reviewed(219, [("a", "x", "abc1234")]), reviewed(221, [("a", "x", "0123abc"), ("c", "x", "fff0000")])],
                                    ["a", "c"]) == [221]
        assert plan.batch_retry_refusal("unit/a", [219], "madswan") is None
        assert plan.batch_retry_refusal("bolt/x", [], "madswan") is None
        assert plan.batch_retry_refusal("bolt/x", [4, 5], "madswan").startswith(
            "bolt/x's submission is retried by no answer while review batches 4 and 5 wait on the user's answer: ")
        assert "each on its card, batch/4 and batch/5," in plan.batch_retry_refusal("bolt/x", [4, 5], "madswan")

    def test_a_submission_waiting_on_its_caller_is_sent_again_and_one_held_is_the_users_send(self):
        assert runner.answer_retry("fix/x/rail-word", {"stage": "waits", "of": None, "held": False, "place": "/p"}) == ("submission", None)
        assert runner.answer_retry("fix/main/crew/red", {"stage": "waits", "of": None, "held": True, "place": "/crew/places/fix--main--red"}) == (
            None, "fix/main/crew/red's place /crew/places/fix--main--red has delivered, and its submission waits held for the user's "
                  "send, which no answer gives: crew main fix crew red --send, on the user's word")

    def test_two_works_answering_to_one_name_are_both_named(self):
        requests_ = [plan.Rec("Request", runner.request_fields(1, "launch", "unit/x--n", dict(launch(1, "unit/x--n", "x--n")), "2026-10-31T12:00:00Z", "u")),
                     plan.Rec("Request", runner.request_fields(2, "launch", "fix/x/n", dict(launch(2, "fix/x/n", "x--n"), Kind="fix"), "2026-10-31T12:00:00Z", "u"))]
        assert runner.named_launch(requests_, "x--n") == (None, "x--n names fix/x/n and unit/x--n: name the one meant as requests.rec does")

"""A proven bolt asks to land at once (the fix a-proven-bolt-asks-to-land-at-once; rail-cards "The runner's report raises
a kit whose proven bolt is due a land on proof"): which kits crew _reported raises after the runner's crew control plane
commits a report, decided from the plan, requests.rec, the runners' records and the run record alone (plan.reported_due),
on flume 0.26.0's base place and flume 0.3.6's pieces (tests/py/flume-0.26.0/, tests/py/flume-0.3.6/). Each on plain facts
(code.7): no rail read, no kit read and no clock."""
import pytest

from facts import launched, ran
import plan
import runner

# The head Flume read bolt-unsubmitted.json's base place at: the bolt's branch's head (flume answer.rs, `head`).
HEAD = "4e8d2c1a9b7f6e5d4c3b2a1908f7e6d5c4b3a291"
AT = "2026-12-03T12:00:00Z"


@pytest.fixture
def z(monkeypatch):
    """madswan's bolt z started with its one chore, z-files, launched as request 1 and its base place as request 2:
    (the plan, requests.rec's records)."""
    monkeypatch.setenv("CREW_AGENT", "madswan-planner")
    return launched(["z"], work=[("z-files", "z", [], "chore", [])])


def report(chore="landed", base="flume-0.26.0/bolt-unsubmitted", **more):
    """The runner on deneb as crew reads it once it has reported z-files' place at the fixture chore and z's base place
    at the fixture base."""
    return ran({1: chore, 2: base}, **more)


def asked(head=HEAD, request="3", outcome="asked", form="proof"):
    """crew's entry of a land of z it posted at head, as lands_change writes it."""
    return {"Id": f"land-{request}", "At": AT, "Act": "bolt.submit", "On": ["bolt/z"], "Outcome": outcome, "Request": request,
            "Head": head, "Form": form, "By": "madswan-ops"}


def held(p, kit="crew"):
    """p with a hold on kit's landings, or on the drive's with kit None."""
    return plan.Plan("%rec: Hold\n%allowed: Kit Why\n\n" + (f"Kit: {kit}\n" if kit else "") + "Why: Cutover\n\n" + p.text())


def headless(reads):
    """reads with Flume's status of the base place giving no head, as a Flume older than its head field does."""
    del reads["deneb"]["places"][2]["status"]["status"]["places"][0]["head"]
    return reads


class TestReportedDue:
    """plan.reported_due: a bolt the runner's report reads proven is due its kit's raise once at its head, and not
    while it is marked to stay, left, held, building, landed or already asked."""

    def test_a_bolt_whose_work_the_runner_reports_merged_is_due_its_kits_raise(self, z):
        """The proof recorded by the runner: z-files landed on z and z's base place live and unsubmitted."""
        p, rs = z
        assert plan.reported_due(p, rs, report(), []) == ([("crew", ["z"])], [])

    def test_a_second_run_once_its_land_is_posted_at_that_head_raises_nothing(self, z):
        """Keyed: the land the raise posted at z's head, as the run record holds it, bars a second raise."""
        p, rs = z
        assert plan.reported_due(p, rs, report(), [asked()]) == ([], [])
        assert plan.reported_due(p, rs, report(), [asked(head=HEAD[:7])]) == ([], [])

    def test_a_land_posted_at_an_older_head_bars_nothing_at_the_new_one(self, z):
        """A head moved since the last land, by a fix that took main in, is due again."""
        p, rs = z
        assert plan.reported_due(p, rs, report(), [asked(head="0" * 40)]) == ([("crew", ["z"])], [])

    def test_a_bolt_marked_to_stay_is_not_due(self, z):
        p, rs = z
        p.bolt("z").set("Stays", "yes")
        assert plan.reported_due(p, rs, report(), []) == ([], [])

    @pytest.mark.parametrize("kit", ["crew", None])
    def test_a_hold_on_its_kit_or_its_drive_stops_it(self, z, kit):
        p, rs = z
        assert plan.reported_due(held(p, kit), rs, report(), []) == ([], [])

    def test_a_bolt_the_user_left_at_its_head_is_not_due(self, z):
        p, rs = z
        left = {"Id": "left-1", "At": AT, "Act": "landing.left", "On": ["land/crew"], "Key": "land/crew", "Heads": f"z@{HEAD[:7]}"}
        assert plan.reported_due(p, rs, report(), [left]) == ([], [])

    def test_a_bolt_whose_chore_is_still_building_is_not_due(self, z):
        p, rs = z
        assert plan.reported_due(p, rs, report(chore="code"), []) == ([], [])

    def test_a_bolt_whose_base_place_landed_is_not_due(self, z):
        p, rs = z
        assert plan.reported_due(p, rs, report(base="flume-0.17.0/bolt-landed"), []) == ([], [])

    def test_a_bolt_with_a_fix_in_flight_is_not_due(self, z):
        p, rs = z
        fix = plan.Rec("Request", runner.request_fields(3, "launch", "fix/z/tidy", dict(
            Repo="afterthought/crew", Kind="fix", Name="z--tidy", Base="bolt/z", Priority=2, Intent="madswan/z",
            Recipient="madswan/planner", Brief="Tidy."), AT, "madswan-planner"))
        assert plan.reported_due(p, rs + [fix], ran({1: "landed", 2: "flume-0.26.0/bolt-unsubmitted", 3: "code"}), []) == ([], [])

    def test_a_bolt_not_started_is_not_due(self, z):
        p, rs = z
        p.bolt("z").set("Path", "")
        assert plan.reported_due(p, rs, report(), []) == ([], [])

    def test_a_runner_crew_cannot_read_is_named_and_raises_nothing(self, z):
        """read.1: crew can't tell how far z's work has got, so it names why and raises nothing for it."""
        p, rs = z
        reads = report()
        reads["deneb"]["why"] = "the runner's branch could not be read"
        due, unread = plan.reported_due(p, rs, reads, [])
        assert due == [] and len(unread) == 1 and unread[0].startswith("bolt z: ") and "could not be read" in unread[0]

    def test_with_no_head_from_flume_it_is_due_while_no_land_of_it_stands(self, z):
        """A Flume that gives no head: due while no land of z is asked, submitted or waiting, as the runner reports it."""
        p, rs = z
        assert plan.reported_due(p, rs, headless(report()), []) == ([("crew", ["z"])], [])
        land = plan.Rec("Request", runner.request_fields(3, "land", "bolt/z", dict(Of=2), AT, "madswan-ops"))
        assert plan.reported_due(p, rs + [land], headless(report()), [asked(head="")]) == ([], [])


class TestReported:
    """plan.reported, crew _reported's act, on stand-ins for what it reads and raises: it raises each kit
    reported_due names, and only those, on the drive's main machine, and is refused naming a raise that failed or a
    bolt it could not read, so the runner runs it again after its next report."""

    @pytest.fixture
    def stand(self, z, monkeypatch):
        from facts import madswan_fleet
        import crew
        p, rs = z
        got = {"reads": report(), "entries": [], "raised": [], "refuse": None}
        monkeypatch.setattr(crew, "this_host", lambda: "deneb")
        monkeypatch.setattr(plan, "plan_of", lambda fleet, label: p)
        monkeypatch.setattr(plan, "runner_facts", lambda fleet, label: (rs, got["reads"]))
        monkeypatch.setattr(plan, "drive_entries", lambda fleet, label: got["entries"])

        def raise_landings(fleet, label, kit, acts=None, note=None, dead=False):
            got["raised"].append((label, kit))
            if got["refuse"]:
                raise plan.Refusal(got["refuse"])
        monkeypatch.setattr(plan, "raise_landings", raise_landings)
        got["fleet"] = madswan_fleet()
        return got

    def run(self, stand):
        import argparse
        plan.reported(stand["fleet"], argparse.Namespace(label="madswan"))

    def test_the_kit_holding_a_bolt_due_is_raised_with_no_rail_read(self, stand, capsys):
        self.run(stand)
        assert stand["raised"] == [("madswan", "crew")]
        assert "crew: z is due a land on proof, as the runner reports it, so its landings card is raised on deneb" in capsys.readouterr().out

    def test_nothing_due_raises_nothing_and_says_so(self, stand, capsys):
        stand["entries"] = [asked()]
        self.run(stand)
        assert stand["raised"] == []
        assert "no bolt of madswan is due a land on proof, as the runner reports them" in capsys.readouterr().out

    def test_a_raise_refused_is_named_so_the_runner_runs_it_again(self, stand):
        stand["refuse"] = "Pending You did not answer"
        with pytest.raises(plan.Refusal, match="crew _reported did not finish: crew's landings card is not raised: Pending You did not answer"):
            self.run(stand)

    def test_a_bolt_it_cannot_read_is_named(self, stand):
        stand["reads"]["deneb"]["why"] = "the runner's branch could not be read"
        with pytest.raises(plan.Refusal, match="crew _reported did not finish: bolt z: "):
            self.run(stand)
        assert stand["raised"] == []


class TestTheCarryRaisesTheLandingsDue:
    """crew's carry runs crew _reported's steps after a push of its report that changed a place, and keeps a refused
    raise owed until a later pass raises it (Decision 8 of crew-drops-the-runner; rail-cards "The runner's report raises a
    kit whose proven bolt is due a land on proof"): carry.raise_due decides it on plain facts, and the pass's raise is
    plan.reported_steps, whose failures it keeps owed."""

    def test_a_push_that_changed_a_place_raises(self):
        import carry
        assert carry.raise_due(True, False)

    def test_a_push_that_changed_no_place_raises_nothing(self):
        import carry
        assert not carry.raise_due(False, False)

    def test_an_owed_raise_is_raised_again_with_no_change(self):
        import carry
        assert carry.raise_due(False, True)

    def test_the_raise_is_reported_steps_and_a_refused_one_is_owed(self, monkeypatch):
        tools = plan.CarryTools({}, {"label": "madswan", "host": "deneb", "repo": "afterthought/crew-state"})
        monkeypatch.setattr(plan, "reported_steps", lambda fleet, label: [])
        assert tools.raise_() is None
        monkeypatch.setattr(plan, "reported_steps", lambda fleet, label: ["crew's landings card is not raised: no session"])
        assert tools.raise_() == "crew's landings card is not raised: no session"

    def test_crew_reported_by_hand_is_refused_naming_each_failure(self, monkeypatch):
        monkeypatch.setattr(plan, "reported_steps", lambda fleet, label: ["a", "b"])
        with pytest.raises(plan.Refusal, match="crew _reported did not finish: a; b"):
            plan.reported({}, type("A", (), {"label": "madswan"})())

"""A drive's kits (Decision 3 of the-team-machinery-leaves): the repositories its plan and its landings name, with no
registry of repositories in crew (plan.drive_kits), and the run record's landings found in its files by their act
(record.acts_in). The landings card's key, a bolt's name check, the card hook's areas and the board's Inception lane read
the kits so. Where a kit's work runs (Decisions 4 and 5, the user's ruling of 2026-11-01): crew looks up no kit's host,
and reads where a bolt's or a kit's work runs from what the runner that took it reported (plan.bolt_at, plan.kit_at,
runner.where), a drive's hosts its main level's and its runners' (plan.hosts_of); and what crew does before any runner
has taken a kit's work, it does in the checkout its drive's main-level host keeps of the kit (plan.main_kit,
crew.kit_kept, crew.kits_on)."""
import json
import pathlib
import re

import pytest

import crew
import plan
import record
import runner

from facts import HOSTS, STANDING, FLUME, flume_plan, plan_text


def landing(repo, refused=None, act="bolt.land"):
    """A bolt.land entry as record.parse gives it."""
    return dict({"Id": "20261031T100000Z-1-deneb-1-1", "At": "2026-10-31T10:00:00Z", "Act": act, "On": ["bolt/b"], "From": [],
                 "Commit": []}, **({"Repo": repo} if repo else {}), **({"Refused": refused} if refused else {}))


def the_plan(bolts=(), units=()):
    return plan.Plan(plan_text(bolts, units))


class TestDriveKits:
    def test_the_plan_alone_names_its_bolts_and_units_repositories(self):
        p = the_plan([("console-pages", "switchboard-kit", True)], [("a", "switchboard-kit", "console-pages", []),
                                                                     ("q", "breadboard-kit", None, [])])
        assert plan.drive_kits(p, []) == ["breadboard-kit", "switchboard-kit"]

    def test_the_landings_alone_name_a_kit_whose_last_bolt_has_landed(self):
        assert plan.drive_kits(the_plan(), [landing("atlas-kit")]) == ["atlas-kit"]

    def test_the_plan_and_the_landings_together(self):
        p = the_plan([("console-pages", "switchboard-kit", False)])
        assert plan.drive_kits(p, [landing("atlas-kit"), landing("switchboard-kit")]) == ["atlas-kit", "switchboard-kit"]

    def test_none_where_neither_names_one_or_the_branch_is_not_started(self):
        assert plan.drive_kits(the_plan(), []) == []
        assert plan.drive_kits(None, []) == []

    def test_a_kit_named_twice_is_one_kit(self):
        p = the_plan([("b1", "crew", True), ("b2", "crew", False)], [("a", "crew", "b1", []), ("q", "crew", None, [])])
        assert plan.drive_kits(p, [landing("crew"), landing("crew")]) == ["crew"]

    def test_a_refused_landing_or_another_act_names_no_kit(self):
        assert plan.drive_kits(the_plan(), [landing("atlas-kit", refused="it conflicts"), landing("atlas-kit", act="bolt.drop"),
                                                landing(None)]) == []

    def test_landings_under_another_name(self):
        """bolt-plan "Landings under another name": madswan's plan names timber, and one bolt landed under tailrace."""
        p = the_plan([("b", "timber", True)], [("a", "timber", "b", [])])
        assert plan.drive_kits(p, [landing("tailrace")]) == ["tailrace", "timber"]


class TestRunsRead:
    """run-record "A rename's entry renames nothing": a tip's landings come of one read of runs/, kept for the command
    (plan.12), and a kit.rename entry after a landing renames nothing crew reads."""

    def test_a_renames_entry_renames_nothing(self, monkeypatch):
        shown = []
        text = ("%rec: Entry\n\nId: 1\nAt: 2026-10-30T11:00:00Z\nAct: bolt.land\nOn: bolt/b\nRepo: tailrace\nHead: abc\n\n"
                "Id: 2\nAt: 2026-11-05T10:00:00Z\nAct: kit.rename\nOn: kit/timber\nFrom: kit/tailrace\nRepo: timber\nCount: 2\n")
        monkeypatch.setattr(plan, "READ", plan.Reading())
        monkeypatch.setattr(plan, "paths_at", lambda repo, tip, prefix: ["runs/deneb/2026-11-05.rec"])
        monkeypatch.setattr(plan, "kept_listing", lambda repo, tip: {})
        monkeypatch.setattr(plan, "show", lambda repo, tip, path: shown.append((tip, path)) or text)
        assert [e["Id"] for e in plan.landings_at("o/state", "t1")] == ["1"]
        assert plan.kits_at("o/state", "t1", the_plan()) == ["tailrace"]
        assert shown == [("t1", "runs/deneb/2026-11-05.rec")]
        assert plan.kits_at("o/state", None, None) == []


class TestKitIn:
    def test_a_kit_is_named_by_its_name_or_its_forge_address_either_way_round(self):
        assert plan.kit_in("switchboard-kit", ["switchboard-kit"])
        assert plan.kit_in("WrenleyGroup/switchboard-kit", ["switchboard-kit"])
        assert plan.kit_in("boomdrive-web", ["agentplot/boomdrive-web"])
        assert not plan.kit_in("atlas-kit", ["switchboard-kit"])


class TestKeys:
    """The drive's kits tell a kit's landings card from a bolt's, refuse a bolt under a kit's name, and say which
    kit's area an asker may make."""

    def test_a_landings_key_names_a_kit_of_the_plan_or_the_landings(self):
        kits = plan.drive_kits(the_plan([("b", "crew", True)]), [landing("atlas-kit")])
        assert plan.land_key("land/crew", kits) == ("kit", "crew")
        assert plan.land_key("land/atlas-kit", kits) == ("kit", "atlas-kit")
        assert plan.land_key("land/b", kits) == ("bolt", "b")

    def test_a_bolt_is_not_named_as_a_kit_the_landings_name(self):
        assert plan.kit_named("atlas-kit", plan.drive_kits(the_plan(), [landing("atlas-kit")]), "wrnl") == (
            "a bolt of wrnl may not be named atlas-kit: that is the name of a kit wrnl's plan or landings name, whose landings "
            "card is land/atlas-kit")

    def test_an_area_is_made_for_a_kit_the_drive_names_and_none_other(self):
        fleet = {"drives": {"wrnl": {"label": "wrnl", "machine": "chuck-herdr-alpha"}}, "hosts": {}}
        kits = ["agentplot/boomdrive-web", "switchboard-kit"]
        refused = lambda key: plan.card_refusal(fleet, "wrnl-ops", "wrnl", "create_area", key, kits)
        assert refused("create-area:WrenleyGroup/switchboard-kit") is None
        assert refused("create-area:agentplot/boomdrive-web") is None
        assert refused("create-area:WrenleyGroup/atlas-kit") == (
            "crew refuses an area under create-area:WrenleyGroup/atlas-kit: wrnl-ops makes a kit's area only under "
            "create-area:agentplot/boomdrive-web or create-area:<owner>/switchboard-kit.")
        assert plan.card_refusal(fleet, "wrnl-ops", "wrnl", "create_area", "create-area:a/b", []) == (
            "crew refuses an area under create-area:a/b: no kit's area is wrnl-ops's to make: wrnl's plan and landings name no kit.")


class TestActsIn:
    """A drive's run record is megabytes, so its landings are found by their Act line before anything is parsed."""
    TEXT = ("%rec: Entry\n\n"
            "Id: 1\nAt: 2026-10-30T10:00:00Z\nAct: bolt.give\nOn: bolt/b\nRepo: crew\n\n"
            "Id: 2\nAt: 2026-10-30T11:00:00Z\nAct: bolt.land\nOn: bolt/b\nRepo: crew\nHead: abc\n\n"
            "Id: 3\nAt: 2026-10-30T12:00:00Z\nAct: bolt.landing\nOn: bolt/c\n\n"
            "Id: 4\nAt: 2026-10-30T13:00:00Z\nAct: bolt.land\nOn: bolt/c\nRefused: it conflicts")

    def test_each_entry_of_the_act_and_no_other(self):
        assert [(e["Id"], e.get("Repo"), e.get("Refused")) for e in record.acts_in(self.TEXT, "bolt.land")] == [
            ("2", "crew", None), ("4", None, "it conflicts")]

    def test_an_entry_ending_the_file_at_its_act_is_found(self):
        assert [e["Id"] for e in record.acts_in("Id: 5\nAt: 2026-10-30T14:00:00Z\nRepo: crew\nAct: bolt.land", "bolt.land")] == ["5"]

    def test_a_file_with_none_gives_none(self):
        assert record.acts_in("", "bolt.land") == [] and record.acts_in("%rec: Entry\n", "bolt.land") == []


# ------------------------------------------------------------------------------- where a kit's work runs

TIP = "5e1f0c2a" + "0" * 32
FLEET = {"drives": {"madswan": {"label": "madswan", "machine": "deneb"}}, "hosts": {}}


def launch(n, work, base, repo="crew"):
    """A launch as a start writes it: in its repository, naming no host or stream."""
    return plan.Rec("Request", [("Request", str(n)), ("Act", "launch"), ("Work", work), ("Repo", repo), ("Base", base)])


def took(host, *ns, repository="/w/crew", stream="madswan", kept="place"):
    """A host's runner as crew reads it, having taken each launch numbered ns, its place's status naming the kit's folder
    on host (repository) and its stream; and reporting the repositories it keeps in its repositories.rec, each (address,
    folder) of kept, by default the kit its place names at that folder, under any owner, since crew matches a kit by its
    name (runner.kept_folder); None for a runner whose branch holds no repositories.rec, which reports none."""
    if kept == "place":
        kept = [(f"afterthought/{repository.rsplit('/', 1)[-1]}", repository)]
    status = json.loads((FLUME / "code.json").read_text())
    p = status["status"]["places"][0]
    p.update(repository=repository, stream={"name": stream, "from": "intent"})
    answers = "".join(f"\nRequest: {n}\nOutcome: launched\nPlace: /p{n}\nAt: 2026-10-31T12:01:00Z\n" for n in ns)
    places = "".join(f"\nRequest: {n}\nPlace: {p['place']}\nAt: 2026-10-31T12:02:00Z\nStatus: {json.dumps(status)}\n" for n in ns)
    files = {"runner.rec": plan.Plan(runner.RUNNER + f"\nHost: {host}\nVersion: 0.1.0\nSince: 2026-10-31T11:00:00Z\n"),
             "answers.rec": plan.Plan(runner.ANSWERS + answers), "places.rec": plan.Plan(runner.PLACES + places)}
    if kept is not None:
        files["repositories.rec"] = plan.Plan(runner.REPOSITORIES + "".join(f"\nRepository: {a}\nFolder: {f}\n" for a, f in kept))
    return runner.host_read("madswan", host, TIP, files, {})


class TestWhereABoltRuns:
    BOLT = plan.Plan(flume_plan([("x", None, "flume"), ("y", None, None)])).bolt("x")
    LAUNCHES = [launch(1, "unit/a", "bolt/x"), launch(2, "unit/b", "bolt/x"), launch(3, "unit/c", "bolt/z")]

    def test_its_host_folder_and_stream_are_the_runners_that_took_its_work(self):
        """drive-state "The runner that took the work": x's work taken by deneb's runner, the main level's host, which
        carries Flume's status of its place naming its stream madswan and reports crew at /w/crew in its
        repositories.rec."""
        at = plan.bolt_at(FLEET, "madswan", self.BOLT, (self.LAUNCHES, {"deneb": took("deneb", 1, 2)}))
        assert at == {"label": "madswan", "machine": "deneb", "stream": "madswan",
                      "kit": {"name": "crew", "repo": "crew", "main": "/w/crew", "dir": "/w/crew"}}

    def test_on_another_host_it_runs_there(self):
        at = plan.bolt_at(FLEET, "madswan", self.BOLT, (self.LAUNCHES, {"alpha": took("alpha", 1, repository="/a/crew"), "deneb": took("deneb")}))
        assert (at["machine"], at["kit"]["main"]) == ("alpha", "/a/crew")

    def test_taken_by_two_runners_it_is_refused_naming_both(self):
        with pytest.raises(plan.Refusal, match="^crew can't tell where bolt x's work runs: request 2 was taken by the runners on alpha "
                                               "and deneb, whose configurations each name its repository$"):
            plan.bolt_at(FLEET, "madswan", self.BOLT, (self.LAUNCHES, {"alpha": took("alpha", 2), "deneb": took("deneb", 2)}))

    def test_taken_by_no_runner_it_is_refused_and_one_crew_cant_read_is_named(self):
        silent = runner.host_read("madswan", "alpha", TIP, {}, {"runner.rec": "recfix refused it"})
        with pytest.raises(plan.Refusal, match="^no runner has reported taking bolt x's work yet, so crew can't tell where it runs; "
                                               "alpha's runner can't be read"):
            plan.bolt_at(FLEET, "madswan", self.BOLT, (self.LAUNCHES, {"alpha": silent, "deneb": took("deneb", 3)}))

    def test_a_bolt_none_of_whose_own_work_is_taken_is_read_where_its_kits_work_runs(self):
        """x's own launches not yet taken, crew's work on bolt z taken by deneb: x is read and landed in crew's folder
        there (plan.kit_at); with no work of crew's taken at all, crew can't tell."""
        at = plan.bolt_at(FLEET, "madswan", self.BOLT, (self.LAUNCHES, {"deneb": took("deneb", 3)}))
        assert (at["machine"], at["kit"]["main"]) == ("deneb", "/w/crew")
        with pytest.raises(plan.Refusal, match="^no runner has reported taking crew's work yet"):
            plan.bolt_at(FLEET, "madswan", self.BOLT, (self.LAUNCHES, {"deneb": took("deneb")}))
        assert plan.bolt_taken(FLEET, "madswan", self.BOLT, (self.LAUNCHES, {"deneb": took("deneb", 3)})) == (None, None)

    def test_a_bolt_whose_places_the_runner_no_longer_carries_is_read_in_the_folder_it_reports(self):
        """drive-state "A bolt whose places the runner no longer carries" and "A bolt whose every launch was refused":
        deneb's runner answered x's launches, launched or refused, carries no place of them nor of crew's other work, and
        its repositories.rec names crew at /w/crew: x is read and landed on deneb in /w/crew, its stream none."""
        read = took("deneb", 1, 2, 3)
        read["places"] = {}
        at = plan.bolt_at(FLEET, "madswan", self.BOLT, (self.LAUNCHES, {"deneb": read}))
        assert (at["machine"], at["stream"], at["kit"]["main"]) == ("deneb", None, "/w/crew")
        refused = took("deneb", 1, 2, 3)
        refused["places"] = {}
        refused["answers"] = {n: plan.Rec("Answer", [("Request", str(n)), ("Outcome", "refused"), ("Words", "bolt/x holds it")])
                              for n in (1, 2)}
        assert plan.bolt_at(FLEET, "madswan", self.BOLT, (self.LAUNCHES, {"deneb": refused}))["kit"]["main"] == "/w/crew"

    def test_a_runner_that_reports_no_repositories_is_read_by_its_newest_place_of_the_kit(self):
        """drive-state "A runner that reports no repositories": deneb's branch holds no repositories.rec. Its place of x's
        work names /w/crew: x is read and landed there. With no place of x carried, its place of crew's work on bolt z
        names it: x is read and landed there, in that place's stream, as crew main reads it."""
        read = took("deneb", 1, 2, 3, kept=None)
        at = plan.bolt_at(FLEET, "madswan", self.BOLT, (self.LAUNCHES, {"deneb": read}))
        assert (at["machine"], at["stream"], at["kit"]["main"]) == ("deneb", "madswan", "/w/crew")
        other = took("deneb", 1, 2, 3, kept=None)
        other["places"] = {3: other["places"][3]}
        at = plan.bolt_at(FLEET, "madswan", self.BOLT, (self.LAUNCHES, {"deneb": other}))
        assert (at["machine"], at["stream"], at["kit"]["main"]) == ("deneb", "madswan", "/w/crew")

    def test_a_runner_that_reports_no_repositories_and_carries_no_place_of_the_kit_leaves_it_unread(self):
        """drive-state "A runner that reports no repositories and carries no place of the kit", as on 2026-11-08: deneb's
        runner answered every launch of x launched, carries no place of crew's work and its branch holds no
        repositories.rec: crew can't tell where it keeps crew there, naming deneb, and kit_at says the same of crew
        (read.1)."""
        bare = took("deneb", 1, 2, 3, kept=None)
        bare["places"] = {}
        with pytest.raises(plan.Refusal) as e:
            plan.bolt_at(FLEET, "madswan", self.BOLT, (self.LAUNCHES, {"deneb": bare}))
        assert str(e.value) == ("the runner on deneb took bolt x's work, reports no repositories it keeps and carries no "
                                "place of crew's work naming its folder, so crew can't tell where it keeps crew there")
        with pytest.raises(plan.Refusal) as e:
            plan.kit_at(FLEET, "madswan", "crew", (self.LAUNCHES, {"deneb": bare}))
        assert str(e.value) == ("the runner on deneb took crew's work, reports no repositories it keeps and carries no "
                                "place of it naming its folder, so crew can't tell where it keeps crew there")

    def test_the_folder_the_runner_reports_wins_over_a_places_stale_status(self):
        """drive-state "A kit renamed under its place" (Decision 6 of a-kit-renamed-on-its-host-is-renamed-across-the-plan):
        deneb's place of x's work names /w/crew-old, from before its clone moved, and its runner reports crew at
        /r/crew: x and crew are read and landed in /r/crew, by the kit's forge address or its name."""
        reads = {"deneb": took("deneb", 1, 3, repository="/w/crew-old", kept=[("afterthought/crew", "/r/crew"), ("agentplot/timber", "/r/timber")])}
        at = plan.bolt_at(FLEET, "madswan", self.BOLT, (self.LAUNCHES, reads))
        assert (at["machine"], at["stream"], at["kit"]) == ("deneb", "madswan", {"name": "crew", "repo": "crew", "main": "/r/crew", "dir": "/r/crew"})
        assert plan.kit_at(FLEET, "madswan", "afterthought/crew", (self.LAUNCHES, reads))["kit"]["main"] == "/r/crew"

    def test_a_runner_that_reports_repositories_but_not_the_kit_leaves_it_unread(self):
        """drive-state "A runner that does not keep the kit": deneb took x's work and reports agentplot/timber alone; x
        and crew are refused naming deneb, crew, what deneb keeps and crew kit rename, and its place's folder is not
        taken for it (read.1); bolt_taken says why."""
        reads = {"deneb": took("deneb", 1, 3, kept=[("agentplot/timber", "/r/timber")])}
        why = ("the runner on deneb took bolt x's work and keeps no crew: it keeps agentplot/timber, so crew can't tell where "
               "crew is there; if crew was renamed on its host, crew kit rename crew <new> names it so in the plan")
        with pytest.raises(plan.Refusal) as e:
            plan.bolt_at(FLEET, "madswan", self.BOLT, (self.LAUNCHES, reads))
        assert str(e.value) == why
        with pytest.raises(plan.Refusal, match="^the runner on deneb took crew's work and keeps no crew: it keeps agentplot/timber"):
            plan.kit_at(FLEET, "madswan", "crew", (self.LAUNCHES, reads))
        assert plan.bolt_taken(FLEET, "madswan", self.BOLT, (self.LAUNCHES, reads)) == (None, why)

    def test_a_bolt_not_started_runs_nowhere(self):
        assert plan.bolt_at(FLEET, "madswan", plan.Plan(flume_plan([("y", None, None)])).bolt("y"), ([], {})) is None

    def test_a_kits_work_is_where_its_newest_launch_taken_ran(self):
        """crew's launches on bolt x and on z, the newest taken by alpha: the kit runs there now."""
        at = plan.kit_at(FLEET, "madswan", "crew", (self.LAUNCHES, {"deneb": took("deneb", 1), "alpha": took("alpha", 3, repository="/a/crew")}))
        assert (at["machine"], at["kit"]["main"]) == ("alpha", "/a/crew")
        with pytest.raises(plan.Refusal, match="^no runner has reported taking atlas-kit's work yet"):
            plan.kit_at(FLEET, "madswan", "atlas-kit", (self.LAUNCHES, {"deneb": took("deneb", 1)}))

    def test_a_launch_read_as_written(self, monkeypatch):
        """bolt-plan "A launch read as written": request 1 was launched in flywheel-cloud, which madswan renamed
        boomdrive-cloud after; crew reads it as flywheel-cloud's launch, for the kit (plan.kit_at), and plan.runner_facts
        and the rail's plan.rail_runs give requests.rec's records as written."""
        launches = [launch(1, "unit/one-seam", "bolt/you-sign-in-to-staging", repo="flywheel-cloud")]
        reads = {"deneb": took("deneb", 1, repository="/w/flywheel-cloud")}
        with pytest.raises(plan.Refusal, match="^no runner has reported taking boomdrive-cloud's work yet"):
            plan.kit_at(FLEET, "madswan", "boomdrive-cloud", (launches, reads))
        at = plan.kit_at(FLEET, "madswan", "flywheel-cloud", (launches, reads))
        assert (at["machine"], at["kit"]["name"], at["kit"]["main"]) == ("deneb", "flywheel-cloud", "/w/flywheel-cloud")
        text = runner.REQUESTS + "".join(f"\n{f}: {v}" for f, v in launches[0].fields)
        monkeypatch.setattr(plan, "state_of", lambda fleet, label: ("o/state", "refs/crew/madswan/main"))
        monkeypatch.setattr(plan, "tip_of", lambda repo, ref, fresh=False: "t1")
        monkeypatch.setattr(plan, "show", lambda repo, tip, path: text if path == "requests.rec" else None)
        monkeypatch.setattr(plan, "runners", lambda repo, label: {})
        requests, _ = plan.runner_facts(FLEET, "madswan")
        assert [r.get("Repo") for r in requests] == ["flywheel-cloud"]
        runs = plan.rail_runs([("madswan", "o/state", "t2", plan.Plan(flume_plan([("x", None, "flume")])))])
        assert [r.get("Repo") for r in runs["madswan"][0]] == ["flywheel-cloud"]

def test_a_drives_hosts_are_its_main_levels_and_its_runners():
    """Decision 5: deneb, madswan's main level's, and alpha, where a runner answers for it, each once."""
    assert plan.hosts_of(FLEET, "madswan", {"madswan": ([], {"alpha": took("alpha"), "deneb": took("deneb")})}) == ["alpha", "deneb"]
    assert plan.hosts_of(FLEET, "madswan", {}) == ["deneb"]


def drive(machine, folder, *repos):
    """A drive of the teams file as crew.load gives it, by where its folder keeps its repos (record 0064)."""
    return {"machine": machine, "folder": folder, "repos": list(repos)}


class TestBeforeARunnerTookIt:
    """The user's ruling of 2026-11-01: a start's branch and checks, a unit name's check, a bolt never started landed,
    the design agent's records, the board's explorations and the main level's kit folders run on the drive's
    main-level host, in the checkout the teams file keeps of the kit there (plan.main_kit, crew.kit_kept): in the
    folder of the first drive on that host whose `repos` lists it, refused where none does; nothing is asked of a
    runner, and no file but the teams file is read (record 0064)."""
    DRIVES = {"madswan": dict(drive("deneb", "/d/madswan", "afterthought/blueprints", "afterthought/crew"), label="madswan"),
              "agentplot": dict(drive("deneb", "/d/agentplot", "agentplot/blueprints", "agentplot/sluice", "agentplot/flume"),
                                label="agentplot"),
              "wrnl": dict(drive("alpha", "/a/wrenley", "afterthought/crew", "WrenleyGroup/switchboard-kit"), label="wrnl")}
    FLEET = dict(FLEET, drives=DRIVES)

    def test_a_kit_is_its_main_level_hosts_checkout_by_its_name_or_its_forge_address(self):
        """drive-state, A kit's first bolt is started: deneb keeps afterthought/crew in madswan's folder."""
        for kit in ("crew", "afterthought/crew"):
            assert plan.main_kit(self.FLEET, "madswan", kit) == {"label": "madswan", "machine": "deneb", "stream": None, "kit": {
                "name": "crew", "repo": "afterthought/crew", "dir": "/d/madswan/crew", "main": "/d/madswan/crew/main"}}
        assert plan.main_kit(self.FLEET, "madswan", "sluice")["kit"]["main"] == "/d/agentplot/sluice/main"

    def test_a_kit_the_host_keeps_none_of_is_none_and_said_so_where_it_is_acted_on(self):
        """drive-state, A kit the main-level host keeps no checkout of, and A kit renamed on its host before the plan: a
        kit another host keeps, or one kept under another owner, is not the main-level host's."""
        assert plan.main_kit(self.FLEET, "madswan", "switchboard-kit") is None
        assert plan.main_kit(self.FLEET, "madswan", "agentplot/crew") is None
        assert plan.main_kit_said(self.FLEET, "madswan", "switchboard-kit", "make bolt/b") == (
            "madswan's main level runs on deneb, and the teams file keeps no switchboard-kit there, so crew can't make bolt/b; "
            "if it was renamed on its host, crew kit rename switchboard-kit <new> names it so in the plan")

    def test_a_repository_kept_only_by_a_session_no_drive_has_is_not_kept(self):
        """drive-state; Decision 4: what swancloud's hosts file gave a session of no drive, deneb's `wrenley`, is kept by
        no drive, so no host keeps it, whatever folder holds it."""
        import crew
        assert crew.kit_kept(self.FLEET, "deneb", "atlas-kit") is None
        assert [k["repo"] for k in crew.kept(self.FLEET, "deneb")] == [
            "afterthought/blueprints", "afterthought/crew", "agentplot/blueprints", "agentplot/sluice", "agentplot/flume"]
        assert crew.kept(self.FLEET, "mac-studio") == []

    def test_a_repository_two_drives_list_is_kept_in_the_first_drives_folder(self):
        import crew
        drives = dict(self.DRIVES, swancloud=dict(drive("deneb", "/d/swancloud", "afterthought/crew"), label="swancloud"))
        assert crew.kit_kept(dict(FLEET, drives=drives), "deneb", "crew")["main"] == "/d/madswan/crew/main"

    def test_two_repositories_by_a_kits_name_are_refused_unless_its_owner_tells_them_apart(self):
        fleet = dict(FLEET, drives=dict(self.DRIVES, madswan=dict(
            drive("deneb", "/x", "afterthought/blueprints", "agentplot/blueprints"), label="madswan"), agentplot=dict(
            drive("deneb", "/d/agentplot"), label="agentplot")))
        with pytest.raises(plan.Refusal, match="^the teams file's drives on deneb keep afterthought/blueprints and "
                                               "agentplot/blueprints by the name blueprints, so crew can't tell which is meant$"):
            plan.main_kit(fleet, "madswan", "blueprints")
        assert plan.main_kit(fleet, "madswan", "agentplot/blueprints")["kit"]["repo"] == "agentplot/blueprints"
        assert plan.main_kit_read(fleet, "madswan", "blueprints") is None

    def test_the_main_levels_kit_folders_are_its_drives_kits_its_host_keeps(self, monkeypatch):
        """drive-state, The main level's kit folders. crew.kits_on: the drive's kits (plan.kits_read) its host keeps,
        each once, as crew's cache holds the branch unless fetched; a kit it keeps none of is left out."""
        import crew
        asked = []
        monkeypatch.setattr(plan, "kits_read", lambda fleet, label, fresh=True: asked.append((label, fresh)) or
                            ["afterthought/crew", "crew", "flume", "switchboard-kit"])
        assert crew.kits_on(self.FLEET, "madswan", "deneb") == ["/d/madswan/crew/main", "/d/agentplot/flume/main"]
        assert crew.kits_on(self.FLEET, "madswan", "deneb", fetch=True) == ["/d/madswan/crew/main", "/d/agentplot/flume/main"]
        assert asked == [("madswan", False), ("madswan", True)]


class TestANameSeveralDrivesShare:
    """drive-state, A name that repositories of several drives share (crew.own_kit): each drive's short name is its own
    repository in the reads of its main level, crew.kits_on, crew.main_tokens and plan.land_named. A name its `repos`
    do not settle is refused as before, and so is one that a write of the plan goes through (plan.main_kit)."""
    OWNERS = {"agentplot": "agentplot", "madswan": "afterthought", "boomdrive": "boomdrivedev"}
    BOTH = ("^the teams file's drives on deneb keep {} and {} by the name blueprints, so crew can't tell which is meant$")

    def fleet(self, **repos):
        """Three drives on deneb, each listing its own blueprints, or the repositories given for its label."""
        def one(label, owner):
            return dict(drive("deneb", f"/d/{label}", *repos.get(label, [f"{owner}/blueprints"])), label=label,
                        blueprints=[f"{owner}/plans"], checkout=f"/d/{label}/plans/main", session=label, state=f"{owner}/crew-state",
                        accounts={r: "a" for r in STANDING}, runs=STANDING, sessions={r: label for r in STANDING},
                        review={"after_changes": 5, "after_hours": 4}, roles={})
        return dict(FLEET, drives={l: one(l, o) for l, o in self.OWNERS.items()}, hosts={"deneb": HOSTS["deneb"]})

    def reads(self, monkeypatch, fleet, label, kits):
        """What each of the three callers reads of a drive whose plan and landings name kits, each a call."""
        monkeypatch.setattr(plan, "kits_read", lambda fleet, label, fresh=True: kits)
        monkeypatch.setattr(plan, "boom_kits_read", lambda fleet, label, kept: [(k["name"], {}) for k in kept])  # read no git
        monkeypatch.setattr(crew, "this_host", lambda: "deneb")
        return {"kits_on": lambda: crew.kits_on(fleet, label, "deneb"),
                "main_tokens": lambda: {r: crew.main_tokens(fleet, crew.drive_of(fleet, label), r, "")["KIT_CHECKOUTS"]
                                        for r in crew.MAIN_ROLES},
                "land_named": lambda: plan.land_named(fleet, label, kits) - {f"{o}/plans" for o in self.OWNERS.values()}}

    # the name alone, as a landing holds it, and beside the full address the plan holds: the repository once either way
    @pytest.mark.parametrize("full", [False, True])
    @pytest.mark.parametrize("label", OWNERS)
    def test_each_drives_short_name_is_its_own_repository_once(self, monkeypatch, label, full):
        repo = f"{self.OWNERS[label]}/blueprints"
        read = self.reads(monkeypatch, self.fleet(), label, ([repo] if full else []) + ["blueprints"])
        assert read["kits_on"]() == [f"/d/{label}/blueprints/main"]
        assert read["main_tokens"]() == dict.fromkeys(
            crew.MAIN_ROLES, f"`/d/{label}/blueprints/main` (its folder `/d/{label}/blueprints`)")
        assert read["land_named"]() == {repo}

    @pytest.mark.parametrize("caller", ["kits_on", "main_tokens", "land_named"])
    @pytest.mark.parametrize("repos, both", [
        ({"madswan": ["afterthought/crew"]}, ("agentplot/blueprints", "boomdrivedev/blueprints")),
        ({"madswan": ["afterthought/blueprints", "x/blueprints"], "agentplot": [], "boomdrive": []},
         ("afterthought/blueprints", "x/blueprints"))], ids=["lists none", "lists two"])
    def test_a_name_the_drives_repos_do_not_settle_is_refused_naming_both(self, monkeypatch, caller, repos, both):
        read = self.reads(monkeypatch, self.fleet(**repos), "madswan", ["blueprints"])
        with pytest.raises(plan.Refusal, match=self.BOTH.format(*both)):
            read[caller]()

    def test_a_write_of_the_plan_by_the_shared_name_is_refused_though_the_drive_lists_one(self):
        """A short name main_kit took would enter the plan, and the runner would start none of its work."""
        with pytest.raises(plan.Refusal, match=self.BOTH.format("agentplot/blueprints", "afterthought/blueprints")):
            plan.main_kit(self.fleet(boomdrive=[]), "madswan", "blueprints")


class TestInTheRunnersCopy:
    """drive-state, A kit in the runner's copy (record 0061; Decision 5 of a-kept-repositorys-folder-is-the-runners-container):
    on the host its teams file is for, a repository the file names is kept at its `dir` and `checkout`, whether or not a
    drive's `repos` lists it, by its address or its name alone; every other host's kits are in its drives' folders."""
    DRIVES = dict(TestBeforeARunnerTookIt.DRIVES,
                  madswan=dict(drive("deneb", "/d/madswan", "afterthought/blueprints", "afterthought/swancloud"), label="madswan"),
                  agentplot=dict(drive("deneb", "/d/agentplot", "agentplot/crew", "agentplot/sluice", "agentplot/flume"), label="agentplot"))
    NAMED = {"agentplot/crew": {"dir": "/r/agentplot/crew", "checkout": "/v/agentplot/crew"},
             "agentplot/weir": {"dir": "/r/agentplot/weir", "checkout": "/v/agentplot/weir"}}
    FLEET = dict(FLEET, drives=DRIVES, repositories={"host": "deneb", "named": NAMED})

    def test_a_kit_the_file_names_is_its_container_and_view_by_its_name_or_its_forge_address(self):
        """drive-state, A kit in the runner's copy: agentplot's `repos` also lists agentplot/crew, and the file's wins."""
        for kit in ("crew", "agentplot/crew"):
            assert plan.main_kit(self.FLEET, "madswan", kit)["kit"] == {
                "name": "crew", "repo": "agentplot/crew", "dir": "/r/agentplot/crew", "main": "/v/agentplot/crew"}
        assert plan.main_kit(self.FLEET, "madswan", "sluice")["kit"] == {
            "name": "sluice", "repo": "agentplot/sluice", "dir": "/d/agentplot/sluice", "main": "/d/agentplot/sluice/main"}

    def test_a_repository_the_file_names_and_no_drive_lists_is_kept(self):
        """drive-state, A repository the file names and no space keeps."""
        assert plan.main_kit(self.FLEET, "madswan", "weir")["kit"]["main"] == "/v/agentplot/weir"
        import crew
        assert crew.kept_on(self.FLEET, "deneb", "agentplot/weir") == "/v/agentplot/weir"
        assert crew.kept_on(self.FLEET, "deneb", "agentplot/crew") == "/v/agentplot/crew"

    def test_another_host_keeps_its_drives_folders(self):
        """drive-state, Another host's kit: deneb's file names deneb's repositories alone, so a kit of a drive on alpha is
        in that drive's folder there."""
        import crew
        fleet = dict(self.FLEET, drives=dict(self.DRIVES, madswan=dict(self.DRIVES["madswan"], machine="alpha")))
        assert plan.main_kit(fleet, "madswan", "crew")["kit"] == {
            "name": "crew", "repo": "afterthought/crew", "dir": "/a/wrenley/crew", "main": "/a/wrenley/crew/main"}
        assert crew.kit_kept(fleet, "alpha", "weir") is None
        assert crew.kept_on(fleet, "alpha", "agentplot/crew") is None

    def test_one_name_for_two_repositories_across_the_file_and_the_drives_is_refused_naming_both(self):
        """drive-state, One name, two repositories."""
        fleet = dict(self.FLEET, repositories={"host": "deneb", "named": {
            "agentplot/blueprints": {"dir": "/r/agentplot/blueprints", "checkout": "/v/agentplot/blueprints"}}})
        with pytest.raises(plan.Refusal, match="^deneb's teams file names and its drives keep agentplot/blueprints and "
                                               "afterthought/blueprints by the name blueprints, so crew can't tell which is meant$"):
            plan.main_kit(fleet, "madswan", "blueprints")
        assert plan.main_kit(fleet, "madswan", "agentplot/blueprints")["kit"]["main"] == "/v/agentplot/blueprints"
        assert plan.main_kit(fleet, "madswan", "afterthought/blueprints")["kit"]["main"] == "/d/madswan/blueprints/main"

    def test_the_main_levels_kit_folders_are_the_files_checkouts(self, monkeypatch):
        import crew
        monkeypatch.setattr(plan, "kits_read", lambda fleet, label, fresh=True: ["crew", "agentplot/crew", "flume", "weir"])
        assert crew.kits_on(self.FLEET, "madswan", "deneb") == ["/v/agentplot/crew", "/d/agentplot/flume/main", "/v/agentplot/weir"]

    def test_a_fleet_that_names_none_keeps_its_drives_folders(self):
        import crew
        assert crew.kept(dict(self.FLEET, repositories={}), "deneb")[2] == {
            "name": "crew", "repo": "agentplot/crew", "dir": "/d/agentplot/crew", "main": "/d/agentplot/crew/main"}
        assert crew.kept(TestBeforeARunnerTookIt.FLEET, "deneb") == crew.kept(dict(TestBeforeARunnerTookIt.FLEET, repositories={}), "deneb")


class TestNoFetchInTheRunnersClone:
    """drive-state "crew fetches nothing in the runner's clone" (agentplot-design's ruling on batch 12; agentplot/boomdrive
    core.14; records 0056 and 0061): where the host's teams file names a repository, its folder, its checkout and every
    worktree under either are the runner's clone, which the runner alone fetches, so crew fetches nothing there and reads
    origin's tracking refs as the runner last fetched them; every other checkout is fetched as before."""
    FLEET = TestInTheRunnersCopy.FLEET
    SHA = "a" * 40

    def test_the_files_folder_checkout_and_their_worktrees_are_the_runners_clone_on_its_host_alone(self):
        import crew
        for path in ("/r/agentplot/crew", "/r/agentplot/crew/places/design-x", "/v/agentplot/crew", "/v/agentplot/crew/",
                     "/r/agentplot/weir/places/fix-y"):
            assert not crew.fetches_in(self.FLEET, "deneb", path), path
        assert crew.runners_clone(self.FLEET, "deneb", "/r/agentplot/crew/places/design-x") == "agentplot/crew"
        for path in ("/r/agentplot/crew-kit", "/v/agentplot", "/d/agentplot/sluice/main", "/d/madswan/blueprints/main"):
            assert crew.fetches_in(self.FLEET, "deneb", path), path
        assert crew.fetches_in(self.FLEET, "alpha", "/v/agentplot/crew")
        assert crew.fetches_in(dict(self.FLEET, repositories={}), "deneb", "/v/agentplot/crew")
        assert crew.fetches_in(TestBeforeARunnerTookIt.FLEET, "deneb", "/v/agentplot/crew")

    FETCHING = ("MAIN", "CARRIES", "ORIGIN_FETCH")

    def test_a_script_is_told_fetch_no_in_the_runners_clone_and_nothing_elsewhere(self):
        assert plan.fetch_told(self.FLEET, "deneb", "/v/agentplot/crew", plan.MAIN) == "fetch=no\n" + plan.MAIN
        assert plan.fetch_told(self.FLEET, "deneb", "/d/agentplot/sluice/main", plan.MAIN) is plan.MAIN
        for name in self.FETCHING:
            text = getattr(plan, name)
            assert "origin_fetch()" in text and "git fetch" not in text.replace(plan.FETCH, ""), name

    def test_every_script_that_fetches_is_told_where_it_runs(self):
        """No script that fetches from origin reaches bash or a host but through told, so none fetches in the runner's
        clone by a call that forgot to ask (roles.3)."""
        src = pathlib.Path(plan.__file__).read_text()
        for name in self.FETCHING:
            assert not re.search(rf'(?:host_run\(fleet, [^,()]+, |"-c", ){name}\b', src), name
            assert re.search(rf'told\([^()]*, {name}\)', src), name

    def test_main_now_in_the_runners_clone_is_origin_main_as_the_runner_last_fetched_it(self):
        import kit
        assert kit.main_now(f"ORIGIN=yes\nFETCHED=runner\nGITHUB={self.SHA}\nOWN=-\n", "crew", "deneb") == ("origin/main", self.SHA, None)
        assert kit.main_now(f"ORIGIN=yes\nFETCHED=runner\nGITHUB=-\nOWN={self.SHA}\n", "crew", "deneb") == (
            None, None, "the runner's clone of crew on deneb holds no origin/main yet, and crew fetches nothing there: its "
                        "runner's next fetch brings it")

    def test_a_forecasts_read_fetches_nothing_in_the_runners_clone(self, monkeypatch):
        ran, fetched = [], []
        monkeypatch.setattr(plan, "kit_git", lambda fleet, t, main, *args, ok=(0,): ran.append(args) or (0, ""))
        monkeypatch.setattr(plan, "host_run", lambda fleet, host, script, *args: fetched.append((host, script, *args)) or "")
        t = {"machine": "deneb", "kit": {"main": "/r/agentplot/crew", "dir": "/r/agentplot/crew"}}
        assert plan.origin_fetched(self.FLEET, t, "/r/agentplot/crew") is True
        assert (ran, fetched) == ([("remote", "get-url", "origin")], [])
        ran.clear()
        assert plan.origin_fetched(self.FLEET, dict(t, kit={"main": "/d/agentplot/sluice/main"}), "/d/agentplot/sluice/main") is True
        assert ran == [("remote", "get-url", "origin")]
        assert fetched == [("deneb", plan.ORIGIN_FETCH, "/d/agentplot/sluice/main")]

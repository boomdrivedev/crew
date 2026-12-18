"""crew carries a drive's requests into Flume itself (request-carry; design Decisions 1 to 8 of crew-drops-the-runner):
each request's command line and its answer from the command's exit, a launch held while an After launch has not
landed, a launch's place found by its mark, a Repo's kept folder, the drive a launch goes to, the report a pass writes,
the ends it confirms, a role's run, and whether a drive holds work to carry. The cases port Boomdrive's flume.rs and
read.rs cases at v0.64.1 for the same lines. Each on plain facts (code.7): no process, no file."""
import json

import pytest

import carry
import plan
import runner

LABEL = "madswan"
KEPT = {"afterthought/crew": "/r/afterthought/crew", "agentplot/boomdrive": "/r/agentplot/boomdrive"}
AT = "2026-12-18T10:00:00Z"


def req(n, act, work="unit/a", **fields):
    """A request of requests.rec as plan.Rec reads it: its number, act and work, then each field given, a list for one
    written more than once."""
    out = [("Request", str(n)), ("Act", act), ("Work", work)]
    for f, v in fields.items():
        for x in v if isinstance(v, list) else [v]:
            out.append((f, str(x)))
    return plan.Rec("Request", out + [("Date", AT), ("By", "madswan-planner")])


def launch(n=8, work="unit/a", **more):
    """A unit's launch of afterthought/crew on bolt/x, as a start writes one."""
    fields = dict(Repo="afterthought/crew", Kind="change", Name="a", Base="bolt/x", Priority="7", Intent="madswan/x",
                  Recipient="madswan/planner", Brief="Build a.")
    fields.update(more)
    return req(n, "launch", work, **{k: v for k, v in fields.items() if v is not None})


def status(place, phase="live", mark=None, **more):
    """Flume's status of one place, as `flume --json status <place>` gives it."""
    entry = {"place": place, "phase": phase, **({"mark": mark} if mark else {}), **more}
    return {"status": {"places": [entry]}}


LANDED = {"over": {"over": {"landed": {"commit": "d185a879"}}}}


class TestArgv:
    """carry.argv: each act's command as Boomdrive's runner ran it at v0.64.1 (flume.rs launch_args, act_args)."""

    def test_a_units_launch_is_flumes_launch_in_its_kept_folder(self):
        cmd, why = carry.argv(launch(), LABEL, kept=KEPT)
        assert why is None
        assert cmd["argv"] == [
            "flume", "--json", "launch", "--repository", "/r/afterthought/crew", "--kind", "change", "--name", "a",
            "--base", "bolt/x", "--priority", "7", "--intent", "madswan/x",
            "--recipient", "madswan/planner", "--recipient", "crew", "--brief-file", carry.BRIEF,
            "--mark", "crew:madswan/8",
        ]
        assert cmd["brief"] == "Build a." and cmd["cwd"] is None

    def test_a_launch_names_the_drive_its_stream_and_its_held_submission_where_given(self):
        r = launch(Stream="madswan", Hold="submission", Brief=None, Recipient=["madswan/planner", "madswan/ops"])
        cmd, _ = carry.argv(r, LABEL, kept=KEPT, drive="drv-a")
        a = cmd["argv"]
        assert a[a.index("--drive") + 1] == "drv-a" and a.index("--drive") == a.index("--name") + 2
        assert a[a.index("--stream") + 1] == "madswan"
        assert "--hold-submission" in a and "--brief-file" not in a and cmd["brief"] is None
        assert [a[i + 1] for i, x in enumerate(a) if x == "--recipient"] == ["madswan/planner", "madswan/ops", "crew"]

    def test_no_drive_named_where_none_is_known(self):
        cmd, _ = carry.argv(launch(), LABEL, kept=KEPT)
        assert "--drive" not in cmd["argv"]

    def test_crew_is_named_once(self):
        assert carry.recipients(["crew", "madswan/planner"]) == ["crew", "madswan/planner"]
        assert carry.recipients([]) == ["crew"]

    def test_a_launch_takes_its_newest_priority(self):
        rs = [launch(), req(9, "priority", Of="8", Priority="5"), req(10, "priority", Of="8", Priority="3")]
        assert carry.newest_priority(rs[0], rs) == "3"
        assert carry.newest_priority(rs[0], rs[:1]) == "7"
        cmd, _ = carry.argv(rs[0], LABEL, kept=KEPT, priority="3")
        assert cmd["argv"][cmd["argv"].index("--priority") + 1] == "3"

    def test_a_retry_names_its_stage_words_and_submission(self):
        r = req(12, "retry", Of="8", Stage="apply", Words="go on")
        cmd, _ = carry.argv(r, LABEL, place="/p/change--a")
        assert cmd["argv"] == ["flume", "--json", "retry", "/p/change--a", "--stage", "apply", "--words", "go on"]
        cmd, _ = carry.argv(req(13, "retry", Of="8", Submission="yes"), LABEL, place="/p/change--a")
        assert cmd["argv"] == ["flume", "--json", "retry", "/p/change--a", "--submission"]

    def test_a_land_is_a_retry_of_the_submission(self):
        cmd, _ = carry.argv(req(12, "land", "bolt/x", Of="1"), LABEL, place="/p/bolt--x")
        assert cmd["argv"] == ["flume", "--json", "retry", "/p/bolt--x", "--submission"]

    def test_a_hold_waits_for_its_bound_under_its_words(self):
        cmd, _ = carry.argv(req(13, "hold", "bolt/x", Of="1", Bound="604800", Words="waits on the user"), LABEL,
                            place="/p/bolt--x")
        assert cmd["argv"] == ["flume", "--json", "hold", "/p/bolt--x", "--waiting", "--for=604800s", "--",
                               "waits on the user"]

    def test_a_drop_is_forced_only_when_asked_again(self):
        r = req(14, "drop", Of="8")
        assert carry.argv(r, LABEL, place="/p/a")[0]["argv"] == ["flume", "--json", "drop", "/p/a"]
        assert carry.argv(r, LABEL, place="/p/a", force=True)[0]["argv"] == ["flume", "--json", "drop", "/p/a", "--force"]

    def test_a_priority_a_message_and_a_confirm(self):
        assert carry.argv(req(15, "priority", Of="8", Priority="4"), LABEL, place="/p/a")[0]["argv"] == [
            "flume", "--json", "priority", "/p/a", "4"]
        assert carry.argv(req(16, "message", Of="8", Words="new words"), LABEL, place="/p/a")[0]["argv"] == [
            "flume", "--json", "message", "/p/a", "new words"]
        r = req(17, "confirm", Of="8", Recipient="madswan/planner", Delivery=["k1", "k2"])
        assert carry.argv(r, LABEL)[0]["argv"] == [
            "flume", "--json", "confirm", "--recipient=madswan/planner", "--", "k1", "k2"]

    def test_an_act_on_a_launch_with_no_place_is_refused_naming_the_launch(self):
        cmd, why = carry.argv(req(14, "drop", Of="9"), LABEL, launch=plan.Rec("Answer", [("Outcome", "held")]))
        assert cmd is None and why == "launch 9 has no place: it is held"

    def test_a_preview_is_sluices_in_the_kept_folder(self):
        r = req(12, "preview", "bolt/x", Host="deneb", Repo="afterthought/crew", Branch="bolt/x", Revision="abc1234")
        cmd, _ = carry.argv(r, LABEL, kept=KEPT)
        assert cmd == {"argv": ["sluice", "preview", "bolt/x", "abc1234", "--json"], "cwd": "/r/afterthought/crew",
                       "brief": None}
        done = req(13, "preview", "bolt/x", Host="deneb", Repo="afterthought/crew", Branch="bolt/x", Revision="abc1234",
                   Done="yes")
        assert carry.argv(done, LABEL, kept=KEPT, name="crew-x")[0]["argv"] == ["sluice", "release", "crew-x", "--json"]


class TestFolder:
    """carry.folder: a Repo's kept folder (Boomdrive's read.rs `kept`)."""

    def test_by_address_without_case(self):
        assert carry.folder("Afterthought/Crew", KEPT) == ("/r/afterthought/crew", None)

    def test_by_a_name_one_address_has(self):
        assert carry.folder("boomdrive", KEPT) == ("/r/agentplot/boomdrive", None)

    def test_a_repository_not_kept_is_refused_naming_it(self):
        at, why = carry.folder("birch/tool", KEPT)
        assert at is None and "birch/tool" in why

    def test_a_name_two_addresses_have_is_refused_naming_both(self):
        at, why = carry.folder("crew", dict(KEPT, **{"agentplot/crew": "/r/agentplot/crew"}))
        assert at is None and "afterthought/crew and agentplot/crew" in why

    def test_a_launch_not_kept_runs_nothing(self):
        cmd, why = carry.argv(launch(Repo="birch/tool"), LABEL, kept=KEPT)
        assert cmd is None and "birch/tool" in why


class TestAnswer:
    """carry.answer: Flume's or sluice's exit decides the answer (Decision 4; Boomdrive's flume.rs `read`)."""

    def test_a_launch_exiting_0_is_launched_at_the_place_flume_names(self):
        out = json.dumps({"launched": {"place": {"place": "/p/change--a", "phase": "making"}}})
        assert carry.answer("launch", 0, out, "") == ("launched", "/p/change--a", None)

    def test_an_act_exiting_0_is_done(self):
        assert carry.answer("retry", 0, "{}", "") == ("done", None, None)

    def test_an_exit_of_1_is_refused_with_flumes_reason(self):
        out = json.dumps({"refused": {"refusal": {"reason": "no stream madswan"}}})
        assert carry.answer("launch", 1, out, "") == ("refused", None, "no stream madswan")

    def test_sluices_refusal_is_its_error_message(self):
        out = json.dumps({"error": {"kind": "not_found", "message": "no branch bolt/x"}})
        assert carry.answer("preview", 1, out, "") == ("refused", None, "no branch bolt/x")

    def test_a_refusal_printing_no_reason_is_its_standard_error(self):
        assert carry.answer("launch", 1, "", "the socket is gone\n") == ("refused", None, "the socket is gone")

    @pytest.mark.parametrize("code", [2, 101, None])
    def test_any_other_exit_or_none_is_no_answer(self, code):
        assert carry.answer("launch", code, "", "boom") is None

    def test_a_drop_refused_as_not_quiet_is_no_answer(self):
        reason = "the agent flume:2867c6a5947d:fix--lexer:code:1 is not quiet; ask again forced to end it"
        out = json.dumps({"refused": {"refusal": {"reason": reason}}})
        assert carry.answer("drop", 1, out, "") is None
        assert carry.answer("retry", 1, out, "") == ("refused", None, reason)
        assert not carry.not_quiet("the place fix--a-notes on its branch bolt/a is live")

    def test_why_none_answered_is_one_line(self):
        assert carry.unanswered_said(["flume"], 2, "it broke\nbadly\n") == "flume exited 2: it broke badly"
        assert carry.unanswered_said(["flume"], None, "") == "flume could not be run"


class TestHeld:
    """carry.held: a launch waits on the launches its After names to land first (Decision 4)."""

    def test_a_launch_after_a_live_one_is_held_saying_where_it_stands(self):
        answers = {8: plan.Rec("Answer", [("Outcome", "launched"), ("Place", "/p/a")])}
        words = carry.held(launch(9, After="8"), answers, {8: status("/p/a")}, LABEL)
        assert words == "waits on madswan/8 (launched at /p/a, not landed)"

    def test_once_it_has_landed_it_waits_on_nothing(self):
        answers = {8: plan.Rec("Answer", [("Outcome", "launched"), ("Place", "/p/a")])}
        assert carry.held(launch(9, After="8"), answers, {8: status("/p/a", LANDED)}, LABEL) is None

    def test_where_each_unlanded_launch_stands(self):
        answers = {
            5: plan.Rec("Answer", [("Outcome", "held"), ("Words", "waits on madswan/4 (not yet launched)")]),
            6: plan.Rec("Answer", [("Outcome", "refused"), ("Words", "no stream")]),
            7: plan.Rec("Answer", [("Outcome", "done")]),
        }
        words = carry.held(launch(9, After=["4", "5", "6", "7"]), answers, {}, LABEL)
        assert words == ("waits on madswan/4 (not yet launched), madswan/5 (not yet launched), madswan/6 (refused: "
                         "no stream), madswan/7 (dropped, so its place will never land)")


class TestMarked:
    """carry.marked: Flume's place of a launch's kind and name, found by its mark (Decision 4)."""

    def test_its_own_mark_or_the_runners_is_its_place(self):
        assert carry.marked(status("/p/change--a", mark="crew:madswan/8"), LABEL, 8) == ("/p/change--a", None)
        assert carry.marked(status("/p/change--a", mark="boomdrive:madswan/8"), LABEL, 8) == ("/p/change--a", None)

    def test_a_tidied_record_names_where_it_stood(self):
        s = status("/p/change--a@1765000000", {"tidied": {"over": {"landed": {}}}}, mark="crew:madswan/8")
        assert carry.marked(s, LABEL, 8) == ("/p/change--a", None)

    def test_another_mark_is_not_taken(self):
        place, why = carry.marked(status("/p/change--a", mark="crew:madswan/3"), LABEL, 8)
        assert place is None and "/p/change--a" in why and "crew:madswan/3" in why

    def test_no_place_is_none(self):
        assert carry.marked({"status": {"places": []}}, LABEL, 8) == (None, None)
        assert carry.marked(None, LABEL, 8) == (None, None)

    def test_the_place_name_drops_the_kinds_source_and_version(self):
        assert carry.place_name(launch(Kind="crew/bolt", Name="x")) == "bolt--x"
        assert carry.place_name(launch(Kind="fix@2", Name="main--y")) == "fix--main--y"


def host_toml(*drives, registered=None):
    """One account's host.toml as crew.host_tomls answers it: the drives its attachment names, by id, and each one's
    registered repositories."""
    return ("/a/host.toml", {"drives": [{"id": d} for d in drives], "registered_repositories": registered or {}}, None)


class TestDriveOf:
    """carry.drive_of: the cloud drive a launch names and drive.rec's target (Decision 5; Boom
    a-launch-goes-to-the-cloud-drive-its-repositorys-drive-names@0d79d007b3e0)."""

    REPOS = ["afterthought/crew", "agentplot/boomdrive", "agentplot/flume", "agentplot/sluice"]

    def test_the_drives_cloud_id_where_an_attachment_names_it(self):
        files = [host_toml("drv-a", "drv-b", registered={"drv-a": self.REPOS})]
        assert carry.drive_of({"cloud_id": "drv-b", "repos": self.REPOS}, files) == "drv-b"

    def test_a_cloud_id_no_attachment_names_goes_by_what_is_registered(self):
        files = [host_toml("drv-a", registered={"drv-a": self.REPOS[:1]})]
        assert carry.drive_of({"cloud_id": "drv-z", "repos": self.REPOS}, files) == "drv-a"

    def test_the_drive_that_registers_the_most(self):
        files = [host_toml("drv-a", registered={"drv-a": self.REPOS[:3]}),
                 host_toml("drv-b", registered={"drv-b": self.REPOS[3:]})]
        assert carry.drive_of({"repos": self.REPOS}, files) == "drv-a"

    def test_a_tie_names_no_drive(self):
        files = [host_toml("drv-a", "drv-b", registered={"drv-a": self.REPOS[:2], "drv-b": self.REPOS[2:]})]
        assert carry.drive_of({"repos": self.REPOS}, files) is None

    def test_none_registering_one_names_no_drive(self):
        assert carry.drive_of({"repos": self.REPOS}, [host_toml("drv-a", registered={"drv-a": ["birch/tool"]})]) is None
        assert carry.drive_of({"repos": self.REPOS}, []) is None

    def test_a_file_that_does_not_read_names_nothing(self):
        files = [("/a/host.toml", None, "Expected '=' after a key"), host_toml("drv-a", registered={"drv-a": self.REPOS})]
        assert carry.drive_of({"cloud_id": "drv-x", "repos": self.REPOS}, files) == "drv-a"

    def test_addresses_are_matched_without_case(self):
        files = [host_toml("drv-a", registered={"drv-a": ["AfterThought/Crew"]})]
        assert carry.drive_of({"repos": ["afterthought/crew"]}, files) == "drv-a"


# A runner's branch as Boomdrive's runner wrote it on deneb (madswan/runner/deneb, read 2026-12-18): its runner.rec, and
# request 3 answered launched with its place's status landed.
BOOMDRIVE = "boomdrive revision a4541d48fcabdd08da3758704306c89fffe226d6, built by rustc 1.99.1"
LIVE = json.dumps(status("/p/change--a"), separators=(",", ":"))
DONE = json.dumps(status("/p/change--a", LANDED), separators=(",", ":"))


def branch(version=BOOMDRIVE, since="2026-11-03T13:56:04Z", places=None, answers=None):
    """The files of madswan/runner/deneb as Boomdrive's runner wrote them, byte for byte: runner.rec, and answers.rec and
    places.rec of the requests given, {n: (outcome, place, status text)}."""
    answers = answers if answers is not None else {3: ("launched", "/p/change--a", LIVE)}
    a = "".join(f"\nRequest: {n}\nOutcome: {o}\n" + (f"Place: {p}\n" if p else "") + "At: 2026-12-08T15:10:45Z\n"
                for n, (o, p, _) in answers.items())
    p = "".join(f"\nRequest: {n}\nPlace: {pl}\nAt: 2026-12-11T13:57:30Z\nStatus: {s}\n"
                for n, (_, pl, s) in (places if places is not None else answers).items() if s)
    return {
        "runner.rec": runner.RUNNER + f"\nHost: deneb\nVersion: {version}\nSince: {since}\n",
        "answers.rec": runner.ANSWERS + a,
        "places.rec": runner.PLACES + p + "\n" + runner.RUNS,
        "repositories.rec": None, "drive.rec": runner.DRIVE + "\nDrive: madswan\nTarget: local\n", "previews.rec": None,
    }


def report(old, carried=None, requests=None, units=("a",), bolts=("x",), repositories=(), target="local"):
    """carry.report on deneb for madswan, crew at 0.80.0, at AT."""
    requests = requests if requests is not None else [launch(3)]
    return carry.report(old, carried or {}, LABEL, "deneb", "crew 0.80.0", AT, list(repositories), target, requests,
                        set(units), set(bolts))


class TestReport:
    """carry.report: the files of <label>/runner/<host> a pass changed, under runner.py's descriptors byte for byte
    (Decisions 1 and 6; Boomdrive's write.rs at v0.64.1)."""

    def test_a_first_pass_on_a_host_with_no_branch_writes_runner_rec_and_drive_rec_alone(self):
        new = report(dict.fromkeys(runner.FILES), requests=[])
        assert new == {"runner.rec": runner.RUNNER + "\nHost: deneb\nVersion: crew 0.80.0\nSince: 2026-12-18T10:00:00Z\n",
                       "drive.rec": runner.DRIVE + "\nDrive: madswan\nTarget: local\n"}
        r = runner.host_read(LABEL, "deneb", "0" * 40, {f: plan.Plan(t) if t else None for f, t in new.items()}, {})
        assert r["why"] is None and r["answers"] == {} and r["places"] == {}

    def test_a_branch_with_no_drive_rec_takes_one_at_its_next_write(self):
        old = dict(branch(version="crew 0.80.0"), **{"drive.rec": None})
        assert report(old) == {"drive.rec": runner.DRIVE + "\nDrive: madswan\nTarget: local\n"}

    def test_crews_first_pass_after_the_runner_names_crew_and_a_new_since(self):
        new = report(branch())
        assert set(new) == {"runner.rec"}
        assert "Version: crew 0.80.0\nSince: 2026-12-18T10:00:00Z\n" in new["runner.rec"]

    def test_crews_own_since_is_kept(self):
        assert report(branch(version="crew 0.79.0", since="2026-12-17T09:00:00Z"))["runner.rec"].endswith(
            "Version: crew 0.80.0\nSince: 2026-12-17T09:00:00Z\n")
        assert report(branch(version="crew 0.80.0", since="2026-12-17T09:00:00Z")) is None

    def test_an_answer_is_added_and_nothing_else_changes(self):
        old = branch(version="crew 0.80.0")
        new = report(old, {"answers": {8: carry.answer_record(8, "launched", AT, "/p/change--b")}},
                     requests=[launch(3), launch(8, Name="b")])
        assert set(new) == {"answers.rec"}
        assert new["answers.rec"] == old["answers.rec"] + (
            "\nRequest: 8\nOutcome: launched\nPlace: /p/change--b\nAt: 2026-12-18T10:00:00Z\n")
        assert carry.what(old, new) == "answers 8"

    def test_a_status_changes(self):
        old = branch(version="crew 0.80.0")
        new = report(old, {"places": {3: carry.place_record(3, "/p/change--a", AT, DONE)}})
        assert set(new) == {"places.rec"}
        assert f"Request: 3\nPlace: /p/change--a\nAt: 2026-12-18T10:00:00Z\nStatus: {DONE}\n\n%rec: Run" in new["places.rec"]
        assert carry.places_changed(old, new) and carry.what(old, new) == "places 3"

    def test_a_tidied_place_keeps_its_last_status(self):
        """Flume no longer holds request 3's place, so the pass read no status of it: its record stands."""
        old = branch(version="crew 0.80.0", answers={3: ("launched", "/p/change--a", DONE)})
        assert report(old) is None

    def test_a_place_whose_work_has_left_the_plan_is_left_out_once_over(self):
        old = branch(version="crew 0.80.0", answers={3: ("launched", "/p/change--a", DONE)})
        new = report(old, units=())
        assert new["answers.rec"] == runner.ANSWERS and new["places.rec"] == runner.PLACES + "\n" + runner.RUNS

    def test_a_live_place_whose_work_has_left_the_plan_is_kept(self):
        assert report(branch(version="crew 0.80.0"), units=()) is None

    def test_a_launch_a_drop_named_before_it_launched_is_left_out_with_the_drop(self):
        old = branch(version="crew 0.80.0", answers={3: ("held", None, None), 4: ("refused", None, None)})
        new = report(old, requests=[launch(3), req(4, "drop", Of="3")], units=())
        assert new["answers.rec"] == runner.ANSWERS

    def test_the_repositories_and_a_cloud_drive_are_written_under_their_descriptors(self):
        new = report(branch(version="crew 0.80.0"), repositories=[("afterthought/crew", "/r/afterthought/crew")],
                     target="drv-a")
        assert new["repositories.rec"] == runner.REPOSITORIES + "\nRepository: afterthought/crew\nFolder: /r/afterthought/crew\n"
        assert new["drive.rec"] == runner.DRIVE + "\nDrive: madswan\nTarget: drv-a\n"

    def test_a_drive_rec_the_runner_wrote_is_kept_saying_local(self):
        old = dict(branch(version="crew 0.80.0"), **{"drive.rec": runner.DRIVE + "\nDrive: madswan\nTarget: drv-a\n"})
        assert report(old)["drive.rec"] == runner.DRIVE + "\nDrive: madswan\nTarget: local\n"

    def test_what_it_writes_reads_back_as_the_runners_did(self):
        old = branch(version="crew 0.80.0")
        new = dict(old, **report(old, {"answers": {8: carry.answer_record(8, "held", AT, words="waits on madswan/3")},
                                       "places": {3: carry.place_record(3, "/p/change--a", AT, DONE)}},
                                 requests=[launch(3), launch(8, After="3")]))
        r = runner.host_read(LABEL, "deneb", "0" * 40, {f: plan.Plan(t) if t else None for f, t in new.items()}, {})
        assert r["why"] is None
        assert r["answers"][8].get("Words") == "waits on madswan/3"
        assert r["places"][3]["status"] == json.loads(DONE)


def owed():
    """tests/py/flume-deliveries/owed.json: a place three of whose ends Flume owes boomdrive, two of them agentplot/planner
    too."""
    from facts import flume_fixture
    return json.loads(flume_fixture("flume-deliveries/owed").read_text())


def owing(status, frm, to):
    """status with every end owed to frm owed to to instead, as a place crew launched names crew."""
    for e in status["status"]["places"][0]["ends"]:
        for o in e["owed"]:
            o["recipient"] = to if o["recipient"] == frm else o["recipient"]
    return status


class TestConfirms:
    """carry.confirms: the ends a pass confirms of every place whose status the host's branch holds, less those a pass
    confirmed (Decision 6)."""

    DELIVERY = "change--the-flake-configures-each-tool-by-its-own-module/3f9a61c2/"

    def test_an_end_owed_to_the_runner_is_confirmed_as_boomdrive(self):
        keys = [self.DELIVERY + k for k in ("stage/construct/1/lost", "stage/construct/2/delivered", "stage/code/1/ended-short")]
        assert carry.confirms({3: owed()}) == [("boomdrive", keys)]

    def test_an_end_owed_to_crew_is_confirmed_as_crew_before_the_runners(self):
        s = owed()
        s["status"]["places"][0]["ends"][0]["owed"].append({"recipient": "crew", "expired": False, "known": True})
        got = carry.confirms({3: s})
        assert [name for name, _ in got] == ["crew", "boomdrive"]
        assert got[0][1] == [self.DELIVERY + "stage/construct/1/lost"]

    def test_an_end_confirmed_is_given_no_more(self):
        keys = [self.DELIVERY + k for k in ("stage/construct/1/lost", "stage/construct/2/delivered", "stage/code/1/ended-short")]
        assert carry.confirms({3: owed()}, {"boomdrive": set(keys)}) == []
        assert carry.confirms({3: owed()}, {"boomdrive": set(keys[:1]), "crew": set(keys)}) == [("boomdrive", keys[1:])]

    def test_an_over_place_is_confirmed_as_any_other(self):
        """A place Boomdrive's runner recorded landed, whose ends it never confirmed, and that no pass reads again."""
        s = owed()
        s["status"]["places"][0]["phase"] = LANDED
        assert carry.is_over(s, s["status"]["places"][0]["place"])
        assert carry.confirms({3: s})[0][0] == "boomdrive"

    def test_the_places_owing_are_those_with_an_end_not_confirmed(self):
        keys = carry.owed_ends({3: owed()})["boomdrive"]
        assert carry.owing({3: owed(), 4: status("/p/b")}) == {3: {"boomdrive": keys}}
        assert carry.owing({3: owed()}, {"boomdrive": set(keys)}) == {}

    def test_an_end_still_owed_is_confirmed_and_one_owed_no_more_is_settled(self):
        keys = carry.owed_ends({3: owed()})["boomdrive"]
        now_ = owed()
        now_["status"]["places"][0]["ends"][0]["owed"] = []
        confirm, settled = carry.settle({3: owed()}, {}, {3: now_}, set())
        assert confirm == [("boomdrive", keys[1:])] and settled == {"boomdrive": {keys[0]}}

    def test_an_end_whose_place_flume_holds_no_more_is_settled(self):
        keys = carry.owed_ends({3: owed()})["boomdrive"]
        assert carry.settle({3: owed()}, {}, {}, {3}) == ([], {"boomdrive": set(keys)})

    def test_an_end_whose_place_was_not_read_is_neither(self):
        assert carry.settle({3: owed()}, {}, {}, set()) == ([], {})
        assert carry.settle({3: owed()}, {}, {3: {}}, set()) == ([], {}), "a status crew can't read settles nothing"

    def test_the_confirms_go_in_the_fresh_feeds_order(self):
        old, now_ = owed(), owed()
        for i, e in enumerate(now_["status"]["places"][0]["ends"]):
            e["number"] = 10 - i
        confirm, _ = carry.settle({3: old}, {}, {3: now_}, set())
        assert confirm == [("boomdrive", list(reversed(carry.owed_ends({3: old})["boomdrive"])))]

    def test_what_a_pass_keeps_is_what_the_branch_still_owes(self):
        keys = [self.DELIVERY + k for k in ("stage/construct/1/lost", "stage/construct/2/delivered", "stage/code/1/ended-short")]
        confirmed = {"boomdrive": set(keys) | {"gone/1"}, "crew": {"gone/2"}}
        assert carry.still_confirmed({3: owed()}, confirmed) == {"boomdrive": keys}
        assert carry.still_confirmed({}, confirmed) == {}

    def test_the_kept_file_reads_back_and_a_bad_one_reads_as_none(self):
        assert carry.confirmed_of('{"boomdrive": ["k1", "k2"], "crew": ["k3"]}\n') == {"boomdrive": {"k1", "k2"}, "crew": {"k3"}}
        assert carry.confirmed_of(None) == {} and carry.confirmed_of("not json") == {} and carry.confirmed_of("[1]") == {}
        assert carry.confirmed_of('{"madswan/planner": ["k1"], "crew": "k3"}') == {}

    def test_nothing_owed_confirms_nothing(self):
        assert carry.confirms({3: owing(owed(), "boomdrive", "agentplot/ops")}) == []
        assert carry.confirms({3: status("/p/a")}) == []

    def test_in_the_feeds_order_where_flume_numbers_every_end(self):
        s4, s3 = owed(), owing(owed(), "agentplot/planner", "x")
        for i, e in enumerate(s4["status"]["places"][0]["ends"]):
            e["number"], e["delivery"] = 10 - i, f"d4/{i}"
        for i, e in enumerate(s3["status"]["places"][0]["ends"]):
            e["number"], e["delivery"] = 20 + i, f"d3/{i}"
        assert carry.confirms({3: s3, 4: s4}) == [
            ("boomdrive", ["d4/2", "d4/1", "d4/0", "d3/0", "d3/1", "d3/2"])]


def role(name="planner", host="deneb", **more):
    """madswan's role record of name as roles.rec holds it (asks.role_record), its run on host."""
    r = {"Role": name, "Address": f"madswan/{name}", "Run": f"madswan-{name}", "Host": host,
         "Repository": "afterthought/crew", "Kinds": "crew", "Kind": f"crew-{name}", "Name": "madswan",
         "Stream": "madswan", "Priority": "0", "Intent": f"madswan-{name}", "Model": "opus", "Effort": "high"}
    return dict(r, **more)


ASK = "%rec: Ask\n\nId: 1\nRole: planner\nAt: 2026-12-18T09:00:00Z\n"


def run_rec(phase="live", k=1, waiting=None):
    """The planner's Run record, its place at phase and marked as its kth run, waiting on its caller as waiting where
    given."""
    s = status("/p/crew-planner--madswan", phase, mark=f"crew:madswan/planner/{k}",
               **({"waiting_on": {"why": waiting}} if waiting else {}))
    return carry.run_record("madswan/planner", "/p/crew-planner--madswan", AT, json.dumps(s))


def role_runs(roles=None, asks_text=ASK, requests=(), places=None, runs=None, on_demand=("planner",), drive=None):
    return carry.role_runs(roles if roles is not None else [role()], asks_text, list(requests), places or {}, runs or {},
                           LABEL, "deneb", set(on_demand), KEPT, drive)


class TestRoleRuns:
    """carry.role_runs: a role a drive runs on demand is launched while it is wanted and no run stands, and its run
    declared done once its turn delivered (Decision 7; Boomdrive's roles.rs at v0.64.1)."""

    def test_a_wanted_role_with_no_run_is_launched_of_its_kind_in_its_stream(self):
        (got,) = role_runs()
        assert got["act"] == "launch" and got["address"] == "madswan/planner" and got["k"] == 1
        assert got["command"]["argv"] == [
            "flume", "--json", "launch", "--repository", "/r/afterthought/crew", "--kind", "crew/crew-planner",
            "--name", "madswan", "--stream", "madswan", "--priority", "0", "--intent", "madswan-planner",
            "--agent", "model=opus", "--mark", "crew:madswan/planner/1"]

    def test_a_role_whose_run_stands_is_not_launched_again(self):
        assert role_runs(runs={"madswan/planner": run_rec()}) == []
        unread = carry.run_record("madswan/planner", "/p/crew-planner--madswan", AT)
        assert role_runs(runs={"madswan/planner": unread}) == []

    def test_a_run_whose_turn_delivered_is_declared_done(self):
        assert role_runs(runs={"madswan/planner": run_rec(waiting="delivered")}) == [
            {"act": "done", "address": "madswan/planner", "place": "/p/crew-planner--madswan"}]

    def test_the_next_run_is_one_past_the_last(self):
        (got,) = role_runs(runs={"madswan/planner": run_rec(LANDED, k=4)})
        assert got["k"] == 5 and got["command"]["argv"][-1] == "crew:madswan/planner/5"

    def test_a_role_nothing_is_pending_for_is_left(self):
        assert role_runs(asks_text="") == []
        took = ASK + "\n%rec: Turn\n\nTurn: 1\nRole: planner\nRun: r1\nTook: ask/1\nEnded: 2026-12-18T09:30:00Z\n"
        assert role_runs(asks_text=took) == []

    def test_a_place_waiting_on_the_role_wants_it(self):
        waits = status("/p/change--a", waiting_on={"why": "answer", "since": 1765000000})
        places = {8: carry.place_record(8, "/p/change--a", AT, json.dumps(waits))}
        (got,) = role_runs(asks_text="", requests=[launch(8)], places=places)
        assert got["act"] == "launch"

    def test_a_role_that_stands_or_runs_on_another_host_is_left(self):
        assert role_runs(on_demand=()) == []
        assert role_runs(roles=[role(host="mac-studio")]) == []

    def test_a_role_whose_repository_is_not_kept_is_refused(self):
        (got,) = role_runs(roles=[role(Repository="birch/tool")])
        assert got["act"] == "refused" and "birch/tool" in got["why"]


def plan_of(units=("a",), bolts=("x",)):
    """madswan's plan holding each unit on bolt x."""
    return plan.Plan("%rec: Bolt\n%key: Bolt\n\n" + "".join(f"Bolt: {b}\nRepo: crew\n\n" for b in bolts)
                     + "%rec: Unit\n%key: Unit\n\n" + "".join(f"Unit: {u}\nRepo: crew\nBolt: x\n\n" for u in units))


def reading(files=None):
    """deneb's branch as host_read reads it, from its files' text; with none, no branch at all."""
    if files is None:
        return runner.host_read(LABEL, "deneb", None, {}, {})
    return runner.host_read(LABEL, "deneb", "0" * 40, {f: plan.Plan(t) if t else None for f, t in files.items()}, {})


IDLE = branch(version="crew 0.80.0", answers={3: ("launched", "/p/change--a", DONE)})


class TestCarryDue:
    """runner.carry_due: whether a drive holds work to carry (Decision 2; request-carry "The follower starts a pass while
    the drive holds work to carry")."""

    def test_an_idle_drive_is_not_due(self):
        assert not runner.carry_due([launch(3)], reading(IDLE), plan_of(), False)

    def test_an_unanswered_request_is_due(self):
        assert runner.carry_due([launch(3), launch(8, Name="b")], reading(IDLE), plan_of(), False)

    def test_a_request_whose_work_left_the_plan_is_not(self):
        assert not runner.carry_due([launch(3), launch(8, "unit/gone")], reading(IDLE), plan_of(), False)

    def test_a_launch_answered_held_is_due(self):
        held = branch(version="crew 0.80.0", answers={3: ("launched", "/p/change--a", DONE), 8: ("held", None, None)})
        assert runner.carry_due([launch(3), launch(8, After="3")], reading(held), plan_of(), False)

    def test_a_place_not_over_is_due(self):
        assert runner.carry_due([launch(3)], reading(branch(version="crew 0.80.0")), plan_of(), False)

    def test_a_standing_preview_is_due(self):
        p = req(4, "preview", "bolt/x", Host="deneb", Repo="afterthought/crew", Branch="bolt/x", Revision="abc1234")
        files = dict(IDLE, **{"previews.rec": runner.PREVIEWS + '\nRequest: 4\nOutcome: done\nText: {"name":"x"}\nAt: ' + AT + "\n"})
        assert runner.carry_due([launch(3), p], reading(files), plan_of(), False)
        done = req(5, "preview", "bolt/x", Host="deneb", Repo="afterthought/crew", Branch="bolt/x", Revision="abc1234",
                   Done="yes")
        answered = dict(files, **{"answers.rec": IDLE["answers.rec"] + "\nRequest: 5\nOutcome: done\nAt: " + AT + "\n"})
        assert not runner.carry_due([launch(3), p, done], reading(answered), plan_of(), False)

    def test_a_role_run_wanted_or_standing_is_due(self):
        assert runner.carry_due([launch(3)], reading(IDLE), plan_of(), False, wanted=True)
        stands = dict(IDLE, **{"places.rec": IDLE["places.rec"] + "\n" + carry.rec_text(run_rec())})
        assert runner.carry_due([launch(3)], reading(stands), plan_of(), False)

    def test_an_owed_raise_is_due(self):
        assert runner.carry_due([launch(3)], reading(IDLE), plan_of(), True)

    def test_an_end_not_confirmed_is_due(self):
        assert runner.carry_due([launch(3)], reading(IDLE), plan_of(), False, unconfirmed=True)

    def test_a_drive_whose_host_holds_no_branch_is_due_so_its_first_pass_makes_it(self):
        assert runner.carry_due([], reading(), plan_of(), False)

    def test_a_request_of_another_host_is_not_this_hosts(self):
        p = req(4, "preview", "bolt/x", Host="mac-studio", Repo="afterthought/crew", Branch="bolt/x", Revision="abc1234")
        assert not runner.carry_due([launch(3), p], reading(IDLE), plan_of(), False, host="deneb")


class Tools:
    """A pass's tools as fakes (plan.carry_pass): each command answered as scripted, by the first words of its argv
    after `flume --json` or `sluice`, {words: (exit, stdout, stderr)}, a command not scripted exiting 0 with `{}`; the
    branch's write made on the files given, landing its make's files; each raise answered as scripted; each call kept."""

    def __init__(self, files, script=None, raised=None):
        self.files_, self.script, self.raised = dict(files), dict(script or {}), raised
        self.calls, self.said, self.wrote, self.raises, self.kept, self.confirmed = [], [], [], 0, None, None

    def run(self, cmd, limit=None):
        a = cmd["argv"]
        self.calls.append(a)
        words = a[2:] if a[:2] == ["flume", "--json"] else a[1:]
        for n in range(len(words), 0, -1):
            if tuple(words[:n]) in self.script:
                got = self.script[tuple(words[:n])]
                return got(a) if callable(got) else got
        return 0, "{}", ""

    def files(self, tip):
        return dict(self.files_)

    def write(self, make):
        made = make(None)
        if not made:
            return None
        texts, message = made
        self.wrote.append(message)
        self.files_.update(texts)
        return "c" * 40

    def raise_(self):
        self.raises += 1
        return self.raised

    def keep(self, force, owed, confirmed):
        self.kept, self.confirmed = (set(force), owed), confirmed

    def say(self, line):
        self.said.append(line)

    def flume(self, *words):
        """Every Flume command run whose words after `flume --json` begin with words."""
        return [a for a in self.calls if a[:2] == ["flume", "--json"] and tuple(a[2 : 2 + len(words)]) == words]


def facts(requests, old=None, units=("a", "b"), force=(), owed=False, roles=(), asks_text="", on_demand=(), confirmed=None):
    """What carry_facts reads, for madswan on deneb: its plan's units on bolt x, requests.rec, the branch's files."""
    return {"label": LABEL, "host": "deneb", "repo": "afterthought/crew-state", "units": set(units), "bolts": {"x"},
            "requests": list(requests), "roles": list(roles), "asks": asks_text, "on_demand": set(on_demand),
            "old": old if old is not None else dict.fromkeys(runner.FILES), "kept": KEPT,
            "repositories": [("afterthought/crew", "/r/afterthought/crew")], "drive": None, "version": "crew 0.80.0",
            "force": set(force), "owed": owed, "confirmed": confirmed or {}}


def launched_at(place):
    return 0, json.dumps({"launched": {"place": {"place": place, "phase": "making"}}}), ""


def refused(reason):
    return 1, json.dumps({"refused": {"refusal": {"reason": reason}}}), ""


def read_back(tools):
    return reading({f: tools.files_.get(f) for f in runner.FILES})


class TestThePass:
    """plan.carry_pass: one pass of a drive's carry, its tools faked (Decisions 2, 4, 6 and 8; Task notes 2.1)."""

    def test_a_launch_is_looked_for_by_its_mark_launched_answered_and_its_place_read(self):
        t = Tools(dict.fromkeys(runner.FILES), {
            ("status", "change--a"): (1, json.dumps({"refused": {"refusal": {"reason": "no place change--a"}}}), ""),
            ("launch",): launched_at("/p/change--a"),
            ("status", "/p/change--a"): (0, json.dumps(status("/p/change--a")), ""),
        })
        assert plan.carry_pass(facts([launch(8)]), t, now=AT)
        assert [a[2:4] for a in t.calls] == [["status", "change--a"], ["launch", "--repository"], ["status", "/p/change--a"]]
        assert t.calls[0][-2:] == ["--repository", "/r/afterthought/crew"]
        assert t.calls[1][-2:] == ["--mark", "crew:madswan/8"] and "crew" in t.calls[1]
        r = read_back(t)
        assert r["answers"][8].get("Outcome") == "launched" and r["answers"][8].get("Place") == "/p/change--a"
        assert r["places"][8]["status"] == status("/p/change--a")
        assert r["repositories"] == {"afterthought/crew": "/r/afterthought/crew"}
        assert t.wrote == ["runner, answers 8, places 8, repositories afterthought/crew, drive madswan (crew)"]
        assert t.raises == 1 and t.kept == (set(), None)

    def test_a_launch_flume_already_holds_under_its_mark_is_not_launched_again(self):
        t = Tools(dict.fromkeys(runner.FILES), {
            ("status", "change--a"): (0, json.dumps(status("/p/change--a", mark="crew:madswan/8")), ""),
        })
        plan.carry_pass(facts([launch(8)]), t, now=AT)
        assert not t.flume("launch")
        assert read_back(t)["answers"][8].get("Place") == "/p/change--a"

    def test_a_refusal_is_answered_in_flumes_words(self):
        t = Tools(dict.fromkeys(runner.FILES), {("status", "change--a"): refused("no place"),
                                                ("launch",): refused("no stream madswan")})
        plan.carry_pass(facts([launch(8)]), t, now=AT)
        a = read_back(t)["answers"][8]
        assert (a.get("Outcome"), a.get("Words")) == ("refused", "no stream madswan")
        assert t.raises == 0

    def test_a_flume_that_could_not_run_answers_nothing_and_is_asked_again(self):
        t = Tools(dict.fromkeys(runner.FILES), {("status", "change--a"): refused("no place"),
                                                ("launch",): (2, "", "flume host answers on no socket")})
        plan.carry_pass(facts([launch(8)]), t, now=AT)
        assert 8 not in read_back(t)["answers"]
        assert any("flume exited 2: flume host answers on no socket" in s for s in t.said)
        assert runner.carry_due([launch(8)], read_back(t), plan_of(), False)

    def test_a_held_launch_is_carried_once_its_after_lands(self):
        old = branch(version="crew 0.80.0")
        rs = [launch(3), launch(8, Name="b", After="3")]
        t = Tools(old, {("status", "/p/change--a"): (0, json.dumps(status("/p/change--a")), "")})
        plan.carry_pass(facts(rs, old), t, now=AT)
        a = read_back(t)["answers"][8]
        assert (a.get("Outcome"), a.get("Words")) == ("held", "waits on madswan/3 (launched at /p/change--a, not landed)")
        assert not t.flume("launch")
        t2 = Tools(t.files_, {("status", "/p/change--a"): (0, DONE, ""), ("status", "change--b"): refused("none"),
                              ("launch",): launched_at("/p/change--b"),
                              ("status", "/p/change--b"): (0, json.dumps(status("/p/change--b")), "")})
        plan.carry_pass(facts(rs, t.files_), t2, now=AT)
        assert not t2.flume("launch") and read_back(t2)["answers"][8].get("Outcome") == "held"
        t3 = Tools(t2.files_, {("status", "change--b"): refused("none"), ("launch",): launched_at("/p/change--b"),
                               ("status", "/p/change--b"): (0, json.dumps(status("/p/change--b")), "")})
        plan.carry_pass(facts(rs, t2.files_), t3, now=AT)
        assert len(t3.flume("launch")) == 1 and read_back(t3)["answers"][8].get("Place") == "/p/change--b"
        assert not t3.flume("status", "/p/change--a"), "a place over is read no more"

    def test_an_act_on_a_launch_with_no_place_is_refused_naming_it(self):
        old = branch(version="crew 0.80.0", answers={3: ("launched", "/p/change--a", LIVE),
                                                     9: ("held", None, None)})
        rs = [launch(3), launch(9, Name="b", After="3"), req(14, "drop", Of="9")]
        t = Tools(old, {("status", "/p/change--a"): (0, LIVE, "")})
        plan.carry_pass(facts(rs, old), t, now=AT)
        a = read_back(t)["answers"][14]
        assert (a.get("Outcome"), a.get("Words")) == ("refused", "launch 9 has no place: it is held")
        assert not t.flume("drop") and not t.flume("launch")

    def test_an_act_runs_on_its_launchs_place_and_is_done(self):
        old = branch(version="crew 0.80.0")
        t = Tools(old, {("status", "/p/change--a"): (0, LIVE, "")})
        plan.carry_pass(facts([launch(3), req(12, "retry", Of="3", Stage="apply")], old), t, now=AT)
        assert t.flume("retry") == [["flume", "--json", "retry", "/p/change--a", "--stage", "apply"]]
        assert read_back(t)["answers"][12].get("Outcome") == "done"

    def test_a_drop_refused_as_not_quiet_is_asked_again_forced_at_the_next_pass(self):
        old = branch(version="crew 0.80.0")
        rs = [launch(3), req(14, "drop", Of="3")]
        t = Tools(old, {("status", "/p/change--a"): (0, LIVE, ""),
                        ("drop",): refused("the agent flume:1:change--a:apply:1 is not quiet; ask again forced to end it")})
        plan.carry_pass(facts(rs, old), t, now=AT)
        assert 14 not in read_back(t)["answers"] and t.kept == ({14}, None)
        t2 = Tools(t.files_, {("status", "/p/change--a"): (0, LIVE, "")})
        plan.carry_pass(facts(rs, t.files_, force=t.kept[0]), t2, now=AT)
        assert t2.flume("drop") == [["flume", "--json", "drop", "/p/change--a", "--force"]]
        assert read_back(t2)["answers"][14].get("Outcome") == "done" and t2.kept == (set(), None)

    def test_a_pass_that_changed_nothing_writes_nothing_and_raises_nothing(self):
        old = dict(branch(version="crew 0.80.0"),
                   **{"repositories.rec": runner.REPOSITORIES + "\nRepository: afterthought/crew\nFolder: /r/afterthought/crew\n"})
        t = Tools(old, {("status", "/p/change--a"): (0, LIVE, "")})
        assert plan.carry_pass(facts([launch(3)], old), t, now=AT) is None
        assert t.wrote == [] and t.raises == 0

    def test_a_raise_refused_is_owed_and_raised_again(self):
        old = branch(version="crew 0.80.0")
        t = Tools(old, {("status", "/p/change--a"): (0, DONE, "")}, raised="land/crew is not raised: no session")
        plan.carry_pass(facts([launch(3)], old), t, now=AT)
        assert t.raises == 1 and t.kept[1] == "land/crew is not raised: no session"
        t2 = Tools(t.files_, {})
        plan.carry_pass(facts([launch(3)], t.files_, owed=True), t2, now=AT)
        assert t2.raises == 1 and t2.kept == (set(), None)

    def test_the_ends_of_a_place_it_pushed_are_confirmed(self):
        old = branch(version="crew 0.80.0")
        s = owing(owed(), "boomdrive", "crew")
        s["status"]["places"][0]["place"] = "/p/change--a"
        t = Tools(old, {("status", "/p/change--a"): (0, json.dumps(s), "")})
        plan.carry_pass(facts([launch(3)], old), t, now=AT)
        (c,) = t.flume("confirm")
        assert c[:5] == ["flume", "--json", "confirm", "--recipient=crew", "--"] and len(c) == 8
        assert t.confirmed == {"crew": c[5:]}
        t2 = Tools(t.files_, {("status", "/p/change--a"): (0, json.dumps(s), "")})
        plan.carry_pass(facts([launch(3)], t.files_, confirmed=carry.confirmed_of(json.dumps(t.confirmed))), t2, now=AT)
        assert not t2.flume("confirm") and t2.confirmed == t.confirmed

    def test_a_confirm_flume_refuses_is_made_again_at_the_next_pass(self):
        old = branch(version="crew 0.80.0")
        s = owing(owed(), "boomdrive", "crew")
        s["status"]["places"][0]["place"] = "/p/change--a"
        t = Tools(old, {("status", "/p/change--a"): (0, json.dumps(s), ""), ("confirm",): refused("no store holds it")})
        plan.carry_pass(facts([launch(3)], old), t, now=AT)
        assert len(t.flume("confirm")) == 1 and t.confirmed == {}
        assert any("not confirmed, the next pass confirms them: no store holds it" in x for x in t.said)
        r = read_back(t)
        statuses = {n: x["status"] for n, x in r["places"].items()}
        assert carry.confirms(statuses, carry.confirmed_of(json.dumps(t.confirmed)))
        t2 = Tools(t.files_, {("status", "/p/change--a"): (0, json.dumps(s), "")})
        plan.carry_pass(facts([launch(3)], t.files_), t2, now=AT)
        assert t2.flume("confirm") == t.flume("confirm") and t2.wrote == [], "made again with nothing to write"
        assert t2.confirmed == {"crew": t.flume("confirm")[0][5:]}

    def test_an_end_the_runner_left_on_a_place_over_is_read_again_and_confirmed_where_still_owed(self):
        s = owed()
        s["status"]["places"][0].update(phase=LANDED, place="/p/change--a")
        old = branch(version="crew 0.80.0", answers={3: ("launched", "/p/change--a", json.dumps(s))})
        t = Tools(old, {("status", "/p/change--a"): (0, json.dumps(s), "")})
        plan.carry_pass(facts([launch(3)], old), t, now=AT)
        assert t.flume("status") == [["flume", "--json", "status", "/p/change--a"]]
        (c,) = t.flume("confirm")
        assert c[3] == "--recipient=boomdrive" and len(c) == 8 and t.confirmed == {"boomdrive": c[5:]}
        assert not any("places" in w for w in t.wrote), "a place over is read for its ends alone, its status not written"
        t2 = Tools(t.files_, {("status", "/p/change--a"): (0, json.dumps(s), "")})
        plan.carry_pass(facts([launch(3)], t.files_, confirmed=carry.confirmed_of(json.dumps(t.confirmed))), t2, now=AT)
        assert not t2.flume("status") and not t2.flume("confirm"), "an end confirmed is read no more"

    def test_an_end_whose_place_flume_holds_no_more_is_settled_with_no_confirm(self):
        """Flume refuses a confirm of a key it no longer holds, as with every place the runner left on deneb."""
        s = owed()
        s["status"]["places"][0].update(phase=LANDED, place="/p/change--a")
        old = branch(version="crew 0.80.0", answers={3: ("launched", "/p/change--a", json.dumps(s))})
        t = Tools(old, {("status", "/p/change--a"): refused("no place /p/change--a stands on this host")})
        plan.carry_pass(facts([launch(3)], old), t, now=AT)
        assert len(t.flume("status")) == 1 and not t.flume("confirm")
        assert t.confirmed == {"boomdrive": carry.owed_ends({3: s})["boomdrive"]}
        assert any("3 ends owed to boomdrive settled with no confirm" in x for x in t.said)
        statuses = {n: x["status"] for n, x in read_back(t)["places"].items()}
        assert not carry.confirms(statuses, carry.confirmed_of(json.dumps(t.confirmed))), "the drive is due no more"

    def test_an_end_flume_owes_no_more_is_settled_with_no_confirm(self):
        s = owed()
        s["status"]["places"][0].update(phase=LANDED, place="/p/change--a")
        old = branch(version="crew 0.80.0", answers={3: ("launched", "/p/change--a", json.dumps(s))})
        now_ = owing(json.loads(json.dumps(s)), "boomdrive", "agentplot/ops")
        t = Tools(old, {("status", "/p/change--a"): (0, json.dumps(now_), "")})
        plan.carry_pass(facts([launch(3)], old), t, now=AT)
        assert not t.flume("confirm") and t.confirmed == {"boomdrive": carry.owed_ends({3: s})["boomdrive"]}

    def test_no_end_is_confirmed_while_a_places_status_could_not_be_read(self):
        s = owed()
        s["status"]["places"][0].update(phase=LANDED, place="/p/change--a")
        old = branch(version="crew 0.80.0", answers={3: ("launched", "/p/change--a", json.dumps(s)),
                                                     4: ("launched", "/p/change--b", LIVE.replace("change--a", "change--b"))})
        a = (0, json.dumps(s), "")
        t = Tools(old, {("status", "/p/change--a"): a, ("status", "/p/change--b"): (2, "", "flume host answers on no socket")})
        plan.carry_pass(facts([launch(3), launch(4, Name="b")], old), t, now=AT)
        assert not t.flume("confirm") and t.confirmed == {}
        assert any("since the status of /p/change--b could not be read" in x for x in t.said)
        t2 = Tools(old, {("status", "/p/change--a"): a, ("status", "/p/change--b"): refused("no place /p/change--b")})
        plan.carry_pass(facts([launch(3), launch(4, Name="b")], old), t2, now=AT)
        assert len(t2.flume("confirm")) == 1, "a place Flume answers it holds not stops no confirm"

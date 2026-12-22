"""What crew assumes of recfix --check, each case naming what assumes it: plan.checked runs it on every file a write
commits, a signal's and a capture's markdown by its frontmatter as one record, so a value that breaks the record is
refused, named by its file and line, and nothing is pushed (plan.1, signals.4); a Move the moves file's enum does not
allow is refused (the route a unit add --signal writes); a hand edit that duplicates a key is refused by name
(read.1, crew bolts naming the commit); a started bolt is marked Path: flume, the one Path the plan takes, and a new
branch allows no Team or Agreed while an old branch's records still pass; requests.rec and a runner's branch files are refused for what their descriptors do not allow;
and a repository's rename (plan.op_kit_rename) is one commit whose plan, requests and run-record files pass, its entry
in that commit, while a plan it would leave naming a record's Repo twice is refused before any commit."""
import json
import pathlib
import re

import pytest

from crew import Refusal
import plan
import runner

SIG = "2026-10-12-chuck-mac-studio-abcd1234/01-tiles-split"


def test_a_signal_and_its_capture_pass_by_their_frontmatter():
    plan.checked({f"signals/{SIG}.md": plan.signal_md(SIG, "ask", "user", "tiles, seams", "Tiles split.", plan.quoted("Tiles split.", "14:00:00Z")),
                  "signals/2026-10-12-chuck-mac-studio-abcd1234/capture.md": "---\ncapture: x\nsource: operator\nsignals: 1\n---\n\n# x\n"})


def test_a_value_that_breaks_a_signals_frontmatter_is_refused_naming_the_file_and_its_line():
    text = plan.signal_md(SIG, "ask", "user", "tiles\nseams", "Tiles split at the seam.", plan.quoted("Tiles split.", "14:00:00Z"))
    with pytest.raises(Refusal, match=re.escape(f"signals/{SIG}.md fails recfix --check: 01-tiles-split.md: 6: error")):
        plan.checked({f"signals/{SIG}.md": text})


def test_a_route_the_moves_files_enum_does_not_allow_is_refused():
    route = "\n".join(plan.Rec("Move", [("Signal", SIG), ("Move", "route"), ("Target", "unit/u"), ("Date", "2026-10-12"), ("By", "d")]).lines())
    assert " drop route" in plan.MOVES
    plan.checked({"moves.rec": plan.MOVES + "\n" + route + "\n"})
    with pytest.raises(Refusal, match="^moves.rec fails recfix --check"):
        plan.checked({"moves.rec": plan.MOVES.replace(" drop route", " drop") + "\n" + route + "\n"})


def test_a_plan_with_a_duplicated_key_is_refused_by_name():
    text = "%rec: Unit\n%key: Unit\n\nUnit: a\nRepo: switchboard-kit\nIntent: once\n\nUnit: a\nRepo: switchboard-kit\nIntent: twice\n"
    with pytest.raises(Refusal, match="^plan.rec fails recfix --check: .*duplicated key"):
        plan.recfix(text, "plan.rec")


def test_the_plan_takes_a_chore_among_its_units_and_refuses_any_other_kind():
    """op_unit_add's chore and plan.checked: a Unit record marked Kind: chore sits among the units, between two of them,
    and passes the plan's schema; a Kind the schema's enum does not hold is refused (plan.1, plan.11)."""
    unit = lambda name, kind=None: f"Unit: {name}\nRepo: crew\nBolt: b\n" + (f"Kind: {kind}\n" if kind else "") + f"Intent: {name} is done.\n\n"
    bolt = "Bolt: b\nRepo: crew\nGoal: Upkeep.\n\n"
    text = plan.HEADER.replace("%rec: Unit", bolt + "%rec: Unit") + "\n" + unit("a") + unit("bump", "chore") + unit("c")
    plan.recfix(text, "plan.rec")
    assert [u.name() for u in plan.Plan(text).chores()] == ["bump"]
    with pytest.raises(Refusal, match="^plan.rec fails recfix --check"):
        plan.recfix(text.replace("Kind: chore", "Kind: spike"), "plan.rec")


MADSWAN = {"drives": {"madswan": {"label": "madswan", "machine": "deneb", "blueprints": ["afterthought/blueprints"], "roles": {},
                                      "runs": {"design": "standing", "planner": "on-demand", "reviewer": "standing", "ops": "on-demand",
                                               "operator": "standing"}}}}


def an_asks_write():
    """A write of the drive holding no asks.rec or roles.rec yet, as a branch before its first ask."""
    class W(plan.Write):
        def text(self, path):
            return self.files.get(path)
    return W(None, "madswan", None, plan.Plan(""))


def test_the_asks_turns_and_role_records_crew_writes_pass_recfix():
    """plan.ask_rec and plan.roles_lines, checked as land() checks every file a commit holds (plan.checked; plan.1,
    state.1): asks.rec with its two record sets, an ask with words over two lines and one keyed naming a card, a turn
    that took both and ended and one superseded, and roles.rec with the planner's and ops's records, written from the
    drive's `runs`, each naming the drive's label as its stream (Decision 2 of a-roles-way-of-running-says-what-it-means)."""
    w = an_asks_write()
    plan.ask_rec(w, MADSWAN, "madswan", "planner", "tell", "madswan-design", words="record 0053 is accepted\nand its rule amended")
    plan.ask_rec(w, MADSWAN, "madswan", "planner", "card", "crew", names="proposal/12", key="card/req_1/2026-10-31T10:04:00Z")
    plan.roles_lines(w, MADSWAN, "madswan")
    pl = plan.Plan(w.files["asks.rec"])
    for n, end in ((1, [("Superseded", "2")]), (2, [("Ended", "2026-10-31T10:20:00Z"), ("Said", "proposed the fix bolt")])):
        pl.insert(plan.Rec("Turn", [("Turn", str(n)), ("Role", "planner"), ("Run", "madswan-planner"), ("Place", "crew-planner--madswan"),
                                    ("Host", "deneb"), ("Took", "ask/1"), ("Took", "place/7@1793440000"), ("Began", "2026-10-31T10:10:00Z")] + end))
    plan.checked({"asks.rec": pl.text(), "roles.rec": w.files["roles.rec"]})
    assert [(r.get("Role"), r.get("Stream")) for r in plan.Plan(w.files["roles.rec"]).recs("Role")] == [("planner", "madswan"), ("ops", "madswan")]


@pytest.mark.parametrize("path, drop, field, value", [
    ("asks.rec", "Role", None, None), ("asks.rec", None, "What", "nudge"), ("asks.rec", None, "Id", "one"), ("asks.rec", "At", None, None),
    ("roles.rec", "Stream", None, None), ("roles.rec", None, "Effort", "fast"), ("roles.rec", None, "Role", "dispatcher")])
def test_an_ask_or_a_role_record_the_headers_do_not_allow_is_refused(path, drop, field, value):
    """role-runs, A malformed ask: an ask with no Role, of a kind the enum does not hold, numbered with no number or with
    no time, and a role record with no stream, an effort or a role crew has no kind for, each refused by recfix, so the
    write commits nothing (plan.1)."""
    w = an_asks_write()
    plan.ask_rec(w, MADSWAN, "madswan", "planner", "tell", "madswan-design", words="Go.")
    pl = plan.Plan(w.files[path])
    rec = pl.recs("Ask" if path == "asks.rec" else "Role")[0]
    if drop:
        rec.drop(drop)
    else:
        rec.set(field, value)
    with pytest.raises(Refusal, match=f"^{path} fails recfix --check"):
        plan.checked({path: pl.text()})


def test_a_started_bolt_is_marked_flume_and_no_other_path_passes():
    """crew bolt start marks its bolt Path: flume (Decision 14 of the-team-machinery-leaves): plan.checked takes it, and
    refuses a Path the Bolt set's enum does not hold (plan.1)."""
    bolt = "Bolt: x\nRepo: crew\nGoal: Start.\nPath: flume\n\n"
    text = plan.HEADER.replace("%rec: Unit", bolt + "%rec: Unit")
    plan.recfix(text, "plan.rec")
    assert [b.get("Path") for b in plan.Plan(text).bolts()] == ["flume"]
    with pytest.raises(Refusal, match="^plan.rec fails recfix --check"):
        plan.recfix(text.replace("Path: flume", "Path: other"), "plan.rec")


def test_a_new_branch_allows_no_team_or_agreement_and_an_old_branchs_records_still_pass():
    """bolt-plan (Decision 9 of the-team-machinery-leaves): a new state branch's descriptors (HEADER, PROPOSALS) allow
    no Bolt's Team and no Proposal's Agreed, so recfix --check refuses a record that carries one; a branch whose own
    descriptor allows Team keeps allowing it when crew brings it in step (plan.in_step, still_allowed), so a bolt still
    carrying Team passes, nothing stripped from it (plan.1, state.2)."""
    bolt = "Bolt: x\nRepo: crew\nGoal: Start.\nTeam: crw-4\nPath: flume\n\n"
    with pytest.raises(Refusal, match="^plan.rec fails recfix --check"):
        plan.recfix(plan.HEADER.replace("%rec: Unit", bolt + "%rec: Unit"), "plan.rec")
    proposal = "\nProposal: 1\nCase: Why.\nDo: bolt start x\nAgreed: crw-4-conductor\nState: open\nOpened: 2026-10-31\nBy: madswan-planner\n"
    with pytest.raises(Refusal, match="^proposals.rec fails recfix --check"):
        plan.recfix(plan.PROPOSALS + proposal, "proposals.rec")
    old = plan.Plan(plan.HEADER.replace("%allowed: Bolt Repo Goal Source Path", "%allowed: Bolt Repo Goal Team Source Path")
                    .replace("%rec: Unit", bolt + "%rec: Unit"))
    assert not plan.in_step(old) or "Team" in old.text()
    plan.recfix(old.text(), "plan.rec")
    assert [b.get("Team") for b in old.bolts()] == ["crw-4"]


def launch_rec(n, work="unit/a", after=(), **more):
    """A kit's launch request as plan.request writes it (runner.request_fields), naming its repository and no host or
    stream, its brief over two lines."""
    given = dict(Repo="afterthought/crew", Kind="change", Name=work.split("/")[-1], Base="bolt/b",
                 Priority=2, Intent="madswan/b", Recipient="madswan/planner", After=list(after), Brief="Build a.\nSource: a.md", **more)
    return plan.Rec("Request", runner.request_fields(n, "launch", work, given, "2026-10-31T12:00:00Z", "madswan-dispatch-deneb"))


def requests_text(*recs):
    return runner.REQUESTS + "".join("\n" + "\n".join(r.lines()) + "\n" for r in recs)


def test_requests_of_every_act_a_preview_and_its_done_among_them_pass_and_the_descriptor_refuses_what_it_does_not_allow():
    """plan.request appends each act's request to requests.rec, and land checks the file by recfix with the plan write
    (runner.REQUESTS; Decision 4 of teams-cross-to-flume-as-their-bolts-land, plan.1): a launch with its brief over two
    lines and its After, a retry with a stage and words, a retry of the submission, a drop, a priority, a role's chore
    launch on main at priority 0 (runner.role_launch; Decision 10 of roles-run-as-flume-kinds), and a preview and its
    done as runner.preview_fields gives them (Decision 1 of a-cards-preview-is-asked-of-the-runner) pass; an act, a
    kind or a hold the enums do not hold, a done that is no flag, a number that is no number and a date that is none are
    refused."""
    other = lambda n, act, **g: plan.Rec("Request", runner.request_fields(n, act, "unit/a", g, "2026-10-31T12:00:00Z", "madswan-planner"))
    (_, work, given), _ = runner.role_launch([], {"afterthought/crew"}, "madswan", "design", "deneb", "madswan", "afterthought/crew",
                                             "record-0053", "Write docs/adr/0053.md whole:\n# 53. Roles run as kinds")
    role_land = plan.Rec("Request", runner.request_fields(7, "launch", work, given, "2026-10-31T12:00:00Z", "madswan-design"))
    preview = lambda n, done: plan.Rec("Request", runner.request_fields(
        n, "preview", "bolt/y", runner.preview_fields("deneb", "afterthought/crew", "bolt/y", "abc1234" + "0" * 33, done),
        "2026-10-31T12:00:00Z", "madswan-ops"))
    text = requests_text(launch_rec(1, "unit/a"), launch_rec(2, "unit/b", after=[1]), other(3, "retry", Of=1, Stage="construct", Words="Read it again."),
                         other(4, "retry", Of=1, Submission=True), other(5, "drop", Of=2), other(6, "priority", Of=1, Priority=5), role_land,
                         preview(8, False), preview(9, True))
    plan.checked({"requests.rec": text})
    assert [r.get("Act") for r in plan.Plan(text).recs("Request")] == [
        "launch", "launch", "retry", "retry", "drop", "priority", "launch", "preview", "preview"]
    assert [(r.get("Work"), r.get("Kind"), r.get("Base"), r.get("Priority")) for r in plan.Plan(text).recs("Request")][6] == (
        "role/design/record-0053", "chore", "main", "0")
    assert [(r.get("Host"), r.get("Branch"), r.get("Done")) for r in plan.Plan(text).recs("Request")][7:] == [
        ("deneb", "bolt/y", None), ("deneb", "bolt/y", "yes")]
    assert plan.Plan(text).recs("Request")[0].get("Brief") == "Build a.\nSource: a.md"
    for right, wrong in (("Act: priority", "Act: reorder"), ("Kind: change", "Kind: spike"), ("Submission: yes", "Submission: maybe"),
                         ("Request: 6", "Request: six"), ("Date: 2026-10-31T12:00:00Z", "Date: soon"), ("Of: 2", "Of: 2\nTeam: crw-4"),
                         ("Done: yes", "Done: maybe")):
        with pytest.raises(Refusal, match="^requests.rec fails recfix --check"):
            plan.checked({"requests.rec": text.replace(right + "\n", wrong + "\n", 1)})


def test_a_bolts_base_place_launch_and_its_land_pass_and_a_kind_the_regexp_does_not_hold_is_refused():
    """requests.rec holding a launch of Kind crew/bolt and a land of it passes recfix --check under crew's descriptor,
    whose Kind is a regexp since recutils' enum takes no slash, and whose Act takes land (runner.REQUESTS;
    crew-lands-each-bolt-through-flumes-base-place, Decision 3; bolt-teams "The requests file holds a bolt's launch and
    its land"); a kind the regexp does not hold, a kind's source with no version or a capital among them, and an act no
    enum holds are refused."""
    bolt = plan.Rec("Request", runner.request_fields(1, "launch", "bolt/b", dict(
        Repo="afterthought/crew", Kind="crew/bolt", Name="b", Base="main", Priority=2, Intent="madswan/b", Recipient="madswan/ops"),
        "2026-11-08T12:00:00Z", "madswan-ops"))
    land = plan.Rec("Request", runner.request_fields(3, "land", "bolt/b", dict(Of=1), "2026-11-08T13:00:00Z", "madswan-ops"))
    text = requests_text(bolt, launch_rec(2, "unit/a"), land)
    plan.checked({"requests.rec": text})
    assert [(r.get("Act"), r.get("Kind")) for r in plan.Plan(text).recs("Request")] == [
        ("launch", "crew/bolt"), ("launch", "change"), ("land", None)]
    for right, wrong in (("Kind: crew/bolt", "Kind: flume/bolt"), ("Kind: change", "Kind: boomdrive-alpha/change"),
                         ("Kind: change", "Kind: Boomdrive-alpha/change@1"), ("Act: land", "Act: merge")):
        with pytest.raises(Refusal, match="^requests.rec fails recfix --check"):
            plan.checked({"requests.rec": text.replace(right + "\n", wrong + "\n", 1)})


def test_a_launch_of_a_kinds_identity_passes_and_an_older_descriptor_brought_in_step_takes_it():
    """A unit's launch names its drive's unit_kind, which may be a kind's identity <source>/<name>@<version>
    (runner.REQUESTS; design Decision 3 of crew-launches-each-unit-as-the-kind-its-drive-entry-names; drive-state "A
    launch's kind is one of crew's or a kind's identity"): recfix takes it under crew's descriptor, and on a branch whose
    descriptor's Kind takes crew's four names alone once plan.in_step brings it in step, as plan.requests_of does."""
    launch = launch_rec(1, "unit/a")
    launch.set("Kind", "boomdrive-alpha/change@1")
    plan.checked({"requests.rec": requests_text(launch)})
    before = runner.REQUESTS.replace("|[a-z0-9][a-z0-9-]*/[a-z0-9][a-z0-9-]*@[0-9]+)$#", ")$#")
    assert "%type: Kind regexp #^(change|chore|fix|crew/bolt)$#" in before
    old = plan.Plan(before)
    with pytest.raises(Refusal, match="^requests.rec fails recfix --check"):
        plan.checked({"requests.rec": old.text() + "\n" + "\n".join(launch.lines()) + "\n"})
    assert plan.in_step(old, runner.REQUESTS)
    old.insert(launch)
    plan.checked({"requests.rec": old.text()})
    assert [r.get("Kind") for r in old.recs("Request")] == ["boomdrive-alpha/change@1"]


def test_a_confirm_with_two_deliveries_passes_recfix_and_an_act_the_descriptor_lacks_is_refused():
    """A run's end appends a confirm of a launch's ends for its role's address, one Delivery for each key (runner.REQUESTS;
    design Decision 4 of crews-role-runs-confirm-what-they-collect; drive-state "A confirm in a turn's end"): recfix
    takes the act and Delivery held twice under crew's descriptor, and refuses an act its enum does not hold."""
    keys = ["change--a/3f9a61c2/stage/construct/1/delivered", "change--a/3f9a61c2/stage/code/1/delivered"]
    confirm = plan.Rec("Request", runner.request_fields(2, "confirm", "unit/a", dict(Of=1, Recipient="madswan/planner", Delivery=keys),
                                                        "2026-11-08T12:00:00Z", "madswan-planner"))
    text = requests_text(launch_rec(1, "unit/a"), confirm)
    plan.checked({"requests.rec": text})
    (_, got) = plan.Plan(text).recs("Request")
    assert (got.get("Act"), got.get("Of"), got.get("Recipient"), got.all("Delivery")) == ("confirm", "1", "madswan/planner", keys)
    with pytest.raises(Refusal, match="^requests.rec fails recfix --check"):
        plan.checked({"requests.rec": text.replace("Act: confirm\n", "Act: acknowledge\n", 1)})

def test_a_hold_with_words_and_a_bound_passes_recfix_and_a_bound_of_no_number_is_refused():
    """The rail's read appends a hold of a bolt's base place's launch with its words and a bound in whole seconds
    (runner.REQUESTS; design Decision 1 of a-bolt-waiting-on-the-user-waits-under-words; drive-state "A hold is a
    request"): recfix takes it under crew's descriptor, on a new branch and on one whose requests.rec was written under
    the descriptor before holds and brought in step (plan.in_step, as plan.requests_of does), and refuses a Bound that is
    no number, which Bound's int type holds."""
    bolt = plan.Rec("Request", runner.request_fields(1, "launch", "bolt/x", dict(
        Repo="afterthought/crew", Kind="crew/bolt", Name="x", Base="main", Priority=2, Intent="madswan/x", Recipient="madswan/ops"),
        "2026-11-08T12:00:00Z", "madswan-ops"))
    words = "the user, by their send of its row on crew's landings card, land/crew: it is marked to stay"
    hold = plan.Rec("Request", runner.request_fields(2, "hold", "bolt/x", dict(Of=1, Words=words, Bound=604800),
                                                     "2026-11-16T12:00:00Z", "madswan-ops"))
    assert runner.request_refusal(plan.Plan(requests_text(bolt)).recs("Request"), hold) is None
    text = requests_text(bolt, hold)
    plan.checked({"requests.rec": text})
    (_, got) = plan.Plan(text).recs("Request")
    assert (got.get("Act"), got.get("Of"), got.get("Words"), got.get("Bound"), got.get("Host")) == ("hold", "1", words, "604800", None)
    with pytest.raises(Refusal, match="^requests.rec fails recfix --check"):
        plan.checked({"requests.rec": text.replace("Bound: 604800\n", "Bound: 8h\n", 1)})
    before = (runner.REQUESTS.replace(" confirm hold\n", " confirm\n").replace("%type: Bound int\n", "")
              .replace(" Delivery Bound ", " Delivery "))
    assert before != runner.REQUESTS and not any(l.startswith("%") and "Bound" in l and not l.startswith("%doc") for l in before.splitlines())
    old = plan.Plan(before + "\n" + "\n".join(bolt.lines()) + "\n")
    with pytest.raises(Refusal, match="^requests.rec fails recfix --check"):
        plan.checked({"requests.rec": old.text() + "\n" + "\n".join(hold.lines()) + "\n"})
    assert plan.in_step(old, runner.REQUESTS)
    old.insert(hold)
    plan.checked({"requests.rec": old.text()})
    assert [(r.get("Act"), r.get("Bound")) for r in old.recs("Request")] == [("launch", None), ("hold", "604800")]


def test_a_runners_previews_file_passes_by_its_descriptor_and_an_outcome_it_does_not_allow_is_refused():
    """previews.rec as Boomdrive's runner writes it on <label>/runner/<host> (runner.PREVIEWS, held byte for byte;
    Decision 3 of a-cards-preview-is-asked-of-the-runner): a Preview of each outcome, sluice's answer (Text) and listing
    (Status) each JSON on one line, pass recfix --check; an Outcome the enum does not hold is refused."""
    up = json.dumps({"name": "crew-y", "branch": "bolt/y", "revision": "abc1234", "state": "up", "made": "2026-11-08T12:02:00Z",
                     "addresses": {"web": "http://deneb:4310"}})
    text = (runner.PREVIEWS
            + "\nRequest: 8\nOutcome: held\nWords: sluice is at its bound of previews\nAt: 2026-11-08T12:01:00Z\n"
            + f"\nRequest: 9\nOutcome: done\nText: {up}\nStatus: {up}\nListed: yes\nAt: 2026-11-08T12:02:00Z\n"
            + "\nRequest: 10\nOutcome: refused\nWords: no [preview] in .config/sluice.toml at abc1234\nAt: 2026-11-08T12:03:00Z\n"
            + f"\nRequest: 11\nOutcome: done\nText: {up}\nListed: no\nAt: 2026-11-08T12:04:00Z\n")
    plan.checked({"previews.rec": text})
    r = runner.host_read("madswan", "deneb", "5e1f0c2a" + "0" * 32, {
        "runner.rec": plan.Plan(runner.RUNNER + "\nHost: deneb\nVersion: 0.6.0\nSince: 2026-11-08T11:00:00Z\n"),
        "previews.rec": plan.Plan(text)}, {})
    assert (r["why"], sorted(r["previews"]), r["previews"][9]["status"]["state"]) == (None, [8, 9, 10, 11], "up")
    with pytest.raises(Refusal, match="^previews.rec fails recfix --check"):
        plan.checked({"previews.rec": text.replace("Outcome: held", "Outcome: up")})


def test_a_runners_branch_files_pass_by_their_descriptors_and_an_outcome_they_do_not_allow_is_refused():
    """What a runner writes on <label>/runner/<host>, as crew reads it (runner.RUNNER, ANSWERS, PLACES, RUNS; plan.runners
    checks each by recfix before host_read reads it): the runner's record, an answer per request, a place whose Status
    is Flume's answer on one line and, after the places, a role's run keyed by its address, one holding only the
    runner's words, pass; an Outcome the enum does not hold is refused."""
    status = json.dumps({"status": {"places": [{"place": "/kit/places/change--a", "phase": "live"}], "host": {}}})
    files = {"runner.rec": runner.RUNNER + "\nHost: deneb\nVersion: 0.1.0\nSince: 2026-10-31T11:00:00Z\n",
             "answers.rec": runner.ANSWERS + "\nRequest: 1\nOutcome: launched\nPlace: /kit/places/change--a\nAt: 2026-10-31T12:01:00Z\n"
                            "\nRequest: 2\nOutcome: held\nAt: 2026-10-31T12:01:00Z\n",
             "places.rec": runner.PLACES + f"\nRequest: 1\nPlace: /kit/places/change--a\nAt: 2026-10-31T12:02:00Z\nStatus: {status}\n"
                           "\n" + runner.RUNS + "\nAddress: madswan/design\nAt: 2026-10-31T12:03:00Z\nWords: no stream madswan\n"
                           f"\nAddress: madswan/planner\nPlace: /flume/places/crew-planner--madswan\nAt: 2026-10-31T12:03:00Z\nStatus: {status}\n"}
    plan.checked(files)
    assert json.loads(plan.Plan(files["places.rec"]).recs("Place")[0].get("Status")) == json.loads(status)
    assert [r.get("Address") for r in plan.Plan(files["places.rec"]).recs("Run")] == ["madswan/design", "madswan/planner"]
    with pytest.raises(Refusal, match="^answers.rec fails recfix --check"):
        plan.checked({"answers.rec": files["answers.rec"].replace("Outcome: held", "Outcome: queued")})


CLOUD = "32eaa027-ca86-8bc8-aaa8-f77481c0a7c1"
RUNNER_REC = runner.RUNNER + "\nHost: deneb\nVersion: 0.50.3\nSince: 2026-12-07T11:00:00Z\n"


def on_deneb(state):
    """madswan's fleet with its main level on deneb, the machine whose runner a start reads."""
    return dict(state.fleet, drives={state.LABEL: dict(state.fleet["drives"][state.LABEL], machine="deneb")})


def test_start_drive_gives_the_target_of_a_drive_rec_in_boomdrives_descriptor(state):
    """drive.rec as Boomdrive's runner writes it on <label>/runner/<host> at boomdrive f51f266a (runner.DRIVE, held byte
    for byte) passes recfix --check, and plan.start_drive gives its Target from the tip of the machine's runner branch
    (crews-main-level-agents-read-boom-from-their-drive, Decision 2); one with no Target is refused by recfix, naming
    drive.rec, and no start reads it as local (read.1)."""
    drive = runner.DRIVE + f"\nDrive: {state.LABEL}\nTarget: {CLOUD}\n"
    plan.checked({"drive.rec": drive, "runner.rec": RUNNER_REC})
    state.push(f"{state.LABEL}/runner/deneb", {"runner.rec": RUNNER_REC, "drive.rec": drive}, "runner: drive")
    assert plan.start_drive(on_deneb(state), state.LABEL) == CLOUD
    plan.READ = plan.Reading()
    state.push(f"{state.LABEL}/runner/deneb", {"runner.rec": RUNNER_REC, "drive.rec": runner.DRIVE + f"\nDrive: {state.LABEL}\n"})
    with pytest.raises(Refusal, match=rf"^no main-level role of madswan starts here, since crew can't tell which drive its runner "
                                      rf"reports: deneb's runner can't be read: madswan/runner/deneb at [0-9a-f]{{7}}: drive.rec fails recfix --check"):
        plan.start_drive(on_deneb(state), state.LABEL)


def test_start_drive_refuses_a_runner_rec_with_two_runner_records_naming_the_branch(state):
    """main-level "A runner.rec that can't be read": two Runner records, each passing recfix, refuse the start, naming
    the runner's branch at its tip and what is wrong with runner.rec."""
    tip = state.push(f"{state.LABEL}/runner/deneb", {"runner.rec": RUNNER_REC + "\nHost: alpha\nVersion: 0.50.3\nSince: 2026-12-07T11:00:00Z\n",
                                                     "drive.rec": runner.DRIVE + f"\nDrive: {state.LABEL}\nTarget: local\n"})
    with pytest.raises(Refusal) as e:
        plan.start_drive(on_deneb(state), state.LABEL)
    assert str(e.value).endswith(f"deneb's runner can't be read: madswan/runner/deneb at {tip[:7]}: runner.rec holds 2 Runner records, and names one")


def test_start_drive_reads_the_tip_the_starts_fetch_brought_and_no_other_hosts_runner(state):
    """A start fetches the drive's branch once, its runners' branches with it, and start_drive reads what that fetch
    brought, fetching nothing of its own (plan.12): a runner branch made after it is not read. Another host's runner
    is never read for the machine's: with no deneb branch, the start's drive is local whatever mac-studio's reports."""
    state.push(f"{state.LABEL}/runner/mac-studio", {"runner.rec": RUNNER_REC.replace("deneb", "mac-studio"),
                                                    "drive.rec": runner.DRIVE + f"\nDrive: {state.LABEL}\nTarget: {CLOUD}\n"})
    plan.tip_of(state.REPO, f"{state.LABEL}/main")
    state.push(f"{state.LABEL}/runner/deneb", {"runner.rec": RUNNER_REC, "drive.rec": runner.DRIVE + f"\nDrive: {state.LABEL}\nTarget: {CLOUD}\n"})
    assert plan.start_drive(on_deneb(state), state.LABEL) == "local"
    plan.READ = plan.Reading()
    assert plan.start_drive(on_deneb(state), state.LABEL) == CLOUD


def launch_of_a(w, **more):
    """A change function's request: a launch of unit a on bolt b in its repository, as a start appends it."""
    return plan.request(w, "launch", "unit/a", **dict(dict(Repo="afterthought/crew", Kind="change", Name="a", Base="bolt/b",
                        Priority=1, Intent="madswan/b", Recipient="madswan/planner", Brief="Build a."), **more))


def test_a_request_is_written_in_the_commit_of_the_plan_write_that_occasions_it_and_a_refused_one_pushes_nothing(state, monkeypatch):
    """plan.write commits requests.rec with the plan, one commit and one Crew-Entry (state.1, plan.2); a request crew's
    rules refuse, one recfix refuses and a write that changes a request the branch holds each refuse the whole write,
    and the branch is as it was (Decision 4 of teams-cross-to-flume-as-their-bolts-land). Every write names its act
    (plan.2): the start's entry is the one its commit names, carried in that commit's day file of its host, naming no
    commit (an-act-carries-its-entry-in-its-own-commit), which passes a real recfix --check."""
    import datetime
    import crew
    import record
    monkeypatch.setenv("CREW_AGENT", "madswan-dispatch-deneb")
    ref = f"{state.LABEL}/main"
    before = state.git("rev-parse", ref)

    def start(w):
        w.plan.insert(plan.Rec("Bolt", [("Bolt", "b"), ("Repo", "afterthought/crew"), ("Goal", "Start."), ("Path", "flume")]))
        act, work, given = runner.bolt_launch(w.plan, "b", state.LABEL, runner.FIRST)
        assert plan.request(w, act, work, **given) == 1
        assert launch_of_a(w) == 2
        return []
    sha = plan.write(state.fleet, state.LABEL, start, "plan(b): start the bolt", act="bolt.start", on=["bolt/b"])
    assert state.git("rev-parse", ref) == sha and state.git("rev-list", "--count", f"{before}..{sha}") == "1"
    day = f"runs/{crew.this_host()}/{datetime.datetime.now(datetime.timezone.utc).date().isoformat()}.rec"
    assert state.git("diff-tree", "--no-commit-id", "--name-only", "-r", sha).split() == ["plan.rec", "requests.rec", day]
    eid, = state.git("log", "-1", "--format=%(trailers:key=Crew-Entry,valueonly)", sha).split()
    runs = state.git("show", f"{sha}:{day}") + "\n"
    assert [(e["Act"], e["Commit"], e["Id"]) for e in record.parse(runs)] == [("bolt.start", [], eid)]
    plan.recfix(runs, day)
    held = state.git("show", f"{sha}:requests.rec")
    assert held.startswith(runner.REQUESTS.split("\n")[0]) and "Request: 1\nAct: launch\nWork: bolt/b\n" in held
    assert "Request: 2\nAct: launch\nWork: unit/a\n" in held

    for change, said in ((lambda w: launch_of_a(w, Stream="madswan"), "names a Host or a Stream"),
                         (lambda w: launch_of_a(w, Priority="high"), "^requests.rec fails recfix --check"),
                         (lambda w: w.replace("requests.rec", w.text("requests.rec").replace("Name: a", "Name: c")), "request 2 would be changed")):
        with pytest.raises(Refusal, match=said):
            plan.write(state.fleet, state.LABEL, lambda w: change(w) and [], "plan: ask again", act="bolt.start")
        assert state.git("rev-parse", ref) == sha


def madswan_plan():
    """madswan's plan.rec once tailrace's work is finished, under crew's descriptors (plan.HEADER): no bolt or unit in
    tailrace, and crew's bolt with a unit whose Source names a decision record of tailrace's."""
    return plan.HEADER.replace("%rec: Unit", "Bolt: crew-bolt\nRepo: crew\nGoal: crew reads timber.\n\n%rec: Unit") + (
        "\nUnit: crew-unit\nRepo: crew\nBolt: crew-bolt\nIntent: crew-unit is built.\n"
        "Source: agentplot/tailrace:docs/adr/0017, the cache\n")


# Request 1, a fix of tailrace's main, as crew writes it (runner.request_refusal: its submission held).
REQUESTS = runner.REQUESTS + "\n" + "\n".join(plan.Rec("Request", runner.request_fields(1, "launch", "fix/main/tailrace/cargo-lock", dict(
    Repo="tailrace", Kind="fix", Name="cargo-lock", Base="main", Priority=1, Intent="madswan/cargo-lock", Recipient="madswan/ops",
    Hold="submission", Brief="Fix cargo-lock."), "2026-11-04T23:00:00Z", "chuck@deneb")).lines()) + "\n"
# A landing of tailrace's, in a file of madswan's run record on the branch.
RUNS = "runs/deneb/2026-11-05.rec"
LANDED = ("Id: 20261105T100000Z-deneb-1-1\nAt: 2026-11-05T10:00:00Z\nHost: deneb\nBy: chuck\nAct: bolt.land\nOn: bolt/trc-1\n"
          "Repo: tailrace\nHead: " + "a" * 40 + "\n")


def landed_runner():
    """deneb's runner of madswan, its branch as the runner writes it: request 1 answered launched and its place carried,
    landed on main (tests/py/flume-0.3.6/landed.json), and no repositories.rec, a runner that reports none."""
    status = json.loads((pathlib.Path(__file__).parents[1] / "py" / "flume-0.3.6" / "landed.json").read_text())
    where = status["status"]["places"][0]["place"].split("@")[0]
    return {"runner.rec": runner.RUNNER + "\nHost: deneb\nVersion: 0.1.0\nSince: 2026-11-04T22:00:00Z\n",
            "answers.rec": runner.ANSWERS + f"\nRequest: 1\nOutcome: launched\nPlace: {where}\nAt: 2026-11-04T23:01:00Z\n",
            "places.rec": runner.PLACES + f"\nRequest: 1\nPlace: {where}\nAt: 2026-11-05T00:23:12Z\nStatus: {json.dumps(status)}\n"}


def pushed(state, branch, files, message):
    """A commit of exactly these files, {path: text}, paths under folders among them, as the branch, through a scratch
    index in the bare repository, since State.push writes a tree of top-level files alone; its sha."""
    import os
    import subprocess
    index = state.bare / "rename-index"
    env = dict(os.environ, GIT_INDEX_FILE=str(index))
    run = lambda *args, text=None: subprocess.run(["git", "-C", str(state.bare), *args], input=text, env=env, capture_output=True,
                                                  text=True, check=True).stdout.strip()
    run("read-tree", "--empty")
    for path, text in sorted(files.items()):
        run("update-index", "--add", "--cacheinfo", f"100644,{run('hash-object', '-w', '--stdin', text=text)},{path}")
    parent = state.git("for-each-ref", "--format=%(objectname)", f"refs/heads/{branch}")
    sha = state.git("commit-tree", run("write-tree"), *(["-p", parent] if parent else []), "-m", message)
    state.git("update-ref", f"refs/heads/{branch}", sha)
    index.unlink()
    return sha


def renamed_fleet(state):
    """madswan's fleet with its main level on deneb, whose folder keeps agentplot/timber and no tailrace, as the teams
    file gives it (record 0064)."""
    return dict(state.fleet, drives={state.LABEL: dict(state.fleet["drives"][state.LABEL], machine="deneb", folder="/d",
                                                       repos=["agentplot/timber", "agentplot/boomdrive-cloud"])},
                hosts={"deneb": {"ssh": "deneb", "kind": "darwin"}})


def a_rename(state, monkeypatch):
    """crew kit rename tailrace timber, run by the user on deneb over madswan's branch once tailrace's work is finished:
    the fleet crew reads, the entry's push to the branch (record.reach) among it, and the command's arguments."""
    import argparse
    import crew
    import record
    fleet = renamed_fleet(state)
    monkeypatch.setenv("CREW_AGENT", "")
    monkeypatch.setenv("CREW_SESSION", "")
    monkeypatch.setattr(crew, "load", lambda: fleet)
    monkeypatch.setattr(crew, "this_host", lambda: "deneb")
    monkeypatch.setattr(record, "_session", ...)
    state.push(f"{state.LABEL}/runner/deneb", landed_runner(), "runner: request 1 landed")
    pushed(state, f"{state.LABEL}/main", {"plan.rec": madswan_plan(), "requests.rec": REQUESTS, RUNS: record.DESCRIPTOR + LANDED},
           "plan: madswan's branch (chuck@deneb)")
    return fleet, argparse.Namespace(cmd="kit", sub="rename", old="tailrace", new="timber", label=state.LABEL)


def test_a_rename_is_one_commit_whose_files_pass_recfix_and_its_entry_names_both_names(state, monkeypatch):
    """Decisions 1 and 6 of a-repository-is-renamed-by-one-explicit-command (plan.1, plan.2, state.1, record.4): the
    user's crew kit rename tailrace timber, once tailrace's work is finished and no host keeps it, is one commit of
    plan.rec, requests.rec and the run-record file naming tailrace, under its Crew-Entry, each passing a real recfix
    --check with tailrace renamed timber: the unit's Source, the fix of main's Repo and Work, and the landing's Repo;
    its parent holds each as it was; and its kit.rename entry, in the same commit (read.5;
    an-act-carries-its-entry-in-its-own-commit), names kit/timber and kit/tailrace with Repo timber and Count 3 and no
    commit, and the day file holding it passes a real recfix --check,
    so a branch holding the entry still takes every write (run-record "The entry of a rename"; plan.1)."""
    import datetime
    import record
    fleet, a = a_rename(state, monkeypatch)
    ref = f"{state.LABEL}/main"
    before = state.git("rev-parse", ref)
    plan.COMMANDS[("kit", "rename")](fleet, a)
    sha, = state.git("rev-list", "--reverse", f"{before}..{ref}").split()
    today = f"runs/deneb/{datetime.datetime.now(datetime.timezone.utc).date().isoformat()}.rec"
    assert state.git("diff-tree", "--no-commit-id", "--name-only", "-r", sha).split() == sorted(["plan.rec", "requests.rec", RUNS, today])
    assert state.git("log", "-1", "--format=%s", sha) == f"plan(kit): rename tailrace timber ({plan.agent()})"
    eid = state.git("log", "-1", "--format=%(trailers:key=Crew-Entry,valueonly)", sha).strip()
    files = {name: state.git("show", f"{sha}:{name}") + "\n" for name in ("plan.rec", "requests.rec", RUNS)}
    for name, text in files.items():
        plan.recfix(text, name)
        assert "tailrace" not in text.replace("Act: bolt.land\nOn: bolt/trc-1", ""), name
    assert plan.Plan(files["plan.rec"]).unit("crew-unit").get("Source") == "agentplot/timber:docs/adr/0017, the cache"
    rq, = plan.Plan(files["requests.rec"]).recs("Request")
    assert (rq.get("Repo"), rq.get("Work")) == ("timber", "fix/main/timber/cargo-lock")
    assert [(e["Repo"], e["On"]) for e in record.parse(files[RUNS])] == [("timber", ["bolt/trc-1"])]
    assert (state.git("show", f"{sha}^:plan.rec") + "\n", state.git("show", f"{sha}^:requests.rec") + "\n",
            state.git("show", f"{sha}^:{RUNS}") + "\n") == (madswan_plan(), REQUESTS, record.DESCRIPTOR + LANDED)
    runs = state.git("show", f"{sha}:{today}") + "\n"
    e, = [e for e in record.parse(runs) if e["Id"] == eid]
    assert (e["Act"], e["On"], e["From"], e["Repo"], e["Count"], e.get("Refused"), e["Commit"]) == (
        "kit.rename", ["kit/timber"], ["kit/tailrace"], "timber", "3", None, [])
    plan.recfix(runs, today)


def test_a_rename_whose_plan_breaks_unique_repo_goal_is_refused_before_any_commit(state, monkeypatch):
    """plan.1: the plan a rename leaves goes through a real recfix --check before land commits it, so one that would
    hold a record naming its Repo twice, against %unique: Repo Goal, is refused, the branch as it was."""
    fleet, a = a_rename(state, monkeypatch)
    ref = f"{state.LABEL}/main"
    before = state.git("rev-parse", ref)
    op = plan.op_kit_rename(plan.Direct(fleet, a), a)

    def twice(w):
        op.change(w)
        w.plan.bolt("crew-bolt").add("Repo", "crew")
        return []
    with pytest.raises(Refusal, match=r"^plan.rec fails recfix --check: .*field 'Repo' should be unique in this record"):
        plan.write(fleet, state.LABEL, twice, op.subject, act=op.act, on=op.on, frm=op.frm, fields=op.fields)
    assert state.git("rev-parse", ref) == before

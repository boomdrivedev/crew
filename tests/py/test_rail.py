"""What waits on the user (the crew-rail and rail-cards specs, briefs.12): plan.rail_rows on the plans, the open
proposals, the run record's batches and the kits as surveyed; plan.rail_text on what those rows and the open cards
make, the questions among them, and what the read's sweep did; plan.record_reading for what the rail reads of the run
record; plan.sweep_judgment for the card sessions a read judges dead; and the sweep of the cards (record 0031 §1, §2):
plan.sweep_judged, which judges from the rows, the run record and the cards which to close, ask after, post again or
post, and plan.sweep_cards, which acts on a stand-in for Pending You, herdr and the kinds' raises; and plan.sweep_moved,
which raises each kit's landings card main moved under. That crew rail reads
all of it from the branch and the hosts and sweeps on every host is the review journey's (t-journey-review), and the
sweep's acts through the stubs the cards journey's (t-cards)."""
import datetime
import types

import pytest

from facts import LANDED as BOLT_HEAD, START, kits_of, plan_text

import cards
import crew
import plan

BOX = "chuck-herdr-alpha"
FLEET = {"drives": {"wrnl": {"label": "wrnl", "machine": BOX, "unit_kind": "change"}},
         "hosts": {BOX: {"ssh": "box", "kind": "nixos"}, "mac-studio": {"ssh": "mac-studio", "kind": "darwin"}}}
KIT = "switchboard-kit"
NOW = START + datetime.timedelta(hours=4)


def iso(minutes_ago):
    return (NOW - datetime.timedelta(minutes=minutes_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")


@pytest.fixture(autouse=True)
def here(monkeypatch):
    monkeypatch.setattr(crew, "this_host", lambda: "mac-studio")
    monkeypatch.setenv("CREW_AGENT", "wrnl-ops")


def the_plan():
    return plan.Plan(plan_text(bolts=[("tenant-environments", KIT, "swb-1"), ("apex-zones", KIT, "swb-2", "stays")],
                               units=[(u, KIT, "tenant-environments", []) for u in ("early", "checked", "stale")]
                               + [("zone-one", KIT, "apex-zones", [])]))


def unmarked():
    """the_plan with apex-zones not marked to stay: a bolt that lands on proof (a-proven-bolt-lands-on-proof)."""
    return plan.Plan(the_plan().text().replace("Stays: yes\n", ""))


def place(unit, tasks, ago, planning=True):
    return {"path": f"/kit/places/{unit}", "head": "f" * 40, "head_at": iso(ago), "tasks": tasks, "planning": planning, "open": [],
            "bolt": "tenant-environments"}


def survey(ok=True, merged=True):
    kit = {"ok": True, "main": [], "fixes": [],
           "places": {"early": place("early", (0, 2), 180), "checked": place("checked", (2, 2), 120), "stale": place("stale", (2, 2), 50)},
           "bolts": {"apex-zones": {"exists": True, "head": BOLT_HEAD, "head_at": iso(30), "changes": ["zone-one"] if merged else [],
                                    "archived": ["zone-one"] if merged else []},
                     "tenant-environments": {"head": "d" * 40, "head_at": iso(200), "changes": []}}}
    return {BOX: {"ok": True, "kits": {"/kit/main": kit}}} if ok else {BOX: {"ok": False, "error": "ssh: connect to host timed out"}}


FOUND = [("wrnl", "WrenleyGroup/crew-state", "tip", None)]


def runs(p=None, at=None, before=None, numbered=None, read=True):
    """wrnl's requests and the runner on the box as rail_rows takes them (runs): each unit and chore of each started
    bolt of the plan (the_plan's by default) launched as a start launches it (plan.reach_places) at the number a start
    gives it (facts.numbered), then each bolt's base place (runner.bolt_launch), unanswered, so a started bolt is one of
    this crew's and not one started before bolts were base places, a bolt with no work to launch having its base place
    launched in its pieces' turn, at its number, so the bolts after it are numbered below it; after the requests
    before holds (requests.rec's text), and the runner carrying each at the flume 0.3.6 status fixture at names for it
    ({unit: fixture}), zone-one landed on its bolt, so merged, unless given otherwise, and any other unanswered, and
    each request of before's at the fixture numbered names for it ({its number: fixture}); no runner read with read
    false."""
    from facts import FactsWrite, numbered as numbering, ran
    import runner
    w = FactsWrite((p or the_plan()).text(), files={"requests.rec": before} if before else None, label="wrnl")
    based = set()
    for b in w.plan.bolts():
        if plan.started(b):
            given = numbering(w, b.name())
            if not plan.reach_places(FLEET, w, b.name(), priority=given):  # no work to launch: its base place now, at its number
                act, work, fields = runner.bolt_launch(w.plan, b.name(), "wrnl", given)
                plan.request(w, act, work, **fields)
                based.add(b.name())
    for b in w.plan.bolts():  # each started bolt's base place, after the pieces so their numbers stand, unanswered
        if plan.started(b) and b.name() not in based:
            have = plan.Plan(w.files.get("requests.rec") or runner.REQUESTS).recs("Request")
            act, work, given = runner.bolt_launch(w.plan, b.name(), "wrnl", runner.priority_of(have, b.name()))
            plan.request(w, act, work, **given)
    requests = plan.Plan(w.files.get("requests.rec") or runner.REQUESTS).recs("Request")
    n = {r.get("Work").split("/", 1)[1]: r.get("Request") for r in requests if r.get("Act") == "launch"}
    at = dict({"zone-one": "landed"}, **(at or {}))
    carried = dict({n[u]: f for u, f in at.items() if f and u in n}, **{str(k): f for k, f in (numbered or {}).items()})
    return {"wrnl": (requests, ran(carried, host=BOX, label="wrnl", repository="/kit/main", keeps=(f"WrenleyGroup/{KIT}",)) if read else {})}


def rows(props=(), times=None, held=None, sv=None, at=None):
    found = [("wrnl", "WrenleyGroup/crew-state", "tip", the_plan())]
    return plan.rail_rows(FLEET, found, sv or survey(), list(props), times or {}, held, runs(at=at))


def text(rs, cards=(), sv=None, unread=None, **more):
    found = [("wrnl", "WrenleyGroup/crew-state", "tip", the_plan())]
    read = dict(dict(found=found, rows=rs, cards=list(cards), sv=sv or survey(), unread=unread or {}, kits=kits_of(found), runs=runs()), **more)
    return plan.rail_text(FLEET, ["wrnl"], read, NOW)


def proposal(n, opened="2026-10-12"):
    return {"label": "wrnl", "proposal": n, "by": "chuck@mac-studio", "case": f"The console gets bolt {n}.\nMore.", "opened": opened}


# tenant-environments' units at work in their places: early in construct, checked in code at 6/26, stale submitted.
AT_WORK = {"early": "construct", "checked": "code", "stale": "submitted"}


class TestRows:
    def test_a_unit_whose_change_is_committed_waits_on_nobody(self):
        assert not [r for r in rows(at=AT_WORK) if "early" in r["key"]]

    def test_a_unit_in_verify_waits_on_nobody_since_its_report_is_fixed_in_one_round_with_no_card(self):
        assert not [r for r in rows(at=AT_WORK) if "checked" in r["key"] or "stale" in r["key"]]
        assert {r["group"] for r in rows(at=AT_WORK)} <= set(plan.RAIL) and "verify" not in plan.RAIL

    HEAD = f"{KIT} (wrnl): 1 bolt waits to land on its main, in the plan's order; each lands on your send of land/{KIT}"

    def test_a_kit_with_a_bolt_whose_every_unit_merged_is_one_row_timed_by_its_last_merge(self):
        """crew-rail "The last unit merges": one row a kit, main-level ops's, naming the bolt with the host its work runs on."""
        land, = [r for r in rows() if r["group"] == "land"]
        assert (land["key"], land["at"]) == (f"land/{KIT}", plan.utc(iso(30)))
        assert land["what"] == [self.HEAD, f"apex-zones, on {BOX}, in Flume stream wrnl: stays: can land on your send of land/{KIT}"]
        assert land["cmds"] == []
        assert land["bolts"] == [dict(bolt="apex-zones", host=BOX, can=True, head=BOLT_HEAD, stays=True,
                                      wait={"on": "send", "why": "stays", "hold": None})]

    def two_bolts(self, merged):
        """apex-zones, proven, and beta, started after it, whose unit b-one has merged or not, both of switchboard-kit."""
        p = plan.Plan(plan_text(bolts=[("tenant-environments", KIT, "swb-1"), ("apex-zones", KIT, "swb-2", "stays"), ("beta", KIT, "swb-2", "stays")],
                                units=[("zone-one", KIT, "apex-zones", []), ("b-one", KIT, "beta", [])]))
        sv = survey()
        sv[BOX]["kits"]["/kit/main"]["bolts"]["beta"] = {"head": BOLT_HEAD, "head_at": iso(20),
                                                         "changes": ["b-one"] if merged else [], "archived": ["b-one"] if merged else []}
        rs = plan.rail_rows(FLEET, [("wrnl", "WrenleyGroup/crew-state", "tip", p)], sv, [], {}, None,
                            runs(p, at={"b-one": "landed" if merged else "code"}))
        return {r["key"]: r for r in rs if r["group"] == "land"}

    def test_a_landing_row_leaves_out_a_bolt_of_its_kit_whose_work_has_not_all_merged(self):
        land = self.two_bolts(merged=False)
        assert list(land) == [f"land/{KIT}"]
        assert land[f"land/{KIT}"]["what"][1:] == [f"apex-zones, on {BOX}, in Flume stream wrnl: stays: can land on your send of land/{KIT}"]
        assert land[f"land/{KIT}"]["cmds"] == []

    def test_two_bolts_of_one_kit_are_one_row_its_tell_naming_both_in_order(self):
        """crew-rail "Two bolts of one kit"."""
        land, = self.two_bolts(merged=True).values()
        assert land["what"][1:] == [f"apex-zones, on {BOX}, in Flume stream wrnl: stays: can land on your send of land/{KIT}",
                                    f"beta, on {BOX}, in Flume stream wrnl: stays: can land on your send of land/{KIT}"]
        assert land["what"][0].startswith(f"{KIT} (wrnl): 2 bolts wait to land on its main")
        assert land["cmds"] == [] and land["at"] == plan.utc(iso(30))

    def test_a_landing_sluice_refused_at_the_bolts_head_is_held_in_its_words(self):
        """crew-rail "A refused landing"."""
        held = {"wrnl": {"batches": [], "closed": set(), "posts": set(), "due": set(), "unanswered": {},
                         "refused": {"apex-zones": (BOLT_HEAD, "bolt/apex-zones did not land: sluice found a conflict")}}}
        land, = [r for r in rows(held=held) if r["group"] == "land"]
        assert land["what"][1] == (f"apex-zones, on {BOX}, in Flume stream wrnl: landing rejected at d185a87, open for work: it lands again "
                                   "once a fix moves its head: bolt/apex-zones did not land: sluice found a conflict")
        assert land["cmds"] == []
        held["wrnl"]["refused"] = {"apex-zones": ("c" * 40, "an older head's")}
        land, = [r for r in rows(held=held) if r["group"] == "land"]
        assert land["what"][1] == f"apex-zones, on {BOX}, in Flume stream wrnl: stays: can land on your send of land/{KIT}; follows: the next card under land/{KIT} carries it"

    def test_a_landing_queued_or_landing_again_says_so_holds_the_bolts_work_and_is_no_bolt_that_can_land(self):
        """crew-rail "A landing queued" and "Landing again": submitted and not yet decided, so the tell leaves it out."""
        queued = [dict(Act="bolt.submit", On=["bolt/apex-zones"], Outcome="queued", Submission="412", Head=BOLT_HEAD)]
        held = {"wrnl": {"batches": [], "closed": set(), "posts": set(), "due": set(), "unanswered": {}, "refused": {},
                         "phases": plan.landing_phases(queued)}}
        land, = [r for r in rows(held=held) if r["group"] == "land"]
        assert land["what"][1] == (f"apex-zones, on {BOX}, in Flume stream wrnl: landing queued as #412: no unit, chore or fix joins it "
                                   "until its outcome is read")
        assert (land["cmds"], land["bolts"][0]["can"]) == ([], False)
        again = queued + [dict(queued[0], Outcome=None, Refused="#412 failed: tests:logic"),
                          dict(queued[0], Submission="415")]
        held["wrnl"]["phases"] = plan.landing_phases(again)
        land, = [r for r in rows(held=held) if r["group"] == "land"]
        assert land["what"][1] == (f"apex-zones, on {BOX}, in Flume stream wrnl: landing again as #415, after #412 was rejected: no unit, "
                                   "chore or fix joins it until its outcome is read")

    def test_a_landing_sluice_stopped_at_the_bolts_head_can_land_saying_what_stopped_it(self):
        """crew-rail "A stopped landing": the line says it can land, what stopped it at that head in sluice's words, and
        that it lands on your next send; the row's tell names it; at another head it says nothing."""
        stop = "sluice itself failed (sluice: could not release try/1a2b3c4, whose worktree no longer exists)"
        held = {"wrnl": {"batches": [], "closed": set(), "posts": set(), "due": set(), "unanswered": {}, "refused": {},
                         "stopped": {"apex-zones": (BOLT_HEAD, stop)}}}
        land, = [r for r in rows(held=held) if r["group"] == "land"]
        assert land["what"][1] == (f"apex-zones, on {BOX}, in Flume stream wrnl: stays: can land on your send of land/{KIT}; its last landing at d185a87 was stopped, nothing of the "
                                   f"bolt's: {stop}; it lands on your next send; follows: the next card under land/{KIT} carries it")
        assert land["cmds"] == [] and land["bolts"][0]["can"] is True
        held["wrnl"]["stopped"] = {"apex-zones": ("c" * 40, "an older head's")}
        land, = [r for r in rows(held=held) if r["group"] == "land"]
        assert land["what"][1] == f"apex-zones, on {BOX}, in Flume stream wrnl: stays: can land on your send of land/{KIT}; follows: the next card under land/{KIT} carries it"

    def runner_rows(self, fixture=None, answered=True, entries=(), legacy=False, p=None, forms=None, refused=None, land=True):
        """apex-zones's land line with its base place as the runner on the box reports it (crew-lands-each-bolt-through-
        flumes-base-place, Decision 10): launched, at the flume 0.17.0 fixture named (tests/py/flume-0.17.0/bolt-*.json),
        or another version's named with its folder, or not yet placed; a land of it posted, with land, answered launched
        or not, or refused in the runner's words (refused); the run record holding entries; with legacy, no launch of
        bolt/apex-zones at all. (its line, whether it can land, the land's request)."""
        from facts import ran
        import runner
        p = p or the_plan()
        requests, _ = runs(p)["wrnl"]
        n = {r.get("Work"): r.get("Request") for r in requests if r.get("Act") == "launch"}
        base = n["bolt/apex-zones"]
        if legacy:
            requests = [r for r in requests if r.get("Work") != "bolt/apex-zones"]
        m = runner.next_request(requests)
        requests = requests + ([plan.Rec("Request", runner.request_fields(m, "land", "bolt/apex-zones", {"Of": base},
                                                                          "2026-11-08T12:00:00Z", "wrnl-ops"))] if land else [])
        named = fixture if fixture and "/" in fixture else f"flume-0.17.0/{fixture}"
        launched = dict({n["unit/zone-one"]: "landed"}, **({base: named} if fixture else {}))
        unplaced = dict({} if fixture else {base: "/flume/places/bolt--apex-zones"}, **({str(m): "-"} if answered and land else {}))
        reads = ran(launched, host=BOX, label="wrnl", repository="/kit/main", unplaced=unplaced, keeps=(f"WrenleyGroup/{KIT}",),
                    refused={m: refused} if refused else None)
        held = {"wrnl": {"batches": [], "closed": set(), "posts": set(), "due": set(), "unanswered": {}, "refused": plan.refusals(entries),
                         "stopped": plan.stops(entries), "phases": plan.landing_phases(entries), "forms": forms or {},
                         "left": [e for e in entries if e.get("Act") in ("landing.left", "bolt.leave")]}}
        land, = [r for r in plan.rail_rows(FLEET, [("wrnl", "WrenleyGroup/crew-state", "tip", p)], survey(), [], {}, held,
                                           {"wrnl": (requests, reads)}) if r["group"] == "land"]
        return land["what"][1].split(": ", 1)[1], land["bolts"][0]["can"], m

    HELD = {"batches": [], "closed": set(), "posts": set(), "due": set(), "unanswered": {}, "refused": {}}

    def proof_rows(self, p, **more):
        """The land rows of wrnl's plan p, apex-zones proven, with the run record read as HELD and more give it."""
        held = {"wrnl": dict(self.HELD, **more)}
        return [r for r in plan.rail_rows(FLEET, [("wrnl", "WrenleyGroup/crew-state", "tip", p)], survey(), [], {}, held, runs(p))
                if r["group"] == "land"]

    def test_a_bolt_not_marked_says_it_lands_on_proof(self):
        """crew-rail "The last unit merges" and "Its land posted" (Decision 7 of a-proven-bolt-lands-on-proof): apex-zones,
        not marked to stay, lands on proof, its row's card asking nothing of it; once crew posted its land on proof, its
        line says the land on proof is asked, with its request."""
        land, = self.proof_rows(unmarked())
        assert land["what"] == [f"{KIT} (wrnl): 1 bolt waits to land on its main, in the plan's order; each says how it lands",
                                f"apex-zones, on {BOX}, in Flume stream wrnl: lands on proof: crew asks the runner to land it in "
                                "wrnl-ops's name at the next read of the rail on the main level's host"]
        assert (land["bolts"][0]["stays"], land["bolts"][0]["can"], land["asks"], land["told"], land["cmds"]) == (False, True, False, [], [])
        line, can, m = self.runner_rows(answered=False, p=unmarked(), forms={"apex-zones": "proof"})
        assert (line, can) == (f"landing on proof asked, request {m}: no unit, chore or fix joins it until its outcome is read", False)

    PROOF = ("lands on proof: crew asks the runner to land it in wrnl-ops's name at the next read of the rail on the main "
             "level's host")

    def test_a_bolt_whose_land_on_proof_waits_on_its_branch_says_so(self):
        """crew-rail "Its land on proof waits" (a-land-waits-while-a-place-on-its-bolts-branch-is-live, Decision 5): crew
        posted apex-zones's land on proof, and the runner answered it refused while Flume names its landing fix y-1 on
        its branch; its line says it lands on proof, and that its landing at its head waits on fix--y-1 on its branch,
        nothing of the bolt's, crew asking the runner to land it once none is live, joining no unit, chore or fix held."""
        words = "flume refused the retry: a place on its branch is live (203)"
        line, can, m = self.runner_rows("flume-0.19.0/bolt-forecast-fixing", answered=False, refused=words, p=unmarked(),
                                        forms={"apex-zones": "proof"})
        assert (line, can) == (f"{self.PROOF}; landing at d185a87 waits on fix--y-1 on its branch, nothing of the bolt's: crew asks "
                               "the runner to land it once none is live; Flume's landing fix y-1 takes main in", True)
        asked = [dict(Act="bolt.submit", On=["bolt/apex-zones"], Form="proof", Head=BOLT_HEAD, Request=str(m), Outcome="asked")]
        recorded = asked + [dict(asked[0], Form=None, Outcome="waiting", Why=words)]
        for entries in (asked, recorded):
            assert self.runner_rows("flume-0.19.0/bolt-forecast-fixing", answered=False, refused=words, p=unmarked(),
                                    forms={"apex-zones": "proof"}, entries=entries)[0] == line

    def test_a_proven_bolt_with_a_place_named_on_its_branch_says_no_land_is_asked_while_it_is_live(self):
        """crew-rail "No land posted yet" (Decision 5): apex-zones, not marked to stay, reads proven, no land of it stands,
        and Flume names fix--y-notes on its branch; its line says it lands on proof, and that no land of it is asked while
        fix--y-notes is live there, crew asking the runner once none is."""
        line, can, _ = self.runner_rows("flume-0.19.0/bolt-place-on-branch", p=unmarked(), land=False)
        assert (line, can) == (f"{self.PROOF}; no land of it is asked while fix--y-notes is live on bolt/apex-zones: crew asks the "
                               "runner once none is", True)
        marked, _, _ = self.runner_rows("flume-0.19.0/bolt-place-on-branch", land=False)
        assert marked == (f"stays: can land on your send of land/{KIT}; no land of it is asked while fix--y-notes is live on "
                          f"bolt/apex-zones: crew asks the runner once none is; follows: the next card under land/{KIT} carries it")
        clear, _, _ = self.runner_rows("flume-0.19.0/bolt-forecast-fixed", p=unmarked(), land=False)
        assert clear == self.PROOF

    def test_a_left_bolt_says_it_waits_for_the_users_send_at_its_head_now_whatever_moved_it(self):
        """crew-rail "A left bolt's land line says it waits for the user's send at its head now": apex-zones, not marked
        to stay, was left at an older head by crew bolt leave; Flume names fix--y-notes on its branch. Its line says it
        is left and lands only on the user's send at d185a87, and no land of it is asked while the fix is live, with no
        word of crew asking the runner once none is."""
        stop = dict(Act="bolt.leave", On=["bolt/apex-zones"], Head="0" * 40)
        line, can, _ = self.runner_rows("flume-0.19.0/bolt-place-on-branch", p=unmarked(), land=False, entries=[stop])
        assert line == (f"left by you: lands only on your send of land/{KIT} at d185a87, its head now; no land of it is asked "
                        f"while fix--y-notes is live on bolt/apex-zones; follows: the next card under land/{KIT} carries it")
        assert "crew asks the runner" not in line
        clear, _, _ = self.runner_rows("flume-0.19.0/bolt-forecast-fixed", p=unmarked(), land=False, entries=[stop])
        assert clear.startswith(f"left by you: lands only on your send of land/{KIT} at d185a87, its head now")

    def test_a_bolt_marked_to_stay_says_it_waits_for_the_send(self):
        """crew-rail "Marked to stay": its line says it stays and lands on the user's send of land/<kit>, its card's
        stand after it, and its row's card asks about it."""
        land, = self.proof_rows(the_plan())
        assert land["what"][1] == (f"apex-zones, on {BOX}, in Flume stream wrnl: stays: can land on your send of land/{KIT}; "
                                   f"follows: the next card under land/{KIT} carries it")
        assert (land["bolts"][0]["stays"], land["asks"]) == (True, True)
        assert land["what"][0].endswith(f"; each lands on your send of land/{KIT}")

    def test_a_held_bolt_names_the_hold_and_its_words(self):
        """crew-rail "Under a hold": a bolt that would land on proof says the hold on its kit or its drive holds it, with
        the hold's words, and that it lands once the hold is lifted; a bolt marked to stay still says its send."""
        kit = plan.Plan(unmarked().text() + "\n%rec: Hold\n\nKit: switchboard-kit\nWhy: Cutover\n")
        land, = self.proof_rows(kit)
        assert land["what"][1] == (f"apex-zones, on {BOX}, in Flume stream wrnl: held by the hold on {KIT}'s landings, \"Cutover\": "
                                   "it lands on proof once the hold is lifted")
        assert land["asks"] is False
        drive, = self.proof_rows(plan.Plan(unmarked().text() + "\n%rec: Hold\n\nWhy: Cutover\n"))
        assert drive["what"][1].endswith(": held by the hold on the landings of wrnl's every kit, \"Cutover\": it lands on proof once "
                                         "the hold is lifted")
        marked, = self.proof_rows(plan.Plan(the_plan().text() + "\n%rec: Hold\n\nKit: switchboard-kit\nWhy: Cutover\n"))
        assert ": stays: can land on your send of land/" in marked["what"][1]

    def test_a_kit_with_a_bolt_told_and_nothing_waiting_is_a_row(self):
        """crew-rail "Landed overnight" and "Tapped": y and w landed on proof and are still to be told on land/<kit>, and
        no bolt of the kit waits to land: the kit's row under land names each with the commit main holds after it, told on
        its card; once the user tapped the notice, no row."""
        y, w = ("y", "9f1c2ab" + "0" * 33, iso(300)), ("w", "4d5e6f7" + "0" * 33, iso(200))
        p = plan.Plan(plan_text(bolts=[("tenant-environments", KIT, "swb-1")], units=[("early", KIT, "tenant-environments", [])]))
        land, = self.proof_rows(p, told={KIT: [y, w]})
        assert land["what"] == [f"{KIT} (wrnl): 2 bolts landed on proof, told on land/{KIT}",
                                f"y landed on proof at 9f1c2ab, told on land/{KIT}", f"w landed on proof at 4d5e6f7, told on land/{KIT}"]
        assert (land["key"], land["asks"], land["bolts"], land["at"]) == (f"land/{KIT}", True, [], plan.utc(iso(300)))
        assert [t["bolt"] for t in land["told"]] == ["y", "w"]
        assert self.proof_rows(p, told={}) == []
        entries = []
        for n, (b, c, at) in enumerate((y, w), 4):
            entries += [dict(Id=f"i{n}a", At=at, Act="bolt.submit", On=[f"bolt/{b}"], Form="proof", Head=BOLT_HEAD, Request=str(n),
                             Outcome="asked"),
                        dict(Id=f"i{n}b", At=at, Act="bolt.land", On=[f"bolt/{b}"], Repo=KIT, Head=c)]
        fresh = plan.utc(iso(60 * 24 * 10))
        assert plan.record_reading("wrnl", entries, p, fresh)["held"]["told"] == {KIT: [y, w]}
        tapped = entries + [dict(Id="p", At=iso(100), Act="card.post", On=[f"kit/{KIT}"], By="wrnl-ops", Key=f"land/{KIT}", Card="req_n",
                                 Heads="y@9f1c2ab:landed w@4d5e6f7:landed"),
                            dict(Id="c", At=iso(90), Act="card.close", On=[f"kit/{KIT}"], By="wrnl-ops", Key=f"land/{KIT}", Card="req_n",
                                 State="closed", Outcome=plan.ENDED_ELSEWHERE)]
        assert plan.record_reading("wrnl", tapped, p, fresh)["held"]["told"] == {}

    def test_the_rail_draws_each_told_bolts_line_after_the_bolts_that_wait(self):
        """crew-rail "Landed overnight", drawn: crew rail and the rail tab draw every told bolt's line, after each bolt
        that waits, whose line ends with its time, and a kit with only told bolts draws each of them under its head line."""
        y, w = ("y", "9f1c2ab" + "0" * 33, iso(300)), ("w", "4d5e6f7" + "0" * 33, iso(200))
        told = [f"y landed on proof at 9f1c2ab, told on land/{KIT}", f"w landed on proof at 4d5e6f7, told on land/{KIT}"]
        land, = self.proof_rows(unmarked(), told={KIT: [y, w]})
        drawn = [l.strip() for l in text([land]).splitlines()]
        apex = next(i for i, l in enumerate(drawn) if l.startswith("apex-zones, on"))
        assert "lands on proof" in drawn[apex] and drawn[apex].count("; ") >= 1
        assert drawn[apex + 1:apex + 3] == told
        alone, = self.proof_rows(plan.Plan(plan_text(bolts=[("tenant-environments", KIT, "swb-1")],
                                                     units=[("early", KIT, "tenant-environments", [])])), told={KIT: [y, w]})
        drawn = [l.strip() for l in text([alone]).splitlines()]
        head = next(i for i, l in enumerate(drawn) if l.endswith(f"2 bolts landed on proof, told on land/{KIT}"))
        assert drawn[head + 1:head + 3] == told

    def test_the_runners_landing_on_the_land_line_holds_its_work_and_is_no_bolt_that_can_land(self):
        """crew-rail "A land asked", "A landing queued" and "A landing crew can't tell": asked with its request, #412
        waiting or under test with Flume's entry, or can't be told and why, each holding the bolt's work."""
        joins = ": no unit, chore or fix joins it until its outcome is read"
        line, can, m = self.runner_rows(answered=False)
        assert (line, can) == (f"landing asked, request {m}{joins}", False)
        assert self.runner_rows("bolt-waiting")[:2] == (f"landing #412 waiting in the merge queue{joins}", False)
        assert self.runner_rows("bolt-submitted")[:2] == (f"landing #412 under test{joins}", False)
        unread = ("can't tell its landing: Flume could not read bolt/apex-zones's submission: sluice status #412 exited 3: the "
                  "queue's record is locked")
        assert self.runner_rows("bolt-unread")[:2] == (unread, False)
        asked = [dict(Act="bolt.submit", On=["bolt/apex-zones"], Head=BOLT_HEAD, Request="9", Outcome="asked")]
        assert self.runner_rows("bolt-unread", entries=asked)[:2] == (unread + joins, False)

    def test_a_land_asked_again_after_a_refusal_says_its_request_and_nothing_of_the_refusal(self):
        """crew-rail "Landing again": b's take-main fix moved its head and crew posted its land again as request 63."""
        old, now = "c" * 40, BOLT_HEAD
        entries = [dict(Act="bolt.submit", On=["bolt/apex-zones"], Head=old, Request="57", Outcome="asked"),
                   dict(Act="bolt.submit", On=["bolt/apex-zones"], Head=old, Request="57", Refused="landing refused in conflict"),
                   dict(Act="bolt.submit", On=["bolt/apex-zones"], Head=now, Request="63", Outcome="asked")]
        line, can, _ = self.runner_rows(answered=False, entries=entries)
        assert line.startswith("landing asked, request ") and "refused" not in line and can is False

    def test_a_refusal_at_the_head_its_land_was_posted_at_holds_the_line_in_flumes_words_recorded_or_not(self):
        """crew-rail "A refused landing" and "A landing refused in conflict": before the read records it and after."""
        asked = [dict(Act="bolt.submit", On=["bolt/apex-zones"], Head=BOLT_HEAD, Request="9", Outcome="asked")]
        line, can, _ = self.runner_rows("bolt-failed", entries=asked)
        assert line.startswith("landing refused at d185a87, a check failed, the bolt's, open for work: ") and can is False
        assert "crew fix apex-zones <name> " in line and line.endswith("lands again once that fix moves its head")
        recorded = asked + [dict(asked[0], Outcome=None, Refused="landing refused in conflict with main at 9f1c2ab: x")]
        line, can, _ = self.runner_rows("bolt-conflict", entries=recorded)
        assert line.startswith("takes main first: its landing at d185a87 was refused in conflict with main at 9f1c2ab: ") and can is False

    def test_a_stop_at_its_head_can_land_on_the_next_send_and_a_bolt_started_before_lands_under_its_crew(self):
        """crew-rail "A stopped landing", read from the runner before a read records it, and "A bolt started before bolts
        were base places"."""
        asked = [dict(Act="bolt.submit", On=["bolt/apex-zones"], Head=BOLT_HEAD, Request="9", Outcome="asked")]
        line, can, _ = self.runner_rows("bolt-withdrawn", entries=asked)
        assert line.startswith(f"stays: can land on your send of land/{KIT}; its last landing at d185a87 was stopped, nothing of the "
                               "bolt's: ") and "it lands on your next send" in line and can is True
        assert self.runner_rows(legacy=True)[:2] == (
            "apex-zones was started before bolts were base places and lands under the crew that started it", False)

    def test_a_bolt_carrying_another_bolts_work_is_held_on_its_land_line_and_left_out_of_the_tell(self):
        """crew-rail "A bolt carrying another bolt's work is held on its land line" (plan.8): its kit's read says the
        bolt holds another bolt's landing main lacks, so its line says so, naming the bolt and its landing, and it can't
        land; once main holds that work, its kit's read finds nothing carried and it can land."""
        sv = survey()
        sv[BOX]["kits"]["/kit/main"]["bolts"]["apex-zones"]["carries"] = {"tenant-environments": ["f5e67f35" + "0" * 32]}
        held = {"wrnl": {"batches": [], "closed": set(), "posts": set(), "due": set(), "unanswered": {}}}
        land, = [r for r in rows(held=held, sv=sv) if r["group"] == "land"]
        assert land["what"][1] == (f"apex-zones, on {BOX}, in Flume stream wrnl: held: carries bolt tenant-environments's work, "
                                   "its landing f5e67f3, which main lacks; a bolt never carries another bolt's work to main, so it "
                                   "lands once main holds that work, by the landing of bolt tenant-environments")
        assert land["cmds"] == [] and land["bolts"][0]["can"] is False
        sv[BOX]["kits"]["/kit/main"]["bolts"]["apex-zones"]["carries"] = {}
        land, = [r for r in rows(held=held, sv=sv) if r["group"] == "land"]
        assert land["what"][1] == f"apex-zones, on {BOX}, in Flume stream wrnl: stays: can land on your send of land/{KIT}; follows: the next card under land/{KIT} carries it"

    def test_a_bolt_forecast_at_its_head_to_conflict_with_main_takes_main_first_and_is_left_out_of_the_tell(self):
        """crew-rail "A bolt taking main first" and "A conflict forecast at an older head"."""
        conflict = dict(Act="forecast", On=["bolt/apex-zones"], Heads="bolt/apex-zones@d185a87 main@e4f5a6b", Paths="README.md",
                        Reached="wait")
        held = {"wrnl": {"batches": [], "closed": set(), "posts": set(), "due": set(), "unanswered": {}, "forecasts": [conflict]}}
        land, = [r for r in rows(held=held) if r["group"] == "land"]
        assert land["what"][1] == (f"apex-zones, on {BOX}, in Flume stream wrnl: takes main first: forecast to conflict with main on README.md, "
                                   "until a fix taking main in moves its head")
        assert land["cmds"] == [] and land["bolts"][0]["can"] is False
        held["wrnl"]["forecasts"] = [dict(conflict, Heads="bolt/apex-zones@ccccccc main@e4f5a6b")]
        land, = [r for r in rows(held=held) if r["group"] == "land"]
        assert land["what"][1] == f"apex-zones, on {BOX}, in Flume stream wrnl: stays: can land on your send of land/{KIT}; follows: the next card under land/{KIT} carries it" and land["cmds"] == []

    def test_a_left_bolt_forecast_to_conflict_with_main_takes_main_first_once_ticked_and_is_left_out_of_the_tell(self):
        """crew-rail "Left and forecast to conflict" and "Ticked"."""
        conflict = dict(Act="forecast", On=["bolt/apex-zones"], Heads="bolt/apex-zones@d185a87 main@e4f5a6b", Paths="README.md",
                        Reached="left")
        left = dict(Act="landing.left", On=[f"kit/{KIT}"], Key=f"land/{KIT}", Heads="apex-zones@d185a87")
        held = {"wrnl": {"batches": [], "closed": set(), "posts": set(), "due": set(), "unanswered": {}, "forecasts": [conflict],
                         "left": [left]}}
        land, = [r for r in rows(held=held) if r["group"] == "land"]
        assert land["what"][1] == (f"apex-zones, on {BOX}, in Flume stream wrnl: left by the user: takes main first once ticked, forecast to "
                                   "conflict with main on README.md")
        assert land["cmds"] == [] and land["bolts"][0]["can"] is False
        # ticked at its head now: still left, and the line takes main first until the fix moves its head
        held["wrnl"]["land_cards"] = {f"land/{KIT}": {"card": "req_k1", "heads": [("apex-zones", "d185a87", True)],
                                                      "answered": {"heads": "apex-zones@d185a87:left"}}}
        land, = [r for r in rows(held=held) if r["group"] == "land"]
        assert land["what"][1].split("; follows")[0].split(": ", 1)[1].startswith(
            "takes main first: forecast to conflict with main on README.md, until a fix taking main in moves its head")
        # ticked at an earlier head: the send names it no more, so it is left by the user as before
        held["wrnl"]["land_cards"][f"land/{KIT}"]["answered"] = {"heads": "apex-zones@abc1234:left"}
        land, = [r for r in rows(held=held) if r["group"] == "land"]
        assert ": left by the user: takes main first once ticked" in land["what"][1]
        del held["wrnl"]["land_cards"]
        # left and clean: it lands only on the user's send, at its head now
        held["wrnl"].update(forecasts=[], left=[left])
        land, = [r for r in rows(held=held) if r["group"] == "land"]
        assert land["what"][1] == (f"apex-zones, on {BOX}, in Flume stream wrnl: left by you: lands only on your send of land/{KIT} at "
                                   f"d185a87, its head now; follows: the next card under land/{KIT} carries it")

    # How the kit's card stands for each bolt of its land row (crew-rail "Each bolt's land line says whether its card
    # carries, holds or follows it", design Decision 8).
    H = BOLT_HEAD

    @staticmethod
    def kit_card(heads, answered=None):
        return dict(card="req_k1", heads=plan.card_heads(heads), taking=plan.heads_taking(heads),
                    answered=None if answered is None else dict(at=NOW, answer="ticked", heads=answered))

    @pytest.mark.parametrize("bolt, head, can, card, sends, stand", [
        ("b", H, True, "waiting b@d185a87", {}, ("carries", None)),  # A bolt the open card carries
        ("b", "2222222" + "0" * 33, True, "waiting b@1111111", {}, ("carries", "1111111")),  # A bolt the card shows at an older head
        ("b", H, True, "answered b@d185a87", {}, ("holds",)),  # A bolt the user's send holds
        ("b", H, True, None, {"b": "d185a87"}, ("holds",)),  # A send kept on a closed card
        ("b", H, False, None, {"b": "d185a87"}, ("holds",)),  # held taking main in, on that send
        ("c", H, True, "answered b@d185a87", {}, ("follows", True)),  # A bolt proven since the send
        ("b", H, True, None, {}, ("follows", False)),  # A bolt no card carries yet
        ("b", H, False, None, {}, None),  # A bolt waiting on its verification
        ("b", H, True, "answered left", {}, ("follows", True)),  # left on the send, carried by the card after it
    ])
    def test_a_bolts_card_stand(self, bolt, head, can, card, sends, stand):
        kind, _, heads = (card or "").partition(" ")
        c = (self.kit_card(heads) if kind == "waiting" else self.kit_card("b@d185a87 x@d185a87", answered=heads if heads != "left" else "x@d185a87")
             if kind == "answered" else None)
        assert plan.card_stand(bolt, head, can, c, sends) == stand

    def land_line(self, land_cards=None, sends=None, **more):
        held = {"wrnl": dict({"batches": [], "closed": set(), "posts": set(), "due": set(), "unanswered": {}},
                             land_cards=land_cards or {}, sends=sends or {}, **more)}
        land, = [r for r in rows(held=held) if r["group"] == "land"]
        return land["what"][1]

    def test_each_bolt_line_ends_with_how_its_kits_card_stands_for_it(self):
        line = f"apex-zones, on {BOX}, in Flume stream wrnl: stays: can land on your send of land/{KIT}; "
        key = f"land/{KIT}"
        assert self.land_line({key: self.kit_card("apex-zones@d185a87")}) == line + f"carried by {key}, waiting on you"
        assert self.land_line({key: self.kit_card("apex-zones@1111111")}) == line + f"carried by {key} at 1111111, its head now d185a87, waiting on you"
        assert self.land_line({key: self.kit_card("apex-zones@d185a87", answered="apex-zones@d185a87")}) == line + f"held by your send on {key}: crew asks the runner to land it on that send"
        assert self.land_line(sends={key: {"apex-zones": "d185a87"}}) == line + f"held by your send on {key}: crew asks the runner to land it on that send"
        assert self.land_line({key: self.kit_card("other@d185a87", answered="other@d185a87")}) == line + f"follows: the card after {key}'s answered one carries it"
        assert self.land_line() == line + f"follows: the next card under {key} carries it"

    def test_a_bolt_whose_land_on_the_send_was_stopped_follows_and_is_held_by_no_send(self):
        """crew-rail "A bolt whose land on the send was stopped" (fix a-stopped-landing-puts-its-bolt-back-on-a-card):
        the user's send ticked apex-zones, and the runner stopped the land that send posted; the send is spent, so the
        card after the answered one carries it, and the line no longer says the send holds it."""
        key = f"land/{KIT}"
        spent = dict(self.kit_card("apex-zones@d185a87", answered="apex-zones@d185a87"), spent={"apex-zones"})
        line = (f"apex-zones, on {BOX}, in Flume stream wrnl: stays: can land on your send of land/{KIT}; "
                f"follows: the card after {key}'s answered one carries it")
        assert self.land_line({key: spent}) == line
        assert plan.card_stand("apex-zones", self.H, True, spent, {}) == ("follows", True)
        assert plan.card_stand("apex-zones", self.H, False, spent, {}) is None

    def test_a_bolt_a_spent_kept_send_held_is_held_by_no_send(self):
        """crew-rail "A send kept on a closed card whose land was stopped" and rail-cards "Proven again at a new head"
        (a-stopped-bolt-proven-again-lands, Decisions 2 and 4): land/switchboard-kit's answered card req_k1 closed keeping
        the user's send for apex-zones at d185a87, and the runner stopped the land of apex-zones that send posted. With no
        card open, its line says what stopped its last landing and that the next card carries it, not that the send holds
        it; the same land recorded waiting leaves the send holding it; and apex-zones, not marked to stay, proven at a new
        head after the stop, lands on proof, its line saying nothing of the send."""
        k, why = f"land/{KIT}", "flume refused the retry: fix--apex-zones-1 is live (203)"

        def record(outcome, at=BOLT_HEAD):
            entries = [dict(post("req_k1", k, by="wrnl-ops", minutes=1), Heads=f"apex-zones@{at[:7]}"),
                       dict(Act="card.answer", Card="req_k1", Key=k, By="wrnl-ops", Answer="approved", Heads=f"apex-zones@{at[:7]}", At=iso(9)),
                       dict(Act="bolt.submit", On=["bolt/apex-zones"], Card="req_k1", Head=at, Request="5", Outcome="asked"),
                       dict(Act="card.close", Card="req_k1", Key=k, By="wrnl-ops", Heads=f"apex-zones@{at[:7]}"),
                       dict(Act="bolt.submit", On=["bolt/apex-zones"], Head=at, Request="5", Outcome=outcome, Why=why)]
            return {"wrnl": plan.record_reading("wrnl", entries, the_plan(), NOW - datetime.timedelta(days=14))["held"]}
        line = f"apex-zones, on {BOX}, in Flume stream wrnl: stays: can land on your send of {k}"
        land, = [r for r in rows(held=record("stopped")) if r["group"] == "land"]
        assert land["what"][1] == (line + f"; its last landing at d185a87 was stopped, nothing of the bolt's: {why}; it lands on your "
                                   f"next send; follows: the next card under {k} carries it")
        assert "held by your send" not in land["what"][1]
        land, = [r for r in rows(held=record("waiting")) if r["group"] == "land"]
        assert land["what"][1].endswith(f"held by your send on {k}: crew asks the runner to land it on that send")
        found = [("wrnl", "WrenleyGroup/crew-state", "tip", unmarked())]
        land, = [r for r in plan.rail_rows(FLEET, found, survey(), [], {}, record("stopped", "1111111" + "0" * 33), runs(unmarked()))
                 if r["group"] == "land"]
        assert land["what"][1] == (f"apex-zones, on {BOX}, in Flume stream wrnl: lands on proof: crew asks the runner to land it in "
                                   "wrnl-ops's name at the next read of the rail on the main level's host")

    def test_a_bolt_that_cant_land_and_is_no_row_of_the_card_says_nothing_of_it(self):
        sv = survey()
        sv[BOX]["kits"]["/kit/main"]["bolts"]["apex-zones"]["head"] = "e" * 40
        held = {"wrnl": {"batches": [], "closed": set(), "posts": set(), "due": set(), "unanswered": {}, "land_cards": {}, "sends": {}}}
        land, = [r for r in rows(held=held, sv=sv) if r["group"] == "land"]
        assert land["what"][1].endswith("is no landing of its work that the runner reports")

    def test_the_record_reading_keeps_each_landings_cards_rows_answer_and_the_sends_kept(self):
        k = f"land/{KIT}"
        entries = [post("req_k0", k, by="wrnl-ops", minutes=1), dict(Act="card.close", Card="req_k0", Key=k, By="wrnl-ops", Heads="y@1111111"),
                   dict(post("req_k1", k, by="wrnl-ops", minutes=2), Heads="z@2222222"),
                   dict(Act="card.update", Card="req_k1", Key=k, By="wrnl-ops", Heads="z@2222222 w@3333333:main"),
                   dict(Act="card.answer", Card="req_k1", Key=k, By="wrnl-ops", Answer="ticked z", Heads="z@2222222", At=iso(1)),
                   post("req_p1", "proposal/1", minutes=2)]
        held = plan.record_reading("wrnl", entries, the_plan(), NOW - datetime.timedelta(days=14))["held"]
        assert held["land_cards"] == {k: dict(card="req_k1", heads=[("z", "2222222", False), ("w", "3333333", False)], taking={"w"},
                                              answered=dict(at=NOW - datetime.timedelta(minutes=1), answer="ticked z", heads="z@2222222"),
                                              spent=set())}
        assert held["sends"] == {k: {"y": "1111111"}}
        # z's land on req_k1's send stopped: the send is spent for z, which card_stand and unoffered read (send_spent)
        z = "2222222" + "0" * 33
        stop = [dict(Act="bolt.submit", On=["bolt/z"], Card="req_k1", Head=z, Request="5", Outcome="asked"),
                dict(Act="bolt.submit", On=["bolt/z"], Head=z, Request="5", Outcome="stopped", Why="a place on bolt/z is live")]
        held = plan.record_reading("wrnl", entries + stop, the_plan(), NOW - datetime.timedelta(days=14))["held"]
        assert held["land_cards"][k]["spent"] == {"z"}

    def test_the_record_reading_keeps_what_says_which_bolts_the_user_left(self):
        left = [dict(Act="landing.left", On=["kit/k"], Key="land/k", Heads="b@d185a87"), dict(Act="bolt.leave", On=["bolt/b"], Head="a" * 40)]
        submit = dict(Act="bolt.submit", On=["bolt/b"], Head="a" * 40)  # no word in a pane lands a bolt, so it lifts no mark
        assert plan.record_reading("wrnl", left + [submit, dict(Act="tell", On=["agent/x"])], the_plan(), NOW)["held"]["left"] == left

    def test_the_record_reading_keeps_the_forecasts_the_land_row_reads(self):
        e = dict(Act="forecast", On=["bolt/b"], Heads="bolt/b@d185a87 main@e4f5a6b", Paths="README.md")
        assert plan.record_reading("wrnl", [e, dict(Act="tell", On=["agent/x"])], the_plan(), NOW)["held"]["forecasts"] == [e]

    def test_a_bolt_lands_only_once_its_verification_is_green(self, monkeypatch):
        """merge-gate "A head that is no landing of the bolt's work": zone-one merged at the commit its place landed, and
        apex-zones' head another commit, so the row says why it can't land and offers nothing."""
        sv = survey()
        sv[BOX]["kits"]["/kit/main"]["bolts"]["apex-zones"]["head"] = "e" * 40
        land, = [r for r in rows(sv=sv) if r["group"] == "land"]
        assert land["what"][1] == (f"apex-zones, on {BOX}, in Flume stream wrnl: lands once its verification is green; now its head eeeeeee is no "
                                   "landing of its work that the runner reports")
        assert land["cmds"] == []

    def test_a_bolt_whose_head_is_its_take_main_fix_landed_beside_the_queue_can_land(self):
        """merge-gate "A take-main fix landed beside the queue": zone-one merged at f564d22, the record Flume holds for
        the runner after its tidy (tests/py/flume-0.20.0/landed-held.json), and the runner carries apex-zones' take-main
        fix landed at the bolt's head, which sluice landed beside its queue with nothing run: the bolt is green, naming
        the fix, and a row of its kit's landings card that can land, as any landing of its work."""
        import runner
        fix = (runner.REQUESTS + f"\nRequest: 1\nAct: launch\nHost: {BOX}\nWork: fix/apex-zones/take-main\nRepo: WrenleyGroup/{KIT}\n"
               "Kind: fix\nName: apex-zones--take-main\nBase: bolt/apex-zones\nStream: wrnl\nPriority: 1\nIntent: wrnl/apex-zones\n"
               "Recipient: wrnl/ops\nBrief: Take main in.\nDate: 2026-10-31T12:00:00Z\nBy: wrnl-ops\n")
        sv = survey()
        runs_ = runs(before=fix, at={"zone-one": "flume-0.20.0/landed-held"}, numbered={1: "landed"})
        st = plan.Stages(FLEET, the_plan(), sv, runs_, "wrnl")
        assert st.verification(the_plan().bolt("apex-zones"), BOLT_HEAD) == (
            "green", "its head d185a87 is apex-zones--take-main's landing, as the runner reports it")
        found = [("wrnl", "WrenleyGroup/crew-state", "tip", the_plan())]
        land, = [r for r in plan.rail_rows(FLEET, found, sv, [], {}, None, runs_) if r["group"] == "land"]
        assert land["what"][1] == f"apex-zones, on {BOX}, in Flume stream wrnl: stays: can land on your send of land/{KIT}" and land["bolts"][0]["can"] is True

    def test_a_bolt_whose_head_is_a_passed_landing_no_piece_names_can_land(self):
        """merge-gate "A passed landing at the head that no piece names" (record 0062 as amended 2026-11-10; signal
        2026-11-09-agentplot-design-9b1ec2dd/01): zone-one merged at f564d22, the record Flume holds for the runner
        after its tidy, and then a record's fix landed straight onto apex-zones as sluice's #70 at its head, its verdict
        passed: the bolt is green naming sluice's landing, and a row of its kit's landings card that can land; with no
        verdict at its head it is no row that can land."""
        sv = survey()
        runs_ = runs(at={"zone-one": "flume-0.20.0/landed-held"})
        found = [("wrnl", "WrenleyGroup/crew-state", "tip", the_plan())]
        bolt = sv[BOX]["kits"]["/kit/main"]["bolts"]["apex-zones"]
        bolt["head_landing"] = {"submissions": [], "results": []}
        land, = [r for r in plan.rail_rows(FLEET, found, sv, [], {}, None, runs_) if r["group"] == "land"]
        assert land["what"][1].endswith("is no landing of its work that the runner reports")
        bolt["head_landing"] = {"submissions": ["70"], "results": ["passed (3 run, 0 replayed)"]}
        st = plan.Stages(FLEET, the_plan(), sv, runs_, "wrnl")
        assert st.verification(the_plan().bolt("apex-zones"), BOLT_HEAD, bolt["head_landing"]) == (
            "green", "its head d185a87 is sluice's landing #70 on the bolt, which passed")
        land, = [r for r in plan.rail_rows(FLEET, found, sv, [], {}, None, runs_) if r["group"] == "land"]
        assert land["what"][1] == f"apex-zones, on {BOX}, in Flume stream wrnl: stays: can land on your send of land/{KIT}" and land["bolts"][0]["can"] is True

    def test_a_bolt_lands_only_once_every_units_latest_change_has_been_in_a_batch(self):
        held = {"wrnl": {"batches": [], "closed": set(), "posts": set(), "due": {"zone-one"}}}
        land, = [r for r in rows(held=held) if r["group"] == "land"]
        assert land["what"][1] == f"apex-zones, on {BOX}, in Flume stream wrnl: lands once zone-one has been in a batch, which is due for them" and land["cmds"] == []
        held["wrnl"]["due"] = None
        land, = [r for r in rows(held=held) if r["group"] == "land"]
        assert land["what"][1].endswith("whether every unit's latest change has been in a batch can't be told: wrnl/main could not be read")

    def test_a_bolt_lands_only_once_the_user_has_answered_each_batch_holding_a_units_latest_change(self):
        """briefs.12: the user, 2026-10-19, on card req_5ff4d31d: "Wait for my answer on the batch card"."""
        held = {"wrnl": {"batches": [(8, iso(10), [("zone-one", "swb-2", "abc1234")])], "closed": set(), "posts": set(), "due": set(),
                         "unanswered": {"zone-one": 8, "early": 7}}}
        land, = [r for r in rows(held=held) if r["group"] == "land"]
        assert land["what"][1:] == [f"apex-zones, on {BOX}, in Flume stream wrnl: lands once you have answered batch 8"] and land["cmds"] == []
        held["wrnl"]["unanswered"] = {}
        land, = [r for r in rows(held=held) if r["group"] == "land"]
        assert land["what"][1:] == [f"apex-zones, on {BOX}, in Flume stream wrnl: stays: can land on your send of land/{KIT}; follows: the next card under land/{KIT} carries it"] and land["cmds"] == []

    def test_a_landing_row_names_both_the_units_due_a_batch_and_the_batches_that_wait_on_the_user(self):
        p = plan.Plan(plan_text(bolts=[("apex-zones", KIT, "swb-2", "stays")], units=[(u, KIT, "apex-zones", []) for u in ("zone-one", "zone-two", "zone-three")]))
        sv, zones = survey(), ["zone-one", "zone-two", "zone-three"]
        sv[BOX]["kits"]["/kit/main"]["bolts"]["apex-zones"].update(changes=zones, archived=zones)
        held = {"wrnl": {"batches": [], "closed": set(), "posts": set(), "due": {"zone-one"}, "unanswered": {"zone-two": 8, "zone-three": 9}}}
        landed = runs(p, at={z: "landed" for z in zones})
        land, = [r for r in plan.rail_rows(FLEET, [("wrnl", "WrenleyGroup/crew-state", "tip", p)], sv, [], {}, held, landed) if r["group"] == "land"]
        assert land["what"][1:] == [f"apex-zones, on {BOX}, in Flume stream wrnl: lands once zone-one has been in a batch, which is due for them; "
                                    "lands once you have answered batches 8 and 9"]
        assert land["cmds"] == []

    def test_each_land_row_bolt_carries_what_it_waits_on(self):
        """bolt-teams "A started bolt waiting on the user is held under words naming what for" (Decision 2 of
        a-bolt-waiting-on-the-user-waits-under-words): apex-zones marked to stay and able to land waits on the user's
        send; kept by batch 5 alone, on their answer to it; not marked and under a hold on its kit, on the hold's lift;
        its verification not green, on nothing of theirs, as with a unit's change due a batch too."""
        land, = self.proof_rows(the_plan())
        assert land["bolts"][0]["wait"] == {"on": "send", "why": "stays", "hold": None}
        land, = self.proof_rows(the_plan(), unanswered={"zone-one": 5})
        assert (land["bolts"][0]["can"], land["bolts"][0]["wait"]) == (False, {"on": "batch", "batches": [5], "hold": None})
        land, = self.proof_rows(the_plan(), unanswered={"zone-one": 5}, due={"zone-one"})
        assert land["bolts"][0]["wait"] == {"on": "none"}
        kit = plan.Plan(unmarked().text() + "\n%rec: Hold\n\nKit: switchboard-kit\nWhy: Cutover\n")
        land, = self.proof_rows(kit)
        assert land["bolts"][0]["wait"] == {"on": "hold", "hold": {"kit": KIT, "why": "Cutover"}}
        land, = self.proof_rows(plan.Plan(the_plan().text() + "\n%rec: Hold\n\nKit: switchboard-kit\nWhy: Cutover\n"), unanswered={"zone-one": 5})
        assert land["bolts"][0]["wait"] == {"on": "batch", "batches": [5], "hold": {"kit": KIT, "why": "Cutover"}}
        sv = survey()
        sv[BOX]["kits"]["/kit/main"]["bolts"]["apex-zones"]["head_landing"] = {"submissions": [], "results": []}
        sv[BOX]["kits"]["/kit/main"]["bolts"]["apex-zones"]["head"] = "c" * 40
        held = {"wrnl": dict(self.HELD, unanswered={"zone-one": 5})}
        land, = [r for r in plan.rail_rows(FLEET, [("wrnl", "WrenleyGroup/crew-state", "tip", the_plan())], sv, [], {}, held, runs())
                 if r["group"] == "land"]
        assert (land["bolts"][0]["can"], land["bolts"][0]["wait"]) == (False, {"on": "none"})

    def test_a_land_row_bolt_whose_verification_cant_be_read_waits_on_what_crew_cant_tell(self):
        """bolt-teams, What crew can't read (read.1): its verification unknown, or whether its units' latest changes have
        been in a batch."""
        sv = survey()
        bolt = sv[BOX]["kits"]["/kit/main"]["bolts"]["apex-zones"]
        bolt.update(head="c" * 40, head_landing={"error": "git log of cccccccc failed"})
        land, = [r for r in plan.rail_rows(FLEET, [("wrnl", "WrenleyGroup/crew-state", "tip", the_plan())], sv, [], {},
                                           {"wrnl": dict(self.HELD)}, runs()) if r["group"] == "land"]
        wait = land["bolts"][0]["wait"]
        assert wait["on"] == "unknown" and wait["why"].startswith("its verification can't be read: its head ccccccc is no landing")
        assert wait["why"].endswith("git log of cccccccc failed")
        land, = self.proof_rows(the_plan(), due=None)
        assert land["bolts"][0]["wait"] == {"on": "unknown", "why": "whether every unit's latest change has been in a batch can't be told: "
                                                                     "wrnl/main could not be read"}

    def test_a_proposal_is_timed_by_its_entry_else_its_opened_date_and_waits_on_the_user_alone(self):
        p1, p2 = [r for r in rows([proposal(1), proposal(2)], times={("wrnl", "proposal/1"): NOW}) if r["group"] == "proposals"]
        assert (p1["at"], p1.get("date"), p2["date"]) == (NOW, None, "2026-10-12")
        assert p1["what"] == ["proposal 1 (wrnl), by chuck@mac-studio: The console gets bolt 1."]
        assert p2["what"] == ["proposal 2 (wrnl), by chuck@mac-studio: The console gets bolt 2."]
        assert p1["cmds"] == [("read", "crew plan proposed 1 --label wrnl"), ("open", "crew plan proposed 1 --label wrnl --open"),
                              ("answer", "crew plan approve 1 --label wrnl")]

    def test_a_batch_is_one_row_holding_every_unit_until_its_card_closes(self):
        units = [(f"u{c}", "swb-1", "abc1234") for c in "abcdefg"]
        held = {"wrnl": {"batches": [(2, iso(10), units)], "closed": set(), "posts": set(), "due": set()}}
        b, = [r for r in rows(held=held) if r["group"] == "batches"]
        assert (b["key"], b["what"]) == ("batch/2", ["batch 2 (wrnl): " + ", ".join(f"u{c} (swb-1)" for c in "abcdefg")])
        # crew-rail: a report on another host carries no open command, crit opening only what is on the rail's host
        assert b["cmds"] == [("answer", 'crew tell wrnl-planner "On batch 2: "')]
        held["wrnl"]["closed"] = {"batch/2"}
        assert not [r for r in rows(held=held) if r["group"] == "batches"]

    def test_a_batch_posted_as_cards_of_five_before_keeps_a_row_for_each_card_until_it_closes(self):
        units = [(f"u{c}", "swb-1", "abc1234") for c in "abcdefg"]
        held = {"wrnl": {"batches": [(3, iso(10), units)], "closed": {"batch/3-2"}, "posts": {"batch/3-1", "batch/3-2"}, "due": set()}}
        b, = [r for r in rows(held=held) if r["group"] == "batches"]
        assert (b["key"], b["what"][0]) == ("batch/3-1", "batch 3 (wrnl), card 1 of 2: ua (swb-1), ub (swb-1), uc (swb-1), ud (swb-1), ue (swb-1)")


class TestText:
    def test_the_rail_names_each_hold_it_asked(self):
        """bolt-teams, Two bolts at once: the rail's text names each hold the read asked of the runner, with its request
        and what the bolt waits on, and each drive whose holds' write was refused (Decision 5 of
        a-bolt-waiting-on-the-user-waits-under-words)."""
        waits = {"held": [dict(label="wrnl", bolt="apex-zones", request=52, form="send"), dict(label="wrnl", bolt="beta", request=53, form="batch"),
                          dict(label="wrnl", bolt="gamma", request=54, form="hold"), dict(label="wrnl", bolt="delta", request=55, form="end")],
                 "unheld": [dict(label="wrnl", why="wrnl/main took no write: the push was refused")]}
        out = text(rows(), waits=waits).splitlines()
        i = out.index("holds asked of the runner for bolts waiting on you:")
        assert out[i + 1:i + 5] == ["  apex-zones (wrnl): hold 52, waits on your send", "  beta (wrnl): hold 53, waits on your answer to a batch",
                                    "  gamma (wrnl): hold 54, waits on the hold's lift",
                                    "  delta (wrnl): hold 55, crew's hold ended: it waits on nothing of yours"]
        assert out[out.index("holds not asked:") + 1] == "  wrnl: wrnl/main took no write: the push was refused"
        out = text(rows(), waits={"held": [], "unheld": []})
        assert "holds asked" not in out and "holds not asked" not in out
        assert "holds asked" not in text(rows())
        other = plan.labels_of(dict(found=[], rows=[], cards=[], unread={}, waits={"held": waits["held"] + [dict(label="madswan", bolt="z", request=1, form="send")],
                                                                                    "unheld": []}), ["madswan"])
        assert other["waits"] == {"held": [dict(label="madswan", bolt="z", request=1, form="send")], "unheld": []}

    def test_with_nothing_waiting_each_group_says_none_in_order(self):
        out = text([])
        assert [l for l in out.splitlines() if l.isalpha()] == ["proposals", "cancels", "batches", "land", "operations"]
        assert out.count("\n  none") == 5 and "card:" not in out and "open cards whose row is gone" not in out and "swept" not in out

    def test_each_row_names_its_card_key_and_whether_a_card_is_open_whose_and_its_id(self):
        rs = rows([proposal(1)])
        out = text(rs, cards=[dict(label="wrnl", card="req_prop-1", key="proposal/1", by="wrnl-planner", host="mac-studio", at=NOW)])
        assert "    card:   proposal/1, open, asked by wrnl-planner (req_prop-1)" in out
        assert f"    card:   land/{KIT}, none open" in out

    def test_an_open_card_whose_row_is_gone_is_listed_with_the_host_whose_rail_read_closes_it(self):
        old = dict(label="wrnl", card="req_old-1", key="verify/checked/20260101-0000", by="swb-1-conductor", host=BOX, at=NOW)
        here = dict(old, card="req_old-2", key="proposal/9", by="wrnl-planner", host="mac-studio")
        stray = text(rows(), cards=[old, here]).split("open cards whose row is gone:\n")[1].splitlines()
        assert stray[0].endswith(f"verify/checked/20260101-0000 (wrnl), asked by swb-1-conductor on {BOX}")
        assert stray[1] == f"    left:   a rail read on {BOX} closes it, under that host's sign-in"
        assert stray[2].endswith("proposal/9 (wrnl), asked by wrnl-planner on mac-studio") and stray[3] == "    left:   a later rail read here closes it"
        assert "crew tell" not in "\n".join(stray)

    def test_a_row_names_its_owners_card_and_each_other_card_open_under_its_key_apart(self):
        """crew-rail "Two cards open under one row's key": as afterthought's proposal/508 of 2026-11-07, its planner's
        card and swancloud-planner's both open under it, here wrnl's."""
        rs = rows([proposal(508)])
        ours = dict(label="wrnl", card="req_51", key="proposal/508", by="wrnl-planner", host="mac-studio", at=NOW - datetime.timedelta(minutes=9))
        theirs = dict(ours, card="req_69", by="swancloud-planner", at=NOW)
        out = text(rs, cards=[ours, theirs])
        lines = out.splitlines()
        i = lines.index("    card:   proposal/508, open, asked by wrnl-planner (req_51)")
        assert lines[i + 1] == "    also:   req_69, swancloud-planner's, open under proposal/508, not the row's card"
        assert "asked by swancloud-planner" not in out
        alone = text(rs, cards=[theirs])
        assert "    card:   proposal/508, none open\n    also:   req_69, swancloud-planner's, open under proposal/508, not the row's card" in alone
        assert plan.row_cards([ours, theirs], rs[0]) == (ours, [theirs])

    # A card the user answered (crew-rail "A row whose card the user answered says whose act it waits on", design
    # Decision 3), its answer read from the run record as record_reading gives it.
    @staticmethod
    def answered(key, cid, by, answer, heads=None, minutes=5):
        at = NOW - datetime.timedelta(minutes=minutes)
        return dict(label="wrnl", card=cid, key=key, by=by, host="mac-studio", at=NOW - datetime.timedelta(minutes=60),
                    answered=dict(at=at, answer=answer, heads=heads)), f"{at.astimezone():%H:%M}"

    def test_a_landings_card_the_user_sent_says_when_what_and_that_it_waits_on_ops_to_land_them(self):
        """crew-rail "A landings card the user sent"."""
        k, hm = self.answered(f"land/{KIT}", "req_e9", "wrnl-ops", "ticked a and b", heads="a@1111111 b@2222222")
        out = text(rows(), cards=[k])
        assert f"    card:   land/{KIT}, answered {hm} (5m ago): ticked a and b; waits on the runner to land a and b (req_e9)" in out
        assert "open, asked by" not in out
        none, hm = self.answered(f"land/{KIT}", "req_e9", "wrnl-ops", "ticked none, left a")
        assert f"answered {hm} (5m ago): ticked none, left a; sent with no bolt ticked: waits on wrnl-ops to close it (req_e9)" in text(rows(), cards=[none])

    def test_a_landings_card_the_user_sent_names_only_the_bolts_it_still_waits_on(self):
        """crew-rail "A landings card some of whose bolts landed or were stopped" (fix
        a-stopped-landing-puts-its-bolt-back-on-a-card): the user ticked a, b and c; a landed and the runner stopped the
        land of b that send posted, so the card waits on the runner to land c alone; once c lands too, crew's next raise
        closes it."""
        k, _ = self.answered(f"land/{KIT}", "req_e9", "wrnl-ops", "ticked a, b and c", heads="a@1111111 b@2222222 c@3333333")
        b = "2222222" + "0" * 33
        entries = [did("bolt.land", 3, On=["bolt/a"], Repo=KIT),
                   did("bolt.submit", 4, On=["bolt/b"], Head=b, Request="5", Outcome="asked", Card="req_e9"),
                   did("bolt.submit", 2, On=["bolt/b"], Head=b, Request="5", Outcome="stopped", Why="a place on bolt/b is live")]
        assert plan.answered_waits(k, entries) == "waits on the runner to land c"
        assert plan.answered_waits(k, entries + [did("bolt.land", 1, On=["bolt/c"], Repo=KIT)]) == (
            "every bolt it ticked has landed or been stopped: crew's next raise closes it")
        # a bolt landed before the user answered is none of this send's
        assert plan.answered_waits(k, [did("bolt.land", 10, On=["bolt/a"], Repo=KIT)]) == "waits on the runner to land a, b and c"

    @pytest.mark.parametrize("answer, waits", [("approved", "waits on wrnl-planner to apply it"),
                                                ("ticked u1, left u2", "waits on wrnl-planner to apply it"),
                                                ("declined, with a note", "waits on wrnl-planner to act on it")])
    def test_a_proposals_card_answered_waits_on_the_planner(self, answer, waits):
        """crew-rail "A proposal's card approved on the phone"."""
        p57, hm = self.answered("proposal/57", "req_57", "wrnl-planner", answer)
        assert f"    card:   proposal/57, answered {hm} (5m ago): {answer}; {waits} (req_57)" in text(rows([proposal(57)]), cards=[p57])

    def test_a_batch_a_deploy_and_a_steps_card_answered_each_say_whose_act_they_wait_on(self, monkeypatch):
        """crew-rail "A batch's card tapped" and "A deploy whose word stands"."""
        b12, hm = self.answered("batch/12", "req_b12", "wrnl-planner", "answered with a note")
        d, _ = self.answered("deploy/srv", "req_d1", "wrnl-ops", "approved")
        s, _ = self.answered("op/srv/1", "req_s1", "wrnl-ops", "done")
        rs = [row("batch/12", "batches"), row("deploy/srv", "operations"), row("op/srv/1", "operations")]
        import ops
        monkeypatch.setattr(ops, "word_stands", lambda key, es: False)
        out = text(rs, cards=[b12, d, s])
        assert f"    card:   batch/12, answered {hm} (5m ago): answered with a note; waits on wrnl-planner to hand on its notes (req_b12)" in out
        assert f"    card:   deploy/srv, answered {hm} (5m ago): approved; waits on wrnl-ops to record your word (req_d1)" in out
        assert f"    card:   op/srv/1, answered {hm} (5m ago): done; waits on wrnl-ops to record it (req_s1)" in out
        monkeypatch.setattr(ops, "word_stands", lambda key, es: key == "deploy/srv")
        assert f"approved; your word stands: the deploy's end closes it (req_d1)" in text(rs, cards=[b12, d, s])

    def test_an_answered_question_and_record_card_wait_on_their_askers_and_not_on_the_user(self):
        """crew-rail "A question answered" and "A record card answered"."""
        q, hm = self.answered("ask/wrnl-design/sluice-who-claims", "req_q2", "wrnl-design", "picked a")
        rec, _ = self.answered("record/weir/0004", "req_r4", "wrnl-design", "approved")
        waiting = dict(label="wrnl", card="req_q3", key="ask/wrnl-ops/hold", by="wrnl-ops", host="mac-studio", at=NOW)
        out = text([], cards=[q, rec, waiting])
        asked = out.split("questions waiting on you:\n")[1].split("\n\n")[0]
        assert "req_q3" in asked and "req_q2" not in asked and "decision records waiting on you" not in out
        answered = out.split("answered, waiting on their askers:\n")[1].split("\n\n")[0].splitlines()
        assert [l[29:] for l in answered] == [
            f"ask/wrnl-design/sluice-who-claims (wrnl), asked by wrnl-design on mac-studio, answered {hm}: picked a; waits on wrnl-design to act on it",
            f"record/weir/0004 (wrnl), asked by wrnl-design on mac-studio, answered {hm}: approved; waits on wrnl-design to act on it"]

    def test_a_landings_card_left_as_the_user_answered_it_with_its_row_gone_waits_with_the_answered(self):
        k, hm = self.answered(f"land/{KIT}", "req_5f", "wrnl-ops", "approved", heads="a@1111111")
        logs = {"wrnl": [{"Act": "card.answer", "Card": "req_5f", "Heads": "a@1111111", "At": iso(5)}]}
        out = text([], cards=[k], logs=logs)
        assert out.split("answered, waiting on their askers:\n")[1].splitlines()[0][29:] == (
            f"land/{KIT} (wrnl), asked by wrnl-ops on mac-studio, answered {hm}: approved; waits on the runner to land a")
        assert "open cards whose row is gone" not in out

    def test_the_record_reading_gives_an_open_card_its_first_answer(self):
        entries = [post("req_57", "proposal/57", minutes=60), post("req_58", "proposal/58", minutes=60),
                   dict(Act="card.answer", Card="req_57", Key="proposal/57", Answer="approved", At=iso(5)),
                   dict(Act="card.answer", Card="req_57", Key="proposal/57", Answer="declined", At=iso(4)),
                   dict(Act="card.answer", Card="req_58", Key="proposal/58", Answer="approved", At=iso(3), Refused="x")]
        cards_ = {c["card"]: c for c in plan.record_reading("wrnl", entries, the_plan(), NOW - datetime.timedelta(days=14))["cards"]}
        assert cards_["req_57"]["answered"] == dict(at=NOW - datetime.timedelta(minutes=5), answer="approved", heads=None)
        assert "answered" not in cards_["req_58"]

    def test_a_stray_card_whose_close_was_refused_is_listed_with_the_refusals_words(self):
        """rail-cards "A card whose close was refused"."""
        b40 = dict(label="wrnl", card="req_b40", key="batch/40", by="wrnl-planner", host="mac-studio", at=NOW)
        refused = {"Act": "card.close", "Card": "req_b40", "Key": "batch/40", "By": "wrnl-planner", "At": iso(2),
                   "Refused": "Pending You refused the close: the service is down"}
        stray = text(rows(), cards=[b40], logs={"wrnl": [refused]}).split("open cards whose row is gone:\n")[1].splitlines()
        assert stray[1] == "    left:   its last close was refused: Pending You refused the close: the service is down"
        assert "closes it" not in "\n".join(stray)
        assert plan.last_close_refusal([refused, dict(refused, Refused=None)], "req_b40") is None

    def test_a_row_without_a_card_names_the_refusal_of_its_last_post(self):
        refused = {"Act": "card.post", "Key": "proposal/1", "On": ["proposal/1"], "By": "wrnl-planner", "At": iso(5),
                   "Refused": "Pending You refused post_request: Too many requests."}
        out = text(rows([proposal(1)]), logs={"wrnl": [refused]})
        assert "    card:   proposal/1, none open; its last post was refused: Pending You refused post_request: Too many requests." in out
        posted = dict(refused, Refused=None, Card="req_1")
        assert "    card:   proposal/1, none open\n" in text(rows([proposal(1)]), logs={"wrnl": [refused, posted]}) + "\n"

    def test_a_row_with_its_card_and_a_question_open(self):
        """The rail-cards scenario: proposal/4's card is open, the planner's, and swb-1-conductor's question is listed
        after the groups with its key, its asker and its age, and no words of the card's (record.3)."""
        p4 = dict(label="wrnl", card="req_p4", key="proposal/4", by="wrnl-planner", host=BOX, at=NOW)
        q1 = dict(label="wrnl", card="req_q1", key="ask/swb-1-conductor/hold-the-macs", on="agent/swb-1-conductor", by="swb-1-conductor",
                  host="mac-studio", at=NOW - datetime.timedelta(minutes=14))
        bare = dict(q1, card="req_q2", key=None, at=NOW - datetime.timedelta(minutes=5))
        out = text(rows([proposal(4)]), cards=[p4, q1, bare])
        assert "    card:   proposal/4, open, asked by wrnl-planner (req_p4)" in out
        asked = out.split("questions waiting on you:\n")[1].splitlines()
        assert [l[18:] for l in asked] == ["  14m      ask/swb-1-conductor/hold-the-macs (wrnl), asked by swb-1-conductor on mac-studio (req_q1)",
                                           "  5m       a question (wrnl), asked by swb-1-conductor on mac-studio (req_q2)"]
        assert "title" not in out and "open cards whose row is gone" not in out

    def test_one_drives_rail_of_a_read_of_two_is_the_rail_a_read_of_it_alone_gives(self):
        """The host's follower reads every drive on the host at once (the crew-board spec, Two drives on one
        host): each drive's rail is made from that one read, with nothing of the other's."""
        mine = rows([proposal(4)])
        theirs = [dict(r, label="swancloud", what=["swancloud's " + r["what"][0], *r["what"][1:]]) for r in rows([proposal(7)])]
        card = dict(label="swancloud", card="req_s7", key="proposal/7", by="swancloud-planner", host=BOX, at=NOW)
        ended = [dict(label="swancloud", host=BOX, key="proposal/7", unit=None, why="its row is gone", said="ended")]
        alone = text(mine)
        found = [("wrnl", "WrenleyGroup/crew-state", "tip", the_plan()), ("swancloud", "afterthought/crew-state", "tip2", the_plan())]
        both = dict(found=found, kits=kits_of(found), runs=dict(runs(), swancloud=runs()["wrnl"]),
                    rows=mine + theirs, cards=[card], sv=survey(), unread={"swancloud": {"swancloud/main": "unread"}}, ended=ended,
                    unchecked=[dict(label="swancloud", host=BOX, why="did not answer")],
                    swept={"done": [], "unswept": [dict(label="swancloud", why="this host can't ask through Pending You")]})
        assert plan.rail_text(FLEET, ["wrnl"], both, NOW) == alone
        assert "swancloud's" in plan.rail_text(FLEET, ["swancloud"], both, NOW) and "swancloud's" not in alone

    def test_a_read_that_swept_lists_each_card_it_closed_withdrew_or_posted_again_and_what_it_could_not_sweep(self):
        done = [dict(label="wrnl", key="proposal/4", card="req_p4", by="wrnl-planner", did="closed", words="its proposal was applied", new=None),
                dict(label="wrnl", key="land/y", card="req_l1", by="swb-1-conductor", did="withdrawn", words="its bolt was dropped", new=None),
                dict(label="wrnl", key=None, card="req_q1", by="crw-3-conductor", did="withdrawn", words="crw-3-conductor ended", new=None),
                dict(label="wrnl", key="proposal/17", card="req_1", by="wrnl-planner", did="lost", words="posted again as req_2", new="req_2")]
        out = text([], swept={"done": done, "unswept": [dict(label="wrnl", why="this host can't ask through Pending You")]})
        assert out.split("cards swept:\n")[1].split("\n\n")[0].splitlines() == [
            "  proposal/4 (wrnl), wrnl-planner's req_p4: closed: its proposal was applied",
            "  land/y (wrnl), swb-1-conductor's req_l1: withdrawn: its bolt was dropped",
            "  a question (wrnl), crw-3-conductor's req_q1: withdrawn: crw-3-conductor ended",
            "  proposal/17 (wrnl), wrnl-planner's req_1: lost: posted again as req_2"]
        assert out.endswith("cards not swept:\n  wrnl: this host can't ask through Pending You")

    def test_a_batch_crew_closed_with_no_card_is_named_so_beside_its_card_withdrawn(self):
        """review-batches, "Its card is already open": the read says both what it closed and the card it withdrew."""
        words = "its batch waits on nothing: x1 and x2 have landed"
        done = [dict(label="wrnl", key="batch/3", card=None, by="wrnl-planner", did="closed", words=words, new=None),
                dict(label="wrnl", key="batch/3", card="req_b3", by="wrnl-planner", did="withdrawn", words=words, new=None),
                dict(label="wrnl", key="proposal/5", card=None, by="wrnl-planner", did="left", words="its raise refused: x", new=None)]
        out = text([], swept={"done": done, "unswept": []})
        assert out.split("cards swept:\n")[1].splitlines() == [
            f"  batch/3 (wrnl), wrnl-planner, no card: closed: {words}",
            f"  batch/3 (wrnl), wrnl-planner's req_b3: withdrawn: {words}",
            "  proposal/5 (wrnl), wrnl-planner, no card: left: its raise refused: x"]

    def test_a_card_posted_again_under_its_rows_key_is_the_rows_and_the_older_is_listed_lost(self):
        """The rail-cards scenario: req_1 under proposal/17 read not found and the read posted req_2, so the row's card
        line names req_2, and req_1 is listed lost."""
        old = dict(label="wrnl", card="req_1", key="proposal/17", by="wrnl-planner", host="mac-studio", at=NOW)
        swept = {"done": [dict(label="wrnl", key="proposal/17", card="req_1", by="wrnl-planner", did="lost", words="posted again as req_2",
                               new="req_2")], "unswept": []}
        now = plan.swept_cards([old], swept, "mac-studio", NOW)
        assert [(c["card"], c["key"], c["by"], c["host"], c["on"]) for c in now] == [("req_2", "proposal/17", "wrnl-planner", "mac-studio", "proposal/17")]
        out = text(rows([proposal(17)]), cards=now, swept=swept)
        assert "    card:   proposal/17, open, asked by wrnl-planner (req_2)" in out and "req_1: lost: posted again as req_2" in out

    @pytest.mark.parametrize("key", ["record/atlas-kit/0021/abc1234", "record/atlas-kit/0021"])
    def test_a_decision_records_open_card_is_under_a_heading_of_its_own_with_no_command(self, key):
        rec = dict(label="wrnl", card="req_rec-1", key=key, by="wrnl-design", host="mac-studio", at=NOW)
        out = text([], cards=[rec])
        heads = [l for l in out.splitlines() if l and not l.startswith(" ")]
        assert heads[-1] == "decision records waiting on you:" and "open cards with no row" not in out
        assert out.splitlines()[-1].endswith(f"{key} (wrnl), asked by wrnl-design on mac-studio") and "questions" not in out

    def test_a_host_that_does_not_answer_is_named_and_a_stray_card_of_its_bolts_is_not_listed(self):
        sv = survey(ok=False)
        card = dict(label="wrnl", card="req_l-1", key="land/apex-zones/abc1234", by="swb-2-conductor", host="mac-studio", at=NOW)
        out = text(rows(sv=sv), cards=[card], sv=sv)
        assert f"{BOX} did not answer (ssh: connect to host timed out): its units and bolts may also wait on you" in out
        assert "open cards whose row is gone" not in out

    def test_a_read_that_swept_says_each_session_it_ended_and_each_host_it_could_not_check(self):
        out = text([], ended=[dict(key="proposal/1", unit=None, label="wrnl", host=BOX, why="its row is gone",
                                   said="ended proposal/1's reading, crit pid 42 on port 19432")],
                   unchecked=[dict(label="wrnl", host="mac-studio", why="did not answer (ssh: timed out)")])
        assert out.endswith(f"card sessions ended:\n  proposal/1 (wrnl) on {BOX}: its row is gone; ended proposal/1's reading, crit pid 42 on port 19432\n"
                            "card sessions not checked:\n  mac-studio (wrnl): did not answer (ssh: timed out)")


class TestTheBranchAlone:
    """card-sessions, "The host that closed a card is asleep": the rail reads the drive's run record from its
    branch alone, so a host that does not answer hides no card's post or close."""
    SV = {"macbook-pro": {"ok": False, "error": "ssh: connect to host macbook-pro port 22: Operation timed out"}}

    class AtNow(datetime.datetime):
        """The clock rail_record reads its window from, at NOW, so the cards posted at START stay inside it."""
        @classmethod
        def now(cls, tz=None):
            return NOW

    def read(self, monkeypatch, entries):
        monkeypatch.setattr(plan, "datetime", types.SimpleNamespace(**{**vars(datetime), "datetime": self.AtNow}))
        monkeypatch.setattr(crew, "on_machine", lambda *a, **k: pytest.fail(f"a host was asked for the run record: {a}"))
        monkeypatch.setattr(plan.record, "on_branch", lambda fleet, label, since, tips=None: entries)
        found = [("wrnl", "WrenleyGroup/crew-state", "tip", the_plan())]
        times, cards_, unread, _, held, _, _, logs = plan.rail_record(FLEET, found, [])
        return cards_, unread, held

    def test_a_card_the_planner_closed_on_a_host_that_does_not_answer_is_read_closed(self, monkeypatch):
        entries = [dict(post("req_1", "proposal/1"), Host="macbook-pro", Id="20261012T100000Z-000000-macbook-pro-1-1"),
                   dict(post("req_1", "proposal/1", act="card.close", minutes=1), Host="macbook-pro", Id="20261012T100100Z-000000-macbook-pro-1-2")]
        cards_, unread, held = self.read(monkeypatch, entries)
        assert (cards_, unread) == ([], {"wrnl": {}})
        assert plan.sweep_judgment("wrnl", {"proposal/1"}, cards_, unread["wrnl"], held["wrnl"]) == {"live": [], "blind": []}

    def test_a_question_posted_on_a_host_that_does_not_answer_is_still_listed(self, monkeypatch):
        # Posted an hour ago, since rail_record keeps the cards of the last CARD_DAYS days from today's date.
        at = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=1)
        entries = [dict(post("req_q1", None, by="swb-1-conductor"), Host="macbook-pro", At=at.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        Id=f"{at:%Y%m%dT%H%M%SZ}-000000-macbook-pro-1-1")]
        cards_, unread, _ = self.read(monkeypatch, entries)
        assert [c["card"] for c in plan.question_cards(cards_, unread)] == ["req_q1"]
        assert [c["card"] for c in plan.question_cards(cards_, {"wrnl": {"wrnl/main": "could not fetch"}})] == []


def post(card, key, by="wrnl-planner", minutes=0, act="card.post"):
    return {"Act": act, "Card": card, "Key": key, "On": [key], "By": by, "Host": "mac-studio",
            "At": (START + datetime.timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%SZ")}


class TestRecord:
    def read(self, entries):
        return plan.record_reading("wrnl", entries, the_plan(), START - datetime.timedelta(days=1))

    def test_a_card_is_open_from_its_post_until_its_close(self):
        r = self.read([post("req_1", "proposal/1"), post("req_1", "proposal/1", act="card.close", minutes=1)])
        assert (r["cards"], r["held"]["closed"]) == ([], {"proposal/1"})

    def test_a_follow_on_crew_withheld_opens_no_card_though_it_names_the_card_whose_answer_stands(self):
        """rail-cards "A follow-on with nothing changed is not posted": the withheld post names req_1, which stays closed."""
        stood = dict(post("req_1", "proposal/1", minutes=2), State="stands", Refused="Not posted: nothing has changed since …")
        r = self.read([post("req_1", "proposal/1"), post("req_1", "proposal/1", act="card.close", minutes=1), stood])
        assert r["cards"] == []

    def test_a_refused_close_leaves_its_card_open_and_a_lost_cards_close_leaves_its_row_for_its_card_posted_again(self):
        refused = dict(post("req_1", "batch/1", act="card.close", minutes=1), Refused="Pending You refused the close: x")
        r = self.read([post("req_1", "batch/1"), refused])
        assert ([c["card"] for c in r["cards"]], r["held"]["closed"]) == (["req_1"], set())
        lost = dict(post("req_1", "batch/1", act="card.close", minutes=1), State="lost")
        r = self.read([post("req_1", "batch/1"), lost, post("req_2", "batch/1", minutes=2)])
        assert ([c["card"] for c in r["cards"]], r["held"]["closed"]) == (["req_2"], set())

    def test_a_batch_card_posted_again_after_its_close_keeps_its_row_and_the_sweep_holds_it(self):
        units = [("zone-one", "swb-2", "abc1")]
        batch = {"Act": "review.batch", "Batch": "1", "Units": "zone-one:swb-2@abc1", "At": "2026-10-12T09:59:00Z", "On": []}
        closed = post("req_1", "batch/1", act="card.close", minutes=1)
        r = self.read([batch, post("req_1", "batch/1"), closed, post("req_2", "batch/1", minutes=2)])
        assert ([c["card"] for c in r["cards"]], r["held"]["closed"]) == (["req_2"], set())
        b, = [x for x in rows(held={"wrnl": r["held"]}) if x["group"] == "batches"]
        assert (b["key"], b["units"]) == ("batch/1", [u for u, *_ in units])
        j = TestSweepJudged().judged(rows=[b], cards_=[card("batch/1", "req_2", "wrnl-planner")])
        assert (j["held"], j["gone"]) == ([(card("batch/1", "req_2", "wrnl-planner"), b)], [])
        r = self.read([batch, post("req_1", "batch/1"), closed, post("req_2", "batch/1", minutes=2),
                       post("req_2", "batch/1", act="card.close", minutes=3)])
        assert r["held"]["closed"] == {"batch/1"} and not [x for x in rows(held={"wrnl": r["held"]}) if x["group"] == "batches"]

    def test_a_batch_that_waits_on_nothing_is_no_row_and_one_with_a_unit_still_waiting_is(self):
        """review-batches, "Every unit has landed" and "One unit still waits on the user"; rail-cards, "An old batch card
        whose units have landed": batch 1's unit has landed, batch 2's second card's units have landed and one of its
        first's has not, and batch 9 holds a unit that has neither landed nor been held again."""
        def batch(n, units, minutes):
            return {"Act": "review.batch", "Batch": str(n), "Units": " ".join(f"{u}:swb-2@{i:04x}" for i, u in enumerate(units)),
                    "At": f"2026-10-12T09:{minutes:02d}:00Z", "On": []}
        seven = [f"u{i}" for i in range(7)]
        entries = [batch(1, ["zone-one"], 0), batch(2, seven, 1), post("req_21", "batch/2-1"), post("req_22", "batch/2-2"),
                   batch(9, ["early", "stale"], 2),
                   {"Act": "bolt.land", "On": ["bolt/b"] + [f"unit/{u}" for u in ["zone-one", "early"] + seven[1:]], "At": "2026-10-12T10:30:00Z"}]
        r = self.read(entries)
        assert r["held"]["settled"] == {"batch/1": "its batch waits on nothing: zone-one has landed",
                                        "batch/2-2": "its batch waits on nothing: u5 and u6 have landed"}
        assert {"batch/1", "batch/2-2"} <= r["held"]["closed"]
        assert [x["key"] for x in rows(held={"wrnl": r["held"]}) if x["group"] == "batches"] == ["batch/2-1", "batch/9"]

    def test_a_batch_crew_recorded_read_in_its_session_has_no_row_and_its_card_held_elsewhere_is_left_as_a_stray(self):
        """review-batches, "Sent with no card on the main level's host": batch 1's card is held on mac-studio, and crew
        recorded it read on the box, so the rail no longer shows batch 1 nor raises its card; the older copy is open
        with no row, for mac-studio's rail read."""
        batch = {"Act": "review.batch", "Batch": "1", "Units": "zone-one:swb-2@abc1", "At": "2026-10-12T09:59:00Z", "On": []}
        read = {"Act": "batch.close", "Key": "batch/1", "On": ["batch/1"], "By": "wrnl-planner", "Host": BOX, "State": "read",
                "Outcome": "Read; no notes", "At": "2026-10-12T10:05:00Z"}
        r = self.read([batch, post("req_1", "batch/1"), read])
        assert "batch/1" in r["held"]["closed"] and [c["card"] for c in r["cards"]] == ["req_1"]
        assert not [x for x in rows(held={"wrnl": r["held"]}) if x["group"] == "batches"]
        assert plan.batch_facts(1, [batch, post("req_1", "batch/1"), read], "## zone-one (swb-2)\n\nIt zones.\n", {}) is None

    def test_a_card_its_owner_posts_again_under_a_key_replaces_the_older_but_another_agents_does_not(self):
        r = self.read([post("req_1", "proposal/1"), post("req_2", "proposal/1", minutes=1), post("req_9", "proposal/1", by="wrnl-design", minutes=2)])
        assert [c["card"] for c in r["cards"]] == ["req_2", "req_9"]

    def test_a_post_refused_by_crew_card_or_pending_you_is_no_card(self):
        """crew card post records a refused post as card.post with Refused and no Card or Key: the rail, and so the
        board's markers and the agents' views (code.8), see no card for it."""
        refused = {"Act": "card.post", "On": ["unit/v1"], "By": "swb-1-conductor", "Host": BOX, "At": "2026-10-12T10:00:00Z",
                   "Refused": "Pending You refused post_request: Approve requests give their risk in approve.risk."}
        r = self.read([refused, post("req_1", "batch/1", minutes=1), dict(refused, On=["batch/2"])])
        assert ([c["card"] for c in r["cards"]], r["held"]["posts"]) == (["req_1"], {"batch/1"})

    def test_a_proposal_is_timed_by_its_first_entry_and_no_bolt_by_a_give(self):
        """No team was given the bolt (the-team-machinery-leaves): an old bolt.give on the branch is read for nothing."""
        r = self.read([{"Act": "plan.propose", "On": ["proposal/1"], "At": "2026-10-12T10:00:00Z"},
                       {"Act": "plan.propose", "On": ["proposal/1"], "At": "2026-10-12T11:00:00Z"},
                       {"Act": "bolt.give", "On": ["bolt/apex-zones", "team/swb-2"], "At": "2026-10-12T11:00:00Z"}])
        assert r["times"] == {("wrnl", "proposal/1"): plan.utc("2026-10-12T10:00:00Z")} and "gives" not in r

    def test_while_a_host_of_the_record_does_not_answer_no_unit_is_known_due(self):
        held = plan.record_reading("wrnl", [], the_plan(), START, missing={"mac-studio": "x"})["held"]
        assert (held["due"], held["unanswered"]) == (None, None)

    def test_the_units_waiting_on_the_users_answer_to_their_batch_are_read_with_the_batches(self):
        made = {"Act": "stage.end", "Ended": "delivered", "On": ["stage/zone-one/construct", "unit/zone-one"], "Delivered": "unit/zone-one@abc1",
                "At": "2026-10-12T10:00:00Z"}
        batch = {"Act": "review.batch", "Batch": "8", "Units": "zone-one:swb-2@abc1", "At": "2026-10-12T10:10:00Z", "On": []}
        r = self.read([made, batch, post("req_8", "batch/8", minutes=11)])
        assert (r["held"]["due"], r["held"]["unanswered"]) == (set(), {"zone-one": 8})
        r = self.read([made, batch, post("req_8", "batch/8", minutes=11), post("req_8", "batch/8", act="card.close", minutes=12)])
        assert r["held"]["unanswered"] == {}

    def test_a_batch_answered_in_a_pane_has_no_row_and_the_bolt_it_held_is_offered_for_landing_as_after_a_tap(self):
        """review-batches, "The batch answered in a pane": batch 8 is apex-zones' only unanswered batch, and the user
        answered it in the planner's pane, its card still open on another host."""
        made = {"Act": "stage.end", "Ended": "delivered", "On": ["stage/zone-one/construct", "unit/zone-one"], "Delivered": "unit/zone-one@abc1",
                "At": "2026-10-12T10:00:00Z"}
        batch = {"Act": "review.batch", "Batch": "8", "Units": "zone-one:swb-2@abc1", "At": "2026-10-12T10:10:00Z", "On": []}
        answer = {"Act": "batch.answer", "On": ["batch/8"], "Key": "batch/8", "Batch": "8", "Chars": "17", "By": "wrnl-planner",
                  "From": ["session/s-1/u-1"], "At": "2026-10-12T10:20:00Z"}
        held = self.read([made, batch, post("req_8", "batch/8", minutes=11)])["held"]
        land, = [x for x in rows(held={"wrnl": held}) if x["group"] == "land"]
        assert land["what"][1:] == ["apex-zones, on chuck-herdr-alpha, in Flume stream wrnl: lands once you have answered batch 8"] and land["cmds"] == []
        r = self.read([made, batch, post("req_8", "batch/8", minutes=11), answer])
        assert ([c["card"] for c in r["cards"]], r["held"]["unanswered"]) == (["req_8"], {})
        rs = rows(held={"wrnl": r["held"]})
        assert not [x for x in rs if x["group"] == "batches"]
        land, = [x for x in rs if x["group"] == "land"]
        assert land["what"][1:] == [f"apex-zones, on chuck-herdr-alpha, in Flume stream wrnl: stays: can land on your send of land/{KIT}; follows: the next card under land/{KIT} carries it"] and land["cmds"] == []


def card(key, cid, by, host="mac-studio", minutes=0):
    return dict(label="wrnl", card=cid, key=key, on=cards.row_object(key or "") or f"agent/{by}", by=by, host=host,
                at=NOW - datetime.timedelta(minutes=minutes))


def did(e, minutes=30, **f):
    """A run-record entry of the drive, minutes before NOW."""
    return dict(f, Act=e, At=iso(minutes), Host="mac-studio", By=f.pop("By", "wrnl-planner"))


def row(key, group="proposals", label="wrnl"):
    return dict(group=group, label=label, key=key, at=NOW, what=[key], cmds=[])


OWNERS = {"proposal/4": ("wrnl-planner", "mac-studio"), "deploy/dev": ("wrnl-ops", "mac-studio"), "land/y": ("swb-1-conductor", BOX)}


class TestSweepJudged:
    def judged(self, rows=(), cards_=(), entries=(), blind=(), proposed=(4,), kits=(), kit_of=None, labels=None):
        return plan.sweep_judged("mac-studio", list(rows), list(cards_), list(entries), OWNERS, set(blind),
                                 None if proposed is None else set(proposed), NOW, kits=kits, kit_of=kit_of, labels=labels)

    # The drive was labelled wrenley and is labelled wrnl now: a label changed is a drive removed and another
    # added (record 0055, rejected; record 0058's decision 6, proposed), so wrenley's roles have left the fleet.
    LEFT = "{} left the fleet, so an answer here reaches nobody. "

    @pytest.mark.parametrize("owner, labels, left", [
        ("wrenley-ops", {"wrnl"}, True), ("wrenley-planner", {"wrnl"}, True), ("wrenley-design", {"wrnl"}, True),
        ("wrnl-ops", {"wrnl"}, False), ("wrnl-design", {"wrnl"}, False), ("foo-bar-ops", {"foo-bar"}, False), ("foo-bar-ops", {"foo"}, True),
        ("swb-1-conductor", {"wrnl"}, False), ("wrenley-operator", {"wrnl"}, False), ("chuck@mac-studio", {"wrnl"}, False), (None, {"wrnl"}, False)])
    def test_a_role_left_the_fleet_when_it_is_a_drive_roles_name_whose_label_the_teams_file_no_longer_has(self, owner, labels, left):
        assert cards.role_left(owner, labels) is left

    @pytest.mark.parametrize("key, stands, then", [
        ("deploy/dev", False, "The deploy is offered again in the name of the ops of the drive that holds dev now."),
        ("deploy/dev", True, "Your word on dev's deploy stands, and the deploy goes on."),
        ("op/dev/2", False, "The step on dev is recorded again by the drive that holds it now, its card in its ops's name."),
        (f"land/{KIT}", False, "Its landings are carded by the ops of the drive that holds them now."),
        ("proposal/508", False, "Proposal 508 is carded by the planner of the drive that holds it now."),
        ("batch/62", False, "Batch 62 is carded by the planner of the drive that holds it now."),
        ("record/atlas-kit/0021", False, "Record 0021 of atlas-kit is carded again with crew record by the design agent of the drive that holds it now.")])
    def test_a_card_whose_role_left_is_withdrawn_saying_how_whoever_holds_its_work_now_raises_it(self, key, stands, then):
        said = cards.left_said("wrenley-ops", key, stands)
        assert said == self.LEFT.format("wrenley-ops") + then
        assert "wrnl" not in said  # no drive is named as another's successor

    def test_a_card_of_crews_whose_role_left_the_fleet_is_judged_to_withdraw_and_cards_no_row(self):
        """rail-cards "A card whose role left the fleet is withdrawn": deploy/dev's card in wrenley-ops's name, and a
        record's in wrenley-design's, open on this host while the teams file labels the drive wrnl."""
        d, rec = card("deploy/dev", "req_d1", "wrenley-ops"), card("record/atlas-kit/0021", "req_r1", "wrenley-design")
        rows_ = [row("deploy/dev", "operations")]
        j = self.judged(rows=rows_, cards_=[d, rec], labels={"wrnl"})
        assert j["left_fleet"] == [(d, cards.left_said("wrenley-ops", "deploy/dev")), (rec, cards.left_said("wrenley-design", "record/atlas-kit/0021"))]
        assert (j["held"], j["gone"]) == ([], [])
        assert j["none"] == rows_  # a card in a name that left cards no row, so its row is posted in its owner's name

    def test_a_card_of_a_standing_role_is_judged_as_it_was(self):
        """rail-cards "The drive stays"."""
        d = card("deploy/dev", "req_d1", "wrnl-ops")
        rows_ = [row("deploy/dev", "operations")]
        j = self.judged(rows=rows_, cards_=[d], labels={"wrnl"})
        assert (j["left_fleet"], j["held"], j["none"]) == ([], [(d, rows_[0])], [])

    def test_a_question_and_a_conductors_card_are_no_drive_roles_and_with_no_labels_nothing_is_judged_left(self):
        """rail-cards "A question and a conductor's card are no drive role's"."""
        q, y = card("ask/wrenley-planner/hold", "req_q1", "wrenley-planner"), card("land/y", "req_l1", "swb-1-conductor")
        j = self.judged(cards_=[q, y], entries=[did("bolt.drop", On=["bolt/y"])], labels={"wrnl"})
        assert (j["left_fleet"], j["questions"], j["gone"]) == ([], [q], [(y, None, "its bolt was dropped")])
        d = card("deploy/dev", "req_d1", "wrenley-ops")
        assert self.judged(rows=[row("deploy/dev", "operations")], cards_=[d])["left_fleet"] == []

    def test_a_card_whose_role_left_and_whose_word_stands_says_its_deploy_goes_on(self):
        """rail-cards "A deploy whose word stands"."""
        d = card("deploy/dev", "req_d1", "wrenley-ops")
        word = [did("ops.offer", On=["env/dev"], Head="a" * 40, Base="none"), did("ops.approve", On=["env/dev"], Head="a" * 40)]
        j = self.judged(cards_=[d], entries=word, labels={"wrnl"})
        assert j["left_fleet"] == [(d, self.LEFT.format("wrenley-ops") + "Your word on dev's deploy stands, and the deploy goes on.")]

    def test_a_card_whose_role_left_and_whose_withdrawal_was_refused_lately_is_left_for_a_later_read(self):
        d = card("deploy/dev", "req_d1", "wrenley-ops")
        recent = [did("card.close", 5, Card="req_d1", Refused="Pending You refused the close: Too many requests.")]
        assert self.judged(cards_=[d], entries=recent, labels={"wrnl"})["left_fleet"] == []

    def test_a_rows_card_whose_row_is_gone_is_closed_with_its_events_outcome_or_withdrawn_with_why(self):
        p4, y = card("proposal/4", "req_p4", "wrnl-planner"), card("land/y", "req_l1", "swb-1-conductor")
        j = self.judged(cards_=[p4, y], entries=[did("plan.approve", On=["proposal/4"]), did("bolt.drop", On=["bolt/y"])])
        assert j["gone"] == [(p4, "its proposal was applied", None), (y, None, "its bolt was dropped")]
        assert (j["questions"], j["held"], j["none"]) == ([], [], [])

    @pytest.mark.parametrize("key, entries, why", [
        ("proposal/4", [{"Act": "plan.drop", "On": ["proposal/4"]}], (None, "its proposal was dropped")),
        ("proposal/4", [], (None, "its proposal is closed")),
        ("land/y", [{"Act": "bolt.land", "On": ["bolt/y"]}], ("its bolt landed", None)),
        ("land/y/abc1234", [{"Act": "bolt.land", "On": ["bolt/y"], "Refused": "x"}], (None, "its bolt no longer waits to land at abc1234")),
        ("verify/c/20261012-1200", [], (None, "a verify report has no card, its findings fixed in one round")),
        ("deploy/dev", [], (None, "its deploy no longer waits on your word")),
        ("op/dev/2", [], (None, "its step no longer waits on you")),
        ("batch/3", [], (None, "its batch no longer waits to be read")),
        ("batch/3", [{"Act": "review.batch", "Batch": "3", "Units": "x1:swb-1@aaa1", "At": iso(60), "On": []}, {"Act": "bolt.land", "On": ["bolt/b", "unit/x1"]}],
         (None, "its batch waits on nothing: x1 has landed"))])
    def test_why_a_rows_card_has_no_row_is_read_from_the_run_record(self, key, entries, why):
        assert plan.row_gone(key, entries) == why

    def test_a_batch_card_held_here_whose_batch_was_answered_in_a_pane_elsewhere_is_closed_answered(self):
        """review-batches, "The card on a host the main level has left": batch 13's card was posted from mac-studio, and
        the planner answered it in its pane on another host."""
        c = card("batch/13", "req_13", "wrnl-planner")
        answer = did("batch.answer", On=["batch/13"], Key="batch/13", Batch="13", Chars="28", From=["session/s-1/u-1"])
        j = self.judged(cards_=[c], entries=[did("review.batch", 60, Batch="13", Units="x1:swb-1@aaa1", On=[]), answer])
        assert j["gone"] == [(c, f"Answered in wrnl-planner's pane at {iso(30)[11:16]}Z", None)]

    def test_a_deploys_card_whose_word_stands_is_left_for_its_deploys_end_to_close_and_listed_as_no_stray(self):
        d = card("deploy/dev", "req_d1", "wrnl-ops")
        word = [did("ops.offer", On=["env/dev"], Head="a" * 40, Base="none"), did("ops.approve", On=["env/dev"], Head="a" * 40)]
        assert self.judged(cards_=[d], entries=word)["gone"] == []
        assert "open cards whose row is gone" not in text(rows(), cards=[d], logs={"wrnl": word})
        ended = word + [did("ops.deploy", On=["env/dev"], Head="a" * 40, Phase="end", Outcome="ok")]
        assert self.judged(cards_=[d], entries=ended)["gone"] == [(d, None, "its deploy no longer waits on your word")]
        assert "deploy/dev (wrnl), asked by wrnl-ops on mac-studio" in text(rows(), cards=[d], logs={"wrnl": ended})

    def test_a_deploys_card_whose_word_a_newer_deploys_end_spent_is_no_longer_left_for_its_deploy(self):
        """deploy/macbook-pro and deploy/mac-studio, 2026-10-26 to 31, open as the agent's turn after newer deploys of
        both ended (signal 2026-10-31-swancloud-ops-edced2f9/01)."""
        d = card("deploy/dev", "req_d1", "wrnl-ops")
        spent = [did("ops.offer", 40, On=["env/dev"], Head="a" * 40, Base="none"), did("ops.approve", 30, On=["env/dev"], Head="a" * 40),
                 did("ops.deploy", 20, On=["env/dev"], Head="b" * 40, Phase="start"),
                 did("ops.deploy", 10, On=["env/dev"], Head="b" * 40, Phase="end", Outcome="ok")]
        assert self.judged(cards_=[d], entries=spent)["gone"] == [(d, None, "its deploy no longer waits on your word")]

    def test_only_the_cards_posted_on_this_host_are_judged_and_a_decision_records_only_once_it_is_settled(self):
        there = card("proposal/4", "req_p4", "wrnl-planner", host=BOX)
        rec = card("record/atlas-kit/0021", "req_r1", "wrnl-design")
        assert self.judged(cards_=[there, rec]) == {"gone": [], "questions": [], "held": [], "none": [], "again": [], "settled": [],
                                                    "unread": [], "left_fleet": [], "records": [rec], "waiting_on_owner": [], "moved": [], "claims": []}
        proposed = [did("record.proposed", On=["record/atlas-kit/0021"], Commit=["WrenleyGroup/atlas-kit@" + "a" * 40], By="wrnl-design")]
        assert self.judged(cards_=[rec], entries=proposed)["gone"] == []

    def test_a_decision_records_card_under_either_key_form_is_closed_at_its_status_wherever_crew_record_ran(self):
        """swancloud's record 0029, rejected on 2026-10-22 by crew record on deneb, whose card the design agent had
        posted on mac-studio before record 0031 under record/swancloud/0029/5eba218, which stayed open: the sweep on
        the card's host closes it, and one under record 0031's key, at the record's last status."""
        old, new = card("record/atlas-kit/0021/5eba218", "req_r0", "wrnl-design"), card("record/atlas-kit/0021", "req_r1", "wrnl-design")
        other = card("record/atlas-kit/0022", "req_r2", "wrnl-design")
        status = [did("record.proposed", 60, On=["record/atlas-kit/0021"], By="wrnl-design"),
                  dict(did("record.rejected", On=["record/atlas-kit/0021"], Commit=["WrenleyGroup/atlas-kit@447980bd615c"], By="wrnl-design"),
                       Host=BOX)]
        assert self.judged(cards_=[old, new, other], entries=status)["gone"] == [(old, "Rejected at 447980b", None), (new, "Rejected at 447980b", None)]
        again = status + [did("record.proposed", 10, On=["record/atlas-kit/0021"], By="wrnl-design")]
        assert self.judged(cards_=[old, new], entries=again)["gone"] == []
        refused = status + [did("card.close", 5, Card="req_r0", Refused="Pending You refused the close: Too many requests.")]
        assert self.judged(cards_=[old, new], entries=refused)["gone"] == [(new, "Rejected at 447980b", None)]

    @pytest.mark.parametrize("key, entries, outcome", [
        ("record/atlas-kit/0021", [], None),
        ("record/atlas-kit/0021/abc1234", [{"Act": "record.accepted", "On": ["record/atlas-kit/0021"], "Commit": ["r@0123456789"]}], "Accepted at 0123456"),
        ("record/atlas-kit/0021", [{"Act": "record.accepted", "On": ["record/atlas-kit/0021"], "Commit": []}], "Accepted"),
        ("record/atlas-kit/0021", [{"Act": "record.rejected", "On": ["record/atlas-kit/0021"], "Commit": ["r@0123456789"], "Refused": "x"}], None),
        ("record/atlas-kit/0021", [{"Act": "record.rejected", "On": ["record/atlas-kit/0022"], "Commit": ["r@0123456789"]}], None)])
    def test_a_records_status_is_read_from_the_run_record_under_either_key_form(self, key, entries, outcome):
        assert plan.record_settled(key, entries) == outcome

    def test_a_question_is_asked_after_and_a_rows_card_with_its_row_checked(self):
        q, p4 = card(None, "req_q1", "crw-3-conductor"), card("proposal/4", "req_p4", "wrnl-planner")
        j = self.judged(rows=[row("proposal/4")], cards_=[q, p4])
        assert (j["questions"], j["held"], j["gone"]) == ([q], [(p4, row("proposal/4"))], [])

    def test_a_row_with_no_card_open_on_any_host_is_posted_where_its_owner_runs_and_in_record_0031s_key_form_alone(self):
        rows_ = [row("proposal/4"), row("deploy/dev", "operations"), row("land/y", "land"), row("deploy/dev/abc1234", "operations")]
        assert self.judged(rows=rows_)["none"] == [row("proposal/4"), row("deploy/dev", "operations")]
        assert self.judged(rows=rows_, cards_=[card("proposal/4", "req_p4", "wrnl-planner", host=BOX)])["none"] == [row("deploy/dev", "operations")]

    def test_a_row_whose_follow_on_crew_withheld_is_raised_by_no_sweep_until_an_event_posts_its_card(self):
        """rail-cards "The sweep meets a withheld card": proposal 4's follow-on was withheld, the answer on req_p3
        standing, an hour ago; the sweep raises nothing for its row, and once a card is posted under its key, or Pending
        You refused one an event raised, the row is the sweep's again."""
        answered = [did("card.post", 120, Key="proposal/4", Card="req_p3"), did("card.close", 90, Key="proposal/4", Card="req_p3", State="closed")]
        stood = did("card.post", 60, Key="proposal/4", Card="req_p3", State="stands", Refused="Not posted: nothing has changed since …")
        rows_ = [row("proposal/4"), row("deploy/dev", "operations")]
        assert self.judged(rows=rows_, entries=answered + [stood])["none"] == [row("deploy/dev", "operations")]
        assert self.judged(rows=rows_, entries=answered)["none"] == rows_
        refused = did("card.post", 30, Key="proposal/4", Refused="Pending You refused post_request: x")
        assert self.judged(rows=rows_, entries=answered + [stood, refused])["none"] == rows_
        theirs = dict(stood, By="crw-1-conductor")
        assert self.judged(rows=rows_, entries=answered + [theirs])["none"] == rows_

    def test_a_card_or_row_whose_last_close_or_post_was_refused_lately_is_left_for_a_later_read(self):
        p4 = card("proposal/4", "req_p4", "wrnl-planner")
        recent = [did("card.close", 5, Card="req_p4", Refused="Pending You refused the close: Too many requests."),
                  did("card.post", 5, Key="deploy/dev", Refused="Pending You refused post_request: x")]
        assert self.judged(rows=[row("deploy/dev", "operations")], cards_=[p4], entries=recent) == {"gone": [], "questions": [], "held": [], "none": [],
                                                                                                "again": [], "settled": [], "unread": [], "left_fleet": [],
                                                                                                "records": [], "waiting_on_owner": [], "moved": [], "claims": []}
        old = [dict(e, At=iso(plan.CARD_RETRY // 60 + 1)) for e in recent]
        j = self.judged(rows=[row("deploy/dev", "operations")], cards_=[p4], entries=old)
        assert ([c for c, *_ in j["gone"]], j["none"]) == ([p4], [row("deploy/dev", "operations")])

    # Whether a card stands without its reading, and was last tried ten minutes ago or more (card-sessions "Each rail
    # read tries the reading of a waiting card on this host that stands without it").
    UNREAD = "crit gave batch/3's session no link within 10 seconds, so crew ended it"

    def test_a_card_posted_without_its_reading_stands_so_and_is_due_a_try_ten_minutes_on(self):
        posted = [did("card.post", 20, Key="batch/3", Card="req_b3", Unread=self.UNREAD)]
        assert plan.reading_unread(posted, "batch/3", "req_b3", NOW)
        assert not plan.reading_unread([dict(posted[0], At=iso(5))], "batch/3", "req_b3", NOW)
        assert plan.reading_unread([dict(posted[0], At=iso(5))], "batch/3", "req_b3")
        assert not plan.reading_unread(posted, "batch/3", "req_b9", NOW)

    def test_a_later_change_carrying_the_link_clears_it(self):
        entries = [did("card.post", 20, Key="batch/3", Card="req_b3", Unread=self.UNREAD), did("card.update", 15, Key="batch/3", Card="req_b3")]
        assert not plan.reading_unread(entries, "batch/3", "req_b3", NOW) and not plan.reading_unread(entries, "batch/3", "req_b3")
        assert plan.reading_unread(entries + [did("card.update", 12, Key="batch/3", Card="req_b3", Unread=self.UNREAD)], "batch/3", "req_b3", NOW)

    def test_a_refused_try_restarts_the_ten_minutes_and_a_done_one_changes_nothing(self):
        posted = did("card.post", 20, Key="batch/3", Card="req_b3", Unread=self.UNREAD)
        tried = did("card.reading", 5, Key="batch/3", Card="req_b3", Refused=self.UNREAD)
        assert not plan.reading_unread([posted, tried], "batch/3", "req_b3", NOW)
        assert plan.reading_unread([posted, dict(tried, At=iso(11))], "batch/3", "req_b3", NOW)
        assert plan.reading_unread([posted, did("card.reading", 5, Key="batch/3", Card="req_b3")], "batch/3", "req_b3", NOW)
        opened = did("card.post", 20, Key="batch/3", Card="req_b3")
        assert plan.reading_unread([opened, dict(tried, At=iso(11))], "batch/3", "req_b3", NOW)

    def test_a_refused_post_or_change_changes_nothing(self):
        posted = did("card.post", 20, Key="batch/3", Card="req_b3", Unread=self.UNREAD)
        refused = did("card.update", 5, Key="batch/3", Card="req_b3", Refused="Pending You refused update_request: x")
        assert plan.reading_unread([posted, refused], "batch/3", "req_b3", NOW)
        assert not plan.reading_unread([did("card.post", 20, Key="batch/3", Card="req_b3"), dict(refused, Unread=self.UNREAD)],
                                       "batch/3", "req_b3")

    def test_a_batchs_a_proposals_or_a_landings_card_standing_without_its_reading_ten_minutes_is_tried_and_no_other_card(self):
        """card-sessions "A landing card raised without its reading" and "A landing card on another host"."""
        b3, p4, y = card("batch/3", "req_b3", "wrnl-planner"), card("proposal/4", "req_p4", "wrnl-planner"), card("land/y", "req_l1", "swb-1-conductor")
        d = card("deploy/dev", "req_d1", "wrnl-ops")
        unread = [did("card.post", 20, Key=c["key"], Card=c["card"], Unread=self.UNREAD) for c in (b3, p4, y, d)]
        rows_ = [row("batch/3", "batches"), row("proposal/4"), row("land/y", "land"), row("deploy/dev", "operations")]
        assert self.judged(rows=rows_, cards_=[b3, p4, y, d], entries=unread)["unread"] == [(b3, rows_[0]), (p4, rows_[1]), (y, rows_[2])]
        assert self.judged(rows=rows_, cards_=[b3, p4, y, d], entries=[dict(e, At=iso(5)) for e in unread])["unread"] == []
        assert self.judged(rows=rows_, cards_=[dict(b3, host=BOX), dict(y, host=BOX)], entries=unread)["unread"] == []
        tried = did("card.reading", 5, Key="land/y", Card="req_l1", Refused=self.UNREAD)
        assert self.judged(rows=rows_, cards_=[y], entries=unread + [tried])["unread"] == []

    def test_a_land_card_of_a_bolt_whose_teams_host_did_not_answer_is_left(self):
        assert self.judged(cards_=[card("land/y", "req_l1", "swb-1-conductor")], blind={"y"})["gone"] == []

    def test_a_proposals_card_is_withdrawn_only_on_a_plan_read_at_or_past_the_commit_it_was_raised_at(self):
        """A rail read that fetched the plan before the planner's proposal 5 was written, and read the planner's
        host's card.post for it after: the card has no row on that read, which holds no proposal 5, so it is left,
        its proposal open; a read that holds proposal 5 with no row for it withdraws it."""
        p5 = card("proposal/5", "req_p5", "wrnl-planner")
        assert self.judged(cards_=[p5], proposed={1, 2, 3, 4}) == {"gone": [], "questions": [], "held": [], "none": [], "again": [],
                                                                    "settled": [], "unread": [], "left_fleet": [], "records": [],
                                                                    "waiting_on_owner": [], "moved": [], "claims": []}
        assert self.judged(cards_=[p5], proposed=None)["gone"] == []
        assert self.judged(cards_=[p5], proposed={4, 5})["gone"] == [(p5, None, "its proposal is closed")]
        assert self.judged(rows=[row("proposal/5")], cards_=[p5], proposed={4, 5})["held"] == [(p5, row("proposal/5"))]

    @pytest.mark.parametrize("key, proposed, older", [
        ("proposal/5", {4}, True), ("proposal/5", None, True), ("proposal/5", {4, 5, 6}, False),
        ("land/y", set(), False), ("batch/5", None, False), (None, None, False)])
    def test_a_plan_read_is_older_than_a_proposals_card_when_it_holds_no_proposal_by_its_keys_number(self, key, proposed, older):
        assert plan.older_than_card(key, proposed) is older

    MOVED = {"batch/13": ("wrnl-planner", BOX), "proposal/13": ("wrnl-planner", BOX), f"land/{KIT}": ("wrnl-ops", BOX),
             "deploy/dev": ("wrnl-ops", BOX), "op/dev/2": ("wrnl-ops", BOX)}
    B13 = did("card.post", 60, Card="req_b13", Key="batch/13", On=["batch/13"])
    LOST = did("card.close", 50, Card="req_b13", Key="batch/13", On=["batch/13"], State="lost", Outcome="lost to its owner: Not found")

    def moved(self, here, entries, cards_=(), rows_=(row("batch/13", "batches"),)):
        """The sweep's judgment of batch 13, the drive's main level now on the box, read on here."""
        return plan.sweep_judged(here, list(rows_), list(cards_), list(entries), self.MOVED, set(), {13}, NOW)

    def test_a_batch_whose_card_is_held_on_another_host_is_posted_again_where_the_main_level_runs_and_nowhere_else(self):
        """rail-cards, "The main level moved to another host" and "Read on another host": batch 13's card, posted on
        mac-studio and never closed, is open there, and the main level runs on the box."""
        b13, r = card("batch/13", "req_b13", "wrnl-planner"), row("batch/13", "batches")
        j = self.moved(BOX, [self.B13], [b13])
        assert (j["again"], j["none"], j["held"], j["gone"]) == ([(r, "req_b13")], [], [], [])
        j = self.moved("mac-studio", [self.B13], [b13])
        assert (j["again"], j["none"]) == ([], [])

    def test_a_batch_whose_card_was_lost_to_the_planner_on_another_host_is_posted_again_and_not_as_a_row_with_none(self):
        """rail-cards, "Lost to the planner on the host it was posted from"."""
        r = row("batch/13", "batches")
        j = self.moved(BOX, [self.B13, self.LOST])
        assert (j["again"], j["none"]) == ([(r, "req_b13")], [])
        newer = dict(did("card.post", 40, Card="req_b14", Key="batch/13", On=["batch/13"]), Host=BOX)
        j = self.moved(BOX, [self.B13, self.LOST, newer], [card("batch/13", "req_b14", "wrnl-planner", host=BOX)])
        assert (j["again"], j["none"], j["held"]) == ([], [], [(card("batch/13", "req_b14", "wrnl-planner", host=BOX), r)])

    # Every other row's card held or lost so, each in its owner's name (rail-cards, "A proposal's card left on the host
    # the main level left", "A deploy's and a step's card left behind", "A landings card left on the host the main level
    # left").
    STRANDED = [("proposal/13", "proposals", "wrnl-planner"), (f"land/{KIT}", "land", "wrnl-ops"),
                ("deploy/dev", "operations", "wrnl-ops"), ("op/dev/2", "operations", "wrnl-ops")]

    @pytest.mark.parametrize("key, group, by", STRANDED)
    def test_a_rows_card_held_on_another_host_is_posted_again_where_its_owner_runs(self, key, group, by):
        r, cid = row(key, group), "req_" + key.replace("/", "_")
        held = dict(self.B13, Card=cid, Key=key, On=[cards.row_object(key)], By=by)
        j = self.moved(BOX, [held], [card(key, cid, by)], [r])
        assert (j["again"], j["none"], j["held"], j["gone"]) == ([(r, cid)], [], [], [])

    @pytest.mark.parametrize("key, group, by", STRANDED)
    def test_a_rows_card_lost_to_its_owner_on_another_host_is_posted_again_and_not_as_a_row_with_none(self, key, group, by):
        r, cid = row(key, group), "req_" + key.replace("/", "_")
        held = dict(self.B13, Card=cid, Key=key, On=[cards.row_object(key)], By=by)
        j = self.moved(BOX, [held, dict(self.LOST, Card=cid, Key=key, On=[cards.row_object(key)], By=by)], rows_=[r])
        assert (j["again"], j["none"]) == ([(r, cid)], [])

    def test_a_rows_card_held_on_its_owners_own_host_is_posted_again_by_no_read_on_another(self):
        """rail-cards, "Read on another host": every row's owner runs on mac-studio, where each card was posted, and the
        rail is read on the box."""
        rows_ = [row(k, g) for k, g, _ in self.STRANDED] + [row("batch/13", "batches")]
        entries = [dict(self.B13, Card="req_" + k.replace("/", "_"), Key=k, On=[cards.row_object(k)], By=by) for k, _, by in self.STRANDED]
        lost = [dict(self.LOST, Card=e["Card"], Key=e["Key"], On=e["On"], By=e["By"]) for e in entries]
        home = {k: (by, "mac-studio") for k, (by, _) in self.MOVED.items()}
        for es in (entries + [self.B13], entries + lost + [self.B13, self.LOST]):
            j = plan.sweep_judged(BOX, rows_, [], es, home, set(), {13}, NOW)
            assert (j["again"], j["none"]) == ([], [])

    def test_a_batch_whose_last_post_was_refused_lately_is_left_for_a_later_read(self):
        refused = did("card.post", 5, Key="batch/13", On=["batch/13"], Refused="Pending You refused post_request: x")
        assert self.moved(BOX, [self.B13, refused], [card("batch/13", "req_b13", "wrnl-planner")])["again"] == []
        assert self.moved(BOX, [self.B13, dict(refused, At=iso(plan.CARD_RETRY // 60 + 1))])["again"] == [(row("batch/13", "batches"), "req_b13")]

    # Record 21's card, posted from mac-studio in the design agent's name once crew record recorded it proposed there.
    R21 = [did("record.proposed", 70, On=["record/atlas-kit/0021"], By="wrnl-design", Commit=["WrenleyGroup/atlas-kit@" + "a" * 40]),
           did("card.post", 60, Card="req_r21", Key="record/atlas-kit/0021", On=["record/atlas-kit/0021"], By="wrnl-design")]
    RECORD = dict(label="wrnl", key="record/atlas-kit/0021", group="records", alternatives=False)

    def recorded(self, here, entries, cards_=()):
        return plan.sweep_judged(here, [], list(cards_), list(entries), {}, set(), set(), NOW, design=("wrnl-design", BOX))["again"]

    def test_a_still_proposed_records_card_held_on_another_host_is_posted_again_where_the_design_agent_runs(self):
        """rail-cards, "A record's card left on the host the main level left"."""
        assert self.recorded(BOX, self.R21, [card("record/atlas-kit/0021", "req_r21", "wrnl-design")]) == [(self.RECORD, "req_r21")]
        lost = did("card.close", 50, Card="req_r21", Key="record/atlas-kit/0021", On=["record/atlas-kit/0021"], State="lost", By="wrnl-design")
        assert self.recorded(BOX, self.R21 + [lost]) == [(self.RECORD, "req_r21")]

    def test_a_record_raised_with_alternatives_is_judged_so(self):
        """rail-cards, "A record raised with alternatives"."""
        raised = [dict(self.R21[0], Form="alternatives"), self.R21[1]]
        assert self.recorded(BOX, raised) == [(dict(self.RECORD, alternatives=True), "req_r21")]

    @pytest.mark.parametrize("then", [
        did("record.accepted", 40, On=["record/atlas-kit/0021"], By="wrnl-design", Commit=["WrenleyGroup/atlas-kit@" + "b" * 40]),
        did("record.rejected", 40, On=["record/atlas-kit/0021"], By="wrnl-design", Commit=[]),
        did("record.proposed", 40, On=["record/atlas-kit/0021"], By="wrnl-design", State="settled in the pane"),
        did("card.post", 5, Key="record/atlas-kit/0021", On=["record/atlas-kit/0021"], By="wrnl-design", Refused="Pending You refused post_request: x"),
        dict(did("card.post", 40, Card="req_r22", Key="record/atlas-kit/0021", On=["record/atlas-kit/0021"], By="wrnl-design"), Host=BOX)])
    def test_a_record_settled_since_settled_in_the_pane_posted_lately_or_posted_here_is_not(self, then):
        """rail-cards, "A record settled since"."""
        assert self.recorded(BOX, self.R21 + [then]) == []

    def test_a_record_with_no_status_recorded_under_another_key_or_read_on_another_host_is_not(self):
        assert self.recorded(BOX, self.R21[1:]) == []
        old = [dict(e, Key="record/atlas-kit/0021/5eba218") if e["Act"] == "card.post" else e for e in self.R21]
        assert self.recorded(BOX, old) == []
        assert self.recorded("mac-studio", self.R21) == []
        assert plan.sweep_judged(BOX, [], [], self.R21, {}, set(), set(), NOW)["again"] == []

    def test_an_old_card_of_a_bolts_own_is_withdrawn_as_a_row_of_its_kits_card(self):
        """rail-cards "A card from before": the conductor's land/y, swept on its host, while y waits to land."""
        y = card("land/y", "req_l1", "swb-1-conductor")
        j = self.judged(cards_=[y], kits=("crew",), kit_of={"y": "crew"})
        assert j["gone"] == [(y, None, "y is now a row of crew's landings card")]
        assert plan.row_gone("land/y", [{"Act": "bolt.land", "On": ["bolt/y"]}], ("crew",), {"y": "crew"}) == ("its bolt landed", None)

    def test_a_kits_card_whose_row_is_gone_is_withdrawn_saying_nothing_waits_on_its_main(self):
        assert plan.row_gone("land/crew", [], ("crew",), {}) == (None, "nothing waits to land on crew's main")

    def test_an_answered_landings_card_whose_row_is_gone_is_left_while_a_bolt_it_ticked_waits_to_land(self):
        """rail-cards "The row is gone for a moment" (design Decision 5): the user approved land/crew ticking a; the
        read finds no land/crew row, and a has no bolt.land or bolt.drop since the answer."""
        k = card("land/crew", "req_5f", "wrnl-ops")
        answer = did("card.answer", 10, Card="req_5f", Key="land/crew", By="wrnl-ops", Answer="approved", Heads="a@1111111")
        j = self.judged(cards_=[k], entries=[answer], kits=("crew",))
        assert (j["gone"], j["waiting_on_owner"]) == ([], [(k, ["a"])])
        dropped_before = did("bolt.drop", 20, On=["bolt/a"])
        assert self.judged(cards_=[k], entries=[dropped_before, answer], kits=("crew",))["waiting_on_owner"] == [(k, ["a"])]

    def test_an_answered_landings_card_whose_ticked_bolt_landed_is_gone_and_closed_as_answered(self):
        """rail-cards "The ticked bolt landed"."""
        k = card("land/crew", "req_5f", "wrnl-ops")
        answer = did("card.answer", 10, Card="req_5f", Key="land/crew", By="wrnl-ops", Answer="approved", Heads="a@1111111")
        for ended in [did("bolt.land", 5, On=["bolt/a"], Repo="crew"), did("bolt.drop", 5, On=["bolt/a"])]:
            j = self.judged(cards_=[k], entries=[answer, ended], kits=("crew",))
            assert j["waiting_on_owner"] == [] and [c for c, *_ in j["gone"]] == [k]
        refused = did("bolt.land", 5, On=["bolt/a"], Refused="a has not landed")
        assert self.judged(cards_=[k], entries=[answer, refused], kits=("crew",))["waiting_on_owner"] == [(k, ["a"])]
        assert plan.send_waits([dict(answer, Heads=None)], "req_5f") == [] and plan.send_waits([], "req_5f") == []

    def test_an_answered_landings_card_whose_ticked_bolts_land_on_that_send_was_stopped_waits_on_it_no_more(self):
        """rail-cards "The ticked bolt's land was stopped" (fix a-stopped-landing-puts-its-bolt-back-on-a-card): the user
        approved land/crew ticking a and b; a landed and the runner stopped b's land on that send, which spends it, so
        the send waits on neither and the sweep closes the card its row is gone for. A stop of a land on proof, or on
        another card's send, spends nothing of this one, and b still waits."""
        k = card("land/crew", "req_5f", "wrnl-ops")
        answer = did("card.answer", 10, Card="req_5f", Key="land/crew", By="wrnl-ops", Answer="approved", Heads="a@1111111 b@2222222")
        landed = did("bolt.land", 5, On=["bolt/a"], Repo="crew")
        b = "2222222" + "0" * 33

        def stop(**by):
            return [did("bolt.submit", 8, On=["bolt/b"], Head=b, Request="5", Outcome="asked", **by),
                    did("bolt.submit", 6, On=["bolt/b"], Head=b, Request="5", Outcome="stopped", Why="a place on bolt/b is live")]
        assert plan.send_waits([answer, landed], "req_5f") == ["b"]
        assert plan.send_waits([answer, landed] + stop(Card="req_5f"), "req_5f") == []
        j = self.judged(cards_=[k], entries=[answer, landed] + stop(Card="req_5f"), kits=("crew",))
        assert j["waiting_on_owner"] == [] and [c for c, *_ in j["gone"]] == [k]
        assert plan.send_waits([answer, landed] + stop(Form="proof"), "req_5f") == ["b"]
        assert plan.send_waits([answer, landed] + stop(Card="req_4e"), "req_5f") == ["b"]
        # a later land of b asked on proof at a new head (a-stopped-bolt-proven-again-lands, Decision 1): the stop spent
        # the send for good, so it waits on b no more
        again = did("bolt.submit", 4, On=["bolt/b"], Head="3333333" + "0" * 33, Request="6", Outcome="asked", Form="proof")
        assert plan.send_waits([answer, landed] + stop(Card="req_5f") + [again], "req_5f") == []
        assert plan.send_spent([answer, landed] + stop(Card="req_5f"), "req_5f", ["a", "b"]) == {"b": (b, "a place on bolt/b is live")}

    def test_a_kits_card_is_left_while_the_host_of_a_bolt_of_it_does_not_answer(self):
        p = plan.Plan(plan_text(bolts=[("apex-zones", KIT, "swb-2", "stays")], units=[("zone-one", KIT, "apex-zones", [])]))
        ran = runs(p)  # zone-one's place on the box (runs), so apex-zones runs there
        assert plan.blind_land(FLEET, "wrnl", p, survey(ok=False), f"land/{KIT}", ran) is True
        assert plan.blind_land(FLEET, "wrnl", p, survey(), f"land/{KIT}", ran) is False
        assert plan.blind_land(FLEET, "wrnl", p, survey(ok=False), "land/other-kit", ran) is False

    def test_a_rows_owner_and_its_host(self):
        pl = the_plan()
        assert plan.row_owner(FLEET, pl, row("proposal/4")) == ("wrnl-planner", BOX)
        assert plan.row_owner(FLEET, pl, row("deploy/dev", "operations")) == ("wrnl-ops", BOX)
        assert plan.row_owner(FLEET, pl, row(f"land/{KIT}", "land")) == ("wrnl-ops", BOX)  # the kit's landings card, main-level ops's


class Py:
    """A stand-in for one session with Pending You: each tool answered from answers, a (got, words) pair, or a
    function of the arguments giving one."""

    def __init__(self, acts, name):
        self.acts, self.name = acts, name

    def __enter__(self):
        if self.acts.opening:
            raise crew.Refusal(self.acts.opening)
        return self

    def __exit__(self, *exc):
        pass

    def answer(self, tool, args):
        self.acts.calls.append((self.name, tool, args))
        got = self.acts.answers.get(tool, ({"status": "pending", "version": 1}, None))
        return got(args) if callable(got) else got

    def call(self, tool, args):
        got, words = self.answer(tool, args)
        if words is not None:
            raise crew.Refusal(f"Pending You refused {tool}: {words}")
        return got


class Acts:
    """A stand-in for what the sweep reaches: Pending You, this host's run record, herdr's listing and the raises."""

    def __init__(self, answers=None, entries=(), listed=None, raises=None, opening=None, here="mac-studio", writes=True, readings=None):
        self.answers, self.held, self.listing, self.raises, self.opening = dict(answers or {}), list(entries), listed or {}, raises or {}, opening
        self.here, self.writes, self.readings = here, writes, readings or {}
        self.calls, self.emitted, self.raised = [], [], []

    def bridge(self, name, later, held=None):
        return Py(self, name)

    def emit(self, label, act, on, **fields):
        """The entry's id, as record.emit gives it, or None as when it could not be written (writes)."""
        self.emitted.append(dict(fields, Act=act, On=on))
        return f"e{len(self.emitted)}" if self.writes else None

    def entries(self, label):
        return self.held

    def tell(self, name, text):
        return True

    def put(self, url, data, kind):
        return None

    def host(self):
        return self.here

    def caller(self):
        return "chuck@mac-studio"

    def kits(self, label):  # the kits the drive's teams build, which tell land/<kit> from land/<bolt>
        return ("switchboard-kit",)

    def now(self):
        return NOW

    def listed(self, name):
        return self.listing.get(name, (False, None))

    def raise_of(self, kind):
        return self.raises.get(kind)

    def reading_again(self, label, key):
        """The reading tried again, as readings gives it for the key: its link, None for a kit's landings card's, whose
        links are its rows', or a refusal's words."""
        self.raised.append(("reading", key))
        got = self.readings[key]
        if got is None or got.startswith("http"):
            return got, None, True
        raise crew.Refusal(got)

    def session(self, label, key, facts):
        return None

    def end(self, label, key):
        return None

    def runner(self, label):  # no preview asked, so a batch card's close puts none away
        return [], {}


def swept(rows_=(), cards_=(), entries=(), unread=None, proposed=(4, 5), handed=None, herdr=None, **kw):
    """The sweep of a read of wrnl on mac-studio, the drive's main machine here, with these rows and cards, its
    plan holding the proposals numbered proposed; handed, the host's follower's answers from its clock's last ask, and
    herdr, its listing of the askers read on that tick."""
    fleet = dict(FLEET, drives={"wrnl": dict(FLEET["drives"]["wrnl"], machine="mac-studio")})
    found = [("wrnl", "WrenleyGroup/crew-state", "tip", the_plan())]
    read = dict(found=found, sv=survey(), rows=list(rows_), cards=list(cards_), kits=kits_of(found),
                unread=unread or {}, logs={"wrnl": list(entries)}, proposed={"wrnl": set(proposed)})
    acts = Acts(entries=[{"Act": "card.post", "Key": c["key"], "By": c["by"], "Card": c["card"]} for c in cards_], **kw)
    return plan.sweep_cards(fleet, read, acts, handed, herdr), acts


NOT_FOUND = (None, "Not found: request:req_x.")


class TestSweep:
    def test_every_row_is_live_but_one_the_record_holds_closed_with_no_card_open(self):
        cards = [dict(label="wrnl", key="proposal/1")]
        assert plan.sweep_judgment("wrnl", {"proposal/1", "land/b/abc1234", "batch/1"}, cards, None,
                                   {"closed": {"proposal/1", "land/b/abc1234", "batch/1"}}) == {"live": ["proposal/1"], "blind": []}

    def test_what_the_rail_cannot_judge_is_blind_and_nothing_is_taken_for_closed(self):
        assert plan.sweep_judgment("wrnl", {"batch/1"}, [], {"mac-studio": "x"}, {"closed": {"batch/1"}}) == (
            {"live": ["batch/1"], "blind": ["batch/"]})

    def test_a_forgotten_card_is_closed_with_the_approvals_outcome_after_crew_asks_after_it_in_its_own_name(self):
        """The rail-cards scenario: proposal 4 was approved from the planner's pane and its card is still open."""
        p4 = card("proposal/4", "req_p4", "wrnl-planner")
        out, acts = swept(cards_=[p4], entries=[did("plan.approve", On=["proposal/4"])],
                          answers={"get_request": ({"status": "pending", "version": 2}, None)})
        assert acts.calls[:2] == [("crew", "get_request", {"requestId": "req_p4", "name": "crew"}),
                                  ("crew", "list_pending", {"name": "wrnl-planner"})]
        assert acts.calls[3] == ("wrnl-planner", "cancel_request", {"requestId": "req_p4", "name": "wrnl-planner", "reason": "its proposal was applied"})
        assert [(e["Act"], e["Card"], e["State"], e["Outcome"]) for e in acts.emitted] == [("card.close", "req_p4", "withdrawn", "its proposal was applied")]
        assert out["done"] == [dict(label="wrnl", key="proposal/4", card="req_p4", by="wrnl-planner", did="closed", words="its proposal was applied", new=None)]

    def test_a_fresh_proposals_card_on_a_plan_read_older_than_it_is_neither_asked_after_nor_withdrawn(self):
        """The read's plan was fetched before proposal 6 was written, and the planner's card.post for it was read
        from its host after: Pending You is asked nothing and the card stays open, for a read that holds it."""
        p6 = card("proposal/6", "req_p6", "wrnl-planner")
        out, acts = swept(cards_=[p6], proposed=(4, 5))
        assert (out, acts.calls, acts.emitted) == ({"done": [], "unswept": []}, [], [])
        out, acts = swept(cards_=[p6], proposed=(4, 5, 6))
        assert out["done"] == [dict(label="wrnl", key="proposal/6", card="req_p6", by="wrnl-planner", did="withdrawn", words="its proposal is closed", new=None)]

    def test_a_card_whose_bolt_was_dropped_is_withdrawn(self):
        y = card("land/y", "req_l1", "swb-1-conductor")
        out, acts = swept(cards_=[y], entries=[did("bolt.drop", On=["bolt/y"])])
        assert acts.calls[-1][1:] == ("cancel_request", {"requestId": "req_l1", "name": "swb-1-conductor", "reason": "its bolt was dropped"})
        assert [(d["did"], d["words"]) for d in out["done"]] == [("withdrawn", "its bolt was dropped")]

    # afterthought-ops's deploy card req_f55311fa240a4bee810b on deneb: asked about 28fe95c on 2026-11-16, the user
    # answering with a note and its owner replying in its thread with a question; every close Pending You refused for
    # that question; req_e75bad1d53b2437fb752 posted following it on 2026-12-04, closed at its deploy's end; the box
    # deploying itself since, 0547ac6 last; and the old card open in Pending You before the user, closed by no event.
    LOST = [did("card.post", minutes=600, By="wrnl-ops", Key="deploy/chuck-herdr-alpha", Card="req_f553", On=["env/chuck-herdr-alpha"],
                Head="28fe95c" + "0" * 33),
            did("card.answer", minutes=590, By="wrnl-ops", Key="deploy/chuck-herdr-alpha", Card="req_f553", Answer="answered with a note"),
            did("card.close", minutes=300, By="wrnl-ops", Key="deploy/chuck-herdr-alpha", Card="req_f553",
                Refused="Pending You refused the close: You asked your person something in this thread; put it on a new card with follows "
                        "instead of closing this one."),
            did("card.post", minutes=299, By="wrnl-ops", Key="deploy/chuck-herdr-alpha", Card="req_e75b", On=["env/chuck-herdr-alpha"]),
            did("card.close", minutes=200, By="wrnl-ops", Key="deploy/chuck-herdr-alpha", Card="req_e75b", State="closed"),
            did("ops.deploy", minutes=60, By="swancloud-deployer", On=["env/chuck-herdr-alpha"], Head="0547ac6" + "0" * 33, Phase="end",
                Outcome="done")]
    ASKS = "When the switch is ready, I\u2019ll come back with a single \"go?\""

    def lost_swept(self, answers):
        fleet = dict(FLEET, drives={"wrnl": dict(FLEET["drives"]["wrnl"], machine="mac-studio")})
        found = [("wrnl", "WrenleyGroup/crew-state", "tip", the_plan())]
        read = dict(found=found, sv=survey(), rows=[], cards=[], kits=kits_of(found), unread={}, logs={"wrnl": list(self.LOST)},
                    proposed={"wrnl": {4, 5}})
        acts = Acts(entries=list(self.LOST), answers=answers)
        return plan.sweep_cards(fleet, read, acts), acts

    def test_a_deploy_card_a_newer_card_took_the_place_of_is_closed_by_its_own_id_saying_what_its_host_deployed_since(self):
        """rail-cards "A card a newer card of its owner's took the place of is closed by the rail's sweep": the old card
        is asked after, its close refused for the question in its thread sent again once crew has replied in words that
        ask nothing, and it closes saying what chuck-herdr-alpha has deployed since; the key's card is not touched."""
        replied = []

        def read(args):
            messages = [{"author": "agent", "body": self.ASKS}] + ([{"author": "agent", "body": plan.cards.ASKS_NOTHING}] if replied else [])
            return {"status": "answered", "turn": "agent", "version": 5 if replied else 4, "messages": messages}, None

        def ack(args):
            return ({"status": "resolved"}, None) if replied else (None, "You asked your person something in this thread; put it on "
                                                                         "a new card with follows instead of closing this one.")
        out, acts = self.lost_swept({"get_request": read, "ack_answer": ack, "reply_in_thread": lambda a: (replied.append(a) or ({}, None))})
        words = "chuck-herdr-alpha has deployed 0547ac6 since this card asked about 28fe95c, so nothing waits on you here."
        mine = [c for c in acts.calls if c[0] == "wrnl-ops" and c[1] != "list_pending"]
        assert [c[1] for c in mine][-5:] == ["get_request", "ack_answer", "reply_in_thread", "get_request", "ack_answer"]
        assert mine[-3][2] == {"requestId": "req_f553", "name": "wrnl-ops", "body": plan.cards.ASKS_NOTHING}
        assert mine[-1][2] == {"requestId": "req_f553", "name": "wrnl-ops", "expectedVersion": 5, "outcome": words}
        assert {c[2].get("requestId") for c in acts.calls if c[1] in ("ack_answer", "cancel_request")} == {"req_f553"}
        assert [(e["Act"], e["Card"], e["Key"], e["State"], e["Outcome"]) for e in acts.emitted if e["Act"] == "card.close"] == [
            ("card.close", "req_f553", "deploy/chuck-herdr-alpha", "closed", words)]
        assert dict(label="wrnl", key="deploy/chuck-herdr-alpha", card="req_f553", by="wrnl-ops", did="closed", words=words, new=None) in out["done"]

    def test_a_card_a_newer_card_took_the_place_of_is_left_while_its_close_was_refused_lately(self):
        lately = self.LOST + [did("card.close", minutes=2, By="wrnl-ops", Key="deploy/chuck-herdr-alpha", Card="req_f553", Refused="Too many requests.")]
        assert plan.sweep_judged("mac-studio", [], [], lately, {}, set(), set(), NOW,
                                 superseded=plan.superseded_cards("wrnl", lately, "mac-studio"))["gone"] == []

    def test_the_cards_a_newer_card_took_the_place_of_are_those_posted_here_and_open_under_a_row_or_record_key(self):
        theirs = [dict(e, Host="chuck-herdr-alpha") if e.get("Card") == "req_f553" else e for e in self.LOST]
        question = [did("card.post", By="wrnl-ops", Key="ask/wrnl-ops/x", Card="req_q1"), did("card.post", By="wrnl-ops", Key="ask/wrnl-ops/x", Card="req_q2")]
        assert [(c["card"], c["key"], c["superseded"]) for c in plan.superseded_cards("wrnl", self.LOST + question, "mac-studio")] == [
            ("req_f553", "deploy/chuck-herdr-alpha", None)]
        assert plan.superseded_cards("wrnl", theirs, "mac-studio") == []
        assert plan.superseded_cards("wrnl", self.LOST[:3], "mac-studio") == []  # still the key's card: its event closes it

    def test_what_a_card_a_newer_card_took_the_place_of_closes_with(self):
        c = plan.superseded_cards("wrnl", self.LOST, "mac-studio")[0]
        assert plan.superseded_said(c, self.LOST) == ("chuck-herdr-alpha has deployed 0547ac6 since this card asked about 28fe95c, so "
                                                      "nothing waits on you here.")
        assert plan.superseded_said(c, self.LOST[:-1]) == "A newer card took its place, so nothing waits on you here."
        failed = self.LOST[:-1] + [dict(self.LOST[-1], Outcome="failed")]
        assert plan.superseded_said(c, failed) == "A newer card took its place, so nothing waits on you here."

    def test_a_card_whose_drives_label_changed_is_withdrawn_in_its_owners_name_and_its_row_raised_in_the_name_now(self):
        """rail-cards "A drive's label changed under an open deploy card" and "The deploy row is carded in the
        standing ops's name": the drive was labelled wrenley and the teams file labels it wrnl, as swancloud's is
        afterthought on deneb since 2026-11-07 (signal 2026-11-07-agentplot-planner-2909addd/01 on agentplot/main of
        afterthought/crew-state); deploy/dev's card stands in wrenley-ops's name while the offer waits."""
        seen = []

        def raise_deploy(fleet, r, acts=None):
            seen.append((r["key"], plan.row_owner(fleet, None, r)[0]))
            return "req_d2"
        d = card("deploy/dev", "req_d1", "wrenley-ops")
        out, acts = swept(rows_=[row("deploy/dev", "operations")], cards_=[d], raises={"deploy": raise_deploy},
                          answers={"get_request": ({"status": "pending", "version": 2}, None)})
        words = "wrenley-ops left the fleet, so an answer here reaches nobody. The deploy is offered again in the name of the ops of the drive that holds dev now."
        assert acts.calls == [("crew", "get_request", {"requestId": "req_d1", "name": "crew"}),
                              ("wrenley-ops", "get_request", {"requestId": "req_d1", "name": "wrenley-ops"}),
                              ("wrenley-ops", "cancel_request", {"requestId": "req_d1", "name": "wrenley-ops", "reason": words})]
        assert acts.emitted == [dict(Act="card.close", On=["env/dev"], by="wrenley-ops", Card="req_d1", Key="deploy/dev", State="withdrawn", Outcome=words)]
        assert seen == [("deploy/dev", "wrnl-ops")]
        assert out["done"] == [dict(label="wrnl", key="deploy/dev", card="req_d1", by="wrenley-ops", did="withdrawn", words=words, new=None),
                               dict(label="wrnl", key="deploy/dev", card=None, by="wrnl-ops", did="posted", words="its row had none open", new="req_d2")]
        assert plan.swept_cards([d], out, "mac-studio", NOW) == [dict(label="wrnl", card="req_d2", key="deploy/dev", on="env/dev", by="wrnl-ops",
                                                                      host="mac-studio", at=NOW)]

    def test_a_card_whose_drive_stays_is_kept(self):
        """rail-cards "The drive stays": deploy/dev's card in wrnl-ops's name while the offer waits."""
        d = card("deploy/dev", "req_d1", "wrnl-ops")
        out, acts = swept(rows_=[row("deploy/dev", "operations")], cards_=[d], raises={"deploy": lambda *a, **k: pytest.fail("raised")},
                          answers={"get_request": ({"status": "pending", "version": 2}, None)})
        assert out == {"done": [], "unswept": []} and acts.emitted == []
        assert [(n, t) for n, t, _ in acts.calls] == [("crew", "get_request"), ("crew", "list_pending")]

    def test_a_card_whose_role_left_that_pending_you_no_longer_finds_is_recorded_lost(self):
        d = card("proposal/4", "req_p4", "wrenley-planner")
        out, acts = swept(cards_=[d], answers={"get_request": NOT_FOUND})
        assert [(e["Act"], e["State"], e["Card"]) for e in acts.emitted] == [("card.close", "lost", "req_p4")]
        assert [(x["did"], x["words"]) for x in out["done"]] == [("lost", "wrenley-planner left the fleet, so nobody posts it again in that name")]

    def test_a_question_whose_asker_herdr_no_longer_lists_is_withdrawn_naming_the_asker(self):
        """The rail-cards scenario: crw-3-conductor's question card is open and crw-3's team is closed."""
        q = card("ask/crw-3-conductor/hold", "req_q1", "crw-3-conductor")
        out, acts = swept(cards_=[q], listed={"crw-3-conductor": (False, None)})
        assert acts.calls[1:] == [("crew", "list_pending", {"name": "crw-3-conductor"}),
                                  ("crw-3-conductor", "get_request", {"requestId": "req_q1", "name": "crw-3-conductor"}),
                                  ("crw-3-conductor", "cancel_request", {"requestId": "req_q1", "name": "crw-3-conductor",
                                                                         "reason": "crw-3-conductor ended; ask again if it still matters"})]
        assert acts.emitted == [dict(Act="card.close", On=["agent/crw-3-conductor"], by="crw-3-conductor", Card="req_q1", Key="ask/crw-3-conductor/hold",
                                     State="withdrawn", Outcome="crw-3-conductor ended; ask again if it still matters")]
        assert [(d["did"], d["words"]) for d in out["done"]] == [("withdrawn", "crw-3-conductor ended")]

    def test_the_followers_sweep_judges_a_question_by_the_listing_its_tick_read_and_none_it_did_not_list(self):
        """The crew-board spec, An asker's agent gone: between ticks the sweep asks herdr nothing, judging with the
        listing the tick read; a question whose asker that listing lacks is left for the next tick."""
        q = card("ask/crw-3-conductor/hold", "req_q1", "crw-3-conductor")
        r = card("ask/swb-1-conductor/x", "req_q2", "swb-1-conductor")
        answers = ({"req_q1": ({"status": "pending", "version": 2}, None), "req_q2": ({"status": "pending", "version": 2}, None)}, None)
        out, acts = swept(cards_=[q, r], handed=answers, herdr={"crw-3-conductor": (False, None)},
                          listed={"crw-3-conductor": (True, None), "swb-1-conductor": (False, None)})
        assert [(d["key"], d["did"], d["words"]) for d in out["done"]] == [("ask/crw-3-conductor/hold", "withdrawn", "crw-3-conductor ended")]

    def test_a_question_pending_you_already_ended_when_its_asker_is_gone_is_recorded_closed_and_sent_nothing(self):
        """The rail-cards scenario: crw-3-conductor's question, which Pending You reports resolved, after crw-3's team
        closed."""
        q = card("ask/crw-3-conductor/hold", "req_q1", "crw-3-conductor")
        out, acts = swept(cards_=[q], listed={"crw-3-conductor": (False, None)},
                          answers={"get_request": ({"status": "resolved", "version": 3}, None),
                                   "cancel_request": (None, "This request is already closed.")})
        assert acts.calls[1:] == [("crew", "list_pending", {"name": "crw-3-conductor"}),
                                  ("crw-3-conductor", "get_request", {"requestId": "req_q1", "name": "crw-3-conductor"})]
        assert acts.emitted == [dict(Act="card.close", On=["agent/crw-3-conductor"], by="crw-3-conductor", Card="req_q1", Key="ask/crw-3-conductor/hold",
                                     State="closed", Outcome=plan.ENDED_ELSEWHERE)]
        assert [(d["did"], d["words"]) for d in out["done"]] == [("closed", "crw-3-conductor ended")]

    def test_a_question_whose_asker_runs_is_kept_and_one_herdr_cant_answer_for_is_kept_saying_why(self):
        q, r = card(None, "req_q1", "swb-1-conductor"), card(None, "req_q2", "wrnl-ops")
        out, acts = swept(cards_=[q, r], listed={"swb-1-conductor": (True, None), "wrnl-ops": (None, "herdr's agent list in session wrnl-3 failed: x")},
                          answers={"get_request": (None, "This is wrnl-ops's card; leave it.")})
        assert [(d["card"], d["did"], d["words"]) for d in out["done"]] == [
            ("req_q2", "left", "whether wrnl-ops still runs can't be told: herdr's agent list in session wrnl-3 failed: x")]
        assert acts.emitted == [] and {n for n, *_ in acts.calls} == {"crew"}

    def test_a_conductor_herdr_lists_by_no_name_is_kept(self):
        """swc-3-conductor's question on deneb, 2026-10-23: herdr had dropped its name, its pane still holding it, and
        its card was withdrawn within a minute as the conductor's ending (signal 2026-10-23-swc-3-conductor-8556b697/01)."""
        q = card("ask/swc-3-conductor/q", "req_q1", "swc-3-conductor")
        unnamed = {"pane_id": "w7:p1", "agent": "claude", "agent_status": "done"}
        out, acts = swept(cards_=[q], listed={"swc-3-conductor": crew.pane_holds("swc-3-conductor", "w7:p1", {"pane_id": "w7:p1"}, unnamed)},
                          answers={"get_request": (None, "This is swc-3-conductor's card; leave it.")})
        assert (out["done"], acts.emitted) == ([], [])
        assert {n for n, *_ in acts.calls} == {"crew"}

    def test_a_question_whose_askers_pane_crew_cant_read_is_left_saying_why(self):
        q = card("ask/swc-3-conductor/q", "req_q1", "swc-3-conductor")
        out, acts = swept(cards_=[q], listed={"swc-3-conductor": crew.pane_holds("swc-3-conductor", "w7:p1", None, None)},
                          answers={"get_request": (None, "This is swc-3-conductor's card; leave it.")})
        assert [(d["did"], d["words"]) for d in out["done"]] == [
            ("left", "whether swc-3-conductor still runs can't be told: herdr lists no pane w7:p1, which crew keeps for swc-3-conductor")]
        assert acts.emitted == []

    def test_a_rows_card_pending_you_no_longer_finds_is_posted_again_through_its_kinds_raise_saying_the_older_copy_is_dead(self):
        """The rail-cards scenario of a lost operations card: deploy/dev's card reads not found while the offer waits;
        its raise posts through the act's change, which finds it lost and posts it again."""
        facts = dict(env="dev", head="abc1234", base=None, landings=[], notes=None, release=None, steps=[], before=[], after=[])
        raise_deploy = lambda fleet, r, acts=None: plan.row_card_change(fleet, r["label"], "wrnl-ops", cards.deploy_card, facts, "x", ("/kit/main", "github.com/o/k"), acts)
        d = card("deploy/dev", "req_d1", "wrnl-ops")
        out, acts = swept(rows_=[row("deploy/dev", "operations")], cards_=[d], raises={"deploy": raise_deploy},
                          answers={"get_request": NOT_FOUND, "match_area": ({"decision": "use", "suggestions": [{"areaId": "prj_k"}]}, None),
                                   "post_request": ({"requestId": "req_d2", "version": 1}, None)})
        assert [(n, t) for n, t, _ in acts.calls] == [("crew", "get_request"), ("crew", "list_pending"), ("wrnl-ops", "get_request"),
                                                      ("wrnl-ops", "match_area"), ("wrnl-ops", "post_request")]
        posted = acts.calls[-1][2]
        assert posted["idempotencyKey"] == "deploy/dev@wrnl:2" and posted["summary"].startswith(cards.DEAD)
        assert [(e["Act"], e.get("State"), e["Card"]) for e in acts.emitted] == [("card.close", "lost", "req_d1"), ("card.post", None, "req_d2")]
        assert out["done"] == [dict(label="wrnl", key="deploy/dev", card="req_d1", by="wrnl-ops", did="lost", words="posted again as req_d2", new="req_d2")]

    def test_a_card_pending_you_refuses_crew_as_its_owners_is_there_and_left(self):
        """Read in the recovery session on 2026-10-16: get_request on crw-2-conductor's card under another name, on this
        host's connection, answers with the card's ownership, not "not found", which only a card stranded on an older
        connection reads."""
        c = card("proposal/4", "req_188b8b6a", "crw-2-conductor")
        refused = "This is crw-2-conductor's card; leave it. You're \"recovery\": act only on the cards you posted."
        out, acts = swept(rows_=[row("proposal/4")], cards_=[c], answers={"get_request": (None, refused)})
        assert out["done"] == [] and acts.emitted == [] and [(n, t) for n, t, _ in acts.calls] == [("crew", "get_request"), ("crew", "list_pending")]

    def test_a_lost_card_of_a_kind_with_no_raise_is_recorded_lost_for_its_owner_to_raise_again(self):
        p4 = card("proposal/4", "req_p4", "wrnl-planner")
        out, acts = swept(rows_=[row("proposal/4")], cards_=[p4], answers={"get_request": NOT_FOUND})
        assert [(e["Act"], e["State"], e["Card"]) for e in acts.emitted] == [("card.close", "lost", "req_p4")]
        assert [(d["did"], d["words"]) for d in out["done"]] == [("lost", "crew raises no card for proposal/4 on a rail read, so wrnl-planner raises it again with the command that raised it")]

    def test_a_lost_card_whose_row_is_gone_is_posted_again_by_nobody(self):
        p4 = card("proposal/4", "req_p4", "wrnl-planner")
        out, acts = swept(cards_=[p4], raises={"proposal": lambda *a, **k: pytest.fail("raised")}, answers={"get_request": NOT_FOUND})
        assert [(e["Act"], e["State"]) for e in acts.emitted] == [("card.close", "lost")] and out["done"][0]["did"] == "lost"

    def test_a_row_with_no_card_is_posted_through_its_kinds_raise_and_a_kind_with_none_is_left_as_it_is(self):
        seen = []

        def raise_proposal(fleet, r, acts=None):
            seen.append((r["key"], acts))
            return "req_p5"
        out, acts = swept(rows_=[row("proposal/5"), row("deploy/dev", "operations")], raises={"proposal": raise_proposal})
        assert [k for k, _ in seen] == ["proposal/5"] and seen[0][1] is acts
        assert out["done"] == [dict(label="wrnl", key="proposal/5", card=None, by="wrnl-planner", did="posted", words="its row had none open", new="req_p5")]
        out, acts = swept(rows_=[row("deploy/dev", "operations")])
        assert out == {"done": [], "unswept": []} and acts.calls == []

    def test_a_landing_row_whose_point_has_not_come_has_its_raise_asked_and_nothing_done(self):
        """A land row stands once every unit has merged, saying why the bolt can't land yet; its card is raised only once
        the bolt reads proven, so the sweep's raise for it, finding the point not come, posts nothing and nothing is
        recorded."""
        seen = []

        def raise_land(fleet, r, acts=None):
            seen.append(r["key"])
            return None
        out, acts = swept(rows_=[row(f"land/{KIT}", "land")], raises={"land": raise_land})
        assert seen == [f"land/{KIT}"] and out == {"done": [], "unswept": []} and acts.emitted == []

    def test_a_raise_that_refuses_is_said_and_refuses_nothing_else(self):
        def raise_proposal(fleet, r, acts=None):
            crew.fail("proposal 5's plan can't be read")
        out, _ = swept(rows_=[row("proposal/5")], raises={"proposal": raise_proposal})
        assert [(d["key"], d["did"], d["words"]) for d in out["done"]] == [("proposal/5", "left", "its raise refused: proposal 5's plan can't be read")]

    # Each rail read tries the reading of a waiting card on this host that stands without it (card-sessions).
    UNREAD = "crit gave batch/3's session no link within 10 seconds, so crew ended it"
    LINK = "http://mac-studio.ts.swancloud.net:19432"
    MINE = "This is wrnl-planner's card; leave it."

    def unread(self, *cs, minutes=20):
        return [did("card.post", minutes, Key=c["key"], Card=c["card"], Unread=self.UNREAD) for c in cs]

    def owners(self, status):
        """Pending You's answer to get_request: crew's own name refused the planner's card, the planner shown it with
        status."""
        return lambda args: (None, self.MINE) if args["name"] == "crew" else ({"status": status, "version": 2}, None)

    def test_a_waiting_batch_card_posted_without_its_reading_long_ago_is_tried_and_listed_opened(self):
        """card-sessions "A batch card raised without its reading": its waiting is read in the planner's name."""
        b3 = card("batch/3", "req_b3", "wrnl-planner")
        out, acts = swept(rows_=[row("batch/3", "batches")], cards_=[b3], entries=self.unread(b3),
                          answers={"get_request": self.owners("pending")}, readings={"batch/3": self.LINK})
        assert acts.raised == [("reading", "batch/3")]
        assert [(n, t) for n, t, _ in acts.calls] == [("crew", "get_request"), ("crew", "list_pending"), ("wrnl-planner", "get_request")]
        assert out["done"] == [dict(label="wrnl", key="batch/3", card="req_b3", by="wrnl-planner", did="opened",
                                    words=f"its reading opened at {self.LINK}", new=None)]
        assert f"  batch/3 (wrnl), wrnl-planner's req_b3: opened: its reading opened at {self.LINK}" in text(
            [row("batch/3", "batches")], cards=[b3], swept=out)

    def test_a_waiting_landings_card_posted_without_a_rows_reading_long_ago_is_tried_and_listed_opened(self):
        """card-sessions "A landings card raised without a row's reading": its waiting is read in main-level ops's name."""
        k = card(f"land/{KIT}", "req_k1", "wrnl-ops")
        out, acts = swept(rows_=[row(f"land/{KIT}", "land")], cards_=[k], entries=self.unread(k),
                          answers={"get_request": self.owners("pending")}, readings={f"land/{KIT}": None})
        assert acts.raised == [("reading", f"land/{KIT}")]
        assert [(n, t) for n, t, _ in acts.calls] == [("crew", "get_request"), ("crew", "list_pending"), ("wrnl-ops", "get_request")]
        assert out["done"] == [dict(label="wrnl", key=f"land/{KIT}", card="req_k1", by="wrnl-ops", did="opened",
                                    words="its rows' readings opened", new=None)]

    def test_a_landings_cards_try_that_refuses_is_listed_left_with_why(self):
        """card-sessions "A landings card's try that fails is left for later"."""
        k = card(f"land/{KIT}", "req_k1", "wrnl-ops")
        why = "y: crit is not on this host's path, and a card's reading is a crit review"
        out, acts = swept(rows_=[row(f"land/{KIT}", "land")], cards_=[k], entries=self.unread(k),
                          answers={"get_request": self.owners("pending")}, readings={f"land/{KIT}": why})
        assert [(d["key"], d["did"], d["words"]) for d in out["done"]] == [(f"land/{KIT}", "left", f"its reading could not be opened: {why}")]

    def test_the_sweeps_try_of_a_landings_card_is_its_raise_and_refused_while_a_row_still_stands_unread(self, monkeypatch):
        """A kit's landings card's key is tried by raising it again with RELINKED as its note, which tries each row's
        reading on its team's host; refused in the words its card is left standing without one in; every other key as
        before (reading_again)."""
        seen, posted = [], []
        monkeypatch.setattr(plan, "raise_landings", lambda fleet, label, kit, acts, note=None: seen.append(("land", kit, note)))
        monkeypatch.setattr(plan, "reading_again", lambda fleet, label, key, acts: seen.append(("again", key)) or (self.LINK, False, True))
        monkeypatch.setattr(plan.SweepActs, "entries", lambda self, label: posted)
        acts = plan.SweepActs(FLEET)
        posted[:] = [did("card.post", 5, Key=f"land/{KIT}", Card="req_k1", By="wrnl-ops")]
        assert acts.reading_again("wrnl", f"land/{KIT}") == (None, False, True)
        posted.append(did("card.update", 1, Key=f"land/{KIT}", Card="req_k1", By="wrnl-ops", Unread="y: it still will not open"))
        with pytest.raises(crew.Refusal, match="^y: it still will not open$"):
            acts.reading_again("wrnl", f"land/{KIT}")
        acts.reading_again("wrnl", "batch/3")
        assert seen == [("land", KIT, plan.RELINKED), ("land", KIT, plan.RELINKED), ("again", "batch/3")]

    def test_an_answered_landings_card_is_not_tried(self):
        """card-sessions "A card the user has answered", for a kit's landings card."""
        k = card(f"land/{KIT}", "req_k1", "wrnl-ops")
        out, acts = swept(rows_=[row(f"land/{KIT}", "land")], cards_=[k], entries=self.unread(k),
                          answers={"get_request": self.owners("answered")}, readings={f"land/{KIT}": None})
        assert acts.raised == [] and out["done"] == []

    def test_a_try_that_refuses_is_listed_left_with_why(self):
        """card-sessions "A try that fails is left for later": the next read's judgment waits on its refused entry."""
        p4 = card("proposal/4", "req_p4", "wrnl-planner")
        why = "crit is not on this host's path, and a card's reading is a crit review"
        out, acts = swept(rows_=[row("proposal/4")], cards_=[p4], entries=self.unread(p4),
                          answers={"get_request": self.owners("pending")}, readings={"proposal/4": why})
        assert [(d["key"], d["did"], d["words"]) for d in out["done"]] == [("proposal/4", "left", f"its reading could not be opened: {why}")]

    def test_an_answered_card_is_not_tried(self):
        """card-sessions "A card the user has answered"."""
        b3 = card("batch/3", "req_b3", "wrnl-planner")
        out, acts = swept(rows_=[row("batch/3", "batches")], cards_=[b3], entries=self.unread(b3),
                          answers={"get_request": self.owners("answered")}, readings={"batch/3": self.LINK})
        assert acts.raised == [] and out["done"] == []

    def test_a_card_whose_waiting_cant_be_read_is_left_saying_why(self):
        b3 = card("batch/3", "req_b3", "wrnl-planner")
        out, acts = swept(rows_=[row("batch/3", "batches")], cards_=[b3], entries=self.unread(b3),
                          answers={"get_request": lambda args: (None, self.MINE) if args["name"] == "crew" else (None, "Too many requests.")})
        assert acts.raised == [] and [(d["did"], d["words"]) for d in out["done"]] == [
            ("left", "whether it waits on the user can't be read: Pending You refused get_request: Too many requests.")]

    def test_a_landing_card_on_another_host_and_a_card_tried_lately_are_not_tried(self):
        """card-sessions "A landing card on another host" and "A try that fails is left for later"."""
        y = card("land/y", "req_l1", "swb-1-conductor", host=BOX)
        out, acts = swept(rows_=[row("land/y", "land")], cards_=[y], entries=self.unread(y),
                          answers={"get_request": (None, "This is swb-1-conductor's card; leave it.")}, readings={"land/y": self.LINK})
        assert acts.raised == [] and out["done"] == []
        b3 = card("batch/3", "req_b3", "wrnl-planner")
        out, acts = swept(rows_=[row("batch/3", "batches")], cards_=[b3], entries=self.unread(b3, minutes=5),
                          answers={"get_request": self.owners("pending")}, readings={"batch/3": self.LINK})
        assert acts.raised == [] and out["done"] == []

    def test_a_lost_card_standing_without_its_reading_is_posted_again_through_its_raise_and_not_tried(self):
        """Its raise tries the reading twice itself (card_built)."""
        b3, seen = card("batch/3", "req_b3", "wrnl-planner"), []

        def raise_batch(fleet, r, acts=None):
            seen.append(r["key"])
            return "req_b4"
        out, acts = swept(rows_=[row("batch/3", "batches")], cards_=[b3], entries=self.unread(b3), raises={"batch": raise_batch},
                          answers={"get_request": NOT_FOUND}, readings={"batch/3": self.LINK})
        assert seen == ["batch/3"] and acts.raised == []
        assert [(d["did"], d["words"]) for d in out["done"]] == [("lost", "posted again as req_b4")]

    def test_the_followers_answers_handed_in_are_acted_on_with_no_ask_of_its_own(self):
        """The crew-board spec, Between asks the follower's sweeps judge the cards as the last ask answered: a sweep between ticks judges the
        cards as the tick last answered, asking nothing in crew's own name, and acts as it would on its own ask."""
        p4 = card("proposal/4", "req_p4", "wrnl-planner")
        out, acts = swept(cards_=[p4], entries=[did("plan.approve", On=["proposal/4"])], handed=({"req_p4": ({"status": "pending", "version": 2}, None)}, None))
        assert [c for c in acts.calls if c[0] == "crew"] == []
        assert [(d["key"], d["did"]) for d in out["done"]] == [("proposal/4", "closed")]

    def test_a_card_the_ticks_ask_did_not_answer_for_waits_for_the_next_tick(self):
        """A question opened since the tick: neither asked after nor acted on until the next tick asks after it."""
        q = card("ask/crw-3-conductor/hold", "req_q1", "crw-3-conductor")
        out, acts = swept(cards_=[q], listed={"crw-3-conductor": (False, None)}, handed=({}, None))
        assert (out, acts.calls, acts.emitted) == ({"done": [], "unswept": []}, [], [])

    def test_a_ticks_failed_ask_handed_in_leaves_the_drive_unswept_and_asks_nothing_again(self):
        said = "Pending You did not answer whoami within 30 seconds. " + plan.SWEEP_LATER
        out, acts = swept(cards_=[card("proposal/4", "req_p4", "wrnl-planner")], entries=[did("plan.approve", On=["proposal/4"])], handed=({}, said))
        assert out == {"done": [], "unswept": [dict(label="wrnl", why=said)]} and acts.calls == [] and acts.emitted == []

    def test_the_cards_asked_on_the_clock_are_those_the_sweep_would_ask_after(self):
        """plan.cards_asked, the follower's tick's ask: the cards of rows gone, held with their row, and questions."""
        p4, q = card("proposal/4", "req_p4", "wrnl-planner"), card("ask/crw-3-conductor/hold", "req_q1", "crw-3-conductor")
        fleet = dict(FLEET, drives={"wrnl": dict(FLEET["drives"]["wrnl"], machine="mac-studio")})
        found = [("wrnl", "WrenleyGroup/crew-state", "tip", the_plan())]
        read = dict(found=found, sv=survey(), rows=[], cards=[p4, q], unread={}, kits=kits_of(found),
                    logs={"wrnl": [did("plan.approve", On=["proposal/4"])]}, proposed={"wrnl": {4, 5}})
        assert plan.cards_asked(fleet, read, "mac-studio", NOW) == ["req_p4", "req_q1"]
        assert plan.cards_asked(fleet, dict(read, cards=[]), "mac-studio", NOW) == []
        left = card("deploy/dev", "req_d1", "wrenley-ops")  # a card whose role left the fleet
        assert plan.cards_asked(fleet, dict(read, cards=[p4, left]), "mac-studio", NOW) == ["req_p4", "req_d1"]

    # The sweep reads each owner's pending list in its one bridge (design Decision 2 of
    # a-wait-on-the-user-is-one-open-card-the-rail-agrees-with), and records the answer of each card it reads answered.
    APPROVED = {"status": "answered", "turn": "agent", "version": 3, "answer": {"approved": True}}

    @staticmethod
    def listing(*cards_on):
        """Pending You's list_pending in the planner's name: each (card, turn) it holds."""
        return ({"requests": [{"id": c, "title": "t", "status": "answered" if t == "agent" else "pending", "turn": t, "version": 2}
                              for c, t in cards_on], "total": len(cards_on)}, None)

    def test_a_held_proposal_card_on_the_agents_turn_has_its_answer_recorded_once(self):
        """rail-cards "The sweep finds a row's card answered"."""
        p57 = card("proposal/57", "req_57", "wrnl-planner")
        mine = lambda args: (None, f"This is wrnl-planner's card; leave it.") if args["name"] == "crew" else (self.APPROVED, None)
        out, acts = swept(rows_=[row("proposal/57")], cards_=[p57], proposed=(57,),
                          answers={"get_request": mine, "list_pending": self.listing(("req_57", "agent"))})
        assert [(n, t, a.get("name")) for n, t, a in acts.calls] == [
            ("crew", "get_request", "crew"), ("crew", "list_pending", "wrnl-planner"), ("crew", "get_request", "wrnl-planner")]
        assert [(e["Act"], e["On"], e["by"], e["Card"], e["Key"], e["Answer"]) for e in acts.emitted] == [
            ("card.answer", ["proposal/57"], "wrnl-planner", "req_57", "proposal/57", "approved")]
        assert out["done"] == [dict(label="wrnl", key="proposal/57", card="req_57", by="wrnl-planner", did="answered", words="approved", new=None)]
        assert out["answered"] == {"req_57": dict(at=NOW, answer="approved", heads=None)}
        assert plan.swept_cards([p57], out, "mac-studio", NOW) == [dict(p57, answered=dict(at=NOW, answer="approved", heads=None))], (
            "an answered card is still open, and carries the answer recorded")

    def test_a_card_already_recorded_answered_is_read_no_more_and_one_waiting_on_the_user_is_not_read(self):
        p57 = card("proposal/57", "req_57", "wrnl-planner")
        answered = [did("card.answer", Card="req_57", Key="proposal/57", Answer="approved")]
        out, acts = swept(rows_=[row("proposal/57")], cards_=[p57], proposed=(57,), entries=answered,
                          answers={"get_request": (self.APPROVED, None), "list_pending": self.listing(("req_57", "agent"))})
        assert [t for _, t, _ in acts.calls] == ["get_request", "list_pending"] and acts.emitted == [] and out["done"] == []
        out, acts = swept(rows_=[row("proposal/57")], cards_=[p57], proposed=(57,),
                          answers={"list_pending": self.listing(("req_57", "you"))})
        assert [t for _, t, _ in acts.calls] == ["get_request", "list_pending"] and acts.emitted == [] and out["done"] == []

    @pytest.mark.parametrize("answer, entries", [({"done": True}, ()), (None, ()),
                                                 (None, [did("card.answer", Card="req_b7", Key="batch/7", Answer="done")])])
    def test_an_answered_batch_card_still_open_is_told_to_the_planner_once(self, monkeypatch, tmp_path, answer, entries):
        """review-batches "Answered and not read" and "The planner is not up": wrenley's batches 467 and 468, answered
        and left open since the planner never ran the read; the tell that fails is tried again."""
        monkeypatch.setattr(plan, "CARDS", tmp_path)
        told, up = [], [False]
        monkeypatch.setattr(Acts, "tell", lambda self, name, text: (told.append((name, text)) or True) if up[0] else False)
        got = lambda args: (None, "refused") if args["name"] == "crew" else (dict(self.APPROVED, answer=answer), None)

        def refresh():
            out, _ = swept(rows_=[row("batch/7", "batches")], cards_=[card("batch/7", "req_b7", "wrnl-planner")], entries=entries,
                           answers={"get_request": got, "list_pending": self.listing(("req_b7", "agent"))})
            return [d["did"] for d in out["done"] if d["did"] != "answered"]
        assert refresh() == ["left"] and told == []
        up[0] = True
        assert refresh() == ["told"] and refresh() == []
        assert told == [("wrnl-planner", "The user answered batch/7's card, which stays open until you read it. Run crew card read batch/7.")]

    def test_an_answered_question_and_record_card_have_their_answers_recorded_on_their_askers_and_records(self):
        """rail-cards "A question answered": a question's answer on agent/<asker>; a record card's open, its record not
        settled, asked after too."""
        q = card("ask/wrnl-design/sluice-who-claims", "req_q2", "wrnl-design")
        rec = card("record/atlas-kit/0021", "req_r1", "wrnl-design")
        listed = ({"requests": [{"id": "req_q2", "turn": "agent"}, {"id": "req_r1", "turn": "agent"}]}, None)
        got = lambda args: (None, "refused") if args["name"] == "crew" else (dict(self.APPROVED, answer={"choiceIds": ["a"]}), None)
        out, acts = swept(cards_=[q, rec], listed={"wrnl-design": (True, None)}, answers={"get_request": got, "list_pending": listed})
        assert [(e["On"], e["Card"], e["Answer"]) for e in acts.emitted if e["Act"] == "card.answer"] == [
            (["agent/wrnl-design"], "req_q2", "picked a"), (["record/atlas-kit/0021"], "req_r1", "picked a")]
        assert [(d["key"], d["did"]) for d in out["done"]] == [("ask/wrnl-design/sluice-who-claims", "answered"),
                                                               ("record/atlas-kit/0021", "answered")]

    def test_an_answered_landings_card_records_the_bolts_ticked_at_the_heads_it_showed(self):
        k = card(f"land/{KIT}", "req_k1", "wrnl-ops")
        shown = [did("card.post", Key=f"land/{KIT}", Card="req_k1", By="wrnl-ops", Heads="a@1111111 b@2222222")]
        ticked = dict(self.APPROVED, answer={"choiceIds": ["land:a"]})
        got = lambda args: (None, "refused") if args["name"] == "crew" else (ticked, None)
        out, acts = swept(rows_=[row(f"land/{KIT}", "land")], cards_=[k], entries=shown,
                          answers={"get_request": got, "list_pending": ({"requests": [{"id": "req_k1", "turn": "agent"}]}, None)})
        (e,) = [e for e in acts.emitted if e["Act"] == "card.answer"]
        assert (e["On"], e["Answer"], e["Heads"]) == ([f"kit/{KIT}"], "ticked a, left b", "a@1111111")

    def test_an_answered_landings_card_whose_row_is_gone_is_left_said_as_waiting_on_ops_and_nothing_withdrawn(self):
        """rail-cards "The row is gone for a moment": agentplot's land/sluice of 2026-11-08, its row gone for a read;
        the card is left, said as waiting on ops to land a, and is no stray of the rail's."""
        k = card(f"land/{KIT}", "req_5f", "wrnl-ops")
        answer = did("card.answer", 10, Card="req_5f", Key=f"land/{KIT}", By="wrnl-ops", Answer="approved", Heads="a@1111111")
        out, acts = swept(cards_=[k], entries=[answer], answers={"get_request": ({"status": "answered", "turn": "agent", "version": 3}, None)})
        assert [t for _, t, _ in acts.calls if t in ("ack_answer", "cancel_request")] == [] and acts.emitted == []
        assert out["done"] == [dict(label="wrnl", key=f"land/{KIT}", card="req_5f", by="wrnl-ops", did="left",
                                    words="answered: waits on the runner to land a", new=None)]
        import board
        assert not board.card_left(out), "a card waiting on its owner is no act the next tick tries again"
        assert plan.stray_cards(FLEET, [("wrnl", "o/s", "tip", the_plan())], survey(), [], [k], {}, {"wrnl": [answer]}) == []

    def test_a_gone_landings_card_whose_answer_the_sweep_reads_now_is_left_too(self):
        k = card(f"land/{KIT}", "req_5f", "wrnl-ops")
        shown = did("card.post", 30, Key=f"land/{KIT}", Card="req_5f", By="wrnl-ops", Heads="a@1111111")
        approved = {"status": "answered", "turn": "agent", "version": 3, "answer": {"approved": True}}
        out, acts = swept(cards_=[k], entries=[shown], answers={"get_request": (approved, None),
                                                                 "list_pending": ({"requests": [{"id": "req_5f", "turn": "agent"}]}, None)})
        assert [e["Act"] for e in acts.emitted] == ["card.answer"]
        assert [(d["did"], d["words"]) for d in out["done"]] == [("answered", "approved"), ("left", "answered: waits on the runner to land a")]

    # A card the sweep's owner read finds ended in Pending You (design Decision 5): recorded on that read, nothing sent.
    @staticmethod
    def ended(status, answer=None):
        got = {"status": status, "turn": "agent", "version": 4, **({"answer": answer} if answer else {})}
        return lambda args: (None, "This is the owner's card; leave it.") if args["name"] == "crew" else (got, None)

    def test_a_card_the_user_dismissed_is_recorded_withdrawn_and_its_row_is_a_row_with_none_at_the_next_read(self):
        """rail-cards "A card the user dismissed"."""
        p4 = card("proposal/4", "req_p4", "wrnl-planner")
        out, acts = swept(rows_=[row("proposal/4")], cards_=[p4],
                          answers={"get_request": self.ended("cancelled"), "list_pending": ({"requests": []}, None)})
        assert [t for _, t, _ in acts.calls] == ["get_request", "list_pending", "get_request"]
        assert [{k: e[k] for k in ("Act", "Card", "State", "Outcome")} for e in acts.emitted] == [
            dict(Act="card.close", Card="req_p4", State="withdrawn", Outcome=plan.ENDED_ELSEWHERE)]
        assert out["done"] == [dict(label="wrnl", key="proposal/4", card="req_p4", by="wrnl-planner", did="withdrawn",
                                    words="ended in Pending You already", new=None)]
        left = plan.swept_cards([p4], out, "mac-studio", NOW)
        assert left == []
        posted = [{"Act": "card.post", "Key": "proposal/4", "By": "wrnl-planner", "Card": "req_p4", "At": iso(60)}]
        closed = [dict(e, By=e["by"], At=iso(0)) for e in acts.emitted]
        j = plan.sweep_judged("mac-studio", [row("proposal/4")], left, posted + closed, OWNERS, set(), {4}, NOW)
        assert j["none"] == [row("proposal/4")]

    def test_a_question_its_asker_acked_is_recorded_closed_and_listed_nowhere(self):
        """rail-cards "A question its asker acked"."""
        q = card("ask/crw-3-conductor/hold", "req_q1", "crw-3-conductor")
        out, acts = swept(cards_=[q], listed={"crw-3-conductor": (True, None)},
                          answers={"get_request": self.ended("resolved", {"choiceIds": ["a"]}), "list_pending": ({"requests": []}, None)})
        assert [{k: e[k] for k in ("Act", "On", "Card", "State", "Outcome", "Answer")} for e in acts.emitted] == [
            dict(Act="card.close", On=["agent/crw-3-conductor"], Card="req_q1", State="closed", Outcome=plan.ENDED_ELSEWHERE, Answer="picked a")]
        assert [(d["did"], d["words"]) for d in out["done"]] == [("closed", "ended in Pending You already")]
        assert plan.question_cards(plan.swept_cards([q], out, "mac-studio", NOW), {}) == []

    def test_a_cancelled_batch_card_closes_its_batchs_row(self):
        b3 = card("batch/3", "req_b3", "wrnl-planner")
        out, acts = swept(rows_=[row("batch/3", "batches")], cards_=[b3],
                          answers={"get_request": self.ended("expired"), "list_pending": ({"requests": []}, None)})
        (close,) = acts.emitted
        assert (close["State"], close["Key"]) == ("withdrawn", "batch/3")
        assert "batch/3" in plan.batch_closed([{"Act": "card.post", "Key": "batch/3", "Card": "req_b3"}, close])

    def test_an_ended_landings_card_keeps_its_answer_and_send(self):
        k = card(f"land/{KIT}", "req_k1", "wrnl-ops")
        shown = did("card.post", 30, Key=f"land/{KIT}", Card="req_k1", By="wrnl-ops", Heads="a@1111111 b@2222222")
        out, acts = swept(rows_=[row(f"land/{KIT}", "land")], cards_=[k], entries=[shown],
                          answers={"get_request": self.ended("resolved", {"choiceIds": ["land:a"]}), "list_pending": ({"requests": []}, None)})
        (close,) = acts.emitted
        assert (close["State"], close["Answer"], close["Heads"]) == ("closed", "ticked a, left b", "a@1111111")

    # A card Pending You holds in another assistant's name is lost to its recorded owner (design Decision 6).
    @staticmethod
    def held_by(holder):
        words = f"This is {holder}'s card; leave it. You're \"x\": act only on the cards you posted."
        return lambda args: (None, words), words

    def test_a_gone_batch_card_held_in_another_name_is_recorded_lost_and_no_longer_a_stray(self):
        """rail-cards "A batch card posted under another name": as madswan's batch/16 card, here wrnl's, posted under
        swancloud-planner's name, its batch answered in a pane."""
        b16 = card("batch/16", "req_ea", "wrnl-planner")
        refusal, words = self.held_by("swancloud-planner")
        answered = did("batch.answer", 60, Key="batch/16", By="wrnl-ops")
        out, acts = swept(cards_=[b16], entries=[answered], answers={"get_request": refusal, "list_pending": ({"requests": []}, None)})
        assert [(t, a["name"]) for _, t, a in acts.calls] == [("get_request", "crew"), ("list_pending", "wrnl-planner"),
                                                              ("get_request", "wrnl-planner")]
        assert [(e["Act"], e["State"], e["Card"], e["Outcome"]) for e in acts.emitted] == [
            ("card.close", "lost", "req_ea", f"lost to its owner: {words}")]
        assert [(d["did"], d["words"]) for d in out["done"]] == [("lost", "its row is gone, so nobody posts it again")]
        assert plan.swept_cards([b16], out, "mac-studio", NOW) == []

    def test_a_held_rows_card_in_another_name_is_posted_again_in_its_owners_name_saying_the_older_copy_is_dead(self):
        """rail-cards "A row's card posted under another name": proposal/12's card, wrnl-planner's in the run record,
        refused to wrnl-planner as swancloud-planner's."""
        build = lambda facts: dict(key="proposal/12", card={"kind": "approval", "title": "Proposal 12", "summary": "Two units."})
        raise_proposal = lambda fleet, r, acts=None: plan.row_card_change(fleet, r["label"], "wrnl-planner", build, {}, "x",
                                                                          ("/kit/main", "github.com/o/k"), acts)
        p12 = card("proposal/12", "req_69", "wrnl-planner")
        refusal, words = self.held_by("swancloud-planner")
        out, acts = swept(rows_=[row("proposal/12")], cards_=[p12], proposed=(12,), raises={"proposal": raise_proposal},
                          answers={"get_request": refusal, "list_pending": ({"requests": []}, None),
                                   "match_area": ({"decision": "use", "suggestions": [{"areaId": "prj_k"}]}, None),
                                   "post_request": ({"requestId": "req_70", "version": 1}, None)})
        posted = next(a for _, t, a in acts.calls if t == "post_request")
        assert posted["session"]["label"] == "wrnl-planner" and posted["summary"].startswith(cards.DEAD)
        assert [(e["Act"], e.get("State"), e["Card"]) for e in acts.emitted] == [("card.close", "lost", "req_69"), ("card.post", None, "req_70")]
        assert out["done"] == [dict(label="wrnl", key="proposal/12", card="req_69", by="wrnl-planner", did="lost", words="posted again as req_70", new="req_70")]

    def test_crews_own_ask_refused_as_another_holders_card_is_not_read_as_lost(self):
        p12 = card("proposal/12", "req_69", "wrnl-planner")
        refusal, _ = self.held_by("swancloud-planner")
        out, acts = swept(rows_=[row("proposal/12")], cards_=[p12], proposed=(12,), answers={"get_request": refusal})
        assert out["done"] == [] and acts.emitted == []

    def test_an_owner_whose_list_cant_be_read_has_none_of_its_cards_read(self):
        p57 = card("proposal/57", "req_57", "wrnl-planner")
        for listed in [(None, "Pending You refused list_pending: busy"), ({"total": 0}, None)]:
            out, acts = swept(rows_=[row("proposal/57")], cards_=[p57], proposed=(57,),
                              answers={"get_request": (self.APPROVED, None), "list_pending": listed})
            assert [t for _, t, _ in acts.calls] == ["get_request", "list_pending"] and acts.emitted == []

    def test_the_cards_owned_are_each_judged_cards_owner_with_whether_its_answer_is_recorded(self):
        p4, q = card("proposal/4", "req_p4", "wrnl-planner"), card("ask/crw-3-conductor/hold", "req_q1", "crw-3-conductor")
        rec, left = card("record/atlas-kit/0021", "req_r1", "wrnl-design"), card("deploy/dev", "req_d1", "wrenley-ops")
        j = dict(gone=[(p4, None, "x")], held=[], questions=[q], records=[rec], left_fleet=[(left, "y")])
        logs = {"wrnl": [did("card.answer", Card="req_q1")]}
        assert plan.cards_owned([("wrnl", j)], logs) == {"wrnl-planner": {"req_p4": False}, "crw-3-conductor": {"req_q1": True},
                                                         "wrnl-design": {"req_r1": False}}

    def test_the_owners_list_reads_whole_only_a_card_on_the_agents_turn_unrecorded_and_one_it_no_longer_holds(self):
        acts = Acts(answers={"list_pending": ({"requests": [{"id": "req_a", "turn": "agent"}, {"id": "req_b", "turn": "agent"},
                                                            {"id": "req_c", "turn": "you"}, {"bad": 1}]}, None)})
        got = plan.cards_fetched(FLEET, ["req_a"], acts, {"wrnl-planner": {"req_a": False, "req_b": True, "req_c": False, "req_d": False}})
        assert [(t, a.get("requestId"), a["name"]) for _, t, a in acts.calls] == [
            ("get_request", "req_a", "crew"), ("list_pending", None, "wrnl-planner"),
            ("get_request", "req_a", "wrnl-planner"), ("get_request", "req_d", "wrnl-planner")]
        assert got[1] is None and sorted(got[2]) == ["req_a", "req_d"]
        assert plan.cards_fetched(FLEET, [], acts, {}) == ({}, None, {}) and plan.cards_fetched(FLEET, [], acts) == ({}, None)
        assert cards.pending_turns({"requests": [{"id": "req_a", "turn": "you"}]}) == {"req_a": "you"}
        assert cards.pending_turns({"requests": "x"}) is None and cards.pending_turns(None) is None

    def test_a_host_not_signed_in_changes_nothing_and_says_so(self):
        said = "this host can't ask through Pending You: it is not signed in. The user signs it in with pendingyou-signin. " + plan.SWEEP_LATER
        out, acts = swept(cards_=[card("proposal/4", "req_p4", "wrnl-planner")], entries=[did("plan.approve", On=["proposal/4"])], opening=said)
        assert out == {"done": [], "unswept": [dict(label="wrnl", why=said)]} and acts.emitted == []

    def test_a_batchs_card_held_on_another_host_is_posted_again_through_its_raise_and_never_asked_after_from_here(self):
        """rail-cards, "The main level moved to another host": batch 13's card is open on the box, whose sign-in this
        host's does not reach, and the drive's main level runs here; its raise, handed the older copy, posts it
        again, and the rail takes the new card as the row's."""
        seen = []

        def raise_batch(fleet, r, acts=None):
            seen.append(r)
            return "req_b14"
        b13 = card("batch/13", "req_b13", "wrnl-planner", host=BOX)
        held = [dict(did("card.post", 60, Card="req_b13", Key="batch/13", On=["batch/13"]), Host=BOX)]
        out, acts = swept(rows_=[row("batch/13", "batches")], cards_=[b13], entries=held, raises={"batch": raise_batch})
        assert [(r["key"], r.get("dead")) for r in seen] == [("batch/13", "req_b13")]
        assert out == {"done": [dict(label="wrnl", key="batch/13", card="req_b13", by="wrnl-planner", did="lost",
                                     words=f"held on {BOX}, which this host's sign-in does not reach: posted again as req_b14", new="req_b14")],
                       "unswept": []}
        assert acts.emitted == [] and acts.calls == []
        assert [(c["card"], c["host"], c["key"]) for c in plan.swept_cards([b13], out, "mac-studio", NOW)] == [("req_b14", "mac-studio", "batch/13")]

    def test_a_batchs_card_lost_to_the_planner_elsewhere_is_said_lost_once_posted_again_and_left_when_its_raise_posts_none(self):
        lost = [dict(did("card.post", 60, Card="req_b13", Key="batch/13", On=["batch/13"]), Host=BOX),
                dict(did("card.close", 50, Card="req_b13", Key="batch/13", On=["batch/13"], State="lost"), Host=BOX)]
        out, _ = swept(rows_=[row("batch/13", "batches")], entries=lost, raises={"batch": lambda fleet, r, acts=None: "req_b14"})
        assert [(d["card"], d["did"], d["words"], d["new"]) for d in out["done"]] == [
            ("req_b13", "lost", "lost to wrnl-planner: posted again as req_b14", "req_b14")]
        out, _ = swept(rows_=[row("batch/13", "batches")], entries=lost, raises={"batch": lambda fleet, r, acts=None: None})
        assert [(d["card"], d["did"], d["words"], d["new"]) for d in out["done"]] == [
            ("req_b13", "left", "its batch no longer waits to be read", None)]

    # Every other row's card held on a host its owner's sign-in does not reach: a proposal's, a deploy's and a step's
    # where the main level runs, here mac-studio, and a landing's on its team's host, the box.
    STRANDED = [("proposal/13", "proposals", "proposal", "wrnl-planner", "mac-studio", BOX),
                ("deploy/dev", "operations", "deploy", "wrnl-ops", "mac-studio", BOX),
                ("op/dev/2", "operations", "op", "wrnl-ops", "mac-studio", BOX),
                (f"land/{KIT}", "land", "land", "wrnl-ops", "mac-studio", BOX)]

    @pytest.mark.parametrize("key, group, kind, by, here, there", STRANDED)
    def test_a_rows_card_held_on_another_host_is_posted_again_through_its_kinds_raise_handed_the_older_copy(self, key, group, kind, by, here, there):
        """rail-cards, "A proposal's card left on the host the main level left", "A deploy's and a step's card left
        behind" and "A landings card left on the host the main level left"."""
        seen = []

        def raise_(fleet, r, acts=None):
            seen.append((r["key"], r.get("dead")))
            return "req_new"
        held = [dict(did("card.post", 60, Card="req_old", Key=key, On=[cards.row_object(key)], By=by), Host=there)]
        out, acts = swept(rows_=[row(key, group)], cards_=[card(key, "req_old", by, host=there)], entries=held, raises={kind: raise_}, here=here)
        assert seen == [(key, "req_old")]
        assert out == {"done": [dict(label="wrnl", key=key, card="req_old", by=by, did="lost",
                                     words=f"held on {there}, which this host's sign-in does not reach: posted again as req_new", new="req_new")],
                       "unswept": []}
        assert acts.emitted == [] and acts.calls == []

    @pytest.mark.parametrize("key, group, kind, by, here, there", STRANDED)
    def test_a_rows_card_lost_to_its_owner_is_said_lost_once_posted_again_and_left_when_its_raise_posts_none(self, key, group, kind, by, here, there):
        """rail-cards, "The proposal no longer waits": a raise that finds its row no longer waits posts nothing."""
        lost = [dict(did("card.post", 60, Card="req_old", Key=key, On=[cards.row_object(key)], By=by), Host=there),
                dict(did("card.close", 50, Card="req_old", Key=key, On=[cards.row_object(key)], State="lost", By=by), Host=there)]
        out, _ = swept(rows_=[row(key, group)], entries=lost, raises={kind: lambda fleet, r, acts=None: "req_new" if r.get("dead") else None}, here=here)
        assert [(d["card"], d["did"], d["words"], d["new"]) for d in out["done"]] == [("req_old", "lost", f"lost to {by}: posted again as req_new", "req_new")]
        out, _ = swept(rows_=[row(key, group)], entries=lost, raises={kind: lambda fleet, r, acts=None: None}, here=here)
        assert [(d["card"], d["did"], d["words"], d["new"]) for d in out["done"]] == [("req_old", "left", "its raise posted none", None)]

    def stranded_record(self, **proposed):
        """Record 32's card, posted from the box in wrnl-design's name once crew record recorded it proposed there."""
        return [dict(did("record.proposed", 70, On=["record/switchboard-kit/0032"], By="wrnl-design", **proposed), Host=BOX),
                dict(did("card.post", 60, Card="req_r32", Key="record/switchboard-kit/0032", On=["record/switchboard-kit/0032"],
                         By="wrnl-design"), Host=BOX)]

    def test_a_records_card_held_on_another_host_is_posted_again_through_the_records_raise_in_the_design_agents_name(self):
        """rail-cards, "A record's card left on the host the main level left"."""
        seen = []

        def raise_record(fleet, r, acts=None):
            seen.append(r)
            return "req_r33"
        out, acts = swept(entries=self.stranded_record(), raises={"record": raise_record})
        assert seen == [dict(label="wrnl", key="record/switchboard-kit/0032", group="records", alternatives=False, dead="req_r32")]
        assert out == {"done": [dict(label="wrnl", key="record/switchboard-kit/0032", card="req_r32", by="wrnl-design", did="lost",
                                     words=f"held on {BOX}, which this host's sign-in does not reach: posted again as req_r33", new="req_r33")],
                       "unswept": []}
        assert acts.emitted == [] and acts.calls == []

    def test_a_records_card_raised_with_alternatives_is_left_naming_the_command_that_raises_it_again(self):
        """rail-cards, "A record raised with alternatives": the record's raise refuses, as raise_record_again does."""
        said = ("crew keeps no copy of record 0032's alternatives, so wrnl-design raises it again with "
                "crew record switchboard-kit 32 --proposed --alternatives <file>")

        def raise_record(fleet, r, acts=None):
            not r["alternatives"] or crew.fail(said)
            return "req_r33"
        out, acts = swept(entries=self.stranded_record(Form="alternatives"), raises={"record": raise_record})
        assert out["done"] == [dict(label="wrnl", key="record/switchboard-kit/0032", card=None, by="wrnl-design", did="left",
                                    words=f"its raise refused: {said}", new=None)]
        assert acts.emitted == [] and acts.calls == []

    def test_a_drive_whose_record_could_not_be_read_from_its_branch_is_not_swept(self):
        out, acts = swept(cards_=[card("proposal/4", "req_p4", "wrnl-planner")], unread={"wrnl": {"wrnl/main": "could not fetch wrnl/main"}})
        assert out["unswept"] == [dict(label="wrnl", why="its run record could not be read from wrnl/main, so which cards are open can't be told: "
                                                         "could not fetch wrnl/main")]
        assert acts.calls == []


LANDED = [did("review.batch", 60, Batch="3", Units="x1:swb-1@aaa1 x2:swb-1@bbb1"), did("bolt.land", 40, On=["bolt/b", "unit/x1", "unit/x2"])]
WORDS = "its batch waits on nothing: x1 and x2 have landed"
CLOSE = dict(by="wrnl-planner", why="batch: closed by crew, it waits on nothing", Key="batch/3", Outcome=WORDS, Act="batch.close", On=["batch/3"])


class TestAskerPane:
    """How the sweep reads whether a question's asker ended (briefs.11, read.1): from its pane, never its name."""

    def test_an_agent_in_the_askers_pane_runs_named_or_not(self):
        pane = {"pane_id": "w7:p1"}
        assert crew.pane_holds("swc-3-conductor", "w7:p1", pane, {"pane_id": "w7:p1", "name": "swc-3-conductor"}) == (True, None)
        assert crew.pane_holds("swc-3-conductor", "w7:p1", pane, {"pane_id": "w7:p1"}) == (True, None)

    def test_the_askers_pane_with_no_agent_in_it_is_its_ending(self):
        assert crew.pane_holds("crw-3-conductor", "w2:p1", {"pane_id": "w2:p1"}, None) == (False, None)

    def test_a_pane_crew_keeps_none_of_or_herdr_lists_none_of_is_a_read_it_names(self):
        assert crew.pane_holds("crw-3-conductor", "", None, None) == (None, "crew keeps no pane for crw-3-conductor")
        assert crew.pane_holds("crw-3-conductor", "w2:p1", None, None) == (None, "herdr lists no pane w2:p1, which crew keeps for crw-3-conductor")


class TestSettledSweep:
    """review-batches: the rail's sweep, on the drive's main-level host, records crew's close of a batch that waits
    on nothing once, in the planner's name, before it reaches Pending You, and withdraws a card open under its key with
    the same words."""

    def test_a_batch_that_waits_on_nothing_with_no_card_is_closed_by_crew_and_nothing_is_posted(self):
        out, acts = swept(entries=LANDED, raises={"batch": lambda *a, **k: pytest.fail("raised")})
        assert acts.emitted == [CLOSE] and acts.calls == []
        assert out == {"done": [dict(label="wrnl", key="batch/3", card=None, by="wrnl-planner", did="closed", words=WORDS, new=None)], "unswept": []}

    def test_its_card_open_here_is_withdrawn_with_the_words_of_crews_close(self):
        """review-batches, "Its card is already open"."""
        b3 = card("batch/3", "req_b3", "wrnl-planner")
        out, acts = swept(cards_=[b3], entries=LANDED)
        assert acts.calls[-1] == ("wrnl-planner", "cancel_request", {"requestId": "req_b3", "name": "wrnl-planner", "reason": WORDS})
        assert [(e["Act"], e.get("Card"), e.get("State"), e["Outcome"]) for e in acts.emitted] == [
            ("batch.close", None, None, WORDS), ("card.close", "req_b3", "withdrawn", WORDS)]
        assert [(d["card"], d["did"], d["words"]) for d in out["done"]] == [(None, "closed", WORDS), ("req_b3", "withdrawn", WORDS)]

    def test_its_card_open_here_is_withdrawn_once_its_last_unit_is_dropped(self):
        """review-batches, "A unit dropped"."""
        words = "its batch waits on nothing: x1 has landed; x2 was dropped"
        entries = [did("review.batch", 60, Batch="3", Units="x1:swb-1@aaa1 x2:swb-1@bbb1"), did("bolt.land", 40, On=["bolt/b", "unit/x1"])]
        out, acts = swept(cards_=[card("batch/3", "req_b3", "wrnl-planner")], entries=entries + [did("unit.drop", 35, On=["unit/x2", "bolt/b"])])
        assert acts.calls[-1] == ("wrnl-planner", "cancel_request", {"requestId": "req_b3", "name": "wrnl-planner", "reason": words})
        assert [(e["Act"], e.get("Card"), e.get("State"), e["Outcome"]) for e in acts.emitted] == [
            ("batch.close", None, None, words), ("card.close", "req_b3", "withdrawn", words)]

    def test_a_batch_crew_closed_or_the_user_answered_records_nothing_more(self):
        """review-batches, "Read again after the close": no second close is recorded, and nothing is posted."""
        again = LANDED + [did("batch.close", 30, On=["batch/3"], Key="batch/3", Outcome=WORDS)]
        out, acts = swept(entries=again, raises={"batch": lambda *a, **k: pytest.fail("raised")})
        assert (out, acts.emitted) == ({"done": [], "unswept": []}, [])
        refused = LANDED + [did("batch.close", 30, On=["batch/3"], Key="batch/3", Refused="x")]
        assert swept(entries=refused)[1].emitted == [CLOSE]
        answered = LANDED + [did("card.post", 50, Card="req_b3", Key="batch/3", On=["batch/3"]),
                             did("card.close", 45, Card="req_b3", Key="batch/3", On=["batch/3"], State="closed")]
        assert swept(entries=answered)[1].emitted == []

    def test_the_sweep_on_a_host_other_than_the_main_levels_records_nothing(self):
        out, acts = swept(entries=LANDED, here=BOX)
        assert (out, acts.emitted) == ({"done": [], "unswept": []}, [])

    def test_a_host_not_signed_in_still_records_the_close_and_leaves_the_card_for_a_later_read(self):
        said = "this host can't ask through Pending You: it is not signed in. " + plan.SWEEP_LATER
        out, acts = swept(cards_=[card("batch/3", "req_b3", "wrnl-planner")], entries=LANDED, opening=said)
        assert acts.emitted == [CLOSE] and acts.calls == []
        assert out == {"done": [dict(label="wrnl", key="batch/3", card=None, by="wrnl-planner", did="closed", words=WORDS, new=None)],
                       "unswept": [dict(label="wrnl", why=said)]}

    def test_a_drive_whose_record_did_not_answer_whole_records_no_close(self):
        """review-batches, "The record did not answer whole"."""
        out, acts = swept(entries=LANDED, unread={"wrnl": {"wrnl/main": "could not fetch wrnl/main"}})
        assert acts.emitted == [] and out["done"] == [] and out["unswept"][0]["label"] == "wrnl"

    def test_a_close_the_run_record_could_not_take_is_said_and_tried_again_on_the_next_read(self):
        out, acts = swept(entries=LANDED, writes=False)
        assert acts.emitted == [CLOSE]
        assert out["done"] == [dict(label="wrnl", key="batch/3", card=None, by="wrnl-planner", did="left",
                                    words="crew's close was not recorded, as said above", new=None)]


class TestBolts:
    AT = {"early": "construct", "checked": "code", "stale": "code"}

    def data(self, sv=None, bolt=None):
        return plan.bolts_data(FLEET, ["wrnl"], [("wrnl", "WrenleyGroup/crew-state", "abcdef1" + "0" * 33, the_plan())], sv or survey(), {}, bolt,
                               runs(at=self.AT))

    def test_each_units_stage_is_read_from_the_runners_records(self):
        b = {x["bolt"]: x for x in self.data()["drives"][0]["plans"][0]["bolts"]}
        assert {u["unit"]: u["stage"] for u in b["tenant-environments"]["units"]} == {"early": "construct", "checked": "code", "stale": "code"}
        assert (b["tenant-environments"]["host"], b["tenant-environments"]["state"]) == (BOX, "active")
        zone, = b["apex-zones"]["units"]
        assert b["apex-zones"]["state"] == "waits" and zone["flume"]["stage"] == "merged"
        assert {k: v for k, v in zone.items() if k != "flume"} == dict(unit="zone-one", kind="unit", after=[], sources=[], stage="merged", tasks=None,
                                                                         worktree=None)

    def test_the_text_names_the_branch_each_bolt_and_each_units_stage_and_place(self):
        out = plan.bolts_text(self.data())
        assert out.splitlines()[0] == "wrnl/main abcdef1  WrenleyGroup/crew-state"
        assert f"tenant-environments  switchboard-kit  @ {BOX}, in Flume stream wrnl  active" in out
        assert "  checked                                  code 6/26    flume/change--teams-cross-to-flume-as-their-bolts-land" in out

    def test_a_held_bolt_shows_its_verification(self):
        """merge-gate "A bolt after its last unit's landing": zone-one's place landed at apex-zones' head, as the runner
        carries it."""
        b = {x["bolt"]: x for x in self.data()["drives"][0]["plans"][0]["bolts"]}
        assert b["apex-zones"]["verification"] == {"state": "green", "said": "its head d185a87 is zone-one's landing, as the runner reports it"}
        assert "  verification: green, its head d185a87 is zone-one's landing, as the runner reports it" in plan.bolts_text(self.data())

    def test_a_held_bolt_whose_head_is_no_landing_of_its_work_shows_none_and_is_not_offered(self):
        """merge-gate "A head that is no landing of the bolt's work": apex-zones' head is a commit zone-one did not land at."""
        sv = survey()
        sv[BOX]["kits"]["/kit/main"]["bolts"]["apex-zones"]["head"] = "e" * 40
        b = {x["bolt"]: x for x in self.data(sv=sv)["drives"][0]["plans"][0]["bolts"]}
        assert b["apex-zones"]["verification"] == {"state": "none", "said": "its head eeeeeee is no landing of its work that the runner reports"}
        assert b["apex-zones"]["state"] == "active"

    def test_an_unreachable_hosts_bolts_read_unknown_and_the_host_is_named(self):
        d = self.data(sv=survey(ok=False))
        assert {b["state"] for b in d["drives"][0]["plans"][0]["bolts"]} == {"unknown"}
        assert plan.bolts_text(d).splitlines()[-1] == f"{BOX} did not answer (ssh: connect to host timed out): the stages of its bolts are unknown"

    def test_a_bolts_landing_is_said_from_the_run_record_each_state_its_own(self):
        """bolt-teams "The views say a queued landing and leave it out of the bolts that can land": crew bolts reads queued, landing again and rejected from
        the run record, each in its own words, and names a record it can't read."""
        queued = [dict(Act="bolt.submit", On=["bolt/tenant-environments"], Outcome="queued", Submission="412", Head="d" * 40)]
        d = plan.bolts_data(FLEET, ["wrnl"], [("wrnl", "WrenleyGroup/crew-state", "abcdef1" + "0" * 33, the_plan())], survey(), {}, None,
                            runs(at=self.AT), {"wrnl": queued})
        te = next(b for b in d["drives"][0]["plans"][0]["bolts"] if b["bolt"] == "tenant-environments")
        assert te["landing_record"] == dict(state="queued", n="412", head="d" * 40)
        assert f"tenant-environments  switchboard-kit  @ {BOX}, in Flume stream wrnl  active  landing queued as #412" in plan.bolts_text(d)
        d = plan.bolts_data(FLEET, ["wrnl"], [("wrnl", "WrenleyGroup/crew-state", "abcdef1" + "0" * 33, the_plan())], survey(), {}, None,
                            runs(at=self.AT), {"wrnl": "could not fetch wrnl/main"})
        assert "wrnl's run record can't be read (could not fetch wrnl/main): no bolt's landing is said from it" in plan.bolts_text(d)

    def test_a_plan_not_started_says_how_to_start_it(self):
        d = plan.bolts_data(FLEET, ["wrnl"], [("wrnl", "WrenleyGroup/crew-state", None, None)], {}, {})
        assert plan.bolts_text(d) == "wrnl/main  WrenleyGroup/crew-state  not started: crew state init wrnl"


def test_a_card_act_whose_reply_named_no_card_is_listed_after_the_questions():
    """rail-cards: a question whose reply names no card. The card hook records the act unread on its agent, and the
    rail lists it with its agent, act and time; one older than CARD_DAYS days is not listed."""
    fresh = dict(Act="card.post", By="swb-1-conductor", Host=BOX, At=iso(30), State="unread", Key="ask/swb-1-conductor/hold")
    old = dict(fresh, At=(NOW - datetime.timedelta(days=plan.CARD_DAYS + 1)).strftime("%Y-%m-%dT%H:%M:%SZ"))
    assert plan.unread_card_acts({"wrnl": [old, fresh, dict(fresh, State=None, Card="req_q1")]}, NOW) == [("wrnl", fresh)]
    out = text(rows(), logs={"wrnl": [fresh]})
    assert "card acts crew could not read:" in out
    assert f"card.post by swb-1-conductor on {BOX} (wrnl), under ask/swb-1-conductor/hold: Pending You's reply named no card" in out


class TestMainMoved:
    """The rail read's raise of each kit's landings card main moved under (rail-cards "Main moves under an open card",
    "Main has not moved"), plan.sweep_moved on a stand-in for the survey's revision of main, the one crew kept and the
    raise, and what plan.rail_text says of it."""
    M1, M2 = "a1b2c3d" + "0" * 33, "e4f5a6b" + "0" * 33

    class Acts:
        def __init__(self, mains, kept, here="mac-studio", refuse=None):
            self.mains, self.kept, self.here, self.refuse, self.raised = mains, kept, here, refuse, []

        def host(self):
            return self.here

        def main_at(self, label, kit, sv, runs):
            return self.mains.get(kit, (None, "chuck-herdr-alpha did not answer (ssh: connect to host timed out)"))

        def kept_main(self, label, kit):
            return self.kept.get(kit)

        def raise_kit(self, label, kit):
            self.raised.append(kit)
            if self.refuse:
                raise crew.Refusal(self.refuse)
            return "req_k2"

    def moved(self, acts, cards_=None, machine="mac-studio", answered=()):
        fleet = dict(FLEET, drives={"wrnl": dict(FLEET["drives"]["wrnl"], machine=machine)})
        cards_ = cards_ if cards_ is not None else [dict(label="wrnl", card="req_k1", key=f"land/{KIT}", by="wrnl-ops", host="mac-studio")]
        found = [("wrnl", "WrenleyGroup/crew-state", "tip", the_plan())]
        read = dict(found=found, sv=survey(), cards=cards_, kits=kits_of(found),
                    swept={"answered": {c: dict(at=None, answer="approved", heads=None) for c in answered}})
        return plan.sweep_moved(fleet, read, acts)

    def test_a_card_whose_answer_the_sweep_recorded_is_raised_so_its_lands_are_posted(self):
        """rail-cards "A send's lands are posted by the first act that reads it": the host's follower's sweep records
        the user's answer on land/<kit>, and its read raises the card at once, main having not moved, so the raise posts
        the send's lands; a card answered before this read is raised by none."""
        acts = self.Acts({KIT: (self.M1, None)}, {KIT: self.M1})
        got = self.moved(acts, answered=["req_k1"])
        assert acts.raised == [KIT]
        assert got == {"raised": [dict(label="wrnl", kit=KIT, was=self.M1, now=self.M1, card="req_k2", said=None, sent=True, rows=[], proven=[])], "unread": []}
        assert f"landings cards raised on the user's send, its lands posted:\n  land/{KIT} (wrnl): raised" in text([], moved=got)
        acts = self.Acts({KIT: (self.M1, None)}, {KIT: self.M1})
        assert self.moved(acts, answered=["req_other"]) == {"raised": [], "unread": []} and acts.raised == []

    def test_a_card_raised_for_a_row_it_did_not_offer_is_said_naming_the_row(self):
        """rail-cards "The rail's read raises a landings card that does not show a row as it stands": the rail says
        which card its read raised for which rows, and a raise refused in its words."""
        got = {"raised": [dict(label="wrnl", kit=KIT, was=self.M1, now=self.M1, card="req_k2", said=None, sent=False,
                               rows=["apex-zones"])], "unread": []}
        assert ("landings cards raised for rows they did not offer as they stand:\n"
                f"  land/{KIT} (wrnl): apex-zones: raised (req_k2)") in text([], moved=got)
        assert "landings cards forecast again" not in text([], moved=got)
        got["raised"][0].update(card=None, said="wrnl/main could not be read")
        assert f"  land/{KIT} (wrnl): apex-zones: its raise refused: wrnl/main could not be read" in text([], moved=got)

    def test_a_card_main_moved_under_is_raised_again_and_said(self):
        acts = self.Acts({KIT: (self.M2, None)}, {KIT: self.M1})
        got = self.moved(acts)
        assert acts.raised == [KIT]
        assert got == {"raised": [dict(label="wrnl", kit=KIT, was=self.M1, now=self.M2, card="req_k2", said=None, sent=False, rows=[], proven=[])], "unread": []}
        assert ("landings cards forecast again, main having moved:\n"
                f"  land/{KIT} (wrnl): main is at e4f5a6b, its rows forecast at a1b2c3d: raised again (req_k2)") in text([], moved=got)

    def test_a_card_main_has_not_moved_under_is_raised_by_none(self):
        acts = self.Acts({KIT: (self.M1, None)}, {KIT: self.M1})
        assert self.moved(acts) == {"raised": [], "unread": []} and acts.raised == []

    def test_off_the_main_machine_a_bolts_card_and_another_owners_are_raised_by_none(self):
        acts = self.Acts({KIT: (self.M2, None)}, {})
        assert self.moved(acts, machine=BOX) == {"raised": [], "unread": []}
        others = [dict(label="wrnl", card="req_b", key="land/tenant-environments", by="wrnl-ops", host="mac-studio"),
                  dict(label="wrnl", card="req_c", key=f"land/{KIT}", by="swb-1-conductor", host="mac-studio"),
                  dict(label="wrnl", card="req_d", key=f"land/{KIT}", by="wrnl-ops", host=BOX)]
        assert self.moved(acts, others) == {"raised": [], "unread": []} and acts.raised == []

    def test_a_kit_whose_revision_cant_be_read_is_said_and_a_refused_raise_too(self):
        got = self.moved(self.Acts({}, {KIT: self.M1}))
        assert got["unread"] == [dict(label="wrnl", kit=KIT, why="chuck-herdr-alpha did not answer (ssh: connect to host timed out)")]
        assert (f"  land/{KIT} (wrnl): whether main moved under it can't be told: chuck-herdr-alpha did not answer "
                "(ssh: connect to host timed out)") in text([], moved=got)
        got = self.moved(self.Acts({KIT: (self.M2, None)}, {}, refuse="wrnl/main could not be read"))
        assert (f"  land/{KIT} (wrnl): main is at e4f5a6b, its rows forecast at no revision crew kept: its raise refused: "
                "wrnl/main could not be read") in text([], moved=got)

    def test_the_survey_names_the_revision_read_where_the_kits_work_runs_or_why_it_cant(self):
        """read.2: SweepActs.main_at reads the kit in its folder where the runner that took its work reported it
        (plan.kit_at), as the rail's survey read it, with no read of its own."""
        acts, sv, at = plan.SweepActs(FLEET), survey(), runs()
        sv[BOX]["kits"]["/kit/main"]["main_at"] = self.M2
        assert acts.main_at("wrnl", KIT, sv, at) == (self.M2, None)
        del sv[BOX]["kits"]["/kit/main"]["main_at"]
        assert acts.main_at("wrnl", KIT, sv, at) == (
            None, f"crew on {BOX} names no revision of main it read /kit/main at, as a crew older than the read of it does")
        assert acts.main_at("wrnl", KIT, survey(ok=False), at) == (None, f"{BOX} did not answer (ssh: connect to host timed out)")
        assert acts.main_at("wrnl", "atlas-kit", sv, at) == (
            None, "no runner has reported taking atlas-kit's work yet, so crew can't tell where it runs")


class TestLandTime:
    """crew-rail "A bolt's land line shows its age and who held its time" (plan.20): apex-zones, started five hours
    before the rail was read, its one unit's merge run from 200 minutes to 170 and its kit's landings card open for the
    last two hours."""

    LOGS = [{"Act": "bolt.start", "On": ["bolt/apex-zones"], "At": iso(300)},
            {"Act": "stage.start", "On": ["stage/zone-one/merge", "unit/zone-one", "agent/swb-2-unit-1"], "At": iso(200)},
            {"Act": "stage.end", "On": ["stage/zone-one/merge", "unit/zone-one", "agent/swb-2-unit-1"], "At": iso(170)},
            {"Act": "card.post", "On": [f"land/{KIT}"], "Card": "req_k1", "Key": f"land/{KIT}", "By": "wrnl-ops", "At": iso(120)}]

    @staticmethod
    def hm(minutes_ago):
        t = (NOW - datetime.timedelta(minutes=minutes_ago)).astimezone()
        return f"{t:%H:%M}" if t.date() == NOW.astimezone().date() else f"{t:%Y-%m-%d %H:%M}"

    def read(self):
        sv = survey()
        sv[BOX]["kits"]["/kit/main"].update(submissions=[], decided=[])
        found, ran = [("wrnl", "WrenleyGroup/crew-state", "tip", the_plan())], runs()
        return dict(found=found, rows=plan.rail_rows(FLEET, found, sv, [], {}, None, ran), cards=[], sv=sv, unread={}, errors={}, props=[],
                    landings=[], signals={"wrnl": ([], {})}, ops={"wrnl": []}, logs={"wrnl": list(self.LOGS)}, runs=ran,
                    kits=kits_of(found))

    def test_a_bolt_waiting_on_the_users_yes_says_its_age_the_users_share_and_that_the_user_holds_it(self):
        said = f"5h 00m: team or kit 30m, user 2h 00m, nobody 2h 30m; user since {self.hm(120)}, land/{KIT}; team or kit: sluice keeps no start of its checks"
        out = plan.rail_text(FLEET, ["wrnl"], self.read(), NOW).splitlines()
        assert " " * 29 + f"apex-zones, on {BOX}, in Flume stream wrnl: stays: can land on your send of land/{KIT}; {said}" in out

    def test_the_rail_and_the_board_agree_from_one_read(self):
        import board
        read = self.read()
        rail = next(l for l in plan.rail_text(FLEET, ["wrnl"], read, NOW).splitlines() if l.strip().startswith("apex-zones, on"))
        ledger = next(b for b in board.board_data(FLEET, ["wrnl"], read, NOW)["drives"][0]["construction"] if b["bolt"] == "apex-zones")
        assert rail.endswith(f"stays: can land on your send of land/{KIT}; " + ledger["time"]["said"]) and ledger["time"]["shares"]["user"] == 120

    def test_a_kit_whose_queue_was_not_read_still_tells_its_time(self):
        """The views read no submission (crew-board "No minute of a bolt's is placed by a submission"), so a kit's read
        with nothing of sluice's queue in it tells who held the bolt's time from the run record."""
        import board
        read = self.read()
        del read["sv"][BOX]["kits"]["/kit/main"]["decided"]
        rail = next(l for l in plan.rail_text(FLEET, ["wrnl"], read, NOW).splitlines() if l.strip().startswith("apex-zones, on"))
        assert rail.endswith(f"stays: can land on your send of land/{KIT}; " + next(b for b in board.board_data(FLEET, ["wrnl"], read, NOW)["drives"][0]["construction"]
                                                    if b["bolt"] == "apex-zones")["time"]["said"])
        assert "can't be told" not in rail


class TestMainFix:
    """crew-rail "A delivered fix of main is a line of its kit's landings row, sent as a bolt's is" (Decision 11 of teams-cross-to-flume-as-their-bolts-land):
    a fix of switchboard-kit's main whose code has delivered and whose submission waits held, as the runner on the box
    carries Flume's status of it (tests/py/flume-0.3.6/held.json), is a line of the kit's landings row, ahead of the
    bolts, landing on the user's send of the kit's card and naming no command (crew-lands-each-bolt-through-flumes-base-
    place, Decision 5); the main-level spec's "The user's send" is test_main_fix's."""
    BRIEF = "tests:logic failed on main after landing apex-zones: a fixture is gone.\nThe check's whole output."
    SINCE = datetime.datetime.fromtimestamp(1793469348, datetime.timezone.utc)

    @staticmethod
    def requests(*recs):
        """requests.rec's text: a launch of a fix of switchboard-kit's main for each name, then a land of each launch
        given by number, as the raise of the kit's card posts it on the user's send."""
        import runner
        text = runner.REQUESTS
        for n, r in enumerate(recs, 1):
            text += (f"\nRequest: {n}\nAct: launch\nHost: {BOX}\nWork: fix/main/{KIT}/{r}\nRepo: WrenleyGroup/{KIT}\nKind: fix\n"
                     f"Name: main--{r}\nBase: main\nStream: wrnl\nPriority: 1\nIntent: wrnl/main/{KIT}\nRecipient: wrnl/ops\n"
                     "Hold: submission\nBrief: " + TestMainFix.BRIEF.replace("\n", "\n+ ") + "\n"
                     if not isinstance(r, int) else f"\nRequest: {n}\nAct: land\nWork: fix/main/{KIT}/gone\nOf: {r}\n") + (
                "Date: 2026-10-31T12:00:00Z\nBy: wrnl-ops\n")
        return text

    def runs(self, *recs, fix="held", merged=True):
        """wrnl's runs (runs): the fix's launch and retries (requests), then the_plan's work launched as its starts launch
        it, zone-one merged or at its code; the runner on the box carrying the fix's place (request 1) at the fixture fix
        names, or no runner read for None."""
        return runs(before=self.requests(*recs), at={"zone-one": "landed" if merged else "code"}, numbered={1: fix} if fix else None,
                    read=bool(fix))

    def land(self, runs_, merged=True):
        found = [("wrnl", "WrenleyGroup/crew-state", "tip", the_plan())]
        return [r for r in plan.rail_rows(FLEET, found, survey(merged=merged), [], {}, None, runs_) if r["group"] == "land"]

    def test_a_fix_of_main_waits_beside_a_bolt_ahead_of_it_naming_ops_command_for_its_send(self):
        """crew-rail "A fix of main waits beside a bolt"."""
        land, = self.land(self.runs("gone"))
        assert land["what"] == [
            f"{KIT} (wrnl): 1 fix of main and 1 bolt wait to land on its main, in the plan's order; each lands on your send of land/{KIT}",
            f"fix main--gone on {BOX}: tests:logic failed on main after landing apex-zones: a fixture is gone.; can land on your "
            f"send of land/{KIT}",
            f"apex-zones, on {BOX}, in Flume stream wrnl: stays: can land on your send of land/{KIT}"]
        assert land["cmds"] == []
        assert land["fixes"] == [dict(fix="main--gone", host=BOX, can=True, send=f"land/{KIT}", stopped=False, working=False, request=None)]
        assert land["at"] == min(self.SINCE, plan.utc(iso(30)))

    def test_with_no_bolt_waiting_a_fix_of_main_is_its_kits_row_alone(self):
        land, = self.land(self.runs("gone", merged=False), merged=False)
        assert (land["key"], land["at"], land["bolts"]) == (f"land/{KIT}", self.SINCE, [])
        assert land["what"][0] == f"{KIT} (wrnl): 1 fix of main waits to land on its main; each lands on your send of land/{KIT}"
        assert land["cmds"] == []

    @pytest.mark.parametrize("at", ["code", "submitted", "landed", None])
    def test_a_fix_of_main_still_at_its_code_submitted_landed_or_unread_is_no_line(self, at):
        assert self.land(self.runs("gone", fix=at, merged=False), merged=False) == []

    def test_a_fix_sent_on_the_users_word_is_not_offered_again_until_the_runner_refuses_its_send(self):
        ran = self.runs("gone", 1, merged=False)
        land, = self.land(ran, merged=False)
        assert land["what"][1].endswith(f"; sent on the user's word (request 2): the runner on {BOX} submits it")
        assert (land["cmds"], land["fixes"][0]["can"]) == ([], False)
        ran["wrnl"][1][BOX]["answers"][2] = plan.Rec("Answer", [("Request", "2"), ("Outcome", "refused"), ("At", "2026-10-31T12:03:00Z")])
        land, = self.land(ran, merged=False)
        assert land["cmds"] == []

    def test_the_rail_draws_the_fix_line_whole_and_each_bolt_line_with_its_time(self):
        rs = self.land(self.runs("gone"))
        out = text(rs)
        line = next(x.strip() for x in out.splitlines() if "fix main--gone" in x)
        assert line.endswith(f"can land on your send of land/{KIT}")
        assert next(x.strip() for x in out.splitlines() if x.strip().startswith("apex-zones,")).startswith(
            f"apex-zones, on {BOX}, in Flume stream wrnl: stays: can land on your send of land/{KIT}; ")


class TestCrossedLandings:
    """crew-rail "A crossed team's bolt waits to land on its kit's row" (Decisions 12 and 14 of
    teams-cross-to-flume-as-their-bolts-land): crossed crw-4's x is a row of crew's landings card on the same terms as any
    bolt, its pieces' stages and its fixes in flight read from the runner's records, its line naming the team's host and
    stream."""

    @pytest.fixture(autouse=True)
    def writer(self, monkeypatch):
        monkeypatch.setenv("CREW_AGENT", "madswan-dispatch-deneb")

    def rows(self, at, extra=()):
        from facts import crew_read, launched, madswan_fleet, ran
        fleet = madswan_fleet()
        p, requests = launched(["x"], work=[("a", "x", [], "unit", []), ("b", "x", ["a"], "unit", []), ("c", "x", [], "chore", [])],
                               fleet=fleet)
        p.bolt("x").set("Stays", "yes")
        runs = {"madswan": (requests + [plan.Rec("Request", list(f.items())) for f in extra], ran(at))}
        sv = crew_read(bolts={"x": {"verdict": "passed (3 run)", "head_at": "2026-10-31T12:00:00Z"}})
        return [r for r in plan.rail_rows(fleet, [("madswan", "afterthought/crew-state", "tip0", p)], sv, [], {}, None, runs) if r["group"] == "land"]

    def test_a_crossed_bolt_proven(self):
        """crew-rail "A crossed bolt proven": a, b and c merged by the runner's records and sluice green at x's head."""
        rows = self.rows({1: "landed", 2: "landed", 3: "landed"})
        assert [(r["key"], r["what"][1:], r["bolts"]) for r in rows] == [
            ("land/crew", ["x, on deneb, in Flume stream madswan: stays: can land on your send of land/crew"], [{"bolt": "x", "host": "deneb", "can": True, "head": BOLT_HEAD, "stays": True,
                                                                                          "wait": {"on": "send", "why": "stays", "hold": None}}])]
        assert rows[0]["cmds"] == []

    def test_a_piece_the_runner_reads_unmerged_keeps_it_off_the_row(self):
        assert self.rows({1: "landed", 2: "submitted", 3: "landed"}) == []

    def test_a_fix_in_flight_on_it_holds_its_landing(self):
        """bolt-teams "A review note marked fix": x's row says it lands once that fix has merged or been dropped."""
        fix = {"Request": "5", "Act": "launch", "Host": "deneb", "Work": "fix/x/rail-word", "Repo": "afterthought/crew", "Kind": "fix",
               "Name": "x--rail-word", "Base": "bolt/x"}
        rows = self.rows({1: "landed", 2: "landed", 3: "landed", 5: "code"}, extra=[fix])
        assert rows[0]["what"][1] == "x, on deneb, in Flume stream madswan: lands once fix/x/rail-word has merged or been dropped"
        assert self.rows({1: "landed", 2: "landed", 3: "landed", 5: "landed"}, extra=[fix])[0]["bolts"][0]["can"] is True


class TestPreviews:
    """The rail read's put-away of each preview whose card or row is gone, and its change of each card whose preview
    the runner reports anew, on the drive's main machine alone (rail-cards "A card closed elsewhere", "A row gone
    with no raise of its card", "A card is changed in place when the runner reports its preview anew"; Decisions 7 and
    8 of a-cards-preview-is-asked-of-the-runner): plan.sweep_previews and plan.previews_changed on a stand-in."""
    HEAD = "abc1234" + "0" * 33
    CARD = dict(label="wrnl", card="req_k1", key=f"land/{KIT}", by="wrnl-ops", host="mac-studio")
    POSTED = {"Act": "card.post", "Key": f"land/{KIT}", "By": "wrnl-ops", "Card": "req_k1", "Heads": "tenant-environments@abc1234"}

    class Acts:
        def __init__(self, test, here="mac-studio"):
            self.test, self.here, self.notes = test, here, []

        def host(self):
            return self.here

        def now(self):
            return NOW

        def runner(self, label):
            return list(self.test.requests), dict(self.test.reads)

        def preview_note(self, label, key, note):
            """The card's raise, which keeps what it now tells the card (told_kept)."""
            self.notes.append((key, note))
            plan.told_keep(label, key, self.test.telling)

    @pytest.fixture(autouse=True)
    def state(self, monkeypatch, tmp_path):
        import runner
        from facts import FactsWrite
        self.runner, self.writes, self.telling = runner, [], {}
        self.requests, self.reads = [], self.alpha()
        monkeypatch.setattr(plan, "CARDS", tmp_path)

        def write(fleet, label, change, subject, act=None, on=(), fields=None, **more):
            text = runner.REQUESTS + "".join("\n" + "\n".join(r.lines()) + "\n" for r in self.requests)
            w = FactsWrite("%rec: Bolt\n%key: Bolt\n", files={"requests.rec": text}, runners=self.reads, label=label)
            change(w)
            new = plan.Plan(w.files["requests.rec"]).recs("Request")[len(self.requests):]
            self.requests += new
            self.writes.append(dict(subject=subject, fields=fields, requests=[(r.get("Work"), r.get("Done")) for r in new]))
        monkeypatch.setattr(plan, "write", write)

    def alpha(self, previews=""):
        files = {"runner.rec": plan.Plan(self.runner.RUNNER + f"\nHost: {BOX}\nVersion: 0.6.0\nSince: 2026-11-08T11:00:00Z\n"),
                 "previews.rec": plan.Plan(self.runner.PREVIEWS + previews)}
        return {BOX: self.runner.host_read("wrnl", BOX, "5" * 40, files, {})}

    def ask(self, n, work="bolt/tenant-environments", ago=10):
        return plan.Rec("Request", self.runner.request_fields(n, "preview", work, self.runner.preview_fields(
            BOX, KIT, "bolt/tenant-environments" if work.startswith("bolt/") else work.replace("unit/", "change/"), self.HEAD),
            iso(ago), "wrnl-ops"))

    def read(self, rows_=(), cards_=(), entries=(), unread=None, machine="mac-studio"):
        fleet = dict(FLEET, drives={"wrnl": dict(FLEET["drives"]["wrnl"], machine=machine)})
        found = [("wrnl", "WrenleyGroup/crew-state", "tip", the_plan())]
        return fleet, dict(found=found, rows=list(rows_), cards=list(cards_), unread=unread or {}, batched={"wrnl": {}},
                           logs={"wrnl": list(entries)}, runs={}, kits=kits_of(found))

    def test_a_dead_ask_has_its_done_written_on_the_main_machine_and_none_on_another_host(self):
        self.requests = [self.ask(1)]
        fleet, read = self.read()
        got = plan.sweep_previews(fleet, read, self.Acts(self))
        assert got == [dict(label="wrnl", work="bolt/tenant-environments", revision=self.HEAD, said="put away, its card or row gone")]
        assert [(w["subject"], w["fields"], w["requests"]) for w in self.writes] == [
            (f"plan(card): preview of tenant-environments put away from land/{KIT}", {"Key": f"land/{KIT}", "State": "done"},
             [("bolt/tenant-environments", "yes")])]
        assert ("previews put away, their card or row gone:\n  bolt/tenant-environments at abc1234 (wrnl): put away, its card or "
                "row gone") in text([], previews=got)
        self.requests, self.writes = [self.ask(1)], []
        fleet, read = self.read(machine=BOX)
        assert plan.sweep_previews(fleet, read, self.Acts(self)) == [] and self.writes == []

    def test_an_ask_under_two_minutes_old_or_of_a_live_row_is_kept(self):
        self.requests = [self.ask(1, ago=1)]
        fleet, read = self.read()
        assert plan.sweep_previews(fleet, read, self.Acts(self)) == [] and self.writes == []
        self.requests = [self.ask(1)]
        land = dict(label="wrnl", group="land", key=f"land/{KIT}", bolts=[dict(bolt="tenant-environments", can=True)])
        fleet, read = self.read(rows_=[land])
        assert plan.sweep_previews(fleet, read, self.Acts(self)) == [] and self.writes == []

    def test_a_blind_prefix_keeps_its_asks(self):
        """read.1: while the run record can't be read from its branch, every batch line's ask stands."""
        self.requests = [self.ask(1, "unit/early")]
        fleet, read = self.read(unread={"wrnl": {"wrnl/main": "fatal: bad object"}})
        assert plan.sweep_previews(fleet, read, self.Acts(self)) == [] and self.writes == []
        fleet, read = self.read()
        assert [x["work"] for x in plan.sweep_previews(fleet, read, self.Acts(self))] == ["unit/early"]

    def test_a_waiting_card_is_changed_once_when_the_runners_report_moves_and_not_on_the_read_after(self):
        """rail-cards "The runner reports a preview brought up" and "A report that changes nothing the card says"."""
        import json
        self.requests = [self.ask(1)]
        plan.told_keep("wrnl", f"land/{KIT}", {"1": "asked"})
        up = {"name": "kit-te", "branch": "bolt/tenant-environments", "revision": self.HEAD, "state": "up", "addresses": {"web": "http://w"}}
        self.reads = self.alpha(f"\nRequest: 1\nOutcome: done\nStatus: {json.dumps(up)}\nListed: yes\nAt: {iso(1)}\n")
        fleet, read = self.read(cards_=[self.CARD], entries=[self.POSTED])
        acts, self.telling = self.Acts(self), {"1": "up"}
        got = plan.previews_changed(fleet, read, acts)
        assert acts.notes == [(f"land/{KIT}", "tenant-environments: Its preview of abc1234 is up")]
        assert got == [dict(label="wrnl", key=f"land/{KIT}", note="tenant-environments: Its preview of abc1234 is up", said=None)]
        self.reads = self.alpha(f"\nRequest: 1\nOutcome: done\nStatus: {json.dumps(up)}\nListed: yes\nAt: {iso(0)}\n")
        acts = self.Acts(self)
        assert plan.previews_changed(fleet, read, acts) == [] and acts.notes == []

    def test_an_answered_card_is_left(self):
        """rail-cards "The user answered the card"."""
        self.requests = [self.ask(1)]
        self.reads = self.alpha(f"\nRequest: 1\nOutcome: refused\nWords: no preview\nAt: {iso(1)}\n")
        fleet, read = self.read(cards_=[self.CARD], entries=[self.POSTED, {"Act": "card.answer", "Card": "req_k1", "Key": f"land/{KIT}"}])
        acts = self.Acts(self)
        assert plan.previews_changed(fleet, read, acts) == [] and acts.notes == []

    def test_a_card_posted_with_no_key_is_passed_over(self):
        """code.2: an agent's own question, posted with no Key (rail_times keeps its key None), carries no ask; the
        planner's and ops's alike are passed over, and the card beside them is still changed."""
        self.requests = [self.ask(1)]
        own = [dict(label="wrnl", card=f"req_q{n}", key=None, by=by, host="mac-studio") for n, by in enumerate(("wrnl-planner", "wrnl-ops"))]
        fleet, read = self.read(cards_=[*own, self.CARD], entries=[{"Act": "card.post", "By": "wrnl-planner", "Card": "req_q0"}, self.POSTED])
        acts, self.telling = self.Acts(self), {"1": "asked"}
        assert [(x["key"], x["note"]) for x in plan.previews_changed(fleet, read, acts)] == [
            (f"land/{KIT}", "tenant-environments: Its preview of abc1234 is asked of the runner on chuck-herdr-alpha")]

    def test_a_lost_cache_changes_the_card_once(self):
        """rail-cards "What was told is lost"."""
        self.requests = [self.ask(1)]
        fleet, read = self.read(cards_=[self.CARD], entries=[self.POSTED])
        acts, self.telling = self.Acts(self), {"1": "asked"}
        assert [x["note"] for x in plan.previews_changed(fleet, read, acts)] == [
            "tenant-environments: Its preview of abc1234 is asked of the runner on chuck-herdr-alpha"]
        assert plan.told_read("wrnl") == {f"land/{KIT}": {"1": "asked"}}
        acts = self.Acts(self)
        assert plan.previews_changed(fleet, read, acts) == [] and acts.notes == []


class TestABoltOnMainHasNoLandLine:
    """bolt-teams "A bolt read landed on main is offered no more", its scenario "Not under land on the rail"
    (a-landed-bolt-is-closed-and-offered-no-more, Decision 6): a bolt whose landing reads landed, its close not yet
    recorded, has no line under land on the rail (plan.rail_rows); one with no launch of its own whose kit's main lacks
    its work keeps its line saying it lands under the crew that started it. apex-zones stands for both, its unit
    zone-one landed on bolt/apex-zones at d185a87 and no launch of its own; main_tip, main_holds and landed_by stand for
    git."""
    LANDED = "6cfc4ae" + "0" * 33

    def land_lines(self, monkeypatch, held):
        from facts import ran
        monkeypatch.setattr(plan, "main_tip", lambda repo: "e" * 40)
        monkeypatch.setattr(plan, "main_holds", lambda repo, tip, commits: {c: 0 if c in held else 1 for c in commits})
        monkeypatch.setattr(plan, "landed_by", lambda repo, tip, commits: self.LANDED)
        monkeypatch.setattr(plan, "drive_entries", lambda fleet, label: [])
        p = the_plan()
        requests, _ = runs(p)["wrnl"]
        n = {r.get("Work"): r.get("Request") for r in requests if r.get("Act") == "launch"}
        requests = [r for r in requests if r.get("Work") != "bolt/apex-zones"]
        reads = ran({n["unit/zone-one"]: "landed"}, host=BOX, label="wrnl", repository="/kit/main", keeps=(f"WrenleyGroup/{KIT}",))
        held_ = {"wrnl": {"batches": [], "closed": set(), "posts": set(), "due": set(), "unanswered": {}, "refused": {},
                          "stopped": {}, "phases": {}}}
        return [w for r in plan.rail_rows(FLEET, [("wrnl", "WrenleyGroup/crew-state", "tip", p)], survey(), [], {}, held_,
                                          {"wrnl": (requests, reads)}) if r["group"] == "land" and r["key"] == f"land/{KIT}"
                for w in r["what"][1:]]

    def test_a_bolt_read_landed_on_main_has_no_line_and_one_main_lacks_keeps_its_legacy_line(self, monkeypatch):
        assert self.land_lines(monkeypatch, held=(BOLT_HEAD,)) == []
        assert self.land_lines(monkeypatch, held=()) == [
            f"apex-zones, on {BOX}, in Flume stream wrnl: apex-zones was started before bolts were base places and lands under "
            "the crew that started it"]


class TestStepCardsFold:
    """rail-cards "The rail's read changes a step's card that does not name its environments as they stand" (record
    0070, Decision 7): the cards from before record 0070, one for each host's record of one step, become one, and a
    card whose row gained a host is changed in place, at the rail's read on the main level's host."""

    def es(self):
        from test_ops import disk, done_before
        return (done_before("mac-studio", 6) + done_before("macbook-pro", 7) + done_before("deneb", 41)
                + [disk("mac-studio", 2), disk("macbook-pro", 3), disk("deneb", 4)])

    def posts(self, *keyed):
        return [dict(Act="card.post", Key=k, Card=c, By="wrnl-ops", At=iso(20), **f) for k, c, f in keyed]

    def rows(self, es, posts):
        import ops
        return [dict(r, at=NOW) for r in ops.rows(None, "wrnl", es, posts)]

    def test_three_cards_from_before_become_one_the_first_hosts_changed_and_the_others_closed_naming_it(self):
        es, posts = self.es(), self.posts(("op/mac-studio/7", "req_7", {}), ("op/macbook-pro/8", "req_8", {}), ("op/deneb/42", "req_42", {}))
        rows_ = self.rows(es, posts)
        assert [r["key"] for r in rows_] == ["op/mac-studio/7"]
        c7, c8, c42 = (card(k, c, "wrnl-ops") for k, c, _ in [("op/mac-studio/7", "req_7", 0), ("op/macbook-pro/8", "req_8", 0), ("op/deneb/42", "req_42", 0)])
        j = plan.sweep_judged("mac-studio", rows_, [c7, c8, c42], es + posts, {"op/mac-studio/7": ("wrnl-ops", "mac-studio")}, set(), set(), NOW)
        assert j["moved"] == [(c7, rows_[0], "macbook-pro waits on it too; deneb waits on it too")]
        assert j["gone"] == [(c8, None, "Asked on op/mac-studio/7 with mac-studio and deneb"),
                             (c42, None, "Asked on op/mac-studio/7 with mac-studio and macbook-pro")]
        raised = []
        out, acts = swept(rows_, [c7, c8, c42], es + posts,
                          raises={"op": lambda fleet, row, acts=None, note="Raised again": raised.append((row["key"], note)) or "req_7"})
        assert raised == [("op/mac-studio/7", "macbook-pro waits on it too; deneb waits on it too")]
        assert [(d["key"], d["did"], d["words"]) for d in out["done"]] == [
            ("op/macbook-pro/8", "withdrawn", "Asked on op/mac-studio/7 with mac-studio and deneb"),
            ("op/deneb/42", "withdrawn", "Asked on op/mac-studio/7 with mac-studio and macbook-pro"),
            ("op/mac-studio/7", "changed", "macbook-pro waits on it too; deneb waits on it too")]

    def test_a_card_whose_row_gained_a_host_is_changed_in_place_and_one_the_user_answered_is_left(self):
        from test_ops import S1
        es = self.es()
        posts = self.posts(("op/mac-studio/7", "req_7", {"Heads": f"mac-studio@{S1} macbook-pro@{S1}"}))
        rows_ = self.rows(es, posts)
        c7 = card("op/mac-studio/7", "req_7", "wrnl-ops")
        owners = {"op/mac-studio/7": ("wrnl-ops", "mac-studio")}
        assert plan.sweep_judged("mac-studio", rows_, [c7], es + posts, owners, set(), set(), NOW)["moved"] == [(c7, rows_[0], "deneb waits on it too")]
        answered = posts + [dict(Act="card.answer", Card="req_7", By="wrnl-ops", At=iso(10))]
        assert plan.sweep_judged("mac-studio", rows_, [c7], es + answered, owners, set(), set(), NOW)["moved"] == []
        same = self.posts(("op/mac-studio/7", "req_7", {"Heads": f"mac-studio@{S1} macbook-pro@{S1} deneb@{S1}"}))
        assert plan.sweep_judged("mac-studio", self.rows(es, same), [c7], es + same, owners, set(), set(), NOW)["moved"] == []
        from test_ops import DISK, e
        done = es + [e("ops.step", env="deneb", minutes=9, Head=S1, Key=DISK, State="done", Doer="user")]
        assert plan.sweep_judged("mac-studio", self.rows(done, same), [c7], done + same, owners, set(), set(), NOW)["moved"] == [
            (c7, self.rows(done, same)[0], "deneb's is recorded done")]


class TestClaimsCard:
    """The design agent's card of Boom's waiting batches, claims/waiting (rail-cards "The rail lists the open claims card
    apart", Decision 8 of crews-design-role-keeps-each-decision-in-boom): a crew key kind of its own, listed apart by
    crew rail and never closed by its sweep as a card whose row is gone."""

    def test_claims_is_a_crew_key_kind_of_its_own(self):
        assert (plan.crews_key("claims/waiting"), plan.card_kind("claims/waiting")) == ("claims", "claims")
        assert plan.card_kind("claims/waiting@wrnl") == "claims"

    def test_claims_card_is_listed_under_a_heading_of_its_own_and_not_as_rowless(self):
        c = card("claims/waiting", "req_c1", "wrnl-design")
        out = text([], cards=[c])
        heads = [l for l in out.splitlines() if l and not l.startswith(" ")]
        assert heads[-1] == "Boom's batches waiting on you, on the design agent's card:"
        assert out.splitlines()[-1].endswith(
            "claims/waiting (wrnl), raised by wrnl-design on mac-studio; boom accept --waiting lists them, and crew claims "
            "reads them again")
        assert "row is gone" not in out and "decision records" not in out and "questions" not in out

    def test_claims_card_tapped_is_listed_saying_so(self):
        c = dict(card("claims/waiting", "req_c1", "wrnl-design"), answered={"at": NOW, "answer": "seen"})
        assert f", tapped {NOW.astimezone():%H:%M};" in text([], cards=[c])

    def test_claims_card_is_never_judged_gone_by_the_sweep(self):
        c = card("claims/waiting", "req_c1", "wrnl-design")
        j = TestSweepJudged().judged(cards_=[c], labels={"wrnl"})
        assert (j["gone"], j["questions"], j["records"], j["held"], j["left_fleet"], j["claims"]) == ([], [], [], [], [], [c])
        assert plan.cards_owned([("wrnl", j)], {}) == {"wrnl-design": {"req_c1": False}}  # its answer, not yet recorded, read in its owner's name
        assert plan.stray_cards(FLEET, [], survey(), [], [c], {}) == []

    def test_claims_card_whose_owner_left_the_fleet_is_withdrawn_saying_how_it_is_raised_again(self):
        c = card("claims/waiting", "req_c1", "wrenley-design")
        j = TestSweepJudged().judged(cards_=[c], labels={"wrnl"})
        assert j["left_fleet"] == [(c, cards.left_said("wrenley-design", "claims/waiting"))]
        assert cards.left_said("wrenley-design", "claims/waiting") == (
            "wrenley-design left the fleet, so an answer here reaches nobody. Boom's waiting batches are carded again "
            "with crew claims by the design agent of the drive that holds them now.")


class TestRecordOfABoomKit:
    """plan.record_boom_close and the sweep's judgment of it, Decision 11 of crews-design-role-keeps-each-decision-in-boom
    (rail-cards "A record card of a repository that keeps its decisions in Boom is closed"): a record card of a kit
    whose main, as last fetched, now declares it keeps its decisions in Boom is closed saying so; one whose declaration
    can't be read is kept, why said."""
    MOVED = "sluice keeps its decisions in Boom now: this record's decision is a claim there."

    @pytest.mark.parametrize("key", ["record/sluice/0071", "record/sluice/0071/abc1234"])
    def test_a_record_card_of_a_boom_kit_is_closed_saying_its_decision_is_a_claim_there(self, key):
        assert plan.record_boom_close(key, {"sluice": {"name": "sluice"}}) == {"outcome": self.MOVED}
        rec = card(key, "req_r71", "wrnl-design")
        j = TestSweepJudged().judged(cards_=[rec], labels={"wrnl"})
        j2 = plan.sweep_judged("mac-studio", [], [rec], [], OWNERS, set(), {4}, NOW, labels={"wrnl"},
                               declared={"sluice": {"name": "sluice"}})
        assert (j["gone"], j["records"]) == ([], [rec])
        assert (j2["gone"], j2["records"]) == ([(rec, self.MOVED, None)], [])

    def test_a_record_card_of_a_boom_kit_whose_declaration_cant_be_read_is_kept_saying_why(self):
        why = plan.record_boom_close("record/sluice/0071", {"sluice": {"why": "it holds no key repository"}})
        assert why == {"why": "crew can't read .config/boom.toml on sluice's main: it holds no key repository, so its record's card is kept"}
        rec = card("record/sluice/0071", "req_r71", "wrnl-design")
        j = plan.sweep_judged("mac-studio", [], [rec], [], OWNERS, set(), {4}, NOW, labels={"wrnl"},
                              declared={"sluice": {"why": "it holds no key repository"}})
        assert (j["gone"], j["records"]) == ([], [rec])
        out = text([], cards=[rec], declared={"wrnl": {"sluice": {"why": "it holds no key repository"}}})
        assert f"    left:   {why['why']}" in out

    def test_a_record_card_of_a_boom_kit_that_keeps_its_records_or_was_not_read_stays_open(self):
        assert plan.record_boom_close("record/crew/0071", {"crew": {}}) is None
        assert plan.record_boom_close("record/crew/0071", {}) is None and plan.record_boom_close("record/crew/0071", None) is None
        assert plan.record_boom_close("proposal/4", {"sluice": {"name": "sluice"}}) is None

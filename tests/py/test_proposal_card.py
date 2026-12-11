"""A proposal's Pending You card (plan-proposals spec, briefs.9, record 0031): cards.proposal_card, as crew raises it,
on the plan at the tip and the plan its commands leave, with its picture. The logic tier starts no process, so drawing
it here proves crew needs nothing installed to draw it. The rail's sweep raises it again only on the plan as it stands
(plan.raise_proposal, chain_closed). Raising the card is the proposals journey's (t-journey-plan)."""
import json
import re
import struct
import zlib

import pytest

from facts import FLEET, STANDING, FactsWrite, apply, based, keeping, known, plan_text

import cards
import plan

KIT = "switchboard-kit"
LONG = "a-long-unit-name-that-runs-past-the-width-of-a-phone-line"


def fresh():
    return FactsWrite(plan_text(bolts=[("deploys", KIT, None), ("pages", KIT, None)],
                                units=[(u, KIT, "deploys", []) for u in ("a-first", "b-second", "c-third", "d-fourth")]
                                + [("m-move", KIT, "pages", [])]))


def png(data):
    """A PNG's width and height, and whether its pixels hold the dropped and the new colours."""
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    w, h, depth, kind = struct.unpack(">IIBB", data[16:26])
    raw, i = b"", 8
    while i < len(data):
        n, t = struct.unpack(">I4s", data[i:i + 8])
        raw += data[i + 8:i + 8 + n] if t == b"IDAT" else b""
        i += 12 + n
    raw = zlib.decompress(raw)
    rows = [raw[y * (3 * w + 1) + 1:(y + 1) * (3 * w + 1)] for y in range(h)]
    has = lambda c: any(bytes.fromhex(c) in r for r in rows)
    return w, h, (depth, kind), has("e07b4f"), has("8fb9ae")


# cards.proposal_card on the facts crew raises a proposal's card from: the plan at the tip, the plan the commands
# leave, and the proposal's case and commands, parsed. One checkbox list, a box for each new unit only, ticked.
def adds(prefix, k):
    return [f'unit add {prefix}-{i} "Unit {i}." --repo switchboard-kit' for i in range(1, k + 1)]


def built(n, case, *dos, session=None, state="open", applied=None):
    """The card of a proposal of dos on fresh's plan, the plan it leaves built from applied, dos unless given: a start
    asks a runner the fixture has not."""
    argvs = [plan.do_args("wldn", d) for d in dos]
    return cards.proposal_card(dict(n=n, state=state, case=case, before=fresh().plan,
                                    after=apply(fresh(), *(dos if applied is None else applied)).plan, argvs=argvs, session=session))


DOS = ('unit drop c-third "Not needed now."', 'unit amend b-second "The second thing, done better."',
       'unit add e-fifth "The fifth thing is built." --bolt deploys',
       f'unit add {LONG} "A unit whose name is longer than a phone\'s line." --bolt deploys --before a-first')


class TestBuiltDropAmendAdd:
    B = None

    @classmethod
    def setup_class(cls):
        cls.B = built(1, "The third unit is not needed. The second needs more. Two units finish the bolt.", *DOS)

    def test_its_title_is_the_kind_and_the_thing_with_its_counts_and_no_number_or_question(self):
        c = self.B["card"]
        assert self.B["key"] == "proposal/1"
        assert c["title"] == "Plan change to deploys: 1 dropped, 1 amended, 2 new"
        assert c["summary"] == ("The third unit is not needed. Each new unit below goes ahead as proposed unless you leave it out. "
                                "What it drops or amends applies with it.")
        assert c["context"]["background"] == "The third unit is not needed. The second needs more. Two units finish the bolt."

    def test_it_is_one_checkbox_list_of_its_new_units_ticked_with_no_box_for_the_drop_or_the_amendment(self):
        c = self.B["card"]
        assert (c["kind"], c["intent"]) == ("multi", "decide") and "approve" not in c and "questions" not in c
        assert [(o["id"], o["label"]) for o in c["options"]] == [("add:e-fifth", "Add e-fifth for later"),
                                                                     (f"add:{LONG}", f"Add {LONG} for later")]
        assert c["recommendedIds"] == ["add:e-fifth", f"add:{LONG}"] and c["multi"] == {"min": 0, "max": 2}
        assert c["options"][0]["detail"] == "The fifth thing is built."
        assert [(b["unit"], b["is"], b["ticked"]) for b in self.B["boxes"]] == [("e-fifth", "new", True), (LONG, "new", True)]

    def test_its_face_holds_a_paragraph_for_each_new_unit_and_the_dropped_one_with_its_direction(self):
        md = self.B["card"]["artifacts"][0]
        assert (md["kind"], md["lang"], md["title"]) == ("code", "markdown", "The new and dropped units")
        text = "\n".join(md["lines"])
        assert "**Drop c-third**\n\nUnit c-third.\n\nWhy: Not needed now." in text
        assert "**Add e-fifth**\n\nThe fifth thing is built.\n\nDirection: into deploys." in text
        assert f"**Add {LONG}**\n\nA unit whose name is longer than a phone's line.\n\nDirection: into deploys, before a-first." in text
        assert "b-second" not in text

    def test_its_picture_is_crews_own_png_1560_wide_uploaded_by_its_name_and_its_change_as_text(self):
        img, text = self.B["card"]["artifacts"][1:]
        assert (img["kind"], img["ref"], img["upload"]) == ("image", "proposal-1.png", True)
        w, h, form, dropped, new = png(self.B["picture"])
        assert (w, form, dropped, new) == (1560, (8, 2), True, True)
        assert (text["lang"], text["title"]) == ("text", "The change, in text") and max(len(l) for l in text["lines"]) <= 40

    def test_it_asks_nothing_in_words(self):
        c = self.B["card"]
        assert "text" not in c and not [q for q in c.get("questions") or [] if q["kind"] == "text"]


def test_the_text_of_a_proposal_that_drops_and_adds():
    text = "\n".join(built(2, "One goes, one comes.", 'unit drop a-first "Superseded."',
                           'unit add c-new "The new thing." --bolt deploys')["card"]["artifacts"][-1]["lines"])
    assert "DROP   a-first\n       Superseded." in text and "ADD    c-new\n       The new thing." in text
    assert "ONCE APPROVED\n" in text and " + c-new" in text.split("ONCE APPROVED")[1]


def test_a_proposal_with_no_new_unit_is_a_hold_to_approve_of_low_risk():
    c = built(3, "The last goes first.", "unit order d-fourth --first")["card"]
    assert c["title"] == "Plan change to deploys: 1 moved"
    assert (c["kind"], c["approve"], c["recommendedIds"]) == ("approve", {"action": "Apply the plan change to deploys", "risk": "low",
                                                                         "reversible": True}, ["approve"])
    assert [a["kind"] for a in c["artifacts"]] == ["image", "code"]
    assert c["summary"] == "The last goes first. Approved, all of it applies."


def test_a_proposal_of_drops_alone_is_a_hold_to_approve_declined_with_a_note_to_keep_one():
    b = built(10, "Three units are not needed. They were superseded.", 'unit drop a-first "Superseded."',
              'unit drop b-second "Done elsewhere."', 'unit drop c-third "Not needed now."')
    c = b["card"]
    assert c["title"] == "Plan change to deploys: 3 dropped"
    assert (c["kind"], c["intent"], c["approve"]["risk"], c["approve"]["reversible"]) == ("approve", "approve", "low", True)
    assert "options" not in c and "questions" not in c and b["boxes"] == []
    assert c["summary"] == ("Three units are not needed. Approved, all of it applies. Declined, none of it does, and your note "
                            "tells the planner what to keep.")
    md = c["artifacts"][0]
    assert md["title"] == "The dropped units"
    text = "\n".join(md["lines"])
    for u, why in (("a-first", "Superseded."), ("b-second", "Done elsewhere."), ("c-third", "Not needed now.")):
        assert f"**Drop {u}**\n\nUnit {u}.\n\nWhy: {why}" in text


STAGING, SEAM = "you-sign-in-to-staging", "one-seam-turns-every-credential-into-a-principal"


def madswan():
    """madswan's plan before its renames: the started bolt you-sign-in-to-staging and its unit in flywheel-cloud, and a
    bolt and a queued unit in tailrace."""
    return FactsWrite(plan_text(bolts=[(STAGING, "flywheel-cloud", True), ("trc-1", "tailrace", False)],
                                units=[(SEAM, "flywheel-cloud", STAGING, []), ("moons", "tailrace", "trc-1", []),
                                       ("ledger", "tailrace", None, [])]), label="madswan")


def test_a_rename_is_a_block_naming_both_names_and_no_bolt(monkeypatch):
    """plan-proposals, madswan's renames proposed once each repository's work is finished (Decision 7 of
    a-repository-is-renamed-by-one-explicit-command): each rename is a RENAME KIT block naming its old name and its new
    and no bolt or unit, the picture draws no section for either, and it adds no unit, so the card is a hold to approve
    of low risk."""
    monkeypatch.setattr(plan.record, "reach", lambda label, eid=None: 0)
    monkeypatch.setattr(plan.crew, "this_host", lambda: "deneb")
    dos = ("kit rename flywheel-cloud boomdrive-cloud", "kit rename tailrace timber")
    fleet = {"drives": {"madswan": dict({"label": "madswan", "machine": "deneb", "runs": STANDING}, **keeping("/d/agentplot", "afterthought/crew"))},
             "hosts": {"deneb": {"ssh": "deneb", "kind": "darwin"}}}
    landed = lambda n, repo: f"Id: 2026110{n}T100000Z-deneb-1-{n}\nAt: 2026-11-0{n}T10:00:00Z\nHost: deneb\nBy: chuck\nAct: bolt.land\nRepo: {repo}\n"
    finished = lambda: FactsWrite(plan_text(bolts=[("crew-bolt", "crew", False)], units=[("crew-unit", "crew", "crew-bolt", [])]),
                                  label="madswan", files={"runs/deneb/2026-11-05.rec": plan.record.DESCRIPTOR + landed(1, "flywheel-cloud")
                                                          + "\n" + landed(2, "tailrace")})
    w = finished()
    apply(w, *dos, ctx=known(w, fleet=fleet, n=1))
    argvs = [plan.do_args("madswan", d) for d in dos]
    b = cards.proposal_card(dict(n=5, state="open", case="Two repositories were renamed on their forge. Their records follow.",
                                 before=finished().plan, after=w.plan, argvs=argvs, session=None))
    c = b["card"]
    assert (c["kind"], c["approve"]["risk"], b["boxes"]) == ("approve", "low", []) and "options" not in c
    assert c["title"] == "Plan change to flywheel-cloud and tailrace"
    assert c["summary"] == "Two repositories were renamed on their forge. Approved, all of it applies."
    assert [a["kind"] for a in c["artifacts"]] == ["image", "code"]
    assert c["artifacts"][-1]["lines"] == [
        "RENAME KIT", "       flywheel-cloud → boomdrive-cloud", "       its work is finished; its", "       launches, landings and record",
        "       sources are renamed", "", "RENAME KIT", "       tailrace → timber", "       its work is finished; its",
        "       launches, landings and record", "       sources are renamed"]
    d = cards.drawn(finished().plan, w.plan, argvs)
    assert d["sections"] == [] and d["renames"] == [("flywheel-cloud", "boomdrive-cloud"), ("tailrace", "timber")]
    assert png(b["picture"])[0] == 1560


def test_a_kits_rename_reads_on_the_proposals_page_with_what_it_renames():
    """crew plan proposed <n>: a rename's change names its old and new names, the bolts it renames with the started one
    marked, its units and chores, and that approval drops, adds and launches nothing (plan.describe)."""
    p = plan.Rec("Proposal", [("Proposal", "5"), ("Case", "Renamed on its host."), ("Do", "kit rename flywheel-cloud boomdrive-cloud"),
                              ("State", "open"), ("Opened", "2026-11-05"), ("By", "madswan-planner")])
    c, = plan.describe(FLEET, "madswan", madswan().plan, p, alone=True)["changes"]
    assert c["bolts"] == [STAGING] and c["lines"] == [
        "**Rename kit `flywheel-cloud`** to `boomdrive-cloud`, as its host renamed it", f"Bolts: `{STAGING}` (started)",
        f"Units and chores: `{SEAM}`", "On approval: each names the kit by its new name; nothing is dropped, added or launched again."]


def test_a_lone_row_is_the_choice_of_its_two_sides_since_a_list_holds_two_at_least():
    b = built(4, "One more unit, queued.", 'unit add g-one "One unit for later." --repo switchboard-kit')
    c = b["card"]
    assert c["title"] == "Plan change to the switchboard-kit queue: 1 new"
    assert (c["kind"], [o["id"] for o in c["options"]], c["recommendedIds"]) == ("choice", ["add:g-one", "unticked"], ["add:g-one"])
    assert [(o["label"], o.get("consequence")) for o in c["options"]] == [
        ("Queue g-one for later", "It waits in the switchboard-kit queue until a bolt takes it."),
        ("Leave g-one out", "It is not added to the plan.")]
    assert c["summary"] == "One more unit, queued."
    dropped = built(5, "x.", 'unit drop c-third "Not needed now."')["card"]
    assert (dropped["kind"], "options" not in dropped) == ("approve", True)
    assert dropped["summary"].endswith("Declined, none of it does, and your note tells the planner what to keep.")
    beside = built(5, "x.", 'unit drop c-third "Not needed now."', 'unit add g-one "One unit." --bolt deploys')["card"]
    assert ([o["id"] for o in beside["options"]], beside["recommendedIds"]) == (["add:g-one", "unticked"], ["add:g-one"])
    assert beside["summary"] == "x. What it drops or amends applies with it."


def test_a_lone_unit_moved_into_a_bolt_the_proposal_starts_starts_now_or_stays_queued():
    """plan-proposals "Into a bolt the proposal starts" and "A lone unit moved from a queue", in proposal 73's shape: a
    new bolt, a queued unit moved into it, and the bolt started. The plan it leaves is built without the start, which
    asks a runner the fixture has not; starts is read from the commands."""
    def queued():
        return FactsWrite(plan_text(bolts=[("deploys", KIT, None)], units=[("a-first", KIT, "deploys", []), ("q-one", KIT, None, [])]))
    dos = ('bolt new y "Commands stop freezing." --repo switchboard-kit', "unit move q-one y", "bolt start y")
    b = cards.proposal_card(dict(n=73, state="open", case="The queued unit starts now in a bolt of its own.", before=queued().plan,
                                 after=apply(queued(), *dos[:2]).plan, argvs=[plan.do_args("wldn", d) for d in dos], session=None))
    c = b["card"]
    assert (c["kind"], [o["id"] for o in c["options"]], c["recommendedIds"]) == ("choice", ["add:q-one", "unticked"], ["add:q-one"])
    assert [(o["label"], o["consequence"]) for o in c["options"]] == [
        ("Start q-one now", "It moves into bolt y, which this change starts, and is built now."),
        ("Leave q-one out for now", "It stays in the switchboard-kit queue.")]
    assert c["summary"] == "The queued unit starts now in a bolt of its own."


def test_seven_new_units_are_two_lists_of_four_and_three_on_one_card():
    c = built(6, "Seven units for the queue.", *adds("s", 7))["card"]
    assert "kind" not in c and c["about"] == {"kind": "other", "title": "Plan change to the switchboard-kit queue"}
    assert [(q["id"], q["kind"], len(q["options"])) for q in c["questions"]] == [("rows-1", "multi", 4), ("rows-2", "multi", 3)]
    assert c["questions"][1]["title"] == "The change, part 2 of 2: each row as proposed"
    assert c["questions"][1]["recommendedIds"] == ["add:s-5", "add:s-6", "add:s-7"]


def test_sixteen_new_units_are_a_hold_to_approve_that_links_its_reading_session_first():
    b = built(7, "Sixteen units for the queue.", *adds("x", 16), session="http://mac-studio:19500")
    c = b["card"]
    assert (c["kind"], b["session"]) == ("approve", True)
    assert c["approve"]["action"] == "Apply the plan change to the switchboard-kit queue"
    assert c["summary"].startswith("Read it all in its crit reading: http://mac-studio:19500\n\nSixteen units for the queue.")
    assert c["context"]["links"] == [{"label": "Read proposal 7", "url": "http://mac-studio:19500"}]


def test_a_proposal_of_many_changes_goes_up_without_its_picture_past_pending_yous_megapixels_saying_why_once():
    """A picture past what Pending You takes for an image is never put, so no card says its picture "did not reach the
    card: Payload Too Large": thirty new units draw 1560 by 5742 pixels, past 8 megapixels, and the card goes up with
    the change in text alone, its background saying why, once."""
    b = built(11, "Thirty units for the queue.", *adds("w", 30))
    c = b["card"]
    assert b["picture"] is None and [a["title"] for a in c["artifacts"]] == ["The new units", "The change, in text"]
    assert c["context"]["background"] == ("Thirty units for the queue.\n\nIts picture is left off the card: at 1560 by 5742 "
                                          "pixels it is past the 8 megapixels Pending You takes for an image.")
    assert json.dumps(c).count("left off") == 1


def test_a_picture_past_pending_yous_5_mb_is_left_off_its_card_and_one_that_fits_is_put():
    head = b"\x89PNG\r\n\x1a\n" + struct.pack(">I4sII", 13, b"IHDR", 1560, 2000)
    shown = [{"kind": "image", "title": "The change, once approved", "ref": "p.png", "upload": True},
             {"kind": "code", "lang": "text", "title": "The change, in text", "ref": "p.txt", "lines": ["x"]}]
    heavy = cards.built("proposal/12", "Plan change to deploys: 1 new", "Case.", "Case.", artifacts=shown,
                        picture=head + bytes(cards.IMAGE_BYTES))
    assert heavy["picture"] is None and [a["title"] for a in heavy["card"]["artifacts"]] == ["The change, in text"]
    assert heavy["card"]["context"]["background"] == ("Case.\n\nIts picture is left off the card: at 5.0 MB it is past the "
                                                      "5 MB Pending You takes for an image.")
    light = cards.built("proposal/12", "Plan change to deploys: 1 new", "Case.", "Case.", artifacts=shown, picture=head)
    assert light["picture"] == head and light["card"]["artifacts"] == shown and light["card"]["context"]["background"] == "Case."


class Unopened:
    """A stand-in for the act's reach whose every start of a reading refuses with why, counting the starts."""

    def __init__(self, why):
        self.why, self.starts = why, 0

    def session(self, label, key, facts):
        self.starts += 1
        raise plan.Refusal(self.why)


def test_a_long_proposal_whose_reading_could_not_open_is_raised_naming_crew_card_session(capsys):
    """card-sessions "Both starts fail": the card says so after its first paragraph, within Pending You's budget, and
    names crew card session proposal/<n> as the planner's act, after two starts."""
    why = "crit ended before proposal/7's session was ready: stub: refused to start"
    argvs = [plan.do_args("wldn", d) for d in adds("x", 16)]
    facts = dict(n=7, state="open", case="Sixteen units for the queue.", before=fresh().plan, after=apply(fresh(), *adds("x", 16)).plan,
                 argvs=argvs, session=None)
    acts = Unopened(why)
    b = plan.card_built(acts, "wldn", cards.proposal_card, facts)
    c = b["card"]
    assert acts.starts == 2 and b["unread"] == why and c["context"]["links"] == []
    assert ("Its reading could not be opened: crew tries it again when the rail is read, and the planner starts it "
            "with crew card session proposal/7; this card then carries its link.") in c["summary"]
    assert len(c["summary"]) <= cards.SUMMARY
    assert c["context"]["background"].startswith(f"The reading could not be opened: {why}\n\n")
    assert capsys.readouterr().err.splitlines()[-1] == (
        f"card proposal/7: its reading could not be opened: {why}; crew card session proposal/7 starts it")


@pytest.mark.parametrize("dos, form", [
    (("unit order a-first --first",), "approve"), (adds("p", 1), "choice"), (adds("p", 5), "multi"), (adds("p", 6), "lists"),
    (adds("p", 16), "approve"), (('unit drop c-third "Not needed."', 'unit amend b-second "Better."'), "approve"),
    (('unit drop c-third "Not needed."', *adds("p", 1)), "choice")])
def test_a_proposals_card_form_is_read_from_its_commands_alone_as_its_card_is_built(dos, form):
    """cards.proposal_form, which a rewrite compares with the replaced proposal's, agrees with the card proposal_card
    builds: a hold-to-approve, a choice, one list or lists of questions."""
    assert cards.proposal_form([plan.do_args("wldn", d) for d in dos]) == form
    c = built(3, "Case.", *dos)["card"]
    assert {"approve": c.get("kind") == "approve", "choice": c.get("kind") == "choice", "multi": c.get("kind") == "multi",
            "lists": "questions" in c and "kind" not in c}[form]


def test_a_move_into_a_bolt_is_a_box_to_move_it_in():
    """A move beside an add, so a list: its box moves it in for later, deploys not started, and left out it stays where
    it stood."""
    c = built(8, "The moving page belongs with the deploys.", "unit move m-move deploys",
              'unit add e-fifth "The fifth thing is built." --bolt deploys')["card"]
    assert (c["kind"], c["title"]) == ("multi", "Plan change to pages and deploys: 2 new, 1 moved")
    assert c["options"][0]["label"] == "Move m-move in for later"
    assert c["options"][0]["consequence"] == ("It moves into bolt deploys, which has not started, and is built once deploys "
                                              "starts. Left out, it stays in bolt pages.")


def test_a_list_box_says_both_outcomes(monkeypatch):
    """plan-proposals "Both outcomes in a list": an add to a started bolt, its base place launched as its start leaves
    it (based), and a move from bolt pages into it."""
    monkeypatch.setenv("CREW_AGENT", "chuck@mac-studio")

    def started():
        return FactsWrite(plan_text(bolts=[("deploys", KIT, True), ("pages", KIT, None)],
                                    units=[("a-first", KIT, "deploys", []), ("m-move", KIT, "pages", [])]))
    dos = ('unit add b-new "The new thing." --bolt deploys', "unit move m-move deploys")
    c = cards.proposal_card(dict(n=12, state="open", case="Both join the running bolt.", before=started().plan,
                                 after=apply(based(started()), *dos).plan, argvs=[plan.do_args("wldn", d) for d in dos], session=None))["card"]
    assert [(o["label"], o["consequence"]) for o in c["options"]] == [
        ("Start b-new now", "It joins bolt deploys, which is running, and is built now. Left out, it is not added to the plan."),
        ("Start m-move now", "It moves into bolt deploys, which is running, and is built now. Left out, it stays in bolt pages.")]


def test_a_box_too_long_keeps_its_left_out_whole():
    """plan-proposals "Names too long for both": what happens kept is cut by whole words; "Left out," and what follows
    it stay whole, the consequence within what Pending You takes."""
    to, src = "a-bolt-" + "whose-name-runs-on-" * 4 + "to", "the-bolt-" + "it-stood-in-" * 5 + "first"

    def long():
        return FactsWrite(plan_text(bolts=[(to, KIT, None), (src, KIT, None)],
                                    units=[("a-first", KIT, to, []), ("m-move", KIT, src, [])]))
    dos = (f'unit add b-new "The new thing." --bolt {to}', f"unit move m-move {to}")
    c = cards.proposal_card(dict(n=13, state="open", case="Long names.", before=long().plan, after=apply(long(), *dos).plan,
                                 argvs=[plan.do_args("wldn", d) for d in dos], session=None))["card"]
    moved = c["options"][1]["consequence"]
    assert moved.endswith(f"… Left out, it stays in bolt {src}.") and len(moved) <= cards.DETAIL
    assert all(len(o["consequence"]) <= cards.DETAIL for o in c["options"])


class TestNewRowWords:
    """plan-proposals "Each new unit's choice says what happens to it" and "Leaving a new unit out says where it stays":
    cards.new_row_words on plain facts, no plan read."""

    @staticmethod
    def words(kind="add", unit="e", bolt="x", repo=KIT, came_from=None, running=False, starts=False, after=()):
        return cards.new_row_words(kind, unit, bolt, repo, came_from, running, starts, after)

    def test_into_a_started_bolt_it_starts_now(self):
        w = self.words(running=True)
        assert (w["go"], w["went"]) == ("Start e now", "It joins bolt x, which is running, and is built now.")
        w = self.words(kind="move", unit="m", came_from="p", running=True)
        assert (w["go"], w["went"]) == ("Start m now", "It moves into bolt x, which is running, and is built now.")

    def test_into_a_bolt_the_proposal_starts_it_starts_now(self):
        w = self.words(kind="move", unit="c", bolt="y", repo="flume", starts=True)
        assert (w["go"], w["went"]) == ("Start c now", "It moves into bolt y, which this change starts, and is built now.")

    def test_after_the_work_it_needs(self):
        w = self.words(running=True, after=["a-first"])
        assert (w["go"], w["went"]) == ("Start e after the work it needs",
                                        "It joins bolt x, which is running, and is built once a-first has landed on it.")
        w = self.words(running=True, after=["a-first", "b-second"])
        assert w["went"] == "It joins bolt x, which is running, and is built once a-first and b-second have landed on it."

    def test_into_a_bolt_not_started_it_is_for_later(self):
        w = self.words(bolt="deploys")
        assert (w["go"], w["went"]) == ("Add e for later", "It joins bolt deploys, which has not started, and is built once deploys starts.")
        w = self.words(kind="move", unit="m", bolt="deploys", came_from="pages")
        assert (w["go"], w["went"]) == ("Move m in for later",
                                        "It moves into bolt deploys, which has not started, and is built once deploys starts.")

    def test_into_a_queue_it_is_queued_for_later(self):
        w = self.words(unit="g", bolt=None)
        assert (w["go"], w["went"]) == ("Queue g for later", "It waits in the switchboard-kit queue until a bolt takes it.")

    def test_left_out_says_where_it_stays(self):
        w = self.words(unit="g", bolt=None)
        assert (w["leave"], w["left"]) == ("Leave g out", "it is not added to the plan.")
        w = self.words(kind="move", unit="c", bolt="y", repo="flume", starts=True)
        assert (w["leave"], w["left"]) == ("Leave c out for now", "it stays in the flume queue.")
        w = self.words(kind="move", unit="m", came_from="p", running=True)
        assert (w["leave"], w["left"]) == ("Leave m out for now", "it stays in bolt p.")


def test_a_closed_proposal_has_no_card_drawn_again():
    with pytest.raises(plan.Refusal, match="proposal 9 is dropped: it is closed, so it has no card"):
        built(9, "x", "unit order d-fourth --first", state="dropped")


def dos(*lines):
    return [plan.do_args("wldn", d) for d in lines]


class TestWhatARewriteChanged:
    """rail-cards "A proposal rewritten after the user's note": what a rewrite changed, read against the proposal it
    replaces (cards.proposal_since), which the card that follows the one the user answered says first; nothing when
    its commands and its case are the old's, so that card is withheld."""
    X, Y = 'unit add x "X lands first." --bolt deploys', 'unit add y "Y after." --bolt deploys'

    def test_a_unit_added_and_one_no_longer_added(self):
        assert cards.proposal_since(dos(self.Y), "Case.", dos(self.X), "Case.") == ["It adds x.", "It no longer adds y."]
        moved_in = dos(self.X, "unit move m-move deploys")
        assert cards.proposal_since(dos(self.X), "Case.", moved_in, "Case.") == ["It adds m-move."]

    def test_an_intent_reworded(self):
        reworded = 'unit add x "X lands first,   once its key is cut." --bolt deploys'
        assert cards.proposal_since(dos(self.X, self.Y), "Case.", dos(reworded, self.Y), "Case.") == ["It words x's intent otherwise."]
        assert cards.proposal_since(dos(self.X), "Case.", dos('unit add x "X lands first." --bolt deploys'), "Case.") == []

    def test_a_drop_added_and_one_no_longer_made(self):
        drop = 'unit drop a-first "Folded into x."'
        assert cards.proposal_since(dos(self.X), "Case.", dos(self.X, drop), "Case.") == ["It drops a-first."]
        assert cards.proposal_since(dos(self.X, drop), "Case.", dos(self.X), "Case.") == ["It no longer drops a-first."]

    def test_other_commands_changed_are_counted(self):
        assert cards.proposal_since(dos(self.X, "unit order d-fourth --first"), "Case.", dos(self.X, "unit order d-fourth --before a-first"),
                                    "Case.") == ["It changes 1 command."]
        assert cards.proposal_since(dos("unit order d-fourth --first"), "Case.", dos(self.X, "unit order d-fourth --before a-first"),
                                    "Case.") == ["It adds x.", "It changes 1 other command."]

    def test_a_case_rewritten_alone(self):
        assert cards.proposal_since(dos(self.X), "X first,\nas you said.", dos(self.X), "X first, as   you said.") == []
        assert cards.proposal_since(dos(self.X), "X first.", dos(self.X), "X first, then y.") == ["Its case is rewritten."]

    def test_the_same_commands_and_case_give_nothing(self):
        assert cards.proposal_since(dos(self.X, self.Y), "Case.", dos(self.X, self.Y), "Case.") == []


def test_a_reading_opened_after_the_card_was_raised_changes_the_planners_card_to_carry_its_link():
    """card-sessions "Starting a batch's or a proposal's reading changes its card": proposal_act answers a relink with
    a change noting the reading is open again, for the planner's own proposal alone."""
    assert plan.proposal_act("relink", 4, mine=True) == ("change", plan.RELINKED)
    assert plan.proposal_act("relink", 4, mine=False) is None


# The rail's sweep raises a proposal's card again on the plan as it stands, not on the plan its read holds: wldn's
# proposal 538 was approved at 9b8c8c1 and its card closed, and the sweep, on a read from before, posted it again 15 s
# after (signal 2026-10-23-swancloud-planner-727dc1ea/01).
SWEPT_FLEET = dict(FLEET, drives={"wldn": dict(FLEET["drives"]["wldn"], state="WilldanGroup/crew-state",
                                                   checkout="/w/willdan-blueprints/main", blueprints=["WilldanGroup/willdan-blueprints"])})
TODAY = "2026-10-23"


def chain(*closes):
    """proposals.rec with proposal 1 opened by the planner, then each close (n, state) or rewrite (n, "rewritten") in
    turn, a rewrite of n opening n + 1 in its place."""
    pl = plan.Plan(plan.PROPOSALS)
    plan.open_proposal(pl, 1, "Order first.", ["unit order d-fourth --first"], "wldn-planner", TODAY)
    for n, state in closes:
        if state == "rewritten":
            plan.open_proposal(pl, n + 1, "Order last.", ["unit order d-fourth --last"], "wldn-planner", TODAY, n, "wldn")
        else:
            plan.close(plan.proposal(pl, n, "wldn"), state, TODAY, "Not now." if state == "dropped" else None)
    return pl


@pytest.mark.parametrize("closes, first, said", [
    ((), 1, None), (((1, "approved"),), 1, ("its proposal was applied", None)), (((1, "dropped"),), 1, (None, "its proposal was dropped")),
    (((1, "rewritten"),), 1, None), (((1, "rewritten"), (2, "approved")), 1, ("its proposal was applied", None)),
    (((1, "rewritten"), (2, "dropped")), 1, (None, "its proposal was dropped")), (((1, "rewritten"), (2, "approved")), 2, None),
    (((1, "approved"),), 7, None)])
def test_the_plan_as_it_stands_shows_a_chain_applied_or_dropped_and_nothing_while_one_of_it_is_open(closes, first, said):
    """plan.chain_closed: the chain's last proposal decides, a rewrite's drop of the one it replaces no word on the chain;
    a key that is a later link's, or no proposal's, is no chain's."""
    assert plan.chain_closed(chain(*closes), first) == said


class OnTheTip:
    """A stand-in for the act and the branch a proposal's card is raised from: the branch as a command first read it,
    and as it stands once fetched anew."""

    class Acts:
        def __init__(self, held=()):
            self.held = list(held)

        def entries(self, label):
            return self.held

        def spent(self, label, key, by):  # the host's whole record of the key: here, the days entries holds
            return cards.spent_revision(self.held, key, by, label)

        def host(self):
            return "mac-studio"

    @pytest.fixture(autouse=True)
    def tips(self, monkeypatch):
        """The branch as the rail read it, "read", holding proposal 1 open, and as it stands, "now", holding it as the
        case gives it: a fetch reads "now" only when fetched anew."""
        self.fetched, self.called, self.now, read = [], [], chain(), chain()

        def fetch(repo, ref, fresh=False):
            self.fetched.append(fresh)
            return "now" if fresh else "read"
        monkeypatch.setattr(plan, "tip_of", fetch)
        monkeypatch.setattr(plan, "recfix", lambda text, what: None)
        monkeypatch.setattr(plan, "read", lambda repo, ref, tip: fresh().plan)
        monkeypatch.setattr(plan, "show", lambda repo, tip, path: (self.now if tip == "now" else read).text()
                            if path == "proposals.rec" else None)
        for name in ("row_card_post", "row_card_change", "row_card_close"):
            monkeypatch.setattr(plan, name, lambda *a, name=name, **kw: self.called.append((name, a, kw)) or "req_2")
        # no runner has reported taking the kit's work, so the card is filed in the drive's blueprints (plan.kit_at)
        monkeypatch.setattr(plan, "runners", lambda repo, label: {})
        monkeypatch.setattr(plan, "kit_at", lambda fleet, label, kit, run=None: plan.fail(f"no runner has reported taking {kit}'s work yet"))


class TestSweptOnThePlanAsItStands(OnTheTip):
    """plan.raise_proposal at the sweep: the chain read at the tip fetched anew, a card raised only while a proposal of
    it stands open there."""

    def swept(self, held=(), event="sweep"):
        acts = self.Acts([{"Act": "card.post", "Key": "proposal/1", "By": "wldn-planner", "Card": c} for c in held])
        return plan.raise_proposal(SWEPT_FLEET, {"label": "wldn", "key": "proposal/1", "group": "proposals"}, acts, event), acts

    def test_a_proposal_approved_since_the_read_raises_no_card_and_its_card_left_open_is_closed_as_applied(self, capsys):
        self.now = chain((1, "approved"))
        got, acts = self.swept(held=["req_1"])
        assert (got, self.fetched) == (None, [True])
        assert self.called == [("row_card_close", (SWEPT_FLEET, "wldn", "wldn-planner", "proposal/1", "its proposal was applied", None),
                                {"acts": acts})]
        assert capsys.readouterr().out == "card proposal/1 not raised: its proposal was applied, as the plan stands\n"

    def test_a_proposal_dropped_since_the_read_with_no_card_open_here_raises_none_and_closes_none(self, capsys):
        self.now = chain((1, "dropped"))
        assert self.swept()[0] is None and self.called == []
        assert capsys.readouterr().out == "card proposal/1 not raised: its proposal was dropped, as the plan stands\n"

    def test_a_proposal_still_open_as_the_plan_stands_is_raised_again(self):
        got, _ = self.swept()
        assert (got, self.fetched, [n for n, *_ in self.called]) == ("req_2", [True], ["row_card_change"])

    def test_a_relink_reads_the_tip_the_command_holds(self):
        self.now = chain((1, "approved"))
        got, _ = self.swept(event="relink")
        assert (got, self.fetched, [n for n, *_ in self.called]) == ("req_2", [False], ["row_card_change"])


CONTROLS = re.compile(r"\b(pick|side|tick|ticked|clear|cleared|hold|send)\b", re.I)


def crews_words(c, case):
    """Every word crew itself writes on a proposal's card, where it was written: its title; its summary past the
    case's first sentence and any line linking its reading session; each choice's label and consequence, on the card or
    in its questions; its approval's action; each question's title. The case, the names and the intents are the
    planner's."""
    first = cards.SENTENCE.split(cards.prose(case, 10 ** 6))[0]
    summary = c["summary"].split("\n\n")[-1]
    assert summary.startswith(first)
    out = [("title", c["title"]), ("summary", summary[len(first):])]
    for q in [c] + c.get("questions", []):
        out += [(f"{o['id']} {k}", o.get(k) or "") for o in q.get("options", []) for k in ("label", "consequence")]
    out += [("action", c["approve"]["action"])] if "approve" in c else []
    return out + [(f"{q['id']} title", q["title"]) for q in c.get("questions", [])]


@pytest.mark.parametrize("dos, session, applied", [
    (('unit drop c-third "Not needed now."', 'unit drop d-fourth "Done elsewhere."', 'unit amend b-second "Better."'), None, None),
    (adds("x", 16), "http://mac-studio:19500", None),
    (adds("g", 1), None, None),
    (('bolt new y "Commands stop freezing." --repo switchboard-kit', "unit move m-move y", "bolt start y"), None,
     ('bolt new y "Commands stop freezing." --repo switchboard-kit', "unit move m-move y")),
    (('unit drop c-third "Not needed now."', "unit move m-move deploys", 'unit add e-fifth "The fifth." --bolt deploys',
      "unit order d-fourth --first"), None, None),
    (adds("s", 7), None, None),
    (('bolt new console-pages "Console pages" --repo switchboard-kit --stays', 'unit add p-one "Pages." --bolt console-pages'),
     None, None)],
    ids=["approve-drops-amend", "sixteen-new", "lone-add", "lone-move-started", "one-list", "lists", "a-bolt-to-stay"])
def test_no_word_of_crews_on_a_proposal_card_names_a_control(dos, session, applied):
    """plan-proposals "A proposal's card names no control" (briefs.13, roles.3): none of crew's own words on a
    proposal's card, in any form, tells the user how to work it."""
    case = "The plan moves on. Its reasons follow."
    c = built(14, case, *dos, session=session, applied=applied)["card"]
    found = [(where, m.group(0)) for where, words in crews_words(c, case) for m in [CONTROLS.search(words)] if m]
    assert not found, f"crew's words name a control: {found}"


def test_a_bolt_planned_to_stay_says_it_waits_for_the_send():
    """plan-proposals "A bolt planned to stay" (record 0067): the card of a proposal whose bolt new holds --stays names
    the bolt and says it stays unlanded until the user says to land it, on its face and in its text, so the user
    approves the mark knowingly; a bolt start holding --stays is drawn so too, and a bolt planned without it says
    nothing of it."""
    b = built(5, "The console's pages are a bolt of their own, kept open once done.",
              'bolt new console-pages "Console pages" --repo switchboard-kit --stays')
    c = b["card"]
    assert c["summary"] == ("The console's pages are a bolt of their own, kept open once done. Approved, all of it applies. "
                            "console-pages stays unlanded until you say to land it.")
    assert " ".join(" ".join(c["artifacts"][-1]["lines"]).split()).count("stays unlanded until you say to land it") == 1
    argvs = [plan.do_args("wldn", "bolt start pages --stays")]
    assert "stays unlanded until you say to land it" in " ".join(" ".join(cards.drawn(fresh().plan, fresh().plan, argvs)["lines"]).split())
    plain = built(6, "Pages.", 'bolt new console-pages "Console pages" --repo switchboard-kit')["card"]
    assert "unlanded" not in plain["summary"] and "unlanded" not in "\n".join(plain["artifacts"][-1]["lines"])

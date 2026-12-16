"""A batch the user sends back with notes holds every bolt one of its changes is in from landing, on proof or on a send,
until the planner records its answer to the notes (review-batches; boomdrive-design's ruling of 2026-12-16; the fix
a-sent-back-batch-holds-its-bolts): which batches' notes wait on the planner (plan.notes_waiting), the units they hold
(plan.awaiting_notes), the landing they keep back (plan.landing_facts, plan.batch_waits, runner.lands_due), the words
crew bolts and the rail say them in (plan.notes_said), crew answer batch/<n> (plan.notes_answer and its refusal) and
crew answer of a bolt's base place (plan.notes_retry_refusal). On deneb on 2026-12-16 batch 257 was closed "Read; 1 note
for its unit" at 14:22:27Z and its three bolts landed on proof within five minutes, before the planner's proposal to
drop them."""
import types

import pytest

from facts import at, card_closed, constructed, plan_text, reviewed

import crew
import plan
import record

H1 = "abc1234" + "0" * 33


def closed(key, outcome, minutes=20, act="card.close", **more):
    """A batch's close as crew records it: its card's, with what was read (Outcome) and the user's answer (Answer), or
    crew's own close of the batch, a batch.close, State read."""
    e = card_closed(key, "req_" + key, minutes) if act == "card.close" else {
        "Act": "batch.close", "Key": key, "On": [key], "By": "boomdrive-planner", "State": "read", "At": at(minutes)}
    return dict(e, Outcome=outcome, **more)


def answered(n, minutes=30, refused=None):
    """The planner's answer to batch n's notes, crew answer batch/<n>: stage.answer on batch/<n>, naming it as Batch."""
    return {"Act": "stage.answer", "On": [f"batch/{n}"], "Key": f"batch/{n}", "Batch": str(n), "Chars": "40",
            "By": "boomdrive-planner", "At": at(minutes), "Refused": refused}


# batch 257 as deneb's run record held it: three changes of three bolts, its card sent back with one note.
BATCH = [constructed("eddys-pages", "aaa1"), constructed("headwaters-checks", "bbb1"), constructed("flumes-checks", "ccc1"),
         reviewed(257, [("eddys-pages", "eddy-bolt", "aaa1"), ("headwaters-checks", "headwater-bolt", "bbb1"),
                        ("flumes-checks", "flume-bolt", "ccc1")], 10)]
NOTED = closed("batch/257", "Read; 1 note for its unit", Answer="answered with a note")
HELD = {"eddys-pages": 257, "headwaters-checks": 257, "flumes-checks": 257}


class TestWhatWaits:
    def test_a_read_with_notes_is_any_read_but_no_notes(self):
        assert [plan.read_with_notes(plan.read_outcome(k)) for k in (0, 1, 2, None)] == [False, True, True, True]
        assert plan.read_with_notes("Read; 2 notes sent to their teams")  # as an older crew worded it
        assert not any(plan.read_with_notes(o) for o in ("Answered in boomdrive-planner's pane at 14:20Z",
                                                          "closed outside crew", "its batch waits on nothing: x has landed", None))

    def test_a_batch_sent_back_with_a_note_holds_every_unit_until_the_planner_answers(self):
        """Batch 257, closed "Read; 1 note for its unit": the user has answered it, so it waits on them no more, but its
        notes wait on the planner, and each of its three changes is held, whatever unit the note speaks of; the
        planner's answer lifts the hold."""
        entries = BATCH + [NOTED]
        assert plan.awaiting_answer(entries) == {}
        assert plan.notes_waiting(entries) == {257: at(20)}
        assert plan.awaiting_notes(entries) == HELD
        entries.append(answered(257))
        assert plan.notes_waiting(entries) == {} and plan.awaiting_notes(entries) == {}

    def test_crews_own_close_with_notes_holds_as_the_cards_does(self):
        """The reading sent with annotations and no card closed: crew's close of the batch, in the planner's name, with
        what was read, the notes counted or not."""
        for outcome in ("Read; 2 notes for their units", "Read; its notes for their units"):
            assert plan.awaiting_notes(BATCH + [closed("batch/257", outcome, act="batch.close")]) == HELD

    def test_a_read_with_no_notes_a_pane_answer_or_a_close_outside_crew_holds_nothing(self):
        for e in (closed("batch/257", "Read; no notes"), closed("batch/257", "Read; no notes", act="batch.close"),
                  closed("batch/257", "Answered in boomdrive-planner's pane at 14:20Z"),
                  closed("batch/257", "closed outside crew")):
            assert plan.awaiting_notes(BATCH + [e]) == {} and plan.awaiting_answer(BATCH + [e]) == {}

    def test_a_close_refused_or_lost_and_an_answer_refused_or_of_another_batch_count_for_nothing(self):
        assert plan.awaiting_notes(BATCH + [dict(NOTED, Refused="Pending You did not answer", State=None)]) == {}
        assert plan.awaiting_notes(BATCH + [dict(NOTED, State="lost")]) == {}
        assert plan.awaiting_notes(BATCH + [NOTED, answered(257, refused="crew records no answer")]) == HELD
        assert plan.awaiting_notes(BATCH + [NOTED, answered(256)]) == HELD

    def test_notes_given_again_after_an_answer_hold_again(self):
        """A card of the batch posted again after the answer and sent back with a note once more."""
        posted = {"Act": "card.post", "Key": "batch/257", "Card": "req_2", "At": at(40), "On": []}
        entries = BATCH + [NOTED, answered(257), posted, dict(closed("batch/257", "Read; 1 note for its unit", 50), Card="req_2")]
        assert plan.awaiting_notes(entries) == HELD

    def test_a_batch_that_waits_on_nothing_waits_on_no_answer(self):
        """Each of its units landed, or one held again by a later batch: the change the notes speak of is no bolt's
        latest any more."""
        landed = [{"Act": "bolt.land", "On": [f"bolt/{b}", f"unit/{u}"], "At": at(25)}
                  for u, b in (("eddys-pages", "eddy-bolt"), ("headwaters-checks", "headwater-bolt"), ("flumes-checks", "flume-bolt"))]
        assert plan.notes_waiting(BATCH + [NOTED] + landed) == {}
        again = [constructed("eddys-pages", "aaa2", 30), reviewed(258, [("eddys-pages", "eddy-bolt", "aaa2")], 31)]
        assert plan.awaiting_notes(BATCH + [NOTED] + again) == {"headwaters-checks": 257, "flumes-checks": 257}


class TestTheLandingWaits:
    WORK = [("eddys-pages", "unit", "merged")]

    def facts(self, entries):
        noted = plan.awaiting_notes(entries)
        return noted, plan.landing_facts("eddy-bolt", "eddy", self.WORK, H1, None, set(), plan.awaiting_answer(entries), {},
                                         0, None, noted)

    def test_a_batch_closed_with_a_note_posts_no_land_on_proof_until_the_planner_answers(self):
        """review-batches "Sent back with a note": eddy-bolt reads proven, its unit's change in batch 257, closed "Read;
        1 note for its unit": it is no row of its kit's landings card, so no land of it is due on proof, and its row
        says the batch's notes wait on the planner's answer; once the planner records its answer, the next raise posts
        its land on proof."""
        from test_landings import TestLandsDue, box
        lands = TestLandsDue()
        noted, facts = self.facts(BATCH + [NOTED])
        assert facts is None
        assert plan.batch_waits(["eddys-pages"], set(), {}, noted) == "batch 257's notes wait on the planner's answer"
        assert lands.due([box("y")] if facts else [], {"bolt/y": (None, H1[:7])}) == []
        noted, facts = self.facts(BATCH + [NOTED, answered(257)])
        assert noted == {} and facts["units"] == ["eddys-pages"]
        assert lands.due([box("y")] if facts else [], {"bolt/y": (None, H1[:7])}) == [("bolt/y", 1)]

    def test_a_batch_closed_with_no_notes_lands_on_proof_as_before(self):
        """review-batches "Every unit fine" and "The session approved": closed "Read; no notes", by the card or crew's own
        close, eddy-bolt is a row at once and its land on proof is due."""
        from test_landings import TestLandsDue, box
        for e in (closed("batch/257", "Read; no notes"), closed("batch/257", "Read; no notes", act="batch.close")):
            noted, facts = self.facts(BATCH + [e])
            assert noted == {} and facts is not None
            assert TestLandsDue().due([box("y")], {"bolt/y": (None, H1[:7])}) == [("bolt/y", 1)]

    def test_a_send_lands_nothing_while_the_notes_wait(self):
        """The user's send on the kit's landings card stands at eddy-bolt's head: no row, so nothing is posted on it."""
        from test_landings import TestLandsDue
        _, facts = self.facts(BATCH + [NOTED])
        assert facts is None and TestLandsDue().due([], {"bolt/y": ("req_1", H1[:7])}) == []

    def test_the_words_name_each_batch_and_what_waits_after_the_users_own(self):
        assert plan.notes_said([257]) == "batch 257's notes wait on the planner's answer"
        assert plan.notes_said([255, 257]) == "the notes of batches 255 and 257 wait on the planner's answer"
        assert plan.batch_waits(["a", "b"], set(), {"a": 7}, {"b": 257}) == (
            "the user has not answered batch 7; batch 257's notes wait on the planner's answer")
        assert plan.batch_waits(["a"], set(), {}, {"q": 257}) is None

    def test_crew_bolts_says_why_the_bolt_waits(self):
        """crew bolts' line under the bolt: the batch's number and that its notes wait on the planner's answer."""
        data = {"drives": [{"label": "boomdrive", "plans": [{"repo": "boomdrivedev/crew-state", "plan": "1234567", "queue": [], "bolts": [
            dict(bolt="eddy-bolt", repo="boomdrivedev/eddy", host="deneb", state="waits", units=[], fixes=[], notes=[257])]}]}],
            "unreachable": {}}
        assert "  landing: held: batch 257's notes wait on the planner's answer" in plan.bolts_text(data).splitlines()


class TestTheAnswer:
    def test_the_planner_answers_a_batch_whose_notes_wait(self):
        assert plan.notes_answer_refusal(257, BATCH + [NOTED], "planner") is None
        assert plan.notes_answer_refusal(257, BATCH + [NOTED], "user") is None

    @pytest.mark.parametrize("kind", ["main-ops", "design", "operator"])
    def test_no_one_but_the_planner_or_the_user_answers_a_batchs_notes(self, kind):
        assert plan.notes_answer_refusal(257, BATCH + [NOTED], kind) == (
            "crew records no answer to batch 257's notes: a batch's notes are the planner's to act on and answer; tell the planner")

    def test_an_answer_with_nothing_to_answer_is_refused_saying_why(self):
        head = "crew records no answer to batch 257's notes: "
        assert plan.notes_answer_refusal(258, BATCH + [NOTED], "planner") == "crew records no answer to batch 258's notes: the run record holds no batch 258"
        assert plan.notes_answer_refusal(257, BATCH + [NOTED, answered(257)], "planner") == head + "its notes were answered already"
        assert plan.notes_answer_refusal(257, BATCH, "planner") == (
            head + "batch 257 waits on the user's answer, on its card or its reading, which gives its notes")
        assert plan.notes_answer_refusal(257, BATCH + [closed("batch/257", "Read; no notes")], "planner") == (
            head + "batch 257 was read with no notes, so no bolt waits on an answer of yours")
        pane = {"Act": "batch.answer", "Batch": "257", "Key": "batch/257", "On": ["batch/257"], "By": "boomdrive-planner", "At": at(15)}
        assert plan.notes_answer_refusal(257, BATCH + [pane], "planner") == (
            head + "batch 257 was answered in boomdrive-planner's pane at 10:15Z, which holds no bolt")
        landed = [{"Act": "bolt.land", "On": ["bolt/b", f"unit/{u}"], "At": at(25)} for u in HELD]
        assert plan.notes_answer_refusal(257, BATCH + [NOTED] + landed, "planner").startswith(head + "its batch waits on nothing: ")

    def test_crew_answer_batch_records_the_planners_answer_and_no_words(self, monkeypatch, capsys):
        """crew answer batch/257 "<words>" in boomdrive-planner's name: one stage.answer on batch/257 naming the batch
        and the words' length, and the bolts it held named; a second answer is refused."""
        fleet = {"drives": {"boomdrive": {"machine": "deneb"}}}
        held = BATCH + [NOTED]
        emitted = []
        monkeypatch.setattr(crew, "caller", lambda fleet=None: "boomdrive-planner")
        monkeypatch.setattr(plan, "drive_entries", lambda fleet, label: held)
        bolts = plan.Plan(plan_text(bolts=[(b, "r", True) for b in ("eddy-bolt", "headwater-bolt", "flume-bolt")], units=[
            ("eddys-pages", "r", "eddy-bolt", []), ("headwaters-checks", "r", "headwater-bolt", []), ("flumes-checks", "r", "flume-bolt", [])]))
        monkeypatch.setattr(plan, "plan_of", lambda fleet, label: bolts)
        monkeypatch.setattr(record, "emit", lambda label, act, on, **f: emitted.append(dict(f, Act=act, On=on, label=label)) or "id-1")
        words = "Proposed dropping all three bolts, proposal 900."
        plan.answer(fleet, types.SimpleNamespace(work="batch/257", words=words, label=None))
        assert emitted == [dict(Act="stage.answer", On=["batch/257"], label="boomdrive", Key="batch/257", Batch="257", Chars=len(words))]
        assert capsys.readouterr().out == (
            "batch 257's notes answered: eddy-bolt, flume-bolt and headwater-bolt land once nothing else holds them\n")
        held.append(answered(257))
        with pytest.raises(plan.Refusal, match="its notes were answered already"):
            plan.answer(fleet, types.SimpleNamespace(work="batch/257", words=words, label=None))

    def test_the_read_tells_the_planner_the_hold_and_its_answer(self):
        assert plan.notes_held_said("batch/257", "Read; 1 note for its unit", "boomdrive") == (
            "batch/257: its notes hold the landing of every bolt its changes are in, on proof or on a send, until you "
            'answer them: act on them, then run crew answer batch/257 "<what you did with them>" --label boomdrive')
        assert plan.notes_held_said("batch/257", "Read; no notes", "boomdrive") is None
        assert plan.notes_held_said("batch/257", None, "boomdrive") is None


class TestABoltsSubmission:
    def test_no_answer_retries_a_bolts_submission_while_its_batchs_notes_wait(self):
        """crew answer bolt/<bolt> is refused while a batch holding a change of its units waits on the planner's answer
        to its notes, naming the batch and the planner's answer."""
        assert plan.notes_holding(BATCH + [NOTED], ["eddys-pages"]) == [257]
        assert plan.notes_holding(BATCH + [NOTED, answered(257)], ["eddys-pages"]) == []
        assert plan.notes_holding(BATCH + [NOTED], ["other"]) == []
        assert plan.notes_retry_refusal("bolt/eddy-bolt", [257], "boomdrive") == (
            "bolt/eddy-bolt's submission is retried by no answer while batch 257's notes wait on the planner's answer: the "
            "bolt lands only once the planner has acted on the user's notes and recorded its answer, crew answer batch/257 "
            '"<what you did with them>" --label boomdrive')
        assert plan.notes_retry_refusal("unit/a", [257], "boomdrive") is None
        assert plan.notes_retry_refusal("bolt/eddy-bolt", [], "boomdrive") is None

"""A crew agent's Pending You calls and crew's own cards (the rail-cards and card-sessions specs, briefs.11 to briefs.17,
record 0031): crew's card hook (plugin/hooks/cards), loaded as a module, on the result shapes it reads, what it records
after a call, and a call in another agent's name, on any Pending You tool (name_refusal), with the matcher that runs it;
plan.card_refusal on who may post, change or close a card and under which key, and make an area; the decisions of a
card's crit reading: plan.card_of, session_verdict, reading_link, reading_listen, session_refusal, crit_decision,
crit_comments, waited, card_folder, judged_dead and young; the
six cards crew builds from their events' facts, the words rule, what a card follows and the act's decisions; and crew
record's: a record's facts and the status its file holds (plan.record_facts), its refusals made on the teams file
alone (record_status) and its raise (raise_record). A question asked through the hook, and the commands' wiring, are
the cards journey's (t-cards) and the review journey's (t-journey-review)."""
import argparse
import datetime
import importlib.machinery
import importlib.util
import json
import os
import pathlib
import re

import pytest

from facts import FLEET as BASE, HOSTS, START

import crew
import plan
import transcript

HOOK = pathlib.Path(__file__).resolve().parents[2] / "plugin" / "hooks" / "cards"
_loader = importlib.machinery.SourceFileLoader("cards_hook", str(HOOK))
cards = importlib.util.module_from_spec(importlib.util.spec_from_loader("cards_hook", _loader))
_loader.exec_module(cards)

KIT = {"name": "switchboard-kit", "repo": "WrenleyGroup/switchboard-kit", "main": "/kit/main", "dir": "/kit"}
FLEET = {"drives": {"wrnl": BASE["drives"]["wrnl"], "madswan": {"label": "madswan", "machine": "mac-studio"}},
         "hosts": {"mac-studio": HOSTS["mac-studio"]}, "link_host": "mac-studio.ts.swancloud.net"}
# Where work ran, as the runner that took it reported (plan.bolt_at, plan.batch_unit_at), by the name a case gives it: a
# bolt's, or the team a batch entry written before names in its place.
WHERE = {"swb-1": {"label": "wrnl", "machine": "chuck-herdr-alpha", "stream": "wrnl", "kit": KIT},
         "swb-2": {"label": "wrnl", "machine": "chuck-herdr-alpha", "stream": "wrnl", "kit": KIT},
         "atl-1": {"label": "wrnl", "machine": "mac-studio", "stream": "wrnl",
                   "kit": {"name": "atlas-kit", "repo": "WrenleyGroup/atlas-kit", "main": "/a/main", "dir": "/a"}},
         "brd-1": {"label": "wrnl", "machine": "chuck-herdr-alpha", "stream": "wrnl",
                   "kit": {"name": "breadboard-kit", "repo": "WrenleyGroup/breadboard-kit", "main": "/b/main", "dir": "/b"}},
         "apk-1": {"label": "madswan", "machine": "mac-studio", "stream": "madswan",
                   "kit": {"name": "flywheel-next", "repo": "agentplot/flywheel-next", "main": "/f/main", "dir": "/f"}}}


# Where the bolts BATCH_UNITS names ran their work, as a runner reported it (plan.batch_unit_at).
BUILT = {"tenant-zones": WHERE["swb-1"], "apex-zones": WHERE["swb-2"]}
# Each drive's kits as its plan and landings name them (plan.drive_kits), which an area's key is checked against.
DRIVE_KITS = {"wrnl": ["atlas-kit", "breadboard-kit", "switchboard-kit"], "madswan": ["flywheel-next"]}


@pytest.fixture(autouse=True)
def kits(monkeypatch):
    """Each drive's kits as its plan and landings name them (plan.kits_read), with no branch read; and where a batch's
    unit was built (plan.batch_unit_at) as a runner took its bolt's work, a case's batch naming between its unit and
    commit a name FLEET gives a host and kit, and none for any other name."""
    monkeypatch.setattr(plan, "kits_read", lambda fleet, label: list(DRIVE_KITS.get(label, [])))

    def unit_at(fleet, label, bolt, unit):
        t = (BUILT.get(bolt) or WHERE.get(bolt)
             or plan.fail(f"no runner has reported taking bolt {bolt}'s work yet, so crew can't tell where it runs"))
        return dict(t, label=label)
    monkeypatch.setattr(plan, "batch_unit_at", unit_at)


def key(name, k, tool="post_request", label="wrnl"):
    return plan.card_refusal(FLEET, name, label, tool, k, DRIVE_KITS.get(label, []))


class TestKeys:
    """rail-cards: a question is asked by three roles in their own name, and crew refuses one from any other role or
    under a row's key (record 0031, briefs.11)."""

    def test_the_users_own_card_is_never_checked(self):
        assert key("chuck@mac-studio", "land/tenant-environments") is None

    @pytest.mark.parametrize("name", ["wrnl-planner", "wrnl-ops", "wrnl-design"])
    @pytest.mark.parametrize("tool", ["post_request", "update_request", "cancel_request", "ack_answer"])
    def test_the_three_ask_post_change_and_close_a_question_under_a_key_of_their_own_or_none(self, name, tool):
        assert key(name, f"ask/{name}/hold-the-macs", tool) is None and key(name, None, tool) is None

    @pytest.mark.parametrize("name, words", [
        ("wrnl-operator", "The user is in your pane: ask them there."),
        ("crw-9-unit-1", "Tell the drive's operator what you wait on, as your brief says.")])
    def test_any_other_role_asks_nothing_on_a_card_and_is_told_whom_to_ask(self, name, words):
        """The operator agent posts none, the user being in its pane; an agent crew reads no role of, as crw-9-unit-1,
        tells the operator."""
        for tool in ("post_request", "update_request", "cancel_request", "ack_answer", "create_area"):
            what = "an area" if tool == "create_area" else "a card"
            assert key(name, f"ask/{name}/x", tool) == (
                f"crew refuses {what} from {name}: only the planner, main-level ops and the design agent ask the user on a "
                f"card. {words}")

    @pytest.mark.parametrize("name, k, said", [
        ("wrnl-ops", "land/tenant-environments", "a kit's landings card is crew's, raised in main-level ops's name when a bolt of the kit reads proven, and closed when nothing waits to land on the kit's main"),
        ("wrnl-ops", "land/tenant-environments/abc1234", "a kit's landings card is crew's"),
        ("wrnl-planner", "proposal/4", "a proposal's card is crew's, raised by crew plan propose and closed at its approval or drop"),
        ("wrnl-planner", "proposal/4:2", "a proposal's card is crew's"),
        ("wrnl-planner", "batch/3", "a batch's card is crew's"),
        ("wrnl-design", "batch/2-1", "a batch's card is crew's"),
        ("wrnl-ops", "deploy/dev", "a deploy's card is crew's, raised by crew ops offer"),
        ("wrnl-ops", "op/dev/1", "a step's card is crew's, raised by crew ops step"),
        ("wrnl-design", "record/atlas-kit/0021", "a record's card is crew's, raised by crew record"),
        ("wrnl-design", "proposal/1", "a proposal's card is crew's")])
    def test_none_of_the_three_posts_changes_or_closes_crews_own_card(self, name, k, said):
        for tool, verb in (("post_request", "post"), ("update_request", "change"), ("ack_answer", "close"), ("cancel_request", "close")):
            why = key(name, k, tool)
            assert why.startswith(f"crew refuses {name}'s {verb} of the card under {k}: {said}"), why
            assert why.endswith(f"Ask a question of your own under a key of your own, ask/{name}/<what it is about>.")

    def test_the_planners_ack_of_a_batchs_card_is_refused_naming_the_read_that_closes_it(self):
        """review-batches "The planner acks the card itself"."""
        assert "Run crew card read batch/3, which gives what the user sent and closes the card." in key("wrnl-planner", "batch/3", "ack_answer")
        assert "crew card read" not in key("wrnl-planner", "batch/3", "post_request")

    @pytest.mark.parametrize("name", ["wrnl-planner", "wrnl-ops", "wrnl-design"])
    def test_an_asker_closes_an_answered_verify_card_and_posts_changes_or_withdraws_none(self, name):
        """A card under verify/<unit>/<stamp>, a row form crew no longer raises (teams.17), was a conductor's own, and
        no event of crew's closes it: its ack passes, so its asker closes it with the user's outcome, and its post,
        change and withdrawal are refused, as is any other role's close (crw-2-conductor's three cards of 2026-10-11,
        signal 2026-10-19-crw-2-conductor-2bec975e/01)."""
        k = "verify/a-card-lost-to-its-owner-is-posted-again/20261011-2238"
        assert key(name, k, "ack_answer", label="wrnl") is None
        for tool, verb in (("post_request", "post"), ("update_request", "change"), ("cancel_request", "close")):
            assert key(name, k, tool).startswith(f"crew refuses {name}'s {verb} of the card under {k}: a verify report has no card")
        for other in ("verify/x", "verify/x/abc1234", "verify/x/20261007-1412/y"):
            assert key(name, other, "ack_answer").startswith(f"crew refuses {name}'s close of the card under {other}: a verify report")
        assert key("swb-1-unit-2", k, "ack_answer").startswith("crew refuses a card from swb-1-unit-2")

    def test_the_planner_closes_an_old_batch_card_it_posted_and_posts_or_changes_none(self):
        """rail-cards: the planner closes an old batch card. A card under batch/<n>-<k> was the planner's own, posted
        before a batch was one card, which crew never raises; its close passes, its post and change are refused."""
        for tool in ("cancel_request", "ack_answer"):
            assert key("wrnl-planner", "batch/2-1", tool) is None
        for tool, verb in (("post_request", "post"), ("update_request", "change")):
            assert key("wrnl-planner", "batch/2-1", tool).startswith(f"crew refuses wrnl-planner's {verb} of the card under batch/2-1: a batch's card is crew's")
        assert key("wrnl-planner", "batch/2", "cancel_request").startswith("crew refuses wrnl-planner's close of the card under batch/2")

    def test_a_key_outside_crews_own_is_a_questions_whatever_it_is(self):
        for k in ("gateway-check", "review/x/abc1234", "landing-of-y", "ask/wrnl-ops/hold"):
            assert key("wrnl-ops", k) is None

    def test_an_area_is_made_only_under_a_kit_of_the_askers_drive(self):
        """A kit of the drive is one its plan or its landings name (plan.drive_kits)."""
        assert key("wrnl-ops", "create-area:WrenleyGroup/switchboard-kit", "create_area") is None
        assert key("wrnl-ops", "area:wrnl-ops", "create_area") == (
            "crew refuses an area under area:wrnl-ops: wrnl-ops makes a kit's area only under create-area:<owner>/atlas-kit, "
            "create-area:<owner>/breadboard-kit or create-area:<owner>/switchboard-kit.")
        assert key("madswan-design", "create-area:agentplot/flywheel-next", "create_area", label="madswan") is None
        assert key("wrnl-planner", "create-area:WrenleyGroup/atlas-kit", "create_area") is None
        assert "only under create-area:<owner>/atlas-kit, create-area:<owner>/breadboard-kit or create-area:<owner>/switchboard-kit" in (
            key("wrnl-planner", "create-area:agentplot/flywheel-next", "create_area"))


class TestResult:
    @pytest.mark.parametrize("result", [
        {"content": [{"type": "text", "text": "Posted."}], "structuredContent": {"requestId": "req_a-1"}},
        [{"type": "text", "text": '{"requestId": "req_a-1", "version": 1}'}],
        {"content": [{"type": "text", "text": "not json"}, {"type": "text", "text": '{"requestId": "req_a-1"}'}]},
        '{"requestId":"req_a-1","status":"pending"}'])
    def test_the_card_id_is_read_from_every_shape_of_a_tools_result(self, result):
        assert cards.result_object(result)["requestId"] == "req_a-1"

    def test_an_error_or_a_denial_is_a_failure(self):
        assert cards.failed({"isError": True}) and cards.failed({"deny": "not yours"}) and not cards.failed({"structuredContent": {}})

    def after(self, monkeypatch, tool, given, response, held=None):
        """The PostToolUse half on one call by swb-1-conductor, its emit caught; held, the key this host's run record
        holds a card under."""
        import io
        import record
        caught = []
        monkeypatch.setenv("CREW_AGENT", "swb-1-conductor")
        monkeypatch.setenv("CREW_LABEL", "wrnl")
        monkeypatch.setattr(record, "emit", lambda label, act, on, **fields: caught.append((label, act, on, fields)))
        monkeypatch.setattr(cards, "posted", lambda record, label, card: held)
        monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(
            {"session_id": None, "tool_name": f"mcp__pendingyou__{tool}", "tool_input": given, "tool_response": response})))
        cards.main()
        return caught

    def test_a_question_posted_is_recorded_on_its_asker_with_its_id_and_key_and_nothing_written_on_it(self, monkeypatch):
        given = {"idempotencyKey": "ask/swb-1-conductor/hold-the-macs", "title": "Hold the Macs?", "summary": "Words."}
        assert self.after(monkeypatch, "post_request", given, {"structuredContent": {"requestId": "req_q1"}}) == [
            ("wrnl", "card.post", ["agent/swb-1-conductor"], dict(Card="req_q1", Key="ask/swb-1-conductor/hold-the-macs", State=None))]

    def test_a_reply_that_gives_no_card_is_recorded_unread(self, monkeypatch):
        assert self.after(monkeypatch, "post_request", {"idempotencyKey": "ask/swb-1-conductor/x"}, "Posted.") == [
            ("wrnl", "card.post", ["agent/swb-1-conductor"], dict(Card=None, Key="ask/swb-1-conductor/x", State="unread"))]

    def test_a_close_is_recorded_under_the_key_its_post_was(self, monkeypatch):
        caught = self.after(monkeypatch, "ack_answer", {"requestId": "req_q1", "outcome": "Held."}, {"structuredContent": {"status": "resolved"}},
                            held="ask/swb-1-conductor/hold-the-macs")
        assert caught == [("wrnl", "card.close", ["agent/swb-1-conductor"], dict(Card="req_q1", Key="ask/swb-1-conductor/hold-the-macs", State=None))]

    def test_an_error_writes_nothing(self, monkeypatch):
        assert self.after(monkeypatch, "post_request", {"idempotencyKey": "x"}, {"isError": True}) == []

    def test_pending_you_is_known_under_any_server_name(self):
        assert cards.is_pending_you("pendingyou") and cards.is_pending_you("plugin_pendingyou_pendingyou") and not cards.is_pending_you("github")


REROUTES = ("Pending You labels a session by the name its latest call gives, so a call in another agent's name reroutes that "
            "agent's answers to this session.")


def hooked(tool, given, server="pendingyou"):
    return {"session_id": None, "hook_event_name": "PreToolUse", "tool_name": f"mcp__{server}__{tool}", "tool_input": given}


class TestNames:
    """briefs.17: on 2026-10-15 one session read swancloud-ops's cards under its name and took its deploy approvals, and
    another took swancloud-planner's answers so, since Pending You labels a session by the name its latest call gives."""

    def test_a_whoami_in_another_agents_name_is_refused_naming_the_agents_own_and_why(self):
        assert cards.name_refusal("swancloud-design", "whoami", {"name": "swancloud-ops"}) == (
            f'crew refuses this whoami: it gives name "swancloud-ops", and this session is swancloud-design\'s. {REROUTES} '
            "Call it again in your own name, swancloud-design.")

    @pytest.mark.parametrize("tool, given, gives", [
        ("get_request", {"requestId": "req_a-1", "name": "swancloud-planner"}, 'name "swancloud-planner"'),
        ("list_pending", {"name": "swancloud-planner"}, 'name "swancloud-planner"'),
        ("ack_answer", {"requestId": "req_a-1", "expectedVersion": 2, "name": "swancloud-ops"}, 'name "swancloud-ops"'),
        ("cancel_request", {"requestId": "req_a-1", "reason": "done", "name": "swancloud-ops"}, 'name "swancloud-ops"'),
        ("reply_in_thread", {"requestId": "req_a-1", "body": "x", "name": "swancloud-ops"}, 'name "swancloud-ops"'),
        ("update_request", {"requestId": "req_a-1", "expectedVersion": 1, "changeNote": "new", "name": "swancloud-ops"}, 'name "swancloud-ops"'),
        ("hand_back", {"requestId": "req_a-1", "found": "nothing yet", "name": "swancloud-ops"}, 'name "swancloud-ops"'),
        ("answer_delegated", {"requestId": "req_a-1", "expectedVersion": 1, "why": "I read it", "name": "swancloud-ops"}, 'name "swancloud-ops"'),
        ("get_attachment", {"attachmentId": "att_1", "name": "swancloud-ops"}, 'name "swancloud-ops"'),
        ("set_wake_webhook", {"url": "https://x", "name": "swancloud-ops"}, 'name "swancloud-ops"'),
        ("report_setup", {"source": "claude-code", "name": "Claude"}, 'name "Claude"'),
        ("match_area", {"cwd": "/w", "task": "swancloud-ops"}, 'task "swancloud-ops"'),
        ("post_request", {"idempotencyKey": "x", "session": {"label": "swancloud-ops", "machine": "mac-studio"}}, 'session.label "swancloud-ops"'),
        ("a_tool_pending_you_adds", {"name": "swancloud-ops"}, 'name "swancloud-ops"'),
        ("whoami", {"name": "swancloud-design", "previousName": "swancloud-ops"}, 'previousName "swancloud-ops"'),
        ("whoami", {"name": "swancloud-ops", "previousName": "swancloud-planner"}, 'name "swancloud-ops" and previousName "swancloud-planner"'),
        ("whoami", {"name": ""}, 'name ""'),
        ("list_pending", {"name": None}, "name null")])
    def test_every_tool_that_names_its_caller_is_refused_in_any_name_but_the_agents_own(self, tool, given, gives):
        said = cards.name_refusal("swancloud-design", tool, given)
        assert said.startswith(f"crew refuses this {tool}: it gives {gives}, and this session is swancloud-design's. {REROUTES}")
        assert said.endswith("or with no previousName." if "previousName" in gives else "Call it again in your own name, swancloud-design.")

    @pytest.mark.parametrize("tool, given", [
        ("whoami", {"name": "swancloud-design", "about": "records"}),
        ("whoami", {"name": "swancloud-design", "previousName": "swancloud-design"}),
        ("list_pending", {"name": "swancloud-design"}),
        ("match_area", {"cwd": "/w", "remote": "github.com/x/y", "task": "swancloud-design"}),
        ("post_request", {"idempotencyKey": "x", "name": "swancloud-design", "session": {"label": "swancloud-design"}})])
    def test_a_call_in_the_agents_own_name_passes(self, tool, given):
        assert cards.name_refusal("swancloud-design", tool, given) is None

    @pytest.mark.parametrize("tool, given", [
        ("get_request", {"requestId": "req_a-1"}), ("list_pending", {}), ("list_areas", {}), ("whoami", {"guide": True}),
        ("match_area", {"cwd": "/w"}), ("post_request", {"idempotencyKey": "x", "session": {"machine": "mac-studio"}})])
    def test_a_call_that_names_no_caller_passes_since_it_claims_no_agents_name(self, tool, given):
        assert cards.name_refusal("swancloud-design", tool, given) is None

    @pytest.mark.parametrize("tool", ["create_area", "rename_area", "suggest_area_name"])
    def test_an_areas_name_is_not_the_callers(self, tool):
        assert cards.name_refusal("swancloud-design", tool, {"areaId": "prj_1", "name": "crew"}) is None

    def test_the_hook_refuses_a_crew_agents_call_in_another_name_on_any_pending_you_tool_and_nothing_else(self, monkeypatch):
        monkeypatch.setenv("CREW_AGENT", "swancloud-design")
        monkeypatch.delenv("CREW_LABEL", raising=False)
        assert cards.refusal(hooked("whoami", {"name": "swancloud-ops"})).startswith('crew refuses this whoami: it gives name "swancloud-ops"')
        assert cards.refusal(hooked("get_request", {"requestId": "req_a-1", "name": "swancloud-planner"}, "plugin_pendingyou_pendingyou")).startswith(
            'crew refuses this get_request: it gives name "swancloud-planner"')
        assert cards.refusal(hooked("whoami", {"name": "swancloud-design"})) is None
        assert cards.refusal(hooked("get_issue", {"name": "swancloud-ops"}, "github")) is None
        with pytest.raises(ValueError, match="its input is not an object"):
            cards.refusal(hooked("whoami", "swancloud-ops"))
        monkeypatch.delenv("CREW_AGENT")
        assert cards.refusal(hooked("whoami", {"name": "swancloud-ops"})) is None

    def test_the_hook_refuses_a_card_from_a_role_that_asks_nothing_and_a_card_of_crews_own_and_lets_a_question_through(self, monkeypatch):
        """rail-cards: an agent of no asking role asks; an agent posts a landing card by hand; it closes crew's card; it
        asks."""
        monkeypatch.setenv("CREW_LABEL", "wrnl")
        monkeypatch.setattr(plan.crew, "load", lambda: FLEET)
        monkeypatch.setenv("CREW_AGENT", "swb-1-unit-1")
        assert cards.refusal(hooked("post_request", {"idempotencyKey": "ask/swb-1-unit-1/x"})).startswith(
            "crew refuses a card from swb-1-unit-1: only the planner, main-level ops and the design agent ask")
        monkeypatch.setenv("CREW_AGENT", "wrnl-ops")
        assert "a kit's landings card is crew's, raised in main-level ops's name" in cards.refusal(
            hooked("post_request", {"idempotencyKey": "land/tenant-environments", "name": "wrnl-ops"}))
        monkeypatch.setattr(cards, "posted", lambda record, label, card: "land/tenant-environments" if card == "req_l1" else None)
        monkeypatch.setattr(cards, "held", lambda record, label, card: True)
        assert "close of the card under land/tenant-environments" in cards.refusal(hooked("cancel_request", {"requestId": "req_l1", "reason": "x"}))
        assert cards.refusal(hooked("cancel_request", {"requestId": "req_q1", "reason": "x"})) is None
        assert cards.refusal(hooked("post_request", {"idempotencyKey": "ask/wrnl-ops/hold", "kind": "text"})) is None

    def test_the_hook_lets_an_asker_ack_an_answered_verify_card_by_the_key_its_record_holds(self, monkeypatch):
        """An ack like crw-2-conductor's of req_6d9cca5680a84e08abb2, refused on 2026-10-19 under the key its run record
        holds (signal 2026-10-19-crw-2-conductor-2bec975e/01), goes through; its withdrawal is still refused."""
        monkeypatch.setenv("CREW_LABEL", "wrnl")
        monkeypatch.setenv("CREW_AGENT", "wrnl-ops")
        monkeypatch.setattr(plan.crew, "load", lambda: FLEET)
        k = "verify/a-card-lost-to-its-owner-is-posted-again/20261011-2238"
        monkeypatch.setattr(cards, "posted", lambda record, label, card: k if card == "req_v1" else None)
        monkeypatch.setattr(cards, "held", lambda record, label, card: True)
        assert cards.refusal(hooked("ack_answer", {"requestId": "req_v1", "expectedVersion": 2, "outcome": "Fixed"})) is None
        assert f"close of the card under {k}: a verify report has no card" in cards.refusal(
            hooked("cancel_request", {"requestId": "req_v1", "reason": "x"}))

    def test_the_hook_lets_an_owner_close_a_card_crew_no_longer_holds_under_its_key(self, monkeypatch):
        """afterthought-ops's ack of req_f55311fa240a4bee810b on 2026-12-09, refused as deploy/chuck-herdr-alpha's
        card though crew's record held req_e75bad1d53b2437fb752 as that key's card since 2026-12-04 and closed it,
        so no event of crew's would close the older card Pending You still held open: its close passes, and its
        change is still refused, as a close of the card crew holds under the key is."""
        monkeypatch.setenv("CREW_LABEL", "wrnl")
        monkeypatch.setenv("CREW_AGENT", "wrnl-ops")
        monkeypatch.setattr(plan.crew, "load", lambda: FLEET)
        monkeypatch.setattr(cards, "posted", lambda record, label, card: "deploy/chuck-herdr-alpha")
        monkeypatch.setattr(cards, "held", lambda record, label, card: card == "req_now")
        old = {"requestId": "req_old", "expectedVersion": 4, "outcome": "chuck-herdr-alpha has deployed 0547ac6 since"}
        assert cards.refusal(hooked("ack_answer", old)) is None
        assert cards.refusal(hooked("cancel_request", {"requestId": "req_old", "reason": "superseded"})) is None
        assert "change of the card under deploy/chuck-herdr-alpha: a deploy's card is crew's" in cards.refusal(
            hooked("update_request", {"requestId": "req_old", "title": "x"}))
        assert "close of the card under deploy/chuck-herdr-alpha: a deploy's card is crew's" in cards.refusal(
            hooked("ack_answer", dict(old, requestId="req_now")))

    @pytest.mark.parametrize("entries, held", [
        ([dict(Act="card.post", Key="deploy/a", By="o", Card="req_1")], ("deploy/a", True)),
        ([dict(Act="card.post", Key="deploy/a", By="o", Card="req_1"), dict(Act="card.post", Key="deploy/a", By="o", Card="req_2")],
         ("deploy/a", False)),
        ([dict(Act="card.post", Key="deploy/a", By="o", Card="req_1"), dict(Act="card.close", Card="req_1")], ("deploy/a", False)),
        ([dict(Act="card.post", Key="deploy/a", By="o", Card="req_1"), dict(Act="card.close", Card="req_1", Refused="no")],
         ("deploy/a", True)),
        ([dict(Act="card.post", Key="deploy/a", By="o", Card="req_2")], (None, False))])
    def test_crew_holds_a_card_as_its_keys_card_until_a_newer_card_of_its_owners_takes_its_place_or_its_close_is_recorded(self, entries, held):
        assert plan.cards.held_as(entries, "req_1") == held

    @pytest.mark.parametrize("agent, row, said", [
        ("wrnl-planner", "batch/7", "a batch's card is crew's"), ("wrnl-ops", "land/b1", "a kit's landings card is crew's"),
        ("wrnl-ops", "op/a/1", "a step's card is crew's")])
    def test_the_hook_refuses_an_agents_post_under_crews_key_as_crew_sends_it(self, monkeypatch, agent, row, said):
        """rail-cards: an agent posts under a row's key as crew sends it: a row's key qualified
        by its drive's label (cards.post_key, batch/7 as batch/7@wrnl), and its revision."""
        monkeypatch.setenv("CREW_LABEL", "wrnl")
        monkeypatch.setenv("CREW_AGENT", agent)
        monkeypatch.setattr(plan.crew, "load", lambda: FLEET)
        closed = [dict(Act="card.post", Key=row, By=agent, Card="req_1"), dict(Act="card.close", Card="req_1")]
        for sent in (plan.cards.post_key([], row, agent, "wrnl"), plan.cards.post_key(closed, row, agent, "wrnl")):
            assert len(sent) >= plan.cards.KEY_LEAST
            assert cards.refusal(hooked("post_request", {"idempotencyKey": sent, "name": agent})).startswith(
                f"crew refuses {agent}'s post of the card under {sent}: {said}")

    def test_a_close_the_run_record_cannot_key_is_refused_and_a_question_reads_no_plan(self, monkeypatch):
        """rail-cards: crew's record of its cards cannot be read; the plan cannot be read."""
        monkeypatch.setenv("CREW_LABEL", "wrnl")
        monkeypatch.setenv("CREW_AGENT", "wrnl-ops")
        monkeypatch.setattr(plan.crew, "load", lambda: FLEET)

        def unread(*a, **k):
            raise OSError("wrnl's run record on mac-studio can't be read")
        monkeypatch.setattr(cards, "posted", unread)
        assert cards.refusal(hooked("cancel_request", {"requestId": "req_q1", "reason": "x"})) == (
            "crew could not check this card: wrnl's run record on mac-studio can't be read. Try it again later.")
        monkeypatch.setattr(plan, "tip_of", unread)
        monkeypatch.setattr(plan, "read", unread)
        assert cards.refusal(hooked("post_request", {"idempotencyKey": "ask/wrnl-ops/hold-the-macs"})) is None

    def test_the_name_is_checked_before_and_apart_from_the_cards_key(self, monkeypatch):
        monkeypatch.setenv("CREW_AGENT", "wrnl-planner")
        monkeypatch.setenv("CREW_LABEL", "wrnl")
        given = {"idempotencyKey": "proposal/1", "session": {"label": "wrnl-ops"}}
        assert cards.refusal(hooked("post_request", given)).startswith('crew refuses this post_request: it gives session.label "wrnl-ops"')

    def test_the_hook_runs_before_every_pending_you_tool_under_any_server_name_and_no_other(self):
        hooks = json.loads((HOOK.parent / "hooks.json").read_text())["hooks"]["PreToolUse"]
        matcher = next(h["matcher"] for h in hooks if any("hooks/cards\" --before" in c["command"] for c in h["hooks"]))
        for name in ("mcp__pendingyou__whoami", "mcp__pendingyou__get_request", "mcp__plugin_pendingyou_pendingyou__list_pending",
                     "mcp__pendingyou__a_tool_pending_you_adds", "mcp__pendingyou__post_request"):
            assert re.search(matcher, name), name
        assert not re.search(matcher, "mcp__github__get_issue") and not re.search(matcher, "Bash")


class TestSessions:
    def args(self, k, unit=None, sub="session", label="wrnl"):
        return argparse.Namespace(key=k, unit=unit, sub=sub, label=label)

    def test_a_cards_session_carries_neither_the_agents_herdr_pane_nor_its_crew_identity(self):
        """swc-3-conductor's landing card's session on deneb, 2026-10-23, carried its HERDR_PANE_ID, so the Claude that
        answered the user on the page took the conductor's pane in herdr, which dropped its name."""
        conductor = {"PATH": "/bin", "HOME": "/home/c", "CLAUDE_CONFIG_DIR": "/home/c/.claude-sub-madswan", "CREW_TEST_HOST": "box",
                     "HERDR_ENV": "1", "HERDR_PANE_ID": "w7:p1", "HERDR_TAB_ID": "w7:t1", "HERDR_WORKSPACE_ID": "w7", "HERDR_AGENT": "claude",
                     "HERDR_SESSION": "swancloud-1", "HERDR_SOCKET_PATH": "/s/herdr.sock", "HERDR_BIN_PATH": "/bin/herdr",
                     "CREW_AGENT": "swc-3-conductor", "CREW_LABEL": "swancloud", "CREW_ROLE": "conductor", "CREW_LAUNCH": "73d5",
                     "CREW_SESSION": "deneb:0b1c",
                     "SLUICE_AGENT": "swc-3-conductor", "SLUICE_BRANCH": "bolt/builds-reach-the-phone", "CRIT_PORT": "19440"}
        assert plan.session_env(conductor) == {"PATH": "/bin", "HOME": "/home/c", "CLAUDE_CONFIG_DIR": "/home/c/.claude-sub-madswan",
                                               "CREW_TEST_HOST": "box", "HERDR_BIN_PATH": "/bin/herdr",
                                               "CRIT_NO_UPDATE_CHECK": "1", "CRIT_NO_INTEGRATION_CHECK": "1"}

    def test_a_card_command_runs_on_a_rails_key_for_its_drive(self):
        label, d = plan.card_of(BASE, self.args("batch/1"))
        assert (label, d) == ("wrnl", plan.CARDS / "wrnl" / "batch/1")
        assert plan.card_of(BASE, self.args("batch/2-1", "x1"))[1] == plan.CARDS / "wrnl" / "batch/2-1" / "x1"

    @pytest.mark.parametrize("k, unit, said", [
        ("land/t/HEAD", None, "land/t/HEAD is not a card key"), ("verify/x/HEAD", None, "verify/x/HEAD is not a card key"),
        ("batch/1", "x1", "a batch has one reading session, on the whole batch: crew card session batch/1"),
        ("batch/2-1", None, "a batch card posted as cards of five has a session for each of its units: crew card session batch/2-1 <unit>"),
        ("proposal/1", "x1", "only an old batch card's key, batch/<n>-<k>, takes a unit, and proposal/1 is not one")])
    def test_any_other_is_refused(self, k, unit, said):
        with pytest.raises(plan.Refusal, match=said):
            plan.card_of(BASE, self.args(k, unit))

    def test_with_no_drive_it_is_refused(self, monkeypatch):
        monkeypatch.delenv("CREW_LABEL", raising=False)
        with pytest.raises(plan.Refusal, match="crew card runs as the card's drive"):
            plan.card_of(dict(BASE, drives={**BASE["drives"], "madswan": {}}), self.args("proposal/1", label=None))

    @pytest.mark.parametrize("serves, decided, verdict", [
        (True, None, "serving"), (False, ("approved", "Ship it."), "decided"), (False, ("annotated", "x"), "decided"),
        (False, ("dismissed", None), "dismissed"), (False, None, "ended")])
    def test_a_recorded_session_is_given_again_kept_for_its_wait_or_started_anew(self, serves, decided, verdict):
        assert plan.session_verdict({"pid": 9}, serves, decided) == verdict

    def test_a_localhost_link_host_opens_on_localhost_and_is_never_refused(self):
        """card-sessions, "A Mac that keeps its links local": crit listens on loopback, the link is
        http://localhost:<port>, and nothing refuses it."""
        assert plan.reading_link("localhost", 19432) == "http://localhost:19432"
        assert plan.reading_listen("localhost") == []
        assert plan.session_refusal("batch/3", "wrnl", "mac-studio", "mac-studio", starts=True, link_host="localhost") is None

    def test_a_tailscale_link_host_opens_on_its_name(self):
        """card-sessions, "A host on the tailnet": crit listens on that name, which it asks
        --allow-unauthenticated-network for, and the link names it."""
        name = "mac-a.tail1234.ts.net"
        assert plan.reading_link(name, 19433) == "http://mac-a.tail1234.ts.net:19433"
        assert plan.reading_listen(name) == ["--host", name, "--allow-unauthenticated-network"]
        assert plan.session_refusal("land/b1", "wrnl", "mac-studio", "box", "box", starts=True, link_host=name) is None

    def test_a_host_naming_no_link_host_starts_no_reading_and_says_why(self):
        """card-sessions, "No link host": refused, saying the host's teams file names no link host for review links;
        the refusal of where a reading runs comes first, and a read, which starts nothing, is not refused for it."""
        said = "this host's teams file names no link host for review links (link_host)"
        assert plan.session_refusal("batch/3", "wrnl", "mac-studio", "mac-studio", starts=True, link_host=None) == said
        assert plan.session_refusal("land/b1", "wrnl", "mac-studio", "box", "box", starts=True, link_host=None) == said
        assert plan.session_refusal("batch/3", "wrnl", "mac-studio", "mac-studio") is None
        assert plan.session_refusal("batch/3", "wrnl", "mac-studio", "box", starts=True, link_host=None).startswith(
            "batch/3's reading session runs on mac-studio")

    def test_a_reading_on_a_host_naming_no_link_host_starts_no_crit(self, monkeypatch):
        """card-sessions, "No link host": reading_open refuses before anything is written or started."""
        monkeypatch.setattr(plan.crew, "this_host", lambda: "mac-studio")
        monkeypatch.setattr(plan, "session_open", lambda *a: pytest.fail("a reading was started"))
        fleet = {"drives": {"wrnl": {"machine": "mac-studio"}}}
        with pytest.raises(plan.Refusal, match=r"this host's teams file names no link host for review links \(link_host\)"):
            plan.reading_open(fleet, "wrnl", "batch/3", {"n": 3, "units": []})

    def test_a_wait_says_the_decision_with_the_users_words_as_they_are(self):
        assert plan.waited("verify/x/1", ("approved", 'Ship it — the "tenant" part reads well.'), True) == (
            'verify/x/1: approved\nShip it — the "tenant" part reads well.')
        assert plan.waited("proposal/1", ("approved", None), True) == "proposal/1: approved"
        assert plan.waited("v", ("dismissed", None), True) == "v: ended in crit unfinished, with no decision"
        assert plan.waited("v", None, True) is None
        assert plan.waited("v", None, False) == "v: crew ended its session, as its card closed or crew card end was run"

    @pytest.mark.parametrize("rel, found", [
        ("proposal/1", ("proposal/1", None)), ("batch/1", ("batch/1", None)), ("batch/2-1/x1", ("batch/2-1", "x1")),
        ("verify/x/20261012-1200", ("verify/x/20261012-1200", None)), ("verify/x", None), ("batch/2-1/X1", None)])
    def test_a_sessions_folder_names_its_key_and_an_old_batch_cards_unit(self, rel, found):
        assert plan.card_folder(pathlib.PurePosixPath(rel)) == found

    def test_a_sweep_ends_a_session_no_live_row_holds_unless_blind_and_once_it_is_two_minutes_old(self):
        assert plan.judged_dead(("proposal/2", None), {"proposal/1"}, ["batch/"])
        assert not plan.judged_dead(("proposal/1", None), {"proposal/1"}, [])
        assert not plan.judged_dead(("batch/1", None), set(), ["batch/"])
        assert not plan.judged_dead(None, set(), [])
        now = START + datetime.timedelta(minutes=10)
        assert plan.young("2026-10-12T10:09:00Z", now) and not plan.young("2026-10-12T10:00:00Z", now)

    # A batch's card, a landing's and a long proposal's are raised with their reading session (card-sessions, record
    # 0031 §5).
    def test_a_batchs_and_a_landings_card_link_their_session_a_long_proposals_when_its_builder_says_and_no_other_card_any(self):
        assert plan.reading_of({"key": "batch/3"}) == "batch" and plan.reading_of({"key": "land/b1"}) == "land"
        assert plan.reading_of({"key": "proposal/4", "session": True}) == "proposal"
        assert plan.reading_of({"key": "proposal/4", "session": False}) is None
        assert plan.reading_of({"key": "deploy/srv"}) is None and plan.reading_of({"key": "record/crew/0031"}) is None

    def test_a_proposal_of_more_than_fifteen_new_units_has_a_reading_whatever_else_it_changes(self):
        def args(*dos):
            return [plan.do_args("wrnl", d) for d in dos]
        adds = [f'unit add u{i} "U{i}." --bolt t' for i in range(16)]
        assert plan.proposal_reads(args(*adds)) and not plan.proposal_reads(args(*adds[:15]))
        drops = [f'unit drop d{i} "Gone."' for i in range(20)]
        assert not plan.proposal_reads(args(*adds[:15], *drops)) and not plan.proposal_reads(args(*drops))

    def test_the_session_is_started_before_the_card_is_built_and_its_link_handed_to_the_builder(self, capsys):
        acts = ReadingActs()
        b = plan.card_built(acts, "wrnl", built.batch_card, dict(n=3, previous=2, units=BATCH_UNITS, link=None))
        assert acts.sessions == [("wrnl", "batch/3")]
        assert b["card"]["context"]["links"] == [{"label": "Read batch 3", "url": "http://mac-studio.ts.swancloud.net:19432"}]
        assert b["card"]["context"]["background"].startswith("Read it all in one crit reading: http://mac-studio.ts.swancloud.net:19432")
        landing = plan.card_built(acts, "wrnl", built.landing_card, LANDING)
        assert acts.sessions == [("wrnl", "batch/3"), ("wrnl", "land/b1")] and landing["key"] == "land/b1"
        assert landing["card"]["context"]["links"] == [{"label": "Read bolt b1", "url": "http://mac-studio.ts.swancloud.net:19432"}]
        assert landing["card"]["context"]["background"].startswith("Read the bolt in one crit reading: http://mac-studio.ts.swancloud.net:19432")
        assert capsys.readouterr().err == ""

    def test_a_card_whose_session_could_not_open_is_raised_all_the_same_saying_so(self, capsys):
        """card-sessions "A batch whose reading could not open": tried twice, and named as the planner's to start."""
        why = "crew can't read z1's change: mac-studio, atl-1's host, did not answer (ssh: timed out)"
        acts = ReadingActs(refused=why)
        c = plan.card_built(acts, "wrnl", built.batch_card, dict(n=3, previous=2, units=BATCH_UNITS, link=None))["card"]
        assert acts.sessions == [("wrnl", "batch/3"), ("wrnl", "batch/3")]
        assert c["summary"].startswith("6 changes to read, nothing to approve, since batch 2.\n\nIts reading could not be opened: "
                                       "crew tries it again when the rail is read, and the planner starts it with crew card "
                                       "session batch/3; this card then carries its link.\n\n")
        assert len(c["summary"]) <= 400
        assert c["context"]["background"].startswith(f"The reading could not be opened: {why}\n\n")
        assert c["context"]["links"] == [] and not [a for a in c["artifacts"] if a["kind"] == "url"]
        assert capsys.readouterr().err == (f"card batch/3: its reading could not be opened: {why}; crew tries once more\n"
                                           f"card batch/3: its reading could not be opened: {why}; crew card session "
                                           "batch/3 starts it\n")

    # A batch's or a long proposal's raise tries its reading twice (card-sessions).
    SLOW = "crit gave batch/3's session no link within 10 seconds, so crew ended it"
    ENDED = "crit ended before batch/3's session was ready: stub: refused to start"

    def test_the_first_start_fails_and_the_second_opens(self, capsys):
        acts = ReadingActs(refusals=[self.SLOW, None])
        b = plan.card_built(acts, "wrnl", built.batch_card, dict(n=3, previous=2, units=BATCH_UNITS, link=None))
        assert acts.sessions == [("wrnl", "batch/3"), ("wrnl", "batch/3")]
        assert b["card"]["context"]["links"] == [{"label": "Read batch 3", "url": "http://mac-studio.ts.swancloud.net:19432"}]
        assert "unread" not in b and "could not be opened" not in b["card"]["summary"]
        assert capsys.readouterr().err == f"card batch/3: its reading could not be opened: {self.SLOW}; crew tries once more\n"

    def test_the_second_start_is_made_with_nothing_read_kept(self):
        """The second start writes the batch's files afresh: nothing the first read kept is served to it."""
        fresh = []

        class Acts(ReadingActs):
            def reading(self, label, key, facts):
                fresh.append(plan.READ.bypass > 0)
                return super().reading(label, key, facts)
        plan.card_built(Acts(refusals=[self.SLOW, None]), "wrnl", built.batch_card, dict(n=3, previous=2, units=BATCH_UNITS, link=None))
        assert fresh == [False, True]

    def test_both_starts_fail_and_the_card_holds_the_second_reason(self, capsys):
        b = plan.card_built(ReadingActs(refusals=[self.SLOW, self.ENDED]), "wrnl", built.batch_card,
                            dict(n=3, previous=2, units=BATCH_UNITS, link=None))
        assert b["unread"] == self.ENDED and b["card"]["context"]["links"] == []
        assert b["card"]["context"]["background"].startswith(f"The reading could not be opened: {self.ENDED}\n\n")
        assert capsys.readouterr().err.splitlines()[-1] == (
            f"card batch/3: its reading could not be opened: {self.ENDED}; crew card session batch/3 starts it")

    def test_a_landings_facts_carry_its_raises_two_tries_so_its_card_tries_once(self):
        """A landing's raise tries twice itself (landing_opened): card_built makes one start for facts with neither."""
        acts = ReadingActs(refused="crit is not on this host's path, and a card's reading is a crit review")
        plan.card_built(acts, "wrnl", built.landing_card, LANDING)
        assert acts.sessions == [("wrnl", "land/b1")]

    def test_a_landing_whose_reading_could_not_open_is_raised_all_the_same_an_approval_as_before(self, capsys):
        """card-sessions "A landing whose reading could not open"."""
        why = "crit is not on this host's path, and a card's reading is a crit review"
        b = plan.card_built(ReadingActs(refused=why), "wrnl", built.landing_card, LANDING)
        c, bare = b["card"], built.landing_card(LANDING)["card"]
        assert c["summary"] == bare["summary"] + ("\n\nIts reading could not be opened: crew tries it again when the "
                                                  "rail is read, and main-level ops starts it with crew card session "
                                                  "land/b1; this card then carries its link.")
        assert len(c["summary"]) <= 400
        assert c["context"]["background"] == f"The reading could not be opened: {why}\n\n" + bare["context"]["background"]
        assert (c["kind"], c["approve"], c["context"]["links"]) == ("approve", bare["approve"], [])
        assert b["unread"] == why
        assert capsys.readouterr().err == (f"card land/b1: its reading could not be opened: {why}; "
                                           "crew card session land/b1 starts it\n")

    def test_facts_carrying_the_readings_link_or_why_it_could_not_open_start_no_session(self, capsys):
        """A landing's raise opens the reading itself (landing_opened): the card is built from what it found."""
        link = "http://mac-studio.ts.swancloud.net:19432"
        acts = ReadingActs()
        opened = plan.card_built(acts, "wrnl", built.landing_card, dict(LANDING, link=link))
        assert opened["card"]["context"]["links"] == [{"label": "Read bolt b1", "url": link}] and "unread" not in opened
        why = "crit gave land/b1's session no link within 10 seconds, so crew ended it"
        unread = plan.card_built(acts, "wrnl", built.landing_card, dict(LANDING, unread=why))
        assert unread["unread"] == why and unread["card"]["context"]["links"] == []
        assert "crew card session land/b1" in unread["card"]["summary"]
        assert acts.sessions == []
        assert capsys.readouterr().err == (f"card land/b1: its reading could not be opened: {why}; "
                                           "crew card session land/b1 starts it\n")

    def test_crews_close_ends_the_keys_session_and_a_refused_close_keeps_it(self, capsys):
        held = [{"Act": "card.post", "Key": "batch/3", "By": "wrnl-planner", "Card": "req_b3", "On": ["batch/3"]}]
        acts = ReadingActs({"get_request": ({"status": "pending", "version": 1}, None)}, held)
        assert plan.row_card_close(None, "wrnl", "wrnl-planner", "batch/3", outcome="Read; no notes", acts=acts) == "req_b3"
        assert acts.ended == [("wrnl", "batch/3")]
        assert capsys.readouterr().out.splitlines()[-2:] == ["card batch/3: req_b3 withdrawn", "ended batch/3's reading, crit pid 42 on port 19432"]
        acts = ReadingActs({"get_request": ({"status": "pending", "version": 1}, None), "cancel_request": (None, "Too many requests.")}, held)
        assert plan.row_card_close(None, "wrnl", "wrnl-planner", "batch/3", outcome="Read; no notes", acts=acts) is None
        assert acts.ended == []

    def test_a_landing_cards_close_ends_not_its_reading(self, capsys):
        """rail-cards "The bolt lands" and "A fix holds the landing": a bolt's reading goes with its row on its kit's
        landings card (land_end), never with a card of the bolt's own closed under its key."""
        landing = [{"Act": "card.post", "Key": "land/b1", "By": "swb-1-conductor", "Card": "req_l1", "On": ["bolt/b1"]}]
        for answers in ({"get_request": ({"status": "pending", "version": 1}, None)},
                        {"get_request": ({"status": "pending", "version": 1}, None), "cancel_request": (None, "Too many requests.")}):
            acts = ReadingActs(answers, landing)
            plan.row_card_close(None, "wrnl", "swb-1-conductor", "land/b1", reason="held for a fix: The zone list misses one zone.", acts=acts)
            assert acts.ended == []

    def test_a_batchs_read_gives_the_cards_note_and_the_readings_annotations_as_the_user_wrote_them(self):
        """review-batches "Notes written in a session" and "Two fine, one with notes", read by crew card read."""
        tapped = {"status": "answered", "turn": "agent", "answer": {"note": {"text": "x1: say what a zone is."}}}
        assert plan.batch_waited("batch/3", None, tapped) == (
            "read", "batch/3: sent back on its card, with a note:\nx1: say what a zone is.", "Read; 1 note for its unit")
        assert plan.batch_waited("batch/3", None, {"status": "answered", "turn": "agent", "answer": {}}) == (
            "read", "batch/3: sent back on its card, with no note", "Read; no notes")
        notes = "# Annotations\n\n1. Say what z means.\n2. Why one zone?"
        assert plan.batch_waited("batch/3", ("annotated", notes, 2), {"status": "pending", "turn": "you"}) == (
            "read", f"batch/3: annotated\n{notes}", "Read; 2 notes for their units")
        assert plan.batch_waited("batch/3", ("approved", None, 0), None) == ("read", "batch/3: approved", "Read; no notes")
        assert plan.batch_waited("batch/3", ("annotated", notes, 2), tapped)[2] == "Read; 3 notes for their units"
        assert plan.batch_waited("batch/3", ("annotated", notes, None), None)[2] == "Read; its notes for their units"
        r = plan.reading_read("batch/3", tapped, ("annotated", notes, 2), held=True)
        assert r["lines"] == ["batch/3: sent back on its card, with a note:", "x1: say what a zone is.", "batch/3: annotated",
                              "# Annotations", "", "1. Say what z means.", "2. Why one zone?"]
        assert (r["close"], r["record"], r["end"], r["aside"]) == ("Read; 3 notes for their units", True, False, False)

    def test_a_batch_sent_with_no_card_held_ends_its_reading_at_the_read(self):
        """review-batches "Sent with no card on the main level's host": the card's close would end it, and none is held."""
        r = plan.reading_read("batch/13", None, ("approved", None, 0), held=False)
        assert (r["lines"], r["close"], r["record"], r["end"]) == (["batch/13: approved"], "Read; no notes", True, True)

    def test_a_batch_whose_session_was_sent_is_recorded_read_by_crew_whenever_no_card_of_it_closed(self):
        """review-batches, "A read batch whose card is not closed is closed by crew in the planner's name": a card closed is
        the record; none held, or one lost or whose close was refused, which row_card_close gives as None, is not."""
        assert plan.batch_read_close("req_b13") is False
        assert plan.batch_read_close(None) is True

    def test_a_batch_nothing_sent_of_waits_on_the_user_and_one_closed_outside_crew_is_recorded_so(self):
        for decided in (None, ("dismissed", None, None)):
            assert plan.batch_waited("batch/3", decided, {"status": "pending", "turn": "you"}) is None
            assert plan.batch_waited("batch/3", decided, None) is None
        assert plan.reading_read("batch/3", {"status": "pending", "turn": "you"}, None, held=True) == dict(
            lines=["batch/3: nothing sent yet: the batch waits on the user, on its card or its reading"], close=None,
            record=False, closed=None, aside=False, end=False)
        r = plan.reading_read("batch/3", None, ("dismissed", None, None))
        assert r["lines"] == ["batch/3: ended in crit unfinished, with no decision; the batch waits on the user's word on its card, "
                              "and crew card session batch/3 opens its reading again"] and not (r["close"] or r["end"])
        assert plan.batch_waited("batch/3", None, {"status": "cancelled"}) == (
            "closed", "batch/3: its card was closed outside crew; Pending You shows it cancelled", "cancelled")
        r = plan.reading_read("batch/3", {"status": "cancelled"}, None, held=True)
        assert (r["closed"], r["close"], r["end"]) == ("cancelled", None, True)

    def test_a_batch_answered_in_a_pane_is_said_without_its_words_and_its_card_closed_answered(self):
        """review-batches "The planner's wait was running", now its read."""
        r = plan.reading_read("batch/16", {"status": "pending"}, ("annotated", "x", 1), ("swancloud-operator", "2026-10-22T20:17:03Z"), True)
        assert r == dict(lines=["batch/16: answered in swancloud-operator's pane at 20:17Z"], close="Answered in swancloud-operator's "
                         "pane at 20:17Z", record=False, closed=None, aside=False, end=True)

    def test_a_long_proposals_read_gives_its_readings_decision_after_the_cards_answer(self):
        """card-sessions "Approved in the session", "Annotated in the session" and "Closed with no decision"."""
        assert plan.reading_read("proposal/4", None, ("approved", None, 0))["lines"] == ["proposal/4's reading: approved"]
        r = plan.reading_read("proposal/4", None, ("annotated", "1. Why two?\n2. Name the host.", 2))
        assert (r["lines"], r["aside"]) == (["proposal/4's reading: annotated", "1. Why two?", "2. Name the host."], True)
        r = plan.reading_read("proposal/4", None, ("dismissed", None, None))
        assert r["lines"] == ["proposal/4's reading: ended in crit unfinished, with no decision, and its card is still the "
                              "user's to answer; crew card session proposal/4 opens its reading again"] and not r["aside"]
        assert plan.reading_read("proposal/4", {"status": "pending"}, None)["lines"] == []

    STARTED = "Started crit daemon at http://localhost:19432 (session 03bf009f5fae, PID 8238)\n"

    @pytest.mark.parametrize("err, runs, decided", [
        (STARTED + "approved: true\n\nSession: 2 files and 18s reviewed\n", False, ("approved", None, None)),
        (STARTED + "approved: false\n", False, ("annotated", None, None)),
        (STARTED + "approved: false\n", True, ("annotated", None, None)),
        (STARTED + "crit daemon shut down before review was finished.\n", False, ("dismissed", None, None)),
        (STARTED, False, ("dismissed", None, None)),
        (STARTED, True, None), ("", True, None)])
    def test_a_readings_decision_is_read_from_how_crit_ended_it(self, err, runs, decided):
        """card-sessions, "Finished with comments", "Finished with none" and "Ended unfinished", as crit 0.23.3 ends a
        review: approved: true, approved: false, or a command ended with neither; none while it runs undecided."""
        assert plan.crit_decision(err, runs) == decided

    def test_a_readings_comments_are_its_notes_as_the_user_wrote_them(self):
        """card-sessions, "Finished with comments": crit comments --json's comments as the reading's notes, each with its
        file and lines, a comment on the whole review its words alone."""
        got = json.dumps([
            {"scope": "line", "path": "01-x1-proposal.md", "id": "c_1", "start_line": 3, "end_line": 3, "body": "Say what a zone is."},
            {"scope": "line", "path": "02-z1-design.md", "id": "c_2", "start_line": 4, "end_line": 9, "body": "Why one zone?\n"},
            {"scope": "review", "id": "c_3", "body": "Good batch."}])
        assert plan.crit_comments(got) == ("01-x1-proposal.md:3: Say what a zone is.\n\n02-z1-design.md:4-9: Why one zone?"
                                           "\n\nGood batch.", 3)
        assert plan.crit_comments("[]") == (None, 0)
        assert plan.crit_comments("no json") is None and plan.crit_comments('[{"path": "a"}]') is None

    def test_a_recorded_readings_decision_is_read_from_its_err(self, tmp_path):
        """card_result reads the recorded command's err in the key's folder; a key with no reading recorded has none."""
        assert plan.card_result(tmp_path) is None
        (tmp_path / "session.json").write_text(json.dumps({"pid": 8238, "command": 999999, "port": 19432, "url": "http://localhost:19432",
                                                           "document": "/x/a.md", "started": "2026-12-04T19:57:12Z"}))
        (tmp_path / "err").write_text(self.STARTED + "approved: false\n")
        assert plan.card_result(tmp_path) == ("annotated", None, None)
        assert plan.card_recorded(tmp_path)["folder"] == str(tmp_path)

    def test_the_sweeps_raise_of_a_batch_whose_card_is_lost_posts_it_again_saying_its_older_copy_is_dead(self, monkeypatch, tmp_path):
        (tmp_path / "batch-wrnl-3.md").write_text("## x1 (swb-1)\n\nx1 gives each tenant its own zone.\n")
        monkeypatch.setattr(plan, "batch_file", lambda label, n: tmp_path / f"batch-{label}-{n}.md")
        monkeypatch.setattr(plan, "plan_of", lambda fleet, label: None)
        held = [{"Act": "review.batch", "Batch": "3", "Units": "x1:swb-1@aaa1", "On": ["batch/3"], "At": "2026-10-12T10:00:00Z"},
                {"Act": "card.post", "Key": "batch/3", "By": "wrnl-planner", "Card": "req_b3", "On": ["batch/3"]}]
        acts = ReadingActs({"get_request": (None, "Not found: request:req_b3."), "match_area": ({"decision": "use", "suggestions": [{"areaId": "prj_kit"}]}, None),
                            "post_request": ({"requestId": "req_b4", "version": 1}, None)}, held)
        row = {"label": "wrnl", "key": "batch/3", "group": "batches"}
        assert plan.raise_batch(FLEET, row, acts) == "req_b4"
        assert [(e["Act"], e.get("State"), e["Card"]) for e in acts.emitted] == [("card.close", "lost", "req_b3"), ("card.post", None, "req_b4")]
        sent = next(a for t, a in acts.calls if t == "post_request")
        assert sent["summary"].startswith("An older copy of this card was lost: dismiss it in the app.\n\n1 change to read")
        assert acts.sessions == [("wrnl", "batch/3")]
        assert plan.raise_batch(FLEET, dict(row, key="batch/3-1"), acts) is None
        assert plan.raise_batch(FLEET, dict(row, key="batch/4"), acts) is None

    def test_the_sweeps_raise_of_a_batch_handed_an_older_copy_this_host_cant_reach_posts_it_saying_that_copy_is_dead(self, monkeypatch, tmp_path):
        """rail-cards, "The main level moved to another host": batch 3's card is held under another host's sign-in, so
        this host holds none and its raise, handed the older copy, posts one card saying it is dead and closes nothing;
        a raise handed none posts the batch's card as it is."""
        (tmp_path / "batch-wrnl-3.md").write_text("## x1 (swb-1)\n\nx1 gives each tenant its own zone.\n")
        monkeypatch.setattr(plan, "batch_file", lambda label, n: tmp_path / f"batch-{label}-{n}.md")
        monkeypatch.setattr(plan, "plan_of", lambda fleet, label: None)
        held = [{"Act": "review.batch", "Batch": "3", "Units": "x1:swb-1@aaa1", "On": ["batch/3"], "At": "2026-10-12T10:00:00Z"}]
        answers = {"match_area": ({"decision": "use", "suggestions": [{"areaId": "prj_kit"}]}, None),
                   "post_request": ({"requestId": "req_b4", "version": 1}, None)}
        row = {"label": "wrnl", "key": "batch/3", "group": "batches"}
        acts = ReadingActs(answers, held)
        assert plan.raise_batch(FLEET, dict(row, dead="req_b3"), acts) == "req_b4"
        assert [(e["Act"], e["Card"]) for e in acts.emitted] == [("card.post", "req_b4")]
        assert [t for t, _ in acts.calls if t != "tell"] == ["match_area", "post_request"]
        assert acts.calls[[t for t, _ in acts.calls].index("post_request")][1]["summary"].startswith(f"{built.DEAD}\n\n1 change to read")
        acts = ReadingActs(answers, held)
        assert plan.raise_batch(FLEET, row, acts) == "req_b4"
        assert next(a for t, a in acts.calls if t == "post_request")["summary"].startswith("1 change to read")

    POSTED = {"match_area": ({"decision": "use", "suggestions": [{"areaId": "prj_kit"}]}, None),
              "post_request": ({"requestId": "req_n2", "version": 1}, None)}

    def summaries(self, acts):
        return [a["summary"] for t, a in acts.calls if t == "post_request"]

    def test_the_sweeps_raise_of_a_proposal_handed_an_older_copy_posts_it_saying_that_copy_is_dead(self, monkeypatch):
        """rail-cards, "A proposal's card left on the host the main level left": proposal 1's card is held under another
        host's sign-in, so this host holds none, and its raise at the sweep, handed dead, posts one card saying the older
        copy is dead; without it, the plain card."""
        from test_proposal_life import CARDED, proposals_with, write
        monkeypatch.setattr(plan, "recfix", lambda text, what: None)
        w = write()
        w.files["proposals.rec"] = proposals_with(("Console first.", ['unit add a-new "A new unit." --bolt console-pages'])).text()
        acts = ReadingActs(self.POSTED)
        assert plan.raise_proposal_at(CARDED, "wrnl", w, 1, "sweep", acts, dead=True) == "req_n2"
        assert [(e["Act"], e["Card"]) for e in acts.emitted] == [("card.post", "req_n2")]
        plain = ReadingActs(self.POSTED)
        assert plan.raise_proposal_at(CARDED, "wrnl", w, 1, "sweep", plain) == "req_n2"
        (dead,), (bare,) = self.summaries(acts), self.summaries(plain)
        assert dead == f"{built.DEAD}\n\n{bare}"


LANDING = dict(bolt="b1", kit="k", units=["v1"], chores=[], batches={}, head="abc1234", at=None, moved=0, pr=None)


class ReadingActs:
    """A stand-in for the act's reach (plan.CardActs) where a card's reading session starts and ends: a session's link
    given, or its start refused with why, always (refused) or for each start in turn (refusals, None for a start that
    opens); what each unit made, by host (made, {host: {"made": …}}, a host missing from it not answering); the
    drive's requests and runners (run); Pending You's tools answered from answers, a (got, words) pair."""

    def __init__(self, answers=None, entries=(), refused=None, started=True, refusals=(), made=None, run=None):
        self.answers, self.held, self.refused, self.started = dict(answers or {}), list(entries), refused, started
        self.refusals, self.made_on, self.run = list(refusals), made, run or ([], {})
        self.sessions, self.ended, self.emitted, self.calls = [], [], [], []
        self.read = []

    def runner(self, label):
        return self.run

    def made(self, label, host, units):
        self.read.append((host, list(units)))
        if self.made_on is None:
            return {"made": {}}
        if host not in self.made_on:
            raise crew.Refusal("ssh: connect to host chuck-herdr-alpha port 22: Operation timed out")
        return self.made_on[host]

    def tell(self, name, text):
        self.calls.append(("tell", {"to": name, "text": text}))
        return True

    def session(self, label, key, facts):
        return self.reading(label, key, facts)[0]

    def drive(self, label):  # the drive's run record, which a session given again reads its kit's card in
        return self.held

    def reading(self, label, key, facts):
        self.sessions.append((label, key))
        why = self.refusals.pop(0) if self.refusals else self.refused
        if why:
            raise crew.Refusal(why)
        return "http://mac-studio.ts.swancloud.net:19432", False, self.started

    def end(self, label, key):
        self.ended.append((label, key))
        return f"ended {key}'s reading, crit pid 42 on port 19432"

    def bridge(self, name, later, held=None):
        acts = self

        class Py:
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                pass

            def answer(self, tool, args):
                acts.calls.append((tool, args))
                return acts.answers.get(tool, ({"ok": True}, None))

            def call(self, tool, args):
                got, words = self.answer(tool, args)
                if words is not None:
                    raise crew.Refusal(f"Pending You refused {tool}: {words}")
                return got
        return Py()

    def emit(self, label, act, on, **fields):
        self.emitted.append(dict(fields, Act=act))

    def entries(self, label):
        return self.held

    def spent(self, label, key, by):  # the host's whole record of the key: here, the days entries holds
        return plan.cards.spent_revision(self.held, key, by, label)

    def host(self):
        return "mac-studio"

    def caller(self):
        return "wrnl-planner"

    def kits(self, label):  # the kits the drive's teams build, which tell land/<kit> from land/<bolt>
        return ("switchboard-kit",)


class TestBatchRead:
    """crew card read batch/<n>, the planner's on the main level's host (review-batches, card-sessions): the card and
    its one reading read together, the card closed with what was read, and the batch recorded read when no card
    closed."""
    HELD = [{"Act": "card.post", "Key": "batch/3", "By": "wrnl-planner", "Card": "req_b3", "On": ["batch/3"]}]

    def read(self, monkeypatch, tmp_path, acts, result=None, session=True, who="wrnl-planner", comments=()):
        """batch/3 read with its reading recorded (session), its command still running until crit wrote how it ended
        (result, its last line on err), and crit's comments on it (comments, as crit comments --json gives them)."""
        d = tmp_path / "wrnl" / "batch/3"
        d.mkdir(parents=True)
        if session:
            (d / "session.json").write_text(json.dumps({"pid": 42, "command": None if result else os.getpid(), "port": 19432,
                                                        "document": "/c/00-summary.md", "url": "http://x:19432",
                                                        "started": "2026-10-23T10:00:00Z"}))
            (d / "err").write_text("Started crit daemon at http://x:19432 (session 03bf009f5fae, PID 42)\n" + (result or ""))
        monkeypatch.setattr(plan, "CARDS", tmp_path)
        monkeypatch.setattr(plan, "crit_run", lambda folder, *args, timeout=8: (json.dumps(list(comments)), None)
                            if args == ("comments", "--json") else pytest.fail(f"crit {args} run"))
        plan.batch_card_read(FLEET, "wrnl", "batch/3", who, acts=acts)
        return d

    def test_a_tap_closes_the_card_with_its_note_whose_close_ends_the_reading(self, monkeypatch, tmp_path, capsys):
        """card-sessions "A batch card tapped on the phone"."""
        tapped = {"status": "answered", "turn": "agent", "version": 2, "answer": {"note": {"text": "x1: name the host."}}}
        acts = ReadingActs({"get_request": (tapped, None)}, self.HELD)
        self.read(monkeypatch, tmp_path, acts)
        assert [(e["Act"], e.get("Outcome")) for e in acts.emitted] == [("card.close", "Read; 1 note for its unit")]
        assert acts.ended == [("wrnl", "batch/3")]
        assert capsys.readouterr().out.splitlines() == [
            "batch/3: sent back on its card, with a note:", "x1: name the host.", "card batch/3: req_b3 closed",
            "ended batch/3's reading, crit pid 42 on port 19432",
            "batch/3: its notes hold the landing of every bolt its changes are in, on proof or on a send, until you answer them: "
            'act on them, then run crew answer batch/3 "<what you did with them>" --label wrnl']

    def test_annotations_sent_print_word_for_word_and_close_the_card(self, monkeypatch, tmp_path, capsys):
        """card-sessions "Annotated in a batch's session"."""
        acts = ReadingActs({"get_request": ({"status": "pending", "turn": "you", "version": 1}, None)}, self.HELD)
        notes = "01-x1-proposal.md:3: say what a zone is.\n\n02-z1-design.md:4: why one?"
        self.read(monkeypatch, tmp_path, acts, "approved: false\n", comments=[
            {"path": "01-x1-proposal.md", "start_line": 3, "end_line": 3, "body": "say what a zone is."},
            {"path": "02-z1-design.md", "start_line": 4, "end_line": 4, "body": "why one?"}])
        assert [(e["Act"], e.get("Outcome")) for e in acts.emitted] == [("card.close", "Read; 2 notes for their units")]
        out = capsys.readouterr().out
        assert out.startswith(f"batch/3: annotated\n{notes}\ncard batch/3: req_b3 withdrawn\n")

    def test_a_send_with_no_card_held_is_recorded_read_by_crews_own_close_and_its_reading_ended(self, monkeypatch, tmp_path, capsys):
        """review-batches "Sent with no card on the main level's host"."""
        acts = ReadingActs()
        self.read(monkeypatch, tmp_path, acts, "approved: true\n")
        assert [(e["Act"], e.get("Outcome"), e.get("by")) for e in acts.emitted] == [("batch.close", "Read; no notes", "wrnl-planner")]
        assert acts.ended == [("wrnl", "batch/3")] and acts.calls == []
        assert capsys.readouterr().out.splitlines()[-2:] == ["batch/3: recorded read, Read; no notes", "ended batch/3's reading, crit pid 42 on port 19432"]

    def test_a_lost_card_is_recorded_lost_and_the_reading_still_read(self, monkeypatch, tmp_path, capsys):
        """review-batches "Sent while the card is lost"."""
        acts = ReadingActs({"get_request": (None, "Not found: req_b3")}, self.HELD)
        self.read(monkeypatch, tmp_path, acts, "approved: false\n", comments=[{"body": "a"}, {"body": "b"}])
        assert [(e["Act"], e.get("State"), e.get("Outcome")) for e in acts.emitted] == [
            ("card.close", "lost", "lost to its owner: Not found: req_b3"), ("batch.close", "read", "Read; 2 notes for their units")]
        assert acts.ended == [("wrnl", "batch/3")]

    def test_a_refused_close_records_the_batch_read_and_leaves_the_reading_to_the_cards_withdrawal(self, monkeypatch, tmp_path):
        """review-batches "Sent while the card's close is refused"."""
        acts = ReadingActs({"get_request": ({"status": "pending", "turn": "you", "version": 1}, None),
                            "cancel_request": (None, "Too many requests.")}, self.HELD)
        self.read(monkeypatch, tmp_path, acts, "approved: true\n")
        assert [e["Act"] for e in acts.emitted] == ["card.close", "batch.close"] and acts.emitted[0]["refused"]
        assert acts.ended == []

    def test_a_batch_answered_in_a_pane_closes_the_card_it_holds_and_ends_the_reading(self, monkeypatch, tmp_path, capsys):
        """review-batches "The planner's wait was running", now the planner's read."""
        answered = {"Act": "batch.answer", "Batch": "3", "Key": "batch/3", "By": "wrnl-operator", "At": "2026-10-22T20:17:03Z"}
        acts = ReadingActs({"get_request": ({"status": "pending", "turn": "you", "version": 1}, None)}, self.HELD + [answered])
        self.read(monkeypatch, tmp_path, acts)
        assert [(e["Act"], e.get("Outcome")) for e in acts.emitted] == [("card.close", "Answered in wrnl-operator's pane at 20:17Z")]
        assert acts.ended == [("wrnl", "batch/3")]
        assert capsys.readouterr().out.splitlines()[0] == "batch/3: answered in wrnl-operator's pane at 20:17Z"

    def test_nothing_sent_closes_nothing_and_ends_nothing(self, monkeypatch, tmp_path, capsys):
        acts = ReadingActs({"get_request": ({"status": "pending", "turn": "you", "version": 1}, None)}, self.HELD)
        self.read(monkeypatch, tmp_path, acts)
        assert acts.emitted == [] and acts.ended == []
        assert capsys.readouterr().out == "batch/3: nothing sent yet: the batch waits on the user, on its card or its reading\n"

    def test_another_agent_and_a_batch_with_neither_card_nor_reading_are_refused(self, monkeypatch, tmp_path):
        with pytest.raises(plan.Refusal, match="^batch/3's card and reading are wrnl-planner's to read, not wrnl-ops's$"):
            self.read(monkeypatch, tmp_path, ReadingActs(), who="wrnl-ops")
        with pytest.raises(plan.Refusal, match="^no card and no reading of batch/3 is open on mac-studio"):
            self.read(monkeypatch, tmp_path / "none", ReadingActs(), session=False)

    def test_off_the_main_levels_host_it_is_refused_naming_it(self, monkeypatch, tmp_path):
        fleet = dict(FLEET, drives=dict(FLEET["drives"], wrnl=dict(FLEET["drives"]["wrnl"], machine="chuck-herdr-alpha")))
        monkeypatch.setattr(plan, "CARDS", tmp_path)
        with pytest.raises(plan.Refusal, match="^batch/3's reading session runs on chuck-herdr-alpha"):
            plan.batch_card_read(fleet, "wrnl", "batch/3", "wrnl-planner", acts=ReadingActs())


BOLT = plan.Rec("Bolt", [("Bolt", "b1"), ("Repo", "switchboard-kit")])


class TestLandingSession:
    """crew card session land/<bolt> (card-sessions "The session command puts a landing's link on its card while the card waits", "A later try of a
    reading is recorded"): its link printed, and the kit's landings card raised on the main machine with the new link's
    note when the session was started anew or the kit's card stands without a row's reading; the try recorded as
    card.reading in main-level ops's name when it started or refused; refused for a bolt that is no row that can land,
    for land/<kit>, which has no reading of its own, and off the host its bolt's work runs on."""
    AT = dict(WHERE["swb-1"], machine="mac-studio")
    KIT_UNREAD = [{"Act": "card.post", "Key": "land/switchboard-kit", "By": "wrnl-ops", "Card": "req_k1", "On": ["kit/switchboard-kit"],
                   "Unread": "b1: plannotator is not on this host's path", "At": "2026-10-12T10:00:00Z"}]
    LINK = "http://mac-studio.ts.swancloud.net:19432"
    DONE = dict(Act="card.reading", by="wrnl-ops", Key="land/b1")
    ROW = dict(bolt="b1", box=True, facts=dict(LANDING, host="mac-studio", base="abc0000"))

    def run(self, monkeypatch, acts, row=ROW, why=None, at=AT, key="land/b1", say=None):
        handed = []
        monkeypatch.setattr(plan, "land_held", lambda fleet, label, bolt: (None, BOLT, at))
        monkeypatch.setattr(plan, "land_read", lambda fleet, label, p, b, t: (None, why) if why else (row, None))
        monkeypatch.setattr(plan, "land_hand", lambda fleet, label, kit, note=None: handed.append((label, kit, note)))
        self.got = plan.land_session(FLEET, "wrnl", key, acts, say=say)
        return handed

    @pytest.mark.parametrize("started, got, change", [
        (True, {"status": "pending", "turn": "you"}, True), (True, {"status": "snoozed"}, True), (False, {"status": "pending"}, False),
        (True, {"status": "answered", "turn": "agent"}, False), (True, {"status": "resolved"}, False), (True, None, False)])
    def test_a_card_is_changed_only_for_a_session_due_while_it_waits_on_the_user(self, started, got, change):
        assert plan.relinks(started, got) is change

    def test_a_session_started_anew_hands_the_kits_card_its_new_link_and_is_recorded(self, monkeypatch, capsys):
        """card-sessions "Started again after a restart" and "A landing's reading started by hand"."""
        acts = ReadingActs()
        assert self.run(monkeypatch, acts) == [("wrnl", "switchboard-kit", "b1: Its reading is open again at a new link")]
        assert acts.sessions == [("wrnl", "land/b1")] and acts.calls == []
        assert self.got == (self.LINK, False, True) and acts.emitted == [self.DONE]
        assert capsys.readouterr().out == f"{self.LINK}\n"

    def test_a_running_session_given_again_hands_and_records_nothing(self, monkeypatch, capsys):
        """card-sessions "A running session on a card that carries it" and "A link given again"."""
        acts = ReadingActs(started=False)
        assert self.run(monkeypatch, acts) == [] and capsys.readouterr().out == f"{self.LINK}\n"
        assert acts.emitted == []

    def test_a_running_session_given_again_while_the_kits_card_stands_without_a_rows_reading_hands_it(self, monkeypatch, capsys):
        """card-sessions "A running session whose row never got its link": no new session's try is recorded."""
        acts = ReadingActs(entries=self.KIT_UNREAD, started=False)
        assert self.run(monkeypatch, acts) == [("wrnl", "switchboard-kit", "b1: Its reading is open again at a new link")]
        assert acts.emitted == [] and capsys.readouterr().out == f"{self.LINK}\n"

    def test_a_reading_that_refuses_is_recorded_with_crews_words_and_raised(self, monkeypatch):
        """card-sessions "A try that refuses", for a bolt's reading: the card is not raised."""
        why = "crit gave land/b1's session no link within 10 seconds, so crew ended it"
        acts = ReadingActs(refused=why)
        with pytest.raises(plan.Refusal, match=f"^{re.escape(why)}$"):
            self.run(monkeypatch, acts)
        assert acts.calls == [] and acts.emitted == [dict(self.DONE, refused=why)]

    def test_a_say_given_prints_nothing_and_is_handed_the_link(self, monkeypatch, capsys):
        said = []
        acts = ReadingActs()
        self.run(monkeypatch, acts, say=lambda url, decided: said.append((url, decided)))
        assert said == [(self.LINK, False)]
        assert self.LINK not in capsys.readouterr().out

    def test_a_bolt_that_is_no_row_is_refused_saying_what_it_waits_on_and_nothing_is_started(self, monkeypatch):
        """card-sessions "A bolt that is no row"."""
        acts = ReadingActs()
        with pytest.raises(plan.Refusal, match="^b1 is no row of switchboard-kit's landings card, so it has no reading: "
                                               "unit b has not merged: it is verify$"):
            self.run(monkeypatch, acts, why="unit b has not merged: it is verify")
        assert acts.sessions == []
        assert acts.emitted == [dict(self.DONE, refused="b1 is no row of switchboard-kit's landings card, so it has no reading: "
                                                        "unit b has not merged: it is verify")]

    def test_a_held_row_has_no_reading_until_it_can_land_again(self, monkeypatch):
        acts = ReadingActs()
        with pytest.raises(plan.Refusal, match="^b1 is held for a fix: x \\(fix/b1/gap\\) on switchboard-kit's landings card"):
            self.run(monkeypatch, acts, row=dict(self.ROW, box=False, why="held for a fix: x (fix/b1/gap)"))
        assert acts.sessions == []

    def test_off_the_host_its_work_runs_on_it_is_refused_naming_that_host(self, monkeypatch):
        acts = ReadingActs()
        with pytest.raises(plan.Refusal, match="land/b1's reading session runs on chuck-herdr-alpha, the host its bolt's work runs on"):
            self.run(monkeypatch, acts, at=WHERE["swb-1"])
        assert acts.sessions == [] and acts.emitted == []

    def test_a_kits_landings_card_has_no_reading_of_its_own(self, monkeypatch):
        acts = ReadingActs()
        with pytest.raises(plan.Refusal, match="^land/switchboard-kit is switchboard-kit's landings card, wrnl-ops's, which has "
                                               "no reading of its own"):
            self.run(monkeypatch, acts, key="land/switchboard-kit")
        assert acts.sessions == []

    def opened(self, monkeypatch, tmp_path, on):
        """reading_open of land/b1 at head def5678, its recorded session serving the bolt's range as it stood at on: what
        it ended, and the folder of the session it opened, on the host's link host."""
        d = tmp_path / "wrnl" / "land/b1"
        (d / on[:7]).mkdir(parents=True)
        (d / "session.json").write_text(json.dumps({"pid": 42, "command": 43, "port": 19432, "document": f"abc0000..{on}",
                                                    "url": self.LINK, "started": "2026-10-19T10:00:00Z", "folder": str(d / on[:7])}))
        ended, opened = [], []
        monkeypatch.setattr(plan, "CARDS", tmp_path)
        monkeypatch.setattr(crew, "this_host", lambda: "mac-studio")
        monkeypatch.setattr(plan, "end_session", lambda label, key, unit=None: ended.append((label, key)) or [f"ended {key}'s reading, crit pid 42 on port 19432"])
        monkeypatch.setattr(plan, "landing_write", lambda fleet, facts, folder: plan.range_review(folder, facts["base"], facts["head"]))
        monkeypatch.setattr(plan, "session_open", lambda at, name, write, link_host: opened.append((at, name, write(), link_host))
                            or (self.LINK, None, True))
        head = "def5678" + "0" * 33
        facts = dict(LANDING, host="mac-studio", base="abc0000", head=head)
        assert plan.reading_open(FLEET, "wrnl", "land/b1", facts) == (self.LINK, None, True)
        assert opened == [(d, "land/b1's session", {"args": ["--range", f"abc0000..{head}"], "folder": str(d / "def5678"),
                                                     "document": f"abc0000..{head}", "files": []}, FLEET["link_host"])]
        return ended

    def test_a_merge_that_moves_the_head_ends_the_old_heads_session_and_opens_one_on_the_new(self, monkeypatch, tmp_path, capsys):
        """card-sessions "A merge moves the head"."""
        assert self.opened(monkeypatch, tmp_path, "abc1234" + "0" * 33) == [("wrnl", "land/b1")]
        assert capsys.readouterr().out == "ended land/b1's reading, crit pid 42 on port 19432\n"

    def test_a_session_on_the_head_as_it_stands_is_given_again_and_nothing_is_ended(self, monkeypatch, tmp_path, capsys):
        assert self.opened(monkeypatch, tmp_path, "def5678" + "0" * 33) == []
        assert capsys.readouterr().out == ""


class TestReadingAgain:
    """crew card session batch/<n> or proposal/<n> (card-sessions "Starting a batch's or a proposal's reading changes
    its card", "A later try of a reading is recorded"): its link printed, the planner's card changed in place to carry
    it while it waits on the user when the session started anew or the card stands without its reading, and the try
    recorded as card.reading when it started or refused."""
    HELD = [{"Act": "card.post", "Key": "batch/3", "By": "wrnl-planner", "Card": "req_b3", "On": ["batch/3"]}]
    UNREAD = [dict(HELD[0], Unread="crit ended before batch/3's session was ready: stub: refused to start", At="2026-10-12T10:00:00Z")]
    LINK = "http://mac-studio.ts.swancloud.net:19432"
    WAITING = {"get_request": ({"status": "pending", "turn": "you", "version": 3}, None),
               "match_area": ({"decision": "use", "suggestions": [{"areaId": "prj_kit"}]}, None)}

    def run(self, monkeypatch, tmp_path, acts, key="batch/3"):
        """crew card session <key> on mac-studio, the main level's host, its rail row read as present."""
        monkeypatch.setattr(crew, "this_host", lambda: "mac-studio")
        monkeypatch.setattr(plan, "card_row", lambda fleet, label, k: (dict(key=k, doc=("batch", "wrnl", 3)), []))
        monkeypatch.setattr(plan, "batch_read", lambda fleet, label, n, acts: dict(n=3, previous=2, units=BATCH_UNITS, link=None))
        monkeypatch.setattr(plan, "plan_of", lambda fleet, label: None)
        (tmp_path / "batch-wrnl-3.md").write_text("# Batch 3\n")
        monkeypatch.setattr(plan, "batch_file", lambda label, n: tmp_path / f"batch-{label}-{n}.md")
        fleet = dict(FLEET, drives=dict(FLEET["drives"], wrnl=dict(FLEET["drives"]["wrnl"], machine="mac-studio")))
        plan.card_session(fleet, argparse.Namespace(key=key, unit=None, sub="session", label="wrnl"), acts)

    def test_a_start_anew_changes_the_waiting_card_to_carry_its_link_and_is_recorded(self, monkeypatch, tmp_path, capsys):
        """card-sessions "A batch card raised without its reading"."""
        acts = ReadingActs(dict(self.WAITING), self.UNREAD)
        self.run(monkeypatch, tmp_path, acts)
        sent = [a for t, a in acts.calls if t == "update_request"]
        assert len(sent) == 1 and (sent[0]["requestId"], sent[0]["changeNote"]) == ("req_b3", plan.RELINKED)
        assert sent[0]["context"]["links"][0] == {"label": "Read batch 3", "url": self.LINK}
        assert [(e["Act"], e["Key"], e.get("Card"), e.get("refused"), e.get("Unread")) for e in acts.emitted] == [
            ("card.reading", "batch/3", "req_b3", None, None), ("card.update", "batch/3", "req_b3", None, None)]
        assert capsys.readouterr().out.splitlines() == [self.LINK, "card batch/3: req_b3 changed"]

    def test_a_card_the_user_has_answered_is_left_and_no_card_follows_it(self, monkeypatch, tmp_path, capsys):
        """card-sessions "A proposal card already answered", for a batch's: the start is recorded, the card left."""
        acts = ReadingActs({"get_request": ({"status": "answered", "turn": "agent", "answer": {}}, None)}, self.HELD)
        self.run(monkeypatch, tmp_path, acts)
        assert [t for t, _ in acts.calls] == ["get_request"] and [e["Act"] for e in acts.emitted] == ["card.reading"]
        assert capsys.readouterr().out.splitlines() == [self.LINK, "card batch/3: req_b3 is left as it is: the user has answered it"]

    def test_a_session_given_again_on_a_card_with_its_link_changes_and_records_nothing(self, monkeypatch, tmp_path, capsys):
        """card-sessions "A session that still runs" and "A link given again"."""
        acts = ReadingActs(entries=self.HELD, started=False)
        self.run(monkeypatch, tmp_path, acts)
        assert acts.calls == [] and acts.emitted == [] and capsys.readouterr().out == f"{self.LINK}\n"

    def test_a_session_given_again_on_a_card_standing_without_its_reading_changes_it(self, monkeypatch, tmp_path):
        """A start whose card change did not go through: the link given again is put on the card."""
        acts = ReadingActs(dict(self.WAITING), self.UNREAD, started=False)
        self.run(monkeypatch, tmp_path, acts)
        assert [t for t, _ in acts.calls if t == "update_request"] == ["update_request"]
        assert [e["Act"] for e in acts.emitted] == ["card.update"]

    def test_a_refusal_is_recorded_with_crews_words_and_raised(self, monkeypatch, tmp_path):
        """card-sessions "A try that refuses": the card is not changed."""
        why = "crit gave batch/3's session no link within 10 seconds, so crew ended it"
        acts = ReadingActs(entries=self.HELD, refused=why)
        with pytest.raises(plan.Refusal, match=f"^{re.escape(why)}$"):
            self.run(monkeypatch, tmp_path, acts)
        assert acts.calls == []
        assert acts.emitted == [dict(Act="card.reading", by="wrnl-planner", refused=why, Key="batch/3", Card="req_b3")]

    def test_a_proposals_reading_is_opened_on_the_open_proposal_of_its_chain_and_its_card_changed_by_its_raise(self, monkeypatch, tmp_path):
        seen = []
        monkeypatch.setattr(plan, "chain_read", lambda fleet, label, first: ("w", 6))
        monkeypatch.setattr(plan, "raise_proposal", lambda fleet, row, acts=None, event="sweep": seen.append((row["key"], event)))

        class Acts(ReadingActs):
            def reading(self, label, key, facts):
                seen.append(facts)
                return super().reading(label, key, facts)
        held = [dict(self.HELD[0], Key="proposal/4", Card="req_p4", On=["proposal/4"])]
        acts = Acts({"get_request": ({"status": "pending", "turn": "you", "version": 3}, None)}, held)
        monkeypatch.setattr(plan, "card_row", lambda fleet, label, k: (dict(key=k, doc=("page", "wrnl", 6)),
                                                                       [{"proposal": 6, "changes": [{"do": f'unit add u{i} "U{i}." --bolt t'} for i in range(16)]}]))
        monkeypatch.setattr(crew, "this_host", lambda: "mac-studio")
        fleet = dict(FLEET, drives=dict(FLEET["drives"], wrnl=dict(FLEET["drives"]["wrnl"], machine="mac-studio")))
        plan.card_session(fleet, argparse.Namespace(key="proposal/4", unit=None, sub="session", label="wrnl"), acts)
        assert seen == [dict(n=6, first=4), ("proposal/4", "relink")]
        assert [(e["Act"], e["Key"], e["Card"]) for e in acts.emitted] == [("card.reading", "proposal/4", "req_p4")]


class TestLandingPreview:
    """A bolt's row on its kit's landings card is read with no preview: the raise on the drive's main machine reads
    it from the runner's report (Decision 7 of a-cards-preview-is-asked-of-the-runner); a held row and a bolt that is
    no row end the reading, putting nothing away on the bolt's host (land_row)."""
    AT = dict(WHERE["swb-1"], machine="mac-studio")

    def row(self, monkeypatch, acts, more=None, why=None):
        monkeypatch.setattr(plan, "land_held", lambda fleet, label, bolt: (None, BOLT, self.AT))
        monkeypatch.setattr(plan, "land_facts", lambda fleet, label, p, b, t, fixes_hold=True: (None, why) if why else (
            dict(LANDING, host="mac-studio", base="abc0000", **(more or {})), None))
        monkeypatch.setattr(plan, "kit_git", lambda *a, **k: pytest.fail("a row's read reads no kit's policy"))
        return plan.land_row(FLEET, "wrnl", "b1", acts)

    def test_a_row_that_can_land_carries_no_preview_and_reads_no_policy(self, monkeypatch):
        row = self.row(monkeypatch, ReadingActs())
        assert row["box"] and "preview" not in row["facts"]

    def test_a_previews_change_hands_the_card_it_was_asked_from_its_note(self, monkeypatch):
        """rail-cards "The host is busy when the card is raised" and "A line naming a branch sluice does not land": a
        kit's landings card raised with the note, a batch's card with its own."""
        handed = []
        monkeypatch.setattr(plan, "land_hand", lambda fleet, label, kit, note=None: handed.append(("land", label, kit, note)))
        monkeypatch.setattr(plan, "batch_hand", lambda fleet, label, n, note: handed.append(("batch", label, n, note)))
        plan.preview_changed(FLEET, "wrnl", "land/switchboard-kit", "b1: Its preview of abc1234 is up")
        plan.preview_changed(FLEET, "wrnl", "batch/7", "a/demo: Its preview of abc1234 could not be brought up")
        assert handed == [("land", "wrnl", "switchboard-kit", "b1: Its preview of abc1234 is up"),
                          ("batch", "wrnl", 7, "a/demo: Its preview of abc1234 could not be brought up")]

    def test_a_held_row_ends_its_reading(self, monkeypatch):
        """rail-cards "A fix holds the landing": its preview is put away by the raise that follows."""
        acts = ReadingActs()
        row = self.row(monkeypatch, acts, more=dict(fixes={"fix/b1/gap": "One zone is missing."}))
        assert (row["box"], row["why"]) == (False, "held for a fix: One zone is missing. (fix/b1/gap)")
        assert acts.ended == [("wrnl", "land/b1")] and acts.sessions == []

    def test_a_bolt_that_is_no_row_ends_its_reading(self, monkeypatch):
        acts = ReadingActs()
        assert self.row(monkeypatch, acts, why="unit b has not merged: it is verify") == dict(
            bolt="b1", why="unit b has not merged: it is verify")
        assert acts.ended == [("wrnl", "land/b1")] and acts.sessions == []

    def test_off_its_host_a_row_is_refused_naming_it(self, monkeypatch):
        monkeypatch.setattr(plan, "land_held", lambda fleet, label, bolt: (None, BOLT, WHERE["swb-1"]))
        with pytest.raises(plan.Refusal, match="bolt b1's row is read on chuck-herdr-alpha, where the runner that took its work runs"):
            plan.land_row(FLEET, "wrnl", "b1", ReadingActs())


class TestLandingReading:
    """A row's read opens its reading itself, and tries once more when it refuses, as crew card session would
    (card-sessions "A landing's row tries its reading once more on the bolt's host"): the kit's main fetched on
    the team's host, the landing read afresh and its reading opened again with those facts."""
    AT = dict(WHERE["swb-1"], machine="mac-studio")
    LINK = "http://mac-studio.ts.swancloud.net:19432"
    SLOW = "crit gave land/b1's session no link within 10 seconds, so crew ended it"
    ENDED = "crit ended before land/b1's session was ready: stub: refused to start"

    def read(self, monkeypatch, acts, fresh=None, fetched=None):
        """land_row of b1: the first read proven at abc1234, the second as fresh gives it, (facts, why), or refused
        with fresh's words, proven at def5678 when None; the row, whether each read was a fresh one, and what was
        fetched."""
        reads, fetches = [], []
        first = dict(LANDING, host="mac-studio", base="abc0000")

        def facts(fleet, label, p, b, t, fixes_hold=True):
            reads.append(plan.READ.bypass > 0)
            if len(reads) > 1 and isinstance(fresh, str):
                raise plan.Refusal(fresh)
            return (first, None) if len(reads) == 1 else fresh or (dict(first, head="def5678"), None)

        def fetch(fleet, host, script, *args):
            fetches.append((args[0], script))
            if fetched:
                raise plan.Refusal(fetched)
            return ""
        monkeypatch.setattr(plan, "land_held", lambda fleet, label, bolt: (None, BOLT, self.AT))
        monkeypatch.setattr(plan, "land_facts", facts)
        monkeypatch.setattr(plan.gather, "has_origin", lambda main: True)
        monkeypatch.setattr(plan, "host_run", fetch)
        return plan.land_row(FLEET, "wrnl", "b1", acts), reads, fetches

    def test_a_reading_that_opens_at_once_is_started_once_and_nothing_is_fetched(self, monkeypatch):
        acts = ReadingActs()
        row, reads, fetches = self.read(monkeypatch, acts)
        assert (row["facts"]["link"], reads, fetches) == (self.LINK, [False], [])
        assert acts.sessions == [("wrnl", "land/b1")]

    def test_the_first_start_fails_and_the_second_opens(self, monkeypatch, capsys):
        """card-sessions "The first start fails and the second opens": the row carries the second try's link, built
        from the landing read afresh after the kit's main was fetched."""
        acts = ReadingActs(refusals=[self.SLOW])
        row, reads, fetches = self.read(monkeypatch, acts)
        assert (reads, fetches) == ([False, True], [("/kit/main", plan.ORIGIN_FETCH)])
        assert acts.sessions == [("wrnl", "land/b1"), ("wrnl", "land/b1")]
        assert (row["facts"]["link"], row["facts"]["head"]) == (self.LINK, "def5678") and "unread" not in row["facts"]
        assert capsys.readouterr().err == (f"card land/b1: its reading could not be opened: {self.SLOW}; crew "
                                           "fetches switchboard-kit's main and tries once more\n")

    def test_both_starts_fail(self, monkeypatch):
        """card-sessions "Both starts fail": the row says so with the second start's reason, and the card says crew
        tries it again when the rail is read, names crew card session and keeps why on its entry."""
        acts = ReadingActs(refusals=[self.SLOW, self.ENDED])
        row, _, fetches = self.read(monkeypatch, acts)
        assert fetches == [("/kit/main", plan.ORIGIN_FETCH)]
        assert row["facts"]["unread"] == self.ENDED and "link" not in row["facts"]
        b = built.landings_card(dict(kit="switchboard-kit", rows=[row["facts"]]))
        assert ("crew tries it again when the rail is read, and main-level ops starts it with crew card session land/b1; "
                "this card then carries its link.") in b["card"]["summary"]
        assert b["card"]["context"]["background"].startswith(f"The reading could not be opened: {self.ENDED}\n\n")
        assert plan.built_fields(b) == {"Unread": self.ENDED, "Heads": "b1@def5678"}

    def test_a_fetch_that_fails_is_said_and_the_reading_is_tried_again(self, monkeypatch, capsys):
        why = ("on mac-studio: git fetch with origin was still going after 30s, the most a try may take, and was "
               "stopped")
        acts = ReadingActs(refusals=[self.SLOW])
        row, _, fetches = self.read(monkeypatch, acts, fetched=why)
        assert fetches == [("/kit/main", plan.ORIGIN_FETCH)]
        assert len(acts.sessions) == 2 and row["facts"]["link"] == self.LINK
        assert f"card land/b1: {why}; the reading is tried again all the same" in capsys.readouterr().err

    def test_the_bolt_no_longer_reads_proven_at_the_second_try(self, monkeypatch):
        """card-sessions "The bolt no longer reads proven at the second try": it is no row, its reading ended."""
        acts = ReadingActs(refusals=[self.SLOW])
        row, reads, fetches = self.read(monkeypatch, acts, fresh=(None, "fix/b1/gap is in flight on it"))
        assert (row, reads) == (dict(bolt="b1", why="read afresh, it no longer reads proven"), [False, True])
        assert fetches == [("/kit/main", plan.ORIGIN_FETCH)]
        assert acts.sessions == [("wrnl", "land/b1")] and acts.calls == [] and acts.emitted == []

    def test_a_card_whose_readings_opened_records_no_reason_and_several_unread_name_their_bolts(self):
        """card-sessions "A card whose reading opened records no reason"."""
        row = dict(LANDING, link=self.LINK)
        assert "Unread" not in plan.built_fields(built.landings_card(dict(kit="k", rows=[row])))
        two = built.landings_card(dict(kit="k", rows=[dict(row, link=None, unread="x"), dict(row, bolt="b2", link=None, unread="y")]))
        assert plan.built_fields(two)["Unread"] == "b1: x; b2: y"

    def test_the_run_record_takes_why_on_a_cards_entry_and_leaves_an_empty_one_out(self, monkeypatch, tmp_path):
        import record
        monkeypatch.setattr(record, "ROOT", tmp_path / "crew")
        monkeypatch.setattr(record, "_session", None)
        monkeypatch.setattr(crew, "this_host", lambda: "mac-studio")
        record.emit("wrnl", "card.post", ["bolt/b1"], by="swb-1-conductor", Card="req_l2", Key="land/b1", Unread=self.ENDED)
        record.emit("wrnl", "card.post", ["bolt/b2"], by="swb-1-conductor", Card="req_l3", Key="land/b2", Unread=None)
        f, = (tmp_path / "crew" / "wrnl" / "runs" / "mac-studio").glob("*.rec")
        assert " Unread " in f.read_text().split("%allowed:")[1].splitlines()[0] + " "
        unread, opened = record.parse(f.read_text())
        assert unread["Unread"] == self.ENDED and "Unread" not in opened

    def test_a_fresh_read_that_is_refused_keeps_the_first_facts_with_the_first_reason(self, monkeypatch):
        """read.1: what the second read could not read is not guessed past."""
        acts = ReadingActs(refusals=[self.SLOW])
        row, _, fetches = self.read(monkeypatch, acts, fresh="bolt b1's kit could not be read: ssh: timed out")
        assert fetches == [("/kit/main", plan.ORIGIN_FETCH)]
        assert acts.sessions == [("wrnl", "land/b1")]
        assert (row["facts"]["head"], row["facts"]["unread"]) == ("abc1234", self.SLOW)


class TestSessionWords:
    def test_a_landings_session_runs_on_its_bolts_host_and_a_batch_cards_on_the_main_levels(self):
        """card-sessions "A landing's session on another host": refused naming the host the bolt's work runs on, the
        main level's being no matter."""
        assert plan.session_refusal("land/y", "wrnl", "mac-studio", "mac-studio", "box") == (
            "land/y's reading session runs on box, the host its bolt's work runs on, where the runner that took it keeps its kit: "
            "run crew card session land/y there")
        assert plan.session_refusal("land/crew", "wrnl", "mac-studio", "mac-studio", "box", ("crew",)).startswith(
            "land/crew is crew's landings card, wrnl-ops's, which has no reading of its own")
        assert plan.session_refusal("land/y", "wrnl", "mac-studio", "box", "box") is None
        assert plan.session_refusal("batch/1", "wrnl", "chuck-herdr-alpha", "mac-studio") == (
            "batch/1's reading session runs on chuck-herdr-alpha, where wrnl's main level writes the batch's summary: run crew card session batch/1 there")
        assert plan.session_refusal("batch/2-1", "wrnl", "chuck-herdr-alpha", "mac-studio") is None
        assert plan.session_refusal("verify/x/20261012-1200", "wrnl", "chuck-herdr-alpha", "mac-studio") is None

    def test_a_key_with_no_row_says_its_row_is_gone_or_which_host_did_not_answer(self):
        assert plan.no_row("wrnl", "verify/x/1", []) == "no row of wrnl's rail has the card key verify/x/1: its row is gone, so its card has nothing to read"
        assert plan.no_row("wrnl", "verify/x/1", ["box did not answer (ssh)"]) == (
            "no row of wrnl's rail has the card key verify/x/1, and whether one would can't be known: box did not answer (ssh)")

    def test_an_end_that_ends_nothing_says_why(self):
        """card-sessions, "A process that is not crew's"."""
        s = {"pid": 42, "port": 19432, "document": "/r/v.md", "folder": "/r"}
        assert plan.end_said("v", None) == "no session was recorded for v; its folder is removed"
        assert plan.end_said("v", s) == "no process crew recorded for v's reading still runs (crit pid 42): crew ended nothing, and v is forgotten"

    def test_a_readings_processes_are_those_crew_recorded_still_leading_their_sessions(self):
        """card-sessions, "A review never outlives its card" and "A process that is not crew's": crew ends a reading by
        the pids it recorded, the command and crit's review, each while it still leads the session it was started as;
        a pid gone, or now another process's, is left alone; a reading serves while both are crew's."""
        s = {"pid": 42, "command": 43}
        assert plan.reading_processes(s, {42: 42, 43: 43}.get) == [43, 42] and plan.serving(s, {42: 42, 43: 43}.get)
        assert plan.reading_processes(s, {42: 42}.get) == [42] and not plan.serving(s, {42: 42}.get)
        assert plan.reading_processes(s, {42: 7, 43: 7}.get) == [] and not plan.serving(s, {42: 7, 43: 7}.get)
        assert plan.reading_processes({"pid": 42, "command": None}, {42: 42}.get) == [42]

    def test_a_session_gone_undecided_ends_its_wait(self):
        assert plan.waited("v", None, True, gone=True) == "v: the session ended with no decision"

    def test_a_landings_reading_is_notes_on_its_card_and_its_approval_lands_nothing(self):
        """card-sessions "Annotated in a landing's session" and "Approved in a landing's session"."""
        notes = "# Annotations\n\n1. 03-y-diff.txt: this drops the retry\n"
        assert plan.land_waited("land/y", ("annotated", notes, 1), True) == (
            "land/y: notes from its reading, as notes on the landing card:\n# Annotations\n\n1. 03-y-diff.txt: this drops the retry")
        assert plan.land_waited("land/y", ("approved", None, 0), True) == (
            "land/y: approved in its reading, which lands nothing: the card's approval is the word to land")
        assert plan.land_waited("land/y", ("approved", "Looks right.", 0), True).endswith("the word to land\nLooks right.")
        assert plan.land_waited("land/y", ("dismissed", None, None), True) == "land/y: ended in crit unfinished, with no decision"
        assert plan.land_waited("land/y", None, True) is None
        assert plan.land_waited("land/y", None, True, gone=True) == "land/y: the session ended with no decision"
        assert plan.land_waited("land/y", None, False) == (
            "land/y: crew ended its reading, as its row was held or left its kit's landings card, or crew card end was run")

    def test_a_decided_landing_reading_is_set_aside_and_forgotten_and_an_undecided_one_kept(self, tmp_path, monkeypatch):
        """A reading crew card read printed is set aside: crit's review, which it still serves after comments, ended by the
        pids crew recorded, what its command said kept beside its start, crit's data for it gone and its record
        forgotten."""
        s = {"pid": 42, "command": None, "port": 19432, "document": "/c/00-y.md", "url": "http://mac-studio.ts.swancloud.net:19432",
             "started": "2026-10-19T10:00:00Z"}
        (tmp_path / "session.json").write_text(json.dumps(s))
        (tmp_path / "err").write_text("crit daemon shut down before review was finished.\n")
        ran = []
        monkeypatch.setattr(plan, "end_reading", lambda s: ran.append(s["pid"]) or [s["pid"]])
        plan.reading_decided(tmp_path, ("dismissed", None, None))
        assert sorted(p.name for p in tmp_path.iterdir()) == ["err", "session.json"] and ran == []
        (tmp_path / "err").write_text("approved: false\n")
        (tmp_path / "reviews").mkdir()
        plan.reading_decided(tmp_path, ("annotated", "x", 1))
        assert sorted(p.name for p in tmp_path.iterdir()) == [".lock", "err.20261019T100000Z"]
        assert ran == [42]
        assert plan.card_recorded(tmp_path) is None and plan.card_result(tmp_path) is None
        plan.reading_decided(tmp_path / "gone", ("approved", None, 0))

    def test_a_batch_whose_change_can_not_be_read_names_the_unit_and_the_host(self):
        t = {"name": "atl-1", "machine": "mac-studio", "kit": {"main": "/a/main"}}
        assert plan.unread_change(t, "z1", "abc1234", 255, "ssh: connect to host mac-studio port 22: Operation timed out\n") == (
            "crew can't read z1's change: mac-studio, atl-1's host, did not answer (ssh: connect to host mac-studio port 22: Operation timed out)")
        assert plan.unread_change(t, "z1", "abc1234", 1, "abc1234 is not a commit of /a/main\n") == (
            "crew can't read z1's change at abc1234 in /a/main on mac-studio: abc1234 is not a commit of /a/main")
        assert plan.unread_change(t, "z1", "abc1234", 0, "") is None


def test_a_proposal_opens_by_its_number_and_prints_no_json_beside_it():
    assert plan.open_refusal(None, True, False) == "--open needs a proposal's number: crew plan proposed <n> --open"
    assert plan.open_refusal(1, True, True) == "--open shows the proposal in crit and --json prints it: use one"
    assert plan.open_refusal(1, True, False) is None


def test_a_proposal_opens_in_crit_as_crew_plan_proposed_prints_it(tmp_path, monkeypatch):
    """plan-proposals, "Opened from the rail's shell" and "No crit on the host": the page written as printed, opened by
    crit <file>; refused naming crit and the file where crit is not on the host's path, the page written all the same."""
    import shutil
    f = tmp_path / "proposals" / "wrnl-3.md"
    monkeypatch.setattr(shutil, "which", lambda name: f"/bin/{name}")
    assert plan.proposal_opened(f, "# Proposal 3\n") == ["crit", str(f)] and f.read_text() == "# Proposal 3\n"
    monkeypatch.setattr(shutil, "which", lambda name: None)
    with pytest.raises(plan.Refusal, match=f"^crit is not on this host's path, so the proposal can't open in it; it is "
                                           f"written to {re.escape(str(f))}$"):
        plan.proposal_opened(f, "# Proposal 3, again\n")
    assert f.read_text() == "# Proposal 3, again\n"


# ------------------------------------------------------------------- the six cards crew builds (record 0031 §5)
# cards.py's builders, each a function of its event's facts (code.7, briefs.13): what post_request takes, in the forms
# the card trials settled with the user. The lib's cards is `built` here, since `cards` is the hook.
import cards as built  # noqa: E402

NOTES = """## swancloud-srv-v0.3.0 (2026-10-15)
### Fixes
- deployer: crew reaches the boxes with the peer key (e5b8322)
- cache: deploy a NixOS pusher's token to its machine (4749797)"""
SIX = ["the-deployer-records-each-step", "a-failed-step-holds-its-environment", "the-doctor-names-the-failed-step",
       "a-retry-is-offered-not-run", "the-doctor-shows-the-hosts-sign-in", "a-deploy-ends-with-its-outcome"]


def landing(**more):
    return built.landing_card(dict(bolt="a-deploy-holds-at-a-failure", kit="crew", units=SIX, chores=[],
                                   batches={u: 6 if i < 4 else 7 for i, u in enumerate(SIX)}, head="4581216abcdef",
                                   at="14:02", moved=1, pr={"number": 23, "url": "https://github.com/agentplot/crew/pull/23"},
                                   offers=["srv"], **more))


def deploy(**more):
    return built.deploy_card(dict(dict(
        env="srv", head="c882cff0123", base="6aed25c4567",
        landings=[{"pr": 16, "subject": "The deployer holds at a failure"}, {"pr": 17, "subject": "The doctor names the step"},
                  {"pr": 18, "subject": "A retry is offered"}],
        notes=NOTES, release="swancloud-srv-v0.3.0",
        steps=[{"n": 1, "text": "rotate the kanidm admin password", "doer": "user", "held": False},
               {"n": 2, "text": "restart crew's teams on mac-studio", "doer": "swancloud-ops", "held": True}],
        before=[], after=[{"env": "box", "policy": "auto"}, {"env": "mac-studio", "policy": "manual"}]), **more))


BATCH_UNITS = [{"unit": f"u{i}", "bolt": "tenant-zones" if i < 4 else "apex-zones", "subject": s, "paragraph": f"What u{i} does, in the reviewer's words. It does it well."}
               for i, s in enumerate(["the deployer holds at a failure", "questions reach you", "the deployer holds at a failure",
                                      "cards reach you", "the doctor names the step", "the rail shows its cards"], 1)]


def words_asked(card):
    """Whether a card asks a question in words: a text field, or a question of kind text."""
    return "text" in card or any(q.get("kind") == "text" for q in card.get("questions") or [])


class TestLanding:
    def test_landing_is_approved_only_by_holding_the_button_never_marked_high_stakes(self):
        c = landing()["card"]
        assert (c["kind"], c["intent"], c["recommendedIds"]) == ("approve", "approve", ["approve"])
        assert c["approve"] == {"action": "Land a-deploy-holds-at-a-failure on crew's main", "risk": "high", "reversible": False,
                                "because": "irreversible"}
        assert "highStakes" not in c and c["blocking"] is False

    def test_six_units_on_a_landing_card_are_a_list_on_its_face_and_the_background_names_none(self):
        b = landing()
        c = b["card"]
        assert b["key"] == "land/a-deploy-holds-at-a-failure" and c["title"] == "Land the bolt a-deploy-holds-at-a-failure on crew's main"
        lands = c["artifacts"][0]
        assert (lands["kind"], lands["lang"], lands["title"]) == ("code", "text", "What lands: 6 units, no chores")
        assert lands["lines"] == SIX and max(len(l) for l in lands["lines"]) <= 40
        assert not [u for u in SIX if u in c["context"]["background"] or u in c["summary"]]

    def test_its_summary_gives_the_counts_the_batches_sluices_verdict_and_how_far_main_moved_and_its_rationale_what_follows(self):
        c = landing()["card"]
        assert c["summary"] == ("6 units land, every one merged and every unit read in a batch (6 and 7). sluice is green at "
                                "4581216 since 14:02, its pull request #23 linked below. main has moved 1 landing since the bolt was cut.")
        assert c["rationale"] == ("After you approve: crew asks the runner to land it, Flume submits it through the merge queue, and every host takes it once it lands; srv's deploy "
                                  "will be offered on a card.")
        assert c["context"]["background"].startswith("Read in its batches:\nbatch 6: 4 units\nbatch 7: 2 units\n\nA note naming a defect")

    def test_sluices_pull_request_is_linked_and_a_kit_whose_sluice_opens_none_has_no_link(self):
        c = landing()["card"]
        assert c["artifacts"][1] == {"kind": "url", "title": "Pull request #23 on GitHub, opened by sluice",
                                     "ref": "https://github.com/agentplot/crew/pull/23"}
        assert c["context"]["links"] == [{"label": "Pull request #23 on GitHub, opened by sluice", "url": "https://github.com/agentplot/crew/pull/23"}]
        bare = built.landing_card(dict(bolt="b1", kit="switchboard-kit", units=["v1"], chores=["tidy-the-logs"], batches={"v1": 3},
                                       head="abc1234", at=None, moved=0, pr=None))["card"]
        assert [a["kind"] for a in bare["artifacts"]] == ["code"] and bare["context"]["links"] == []
        assert bare["artifacts"][0]["lines"] == ["v1", "tidy-the-logs (chore)"]
        assert bare["summary"] == ("1 unit and 1 chore land, every one merged and every unit read in a batch (3). sluice is green "
                                   "at abc1234. main has not moved since the bolt was cut.")

    def test_a_card_built_without_a_reading_carries_the_units_and_the_pull_request_and_no_session(self):
        c = landing()["card"]
        assert [(a["kind"], a.get("lang")) for a in c["artifacts"]] == [("code", "text"), ("url", None)]
        assert "plannotator" not in json.dumps(c) and "session" not in c

    READ = "http://mac-studio.ts.swancloud.net:19433"

    def test_a_card_built_with_its_reading_opens_its_details_with_it_and_leads_its_links_with_it(self):
        """rail-cards "A landing card links its reading": the link first in its details and among its links, before
        sluice's pull request, saying the reading lands nothing; the face, the summary and the approval as without."""
        bare, c = landing()["card"], landing(link=self.READ)["card"]
        assert c["context"]["background"] == (f"Read the bolt in one crit reading: {self.READ}\n\nIt lands nothing: approving this "
                                              "card is the word to land.\n\n" + bare["context"]["background"])
        assert c["context"]["links"] == [{"label": "Read bolt a-deploy-holds-at-a-failure", "url": self.READ},
                                         {"label": "Pull request #23 on GitHub, opened by sluice", "url": "https://github.com/agentplot/crew/pull/23"}]
        assert c["artifacts"][0] == bare["artifacts"][0]
        assert c["artifacts"][1:] == [{"kind": "url", "title": "Read bolt a-deploy-holds-at-a-failure", "ref": self.READ},
                                      bare["artifacts"][1]]
        assert {k: c[k] for k in ("title", "summary", "approve", "rationale", "kind")} == {
            k: bare[k] for k in ("title", "summary", "approve", "rationale", "kind")}

    def test_a_card_with_its_reading_and_no_pull_request_links_the_reading_alone(self):
        c = built.landing_card(dict(bolt="b1", kit="switchboard-kit", units=["v1"], chores=[], batches={"v1": 3}, head="abc1234",
                                    at=None, moved=0, pr=None, link=self.READ))["card"]
        assert c["context"]["links"] == [{"label": "Read bolt b1", "url": self.READ}]
        assert [a["kind"] for a in c["artifacts"]] == ["code", "url"]

    WEB, API = "http://web-4581216--bolt-y--crew.localhost:4321", "http://api-4581216--bolt-y--crew.localhost:4322"
    PREVIEW = dict(head="4581216abcdef", name="preview/0123456789ab", state="starting", addresses={"web": WEB, "api": API})
    PR = {"kind": "url", "title": "Pull request #23 on GitHub, opened by sluice", "ref": "https://github.com/agentplot/crew/pull/23"}

    def same_but_details(self, c, bare):
        assert {k: c[k] for k in ("title", "summary", "approve", "rationale", "kind")} == {
            k: bare[k] for k in ("title", "summary", "approve", "rationale", "kind")}

    def test_a_preview_coming_up_is_listed_after_the_reading_and_lands_nothing(self):
        """rail-cards "A kit that declares a preview": each address under the name the kit gives it, after the
        reading's link and its sentence, in the links and on the face after the reading's and before the pull
        request, saying the preview is coming up and lands nothing; the rest of the card as without."""
        bare, c = landing(link=self.READ)["card"], landing(link=self.READ, preview=self.PREVIEW)["card"]
        reading = (f"Read the bolt in one crit reading: {self.READ}\n\nIt lands nothing: approving this card is the word to land.\n\n")
        assert c["context"]["background"] == (
            reading + "Try it running: a preview of 4581216 sluice brings up, at these addresses once it is up. It lands "
            "nothing; approving this card is the word to land. Write on this card that you are done with it to put it "
            f"away.\nweb: {self.WEB}\napi: {self.API}\n\n"
            + bare["context"]["background"].removeprefix(reading))
        assert c["context"]["links"] == [{"label": "Read bolt a-deploy-holds-at-a-failure", "url": self.READ},
                                         {"label": "Preview: web", "url": self.WEB}, {"label": "Preview: api", "url": self.API},
                                         {"label": self.PR["title"], "url": self.PR["ref"]}]
        assert c["artifacts"] == [bare["artifacts"][0], bare["artifacts"][1], {"kind": "url", "title": "Preview: web", "ref": self.WEB},
                                  {"kind": "url", "title": "Preview: api", "ref": self.API}, self.PR]
        self.same_but_details(c, bare)

    def test_a_preview_up_is_listed_as_up(self):
        c = landing(link=self.READ, preview=dict(self.PREVIEW, state="up"))["card"]
        assert ("Try it running: a preview of 4581216, up at these addresses. It lands nothing; approving this card is the "
                "word to land. Write on this card that you are done with it to put it away.\n"
                f"web: {self.WEB}\napi: {self.API}\n\n") in c["context"]["background"]
        assert [a["title"] for a in c["artifacts"][2:4]] == ["Preview: web", "Preview: api"]

    def test_a_preview_that_failed_says_it_did_not_come_up_with_no_output_and_lists_no_address(self):
        """rail-cards "The stack fails to come up": the runner carries no output of sluice's command."""
        bare = landing(link=self.READ)["card"]
        c = landing(link=self.READ, preview={"head": "4581216abcdef", "host": "deneb", "state": "failed"})["card"]
        said = c["context"]["background"].split("\n\n")[2]
        assert said == ("A preview of 4581216 was asked for and is not there: it did not come up, as sluice on deneb lists it. "
                        "Nothing waits on it.")
        assert "Preview:" not in json.dumps(c) and c["artifacts"] == bare["artifacts"]
        self.same_but_details(c, bare)

    def test_a_preview_crew_cant_read_says_why_and_the_card_is_raised_all_the_same(self):
        why = "deneb's runner can't be read: madswan/runner/deneb at 5e1f0c2: previews.rec holds request 12 twice"
        bare = landing()["card"]
        for p in ({"head": "4581216abcdef", "why": why}, {"head": "4581216abcdef", "host": "deneb", "state": "unread", "why": why}):
            c = landing(preview=p)["card"]
            assert c["context"]["background"] == (f"A preview of 4581216 was asked for and is not there: {why}. Nothing waits on it.\n\n"
                                                  + bare["context"]["background"])
            assert c["artifacts"] == bare["artifacts"] and c["context"]["links"] == bare["context"]["links"]
            self.same_but_details(c, bare)

    def test_a_preview_asked_says_whose_runner_brings_it_up_and_that_it_is_not_there_yet(self):
        """rail-cards "Not answered yet"."""
        bare = landing(link=self.READ)["card"]
        c = landing(link=self.READ, preview={"head": "4581216abcdef", "host": "deneb", "state": "asked"})["card"]
        assert c["context"]["background"].split("\n\n")[2] == (
            "A preview of 4581216 is asked of the runner on deneb, which brings it up at its next pass; it is not there yet. "
            "Nothing waits on it.")
        assert c["artifacts"] == bare["artifacts"]
        self.same_but_details(c, bare)

    def test_a_preview_held_says_it_waits_for_room_on_its_host(self):
        """rail-cards "The host is busy when the card is raised"."""
        c = landing(preview={"head": "4581216abcdef", "host": "deneb", "state": "held"})["card"]
        assert c["context"]["background"].startswith(
            "A preview of 4581216 waits for room on deneb; its runner asks for it again at its next pass. Nothing waits on it.\n\n")

    def test_a_preview_refused_says_so_in_the_runners_or_sluices_words(self):
        """rail-cards "The runner refuses the preview", "A kit that declares no preview"."""
        words = "its Act preview, which crew's implementation does not read"
        c = landing(preview={"head": "4581216abcdef", "host": "deneb", "state": "refused", "words": words})["card"]
        assert c["context"]["background"].startswith(
            f"A preview of 4581216 was asked for and is not there: it could not be brought up on deneb: {words}. Nothing waits on it.\n\n")
        assert "Preview:" not in json.dumps(c)

    def test_a_preview_sluice_no_longer_lists_says_so(self):
        """rail-cards "A preview sluice no longer lists"."""
        c = landing(preview={"head": "4581216abcdef", "host": "deneb", "state": "unlisted"})["card"]
        assert c["context"]["background"].startswith(
            "A preview of 4581216 was asked for and is not there: sluice on deneb no longer lists it. Nothing waits on it.\n\n")

    def test_a_preview_of_nine_addresses_keeps_the_cards_face_at_eight_artifacts(self):
        many = {f"site{i}": f"http://site{i}-4581216.localhost:{4320 + i}" for i in range(9)}
        c = landing(link=self.READ, preview=dict(self.PREVIEW, addresses=many))["card"]
        assert len(c["artifacts"]) == 8
        assert [a["title"] for a in c["artifacts"]] == (["What lands: 6 units, no chores", "Read bolt a-deploy-holds-at-a-failure"]
                                                        + [f"Preview: site{i}" for i in range(5)] + [self.PR["title"]])
        assert [l["label"] for l in c["context"]["links"]][1:10] == [f"Preview: site{i}" for i in range(9)]
        assert all(f"site{i}: {u}" in c["context"]["background"] for i, u in enumerate(many.values()))

    def test_a_card_built_with_no_preview_is_as_before(self):
        c = landing(link=self.READ, preview=None)["card"]
        assert c == landing(link=self.READ)["card"] and "preview" not in json.dumps(c).lower()

    def test_a_row_whose_kit_declares_a_preview_names_what_brings_it_up_and_lists_no_address(self):
        """rail-cards "A kit that declares a preview" (record 0043): the bolt branch and head, to bring it up by
        writing on the card, not held while the card waits."""
        bare = landing(link=self.READ)["card"]
        c = landing(link=self.READ, preview={"branch": "bolt/a-deploy-holds-at-a-failure", "head": "4581216abcdef", "state": "ask"})["card"]
        assert c["context"]["background"].split("\n\n")[2] == (
            "Try it running from bolt/a-deploy-holds-at-a-failure at 4581216: write on this card to bring it up, and that "
            "you are done to put it away. It is not held while the card waits.")
        assert c["artifacts"] == bare["artifacts"] and c["context"]["links"] == bare["context"]["links"]
        self.same_but_details(c, bare)

    def test_a_moved_head_says_the_old_ones_preview_was_released(self):
        """rail-cards "The head moves with a preview up"; and one put away at this head, "The user is done"."""
        c = landing(preview={"branch": "bolt/y", "head": "4581216abcdef", "state": "ask", "released": "abc1234000"})["card"]
        assert ("Try it running from bolt/y at 4581216: write on this card to bring it up, and that you are done to put it "
                "away. It is not held while the card waits. Its preview of abc1234 was released as the head moved.") in c["context"]["background"]
        c = landing(preview={"branch": "bolt/y", "head": "4581216abcdef", "state": "ask", "released": "4581216abcdef"})["card"]
        assert "It is not held while the card waits. Its preview of 4581216 was put away.\n\n" in c["context"]["background"]


def landings_row(bolt, head="abc1234def", **more):
    return dict(dict(bolt=bolt, kit="crew", units=["a", "b"], chores=["c"], batches={"a": 7, "b": 7}, head=head, at="10:02",
                     moved=2, pr={"number": 23, "url": "https://github.com/afterthought/crew/pull/23"}, forecast=[], link=f"http://deneb.ts.swancloud.net:19432/{bolt}",
                     preview=None), **more)


def landings(n, **more):
    return built.landings_card(dict(dict(kit="crew", rows=[landings_row(f"b{i}") for i in range(1, n + 1)]), **more))


class TestLandings:
    """A kit's landings card (rail-cards "Each kit has one landings card in main-level ops's name, its rows in plan order", "A row that
    can land is a box, ticked as crew proposes", "A landings card of one row is approved only by holding the button"): land/<kit>, its
    rows in the plan's order, its form by how many can land."""

    def test_one_row_is_todays_approve_of_risk_high_titled_as_today_with_no_high_stakes(self):
        b = landings(1)
        c = b["card"]
        assert b["key"] == "land/crew" and b["heads"] == ["b1@abc1234"] and b["linked"]
        assert c["title"] == "Land the bolt b1 on crew's main"
        assert (c["kind"], c["approve"]["risk"], c["approve"]["reversible"]) == ("approve", "high", False)
        assert "highStakes" not in c
        assert "No conflict is forecast." in c["summary"]

    def test_three_rows_are_one_ticked_list_carrying_high_stakes_in_order(self):
        c = landings(3)["card"]
        assert (c["kind"], c["highStakes"], c["multi"], "approve" in c) == ("multi", True, {"min": 0, "max": 3}, False)
        assert [o["label"] for o in c["options"]] == ["1. b1", "2. b2", "3. b3"]
        assert c["recommendedIds"] == ["land:b1", "land:b2", "land:b3"]
        assert c["title"] == "Land on crew's main: 3 bolts in order"
        assert "One send lands the ticked ones in that order" in c["summary"]
        o = c["options"][0]
        assert o["detail"] == "2 units and 1 chore; read in batch 7; green at abc1234 since 10:02"
        assert o["consequence"] == "No conflict is forecast."
        assert all(len(x["label"]) <= built.LABEL and len(x["detail"]) <= built.DETAIL and len(x["consequence"]) <= built.DETAIL
                   for x in c["options"])

    def test_a_rows_forecast_is_its_consequence_and_on_its_paragraph(self):
        rows = [landings_row("y"), landings_row("z", forecast=[("main", ["README.md"]), ("y", ["plugin/lib/plan.py"])])]
        c = built.landings_card(dict(kit="crew", rows=rows))["card"]
        said = "It is forecast to conflict with main on README.md; and with y on plugin/lib/plan.py."
        assert c["options"][1]["consequence"] == said
        assert said in "\n".join(c["artifacts"][0]["lines"])

    def test_a_left_row_that_would_take_main_first_says_so_first_on_its_consequence_and_paragraph(self):
        """rail-cards "Left, and main conflicts with it": the row keeps its box and says it would take main first."""
        would = ("It would take main first if you tick it: forecast to conflict with main on README.md at e4f5a6b. Ticked, "
                 "it takes main in first, then is asked again.")
        rows = [landings_row("y"), landings_row("z", forecast=[("main", ["README.md"])], would_main=("e4f5a6b", ["README.md"]))]
        b = built.landings_card(dict(kit="crew", rows=rows, left=["z"]))
        c = b["card"]
        assert c["recommendedIds"] == ["land:y"] and c["options"][1]["consequence"] == would
        assert would in "\n".join(c["artifacts"][0]["lines"])
        one = built.landings_card(dict(kit="crew", rows=rows[1:], left=["z"]))["card"]
        assert would in one["summary"] and "It is forecast to conflict" not in one["summary"]

    def test_a_left_rows_forecast_against_main_not_made_is_not_said_beside_the_conflict_the_record_holds(self):
        assert built.forecast_said([("main", None)], "git could not tell", ("2222222", ["a.md", "b.md"])) == (
            "It would take main first if you tick it: forecast to conflict with main on a.md and b.md at 2222222. Ticked, "
            "it takes main in first, then is asked again.")

    def test_a_forecast_not_made_is_said_with_why(self):
        assert built.forecast_said([("main", None)], "bolt/y is on no branch crew can read") == (
            "Its forecast against main could not be made: bolt/y is on no branch crew can read.")

    def test_eight_rows_are_one_list_of_five_boxes_the_rest_waiting_on_its_face(self):
        """rail-cards "A landings card holds five boxes and the rest of its rows wait on its face"."""
        c = landings(8)["card"]
        assert c["kind"] == "multi" and "questions" not in c and "about" not in c
        assert [o["id"] for o in c["options"]] == [f"land:b{i}" for i in range(1, 6)]
        assert [o["label"] for o in c["options"]] == [f"{i}. b{i}" for i in range(1, 6)]
        assert c["multi"] == {"min": 0, "max": 5} and c["recommendedIds"] == [f"land:b{i}" for i in range(1, 6)]
        face = "\n".join(c["artifacts"][0]["lines"])
        places = [face.index(f"**{i}. b{i}**") for i in range(1, 9)]
        assert places == sorted(places)
        assert all(f"**{i}. b{i}**{built.WAITS}\n" in face for i in (6, 7, 8))
        assert not any(f"**{i}. b{i}**{built.WAITS}" in face for i in range(1, 6))
        assert built.WAITS == " · *waits for a box*"

    @pytest.mark.parametrize("n", [6, 8, 21])
    def test_more_than_five_rows_carry_high_stakes_and_what_follows_on_the_card_and_ask_no_questions(self, n):
        """Pending You refuses a card of questions carrying highStakes, on the card ("With questions, each question
        carries its own highStakes; leave the card's highStakes out.", a client's machine, 2026-11-10) or on its
        questions (boomdrive's on deneb from 2026-11-11T23:09Z), and has taken one list carrying it on the card."""
        then = ("After you send: crew asks the runner to land them in this order, Flume submits each through the merge queue, "
                "each closed as it lands, and every host takes them.")
        c = landings(n)["card"]
        assert (c["highStakes"], c["rationale"], "questions" in c, len(c["options"])) == (True, then, False, built.BOXES)
        assert len(c["summary"]) <= built.SUMMARY
        assert f"{n - built.BOXES} more wait below with no box yet; the card that follows your send asks for them." in c["summary"]

    def test_rows_with_no_box_are_marked_next_in_the_cards_heads(self):
        b = landings(8, left=["b1"])
        assert [o["id"] for o in b["card"]["options"]] == [f"land:b{i}" for i in range(2, 7)]
        assert b["heads"] == (["b1@abc1234:left:next"] + [f"b{i}@abc1234" for i in range(2, 7)]
                              + ["b7@abc1234:next", "b8@abc1234:next"])
        assert "3 more wait below" in b["card"]["summary"]
        face = "\n".join(b["card"]["artifacts"][0]["lines"])
        assert "**1. b1** · *left by you: lands only on your send, at abc1234* · *waits for a box*" in face
        taking = built.landings_card(dict(kit="crew", rows=[landings_row("b1", taking=self.TAKING)]
                                          + [landings_row(f"b{i}") for i in range(2, 8)]))
        assert taking["heads"][0] == "b1@abc1234:main:next"
        assert "**1. b1** · *takes main first* · *waits for a box*" in "\n".join(taking["card"]["artifacts"][0]["lines"])

    def test_a_held_row_is_on_the_face_with_why_and_no_box(self):
        c = landings(2, held=[{"bolt": "w", "why": "held for a fix: The zone list misses one zone. (fix/w/gap)"}])["card"]
        assert [o["id"] for o in c["options"]] == ["land:b1", "land:b2"]
        face = "\n".join(c["artifacts"][0]["lines"])
        assert "**Held, with no box**" in face and "- **w**: held for a fix: The zone list misses one zone. (fix/w/gap)" in face
        one = landings(1, held=[{"bolt": "w", "why": "held"}])["card"]
        assert [a["title"] for a in one["artifacts"]][1] == "Held on crew's main, with no box"

    STOP = ("abc1234def", "sluice itself failed (could not release try/1a2b3c4, whose worktree no longer exists)")
    STOPPED = ("Its last landing at abc1234 was stopped, nothing of the bolt's: sluice itself failed (could not release "
               "try/1a2b3c4, whose worktree no longer exists). Your send of it is spent: ticked again, it lands on this send.")

    def test_one_row_stopped_says_so_on_its_face_and_keeps_its_approval(self):
        """rail-cards "A landing the runner or Flume stopped keeps its box": the one row's card is today's approve, its
        summary saying what stopped its last landing at its head and that the send of it is spent."""
        b = built.landings_card(dict(kit="crew", rows=[landings_row("b1", stopped=self.STOP)], ops="wrnl-ops"))
        c = b["card"]
        assert c["kind"] == "approve" and self.STOPPED in c["summary"] and b["heads"] == ["b1@abc1234"]
        assert landings(1)["card"]["summary"] == built.landings_card(dict(kit="crew", rows=[landings_row("b1")], ops="wrnl-ops"))["card"]["summary"]
        assert "stopped" not in landings(1)["card"]["summary"]

    def test_a_stopped_row_of_three_says_so_on_its_paragraph_and_in_its_boxs_detail(self):
        rows = [landings_row("b1"), landings_row("b2", stopped=self.STOP), landings_row("b3")]
        c = built.landings_card(dict(kit="crew", rows=rows, ops="wrnl-ops"))["card"]
        assert c["recommendedIds"] == ["land:b1", "land:b2", "land:b3"]
        face = "\n".join(c["artifacts"][0]["lines"])
        assert face.count(self.STOPPED) == 1 and face.index(self.STOPPED) > face.index("**2. b2**")
        assert c["options"][1]["detail"].startswith("Its last landing at abc1234 was stopped, nothing of the bolt's: sluice itself failed")
        assert len(c["options"][1]["detail"]) <= built.DETAIL
        assert c["options"][0]["detail"] == "2 units and 1 chore; read in batch 7; green at abc1234 since 10:02"
        assert f"2. b2: {self.STOPPED} 2 units and 1 chore" in c["context"]["background"]

    def test_a_bolt_cleared_on_the_last_send_is_unticked_and_said_so(self):
        """rail-cards "A bolt the user left stays left whatever moves its head": its row says it lands only on the
        user's send, at the head the card shows."""
        c = landings(3, left=["b2"])["card"]
        assert c["recommendedIds"] == ["land:b1", "land:b3"]
        assert c["options"][1]["detail"].startswith("Left by you: it lands only on your send, at abc1234. ")
        assert "b2 was left by you, and is unticked: it lands only on your send, at the head shown." in c["summary"]
        assert landings(3, left=["b2"])["heads"] == ["b1@abc1234", "b2@abc1234:left", "b3@abc1234"]

    TAKING = "takes main first: forecast to conflict with main on README.md at e4f5a6b, until a fix taking main in moves its head"

    def test_a_row_taking_main_first_is_an_unticked_box_saying_why_and_what_a_tick_does(self):
        """rail-cards "A row taking main first stays on the card": its box unticked, its detail why, its consequence
        that a tick stands through its take-main, marked :main in the heads the run record keeps."""
        b = built.landings_card(dict(kit="crew", rows=[landings_row("y"), landings_row("z", taking=self.TAKING)]))
        c = b["card"]
        assert (c["kind"], c["highStakes"], c["recommendedIds"]) == ("multi", True, ["land:y"])
        assert [o["id"] for o in c["options"]] == ["land:y", "land:z"]
        assert c["options"][1]["detail"].startswith("Takes main first: forecast to conflict with main on README.md at e4f5a6b")
        assert c["options"][1]["consequence"] == built.TAKING_TICKED == (
            "Ticked, it lands once a fix on it has taken main in and it reads proven at its new head, your send standing through it.")
        assert b["heads"] == ["y@abc1234", "z@abc1234:main"]
        assert "z takes main first, and is unticked." in c["summary"]
        face = "\n".join(c["artifacts"][0]["lines"])
        assert "**2. z** · *takes main first*" in face
        assert f"It {self.TAKING}. Ticked, it lands once" in face and "No conflict is forecast." not in face.split("**2. z**")[1]
        assert "Held, with no box" not in face

    def test_the_face_names_each_rows_reading_preview_and_pull_request(self):
        preview = {"head": "abc1234def", "name": "preview/1", "addresses": {"web": "http://web-abc1234"}, "state": "up"}
        rows = [landings_row("y", preview=preview), landings_row("z", link=None, unread="plannotator is not on the path")]
        b = built.landings_card(dict(kit="crew", rows=rows))
        face = "\n".join(b["card"]["artifacts"][0]["lines"])
        assert "[Read y](http://deneb.ts.swancloud.net:19432/y)" in face and "[Preview web](http://web-abc1234)" in face
        assert "[Pull request #23](https://github.com/afterthought/crew/pull/23)" in face
        assert ("Its reading could not be opened: plannotator is not on the path; crew tries it again when the rail is read, and "
                "main-level ops starts it with crew card session land/z") in face
        assert "- a\n- b\n- c (chore)" in face
        assert [l["label"] for l in b["card"]["context"]["links"]][:2] == ["Read y", "Preview y: web"]

    def test_each_rows_paragraph_names_what_brings_its_preview_up_or_what_the_runner_reports_of_it(self):
        """rail-cards "A landing row carries what brings its bolt's preview up": on a list of rows, each row's own."""
        rows = [landings_row("y", preview={"branch": "bolt/y", "head": "abc1234def", "state": "ask"}),
                landings_row("z", preview={"head": "abc1234def", "host": "deneb", "state": "asked"})]
        b = built.landings_card(dict(kit="crew", rows=rows))
        face = "\n".join(b["card"]["artifacts"][0]["lines"])
        assert ("Try it running from bolt/y at abc1234: write on this card to bring it up, and that you are done to put it "
                "away. It is not held while the card waits.") in face.split("**2. z**")[0]
        assert "A preview of abc1234 is asked of the runner on deneb" in face.split("**2. z**")[1]
        assert not any(l["label"].startswith("Preview") for l in b["card"]["context"]["links"])

    def test_a_card_holds_at_most_pending_yous_artifacts(self):
        c = landings(5)["card"]
        assert len(c["artifacts"]) == built.ARTIFACTS
        assert [a["title"] for a in c["artifacts"]][1:6] == ["Read b1", "Read b2", "Read b3", "Read b4", "Read b5"]

    def test_the_form_by_how_many_rows_can_land(self):
        assert [built.landings_form(n) for n in (1, 2, 5, 6, 20)] == ["approve", "multi", "multi", "multi", "multi"]

    def test_a_card_with_no_row_that_can_land_is_refused(self):
        with pytest.raises(crew.Refusal):
            built.landings_card(dict(kit="crew", rows=[]))

    TOLD = [dict(bolt="y", commit="9f1c2ab" + "0" * 33, at="2026-11-13T03:12:40Z"),
            dict(bolt="w", commit="4d5e6f7" + "0" * 33, at="2026-11-13T04:40:02Z")]

    def test_a_landings_notice_tells_what_landed_on_proof_and_asks_nothing(self):
        """rail-cards "A notice" and "Only bolts landed on proof" (Decision 4 of a-proven-bolt-lands-on-proof): with no row
        to ask about and bolts landed on proof to tell, the card is a one-tap notice in ops's name, kind fyi, intent
        tell, urgency whenever, naming each with the commit main holds after it and when, asking nothing; its heads
        mark each told bolt :landed, which no row reads."""
        assert [built.landings_form(0, self.TOLD), built.landings_form(1, self.TOLD), built.landings_form(2, self.TOLD)] == [
            "tell", "approve", "multi"]
        b = built.landings_card(dict(kit="crew", rows=[], told=self.TOLD, ops="swancloud-ops", follows="req_k0"))
        c = b["card"]
        assert (b["key"], b["heads"], b["linked"]) == ("land/crew", ["y@9f1c2ab:landed", "w@4d5e6f7:landed"], True)
        assert (c["kind"], c["intent"], c["urgency"], c["follows"]) == ("fyi", "tell", "whenever", "req_k0")
        assert not any(k in c for k in ("options", "approve", "questions", "highStakes", "recommendedIds"))
        assert c["title"] == "Landed on crew's main: y and w"
        assert c["summary"].startswith("y at 9f1c2ab (2026-11-13 03:12Z) and w at 4d5e6f7 (2026-11-13 04:40Z) landed on crew's "
                                       "main on proof")
        assert c["artifacts"][0]["lines"] == ["y", "   main at 9f1c2ab, 2026-11-13 03:12Z", "w", "   main at 4d5e6f7, 2026-11-13 04:40Z"]
        heads = " ".join(b["heads"])
        assert plan.heads_landed(heads) == [("y", "9f1c2ab"), ("w", "4d5e6f7")]
        assert plan.card_heads(heads) == [] and plan.heads_taking(heads) == set() and plan.heads_next(heads) == set()

    def test_an_asking_landings_card_opens_with_what_landed_on_proof(self):
        """rail-cards "A bolt marked to stay reads proven while the notice is open": an asking card, of one row or more,
        opens its summary and its face with the bolts landed on proof since the user's last look, then its rows; its
        heads give its rows and then each told bolt :landed."""
        opening = "Landed on proof since your last look: y at 9f1c2ab (2026-11-13 03:12Z) and w at 4d5e6f7 (2026-11-13 04:40Z)."
        one = built.landings_card(dict(kit="crew", rows=[landings_row("z")], told=self.TOLD, ops="swancloud-ops"))
        assert one["card"]["kind"] == "approve" and one["card"]["summary"].startswith(opening)
        assert one["card"]["artifacts"][0]["title"] == "Landed on crew's main on proof since your last look"
        assert one["heads"] == ["z@abc1234", "y@9f1c2ab:landed", "w@4d5e6f7:landed"]
        assert plan.card_heads(" ".join(one["heads"])) == [("z", "abc1234", False)]
        two = built.landings_card(dict(kit="crew", rows=[landings_row("z"), landings_row("x")], told=self.TOLD))
        c = two["card"]
        assert c["kind"] == "multi" and c["summary"].startswith(opening + " 2 bolts wait to land on crew's main")
        assert c["artifacts"][0]["lines"][0] == f"**{opening}**"
        assert [o["id"] for o in c["options"]] == ["land:z", "land:x"]
        plain = built.landings_card(dict(kit="crew", rows=[landings_row("z")]))
        assert "Landed on proof" not in plain["card"]["summary"] and plain["heads"] == ["z@abc1234"]


class TestLandingsBoxed:
    """rail-cards "A landings card holds five boxes and the rest of its rows wait on its face": five boxes, first to the
    rows crew would tick, then to the others, each in the rows' order."""

    @staticmethod
    def rows(n, left=(), taking=()):
        return [{"bolt": f"b{i}", "left": f"b{i}" in left, "taking": "takes main first" if f"b{i}" in taking else None}
                for i in range(1, n + 1)]

    def test_five_rows_or_fewer_all_have_boxes(self):
        assert built.landings_boxed(self.rows(5, left={"b1"}, taking={"b2"})) == ["b1", "b2", "b3", "b4", "b5"]
        assert built.landings_boxed(self.rows(2)) == ["b1", "b2"]

    def test_eight_rows_that_can_land_box_the_first_five(self):
        assert built.landings_boxed(self.rows(8)) == ["b1", "b2", "b3", "b4", "b5"]

    def test_seven_rows_the_first_left_and_the_second_taking_main_first_box_the_third_to_the_seventh(self):
        assert built.landings_boxed(self.rows(7, left={"b1"}, taking={"b2"})) == ["b3", "b4", "b5", "b6", "b7"]

    def test_six_rows_that_can_land_after_a_left_row_box_the_first_five_that_can_land(self):
        assert built.landings_boxed(self.rows(7, left={"b1"})) == ["b2", "b3", "b4", "b5", "b6"]

    def test_seven_rows_three_left_box_the_four_that_can_land_then_the_first_left_row(self):
        assert built.landings_boxed(self.rows(7, left={"b2", "b4", "b6"})) == ["b1", "b2", "b3", "b5", "b7"]


class TestDeploy:
    def test_a_deploys_card_names_its_commit_and_carries_no_preview(self):
        """rail-cards "A deploy's card" (record 0043): a card about a landed revision names the commit it landed as, and
        carries no preview, no branch to bring one up and no word of one."""
        c = deploy(head="9f8e7d60123")["card"]
        assert c["title"] == "Deploy main 9f8e7d6 to srv" and c["approve"]["action"] == "Deploy 9f8e7d6 to srv"
        said = json.dumps(c).lower()
        assert "preview" not in said and "bring it up" not in said and "bolt/" not in said and "try it running" not in said
        assert not any(a["kind"] == "url" for a in c.get("artifacts") or [])

    def test_three_landings_since_srvs_last_deploy(self):
        b = deploy()
        c = b["card"]
        assert b["key"] == "deploy/srv" and c["title"] == "Deploy main c882cff to srv"
        assert c["approve"] == {"action": "Deploy c882cff to srv", "risk": "high", "reversible": False, "because": "irreversible"}
        assert c["summary"] == ("3 landings since srv's last deploy (6aed25c). box (auto) follows on its own; mac-studio is offered "
                                "after srv. After the deploy: 2 steps, 1 yours.")
        notes, steps = c["artifacts"]
        assert (notes["lang"], notes["title"], notes["lines"]) == ("markdown", "What's in it: swancloud-srv-v0.3.0", NOTES.split("\n"))
        assert (steps["lang"], steps["title"]) == ("text", "After the deploy: 2 steps, 1 yours")
        assert steps["lines"] == ["1  rotate the kanidm admin password", "   you", "2  restart crew's teams on mac-studio",
                                  "   swancloud-ops, held for your word"]
        assert c["context"]["background"] == ("Landings since srv's last deploy:\n#16 The deployer holds at a failure\n"
                                              "#17 The doctor names the step\n#18 A retry is offered")

    def test_a_kit_that_hands_no_notes_has_the_landings_subjects_on_its_face(self):
        c = deploy(notes=None, steps=[])["card"]
        assert [(a["lang"], a["title"]) for a in c["artifacts"]] == [("text", "What's in it: 3 landings")]
        assert c["artifacts"][0]["lines"][0] == "#16 The deployer holds at a failure"

    def test_a_head_a_landing_card_put_on_main_follows_no_card_and_its_details_name_the_landing(self):
        """rail-cards "A head a landing card put on main": the landing card is its conductor's, which Pending You
        takes no follows to from main-level ops, so the deploy's card follows nothing and names the landing."""
        entries = [dict(Act="card.post", Key="land/b24", By="swb-1-conductor", Card="req_land24"),
                   dict(Act="bolt.land", On=["bolt/b24"], Head="c882cff0123"),
                   dict(Act="card.close", Card="req_land24", State="closed")]
        follows = built.follows_of("deploy", {"env": "srv", "head": "c882cff"}, entries, "swancloud-ops")
        c = deploy(follows=follows, landings=[{"pr": 24, "subject": "The deployer holds at a failure"}])["card"]
        assert follows is None and "follows" not in c and "#24 The deployer holds at a failure" in c["context"]["background"]

    def test_a_kit_that_hands_no_notes_is_said_to_and_landings_crew_cant_read_are_said_not_counted(self):
        assert deploy(notes=None, steps=[])["card"]["summary"] == (
            "3 landings since srv's last deploy (6aed25c). The kit handed no release notes. box (auto) follows on its own; "
            "mac-studio is offered after srv.")
        c = deploy(notes=None, steps=[], landings=[], landings_why="c882cff is no landing's commit in the record")["card"]
        assert c["summary"].startswith("Which landings it carries since srv's last deploy (6aed25c) can't be read: c882cff is no landing's")
        assert [(a["title"], a["lines"][0]) for a in c["artifacts"]] == [("What's in it", "c882cff is no landing's commit in the")]


class TestFollows:
    """What a card follows (rail-cards "A card follows only a card in its owner's name"): only a card the run record
    shows posted in the poster's own name, since Pending You takes follows to no other."""
    OPS, CONDUCTOR = "swancloud-ops", "swb-1-conductor"
    E = [dict(Act="card.post", Key="land/b24/abc1234", By=CONDUCTOR, Card="req_old"), dict(Act="card.close", Card="req_old"),
         dict(Act="card.post", Key="land/b24", By=CONDUCTOR, Card="req_land"), dict(Act="bolt.land", On=["bolt/b24"], Head="c882cff"),
         dict(Act="card.close", Card="req_land", State="closed"),
         dict(Act="card.post", Key="deploy/srv", By=OPS, Card="req_d1")]

    def test_a_deploy_of_a_newer_head_after_a_no_follows_the_declined_card(self):
        declined = self.E + [dict(Act="card.close", Card="req_d1", State="declined")]
        assert built.follows_of("deploy", {"env": "srv", "head": "9ab12cd"}, declined, self.OPS) == "req_d1"
        assert built.follows_of("deploy", {"env": "srv", "head": "9ab12cd"}, self.E, self.OPS) is None

    def test_a_deploy_after_one_that_ran_follows_nothing_and_none_follows_a_landing_card(self):
        """rail-cards "A deploy after one that ran" and "A deploy of the head a landing left"."""
        ran = self.E + [dict(Act="card.close", Card="req_d1", State="closed")]
        assert built.follows_of("deploy", {"env": "srv", "head": "9ab12cd"}, ran, self.OPS) is None
        assert built.follows_of("deploy", {"env": "srv", "head": "c882cff"}, ran, self.OPS) is None
        assert built.follows_of("deploy", {"env": "srv", "head": "c882cff"}, ran, self.CONDUCTOR) is None

    def test_a_step_follows_the_deploys_card_and_each_later_step_the_one_before(self):
        assert built.follows_of("step", {"env": "srv", "key": "op/srv/1"}, self.E, self.OPS) == "req_d1"
        more = self.E + [dict(Act="card.post", Key="op/srv/1", By=self.OPS, Card="req_s1"), dict(Act="card.close", Card="req_s1")]
        assert built.follows_of("step", {"env": "srv", "key": "op/srv/2"}, more, self.OPS) == "req_s1"

    def test_a_step_whose_deploy_card_is_another_owners_follows_nothing(self):
        """A deploy card a person posted under deploy/srv: the step's card, main-level ops's, follows none of it."""
        theirs = [dict(e, By="chuck") if e.get("Key") == "deploy/srv" else e for e in self.E]
        assert built.follows_of("step", {"env": "srv", "key": "op/srv/1"}, theirs, self.OPS) is None
        more = theirs + [dict(Act="card.post", Key="op/srv/1", By="chuck", Card="req_s1"), dict(Act="card.close", Card="req_s1")]
        assert built.follows_of("step", {"env": "srv", "key": "op/srv/2"}, more, self.OPS) is None

    def test_a_landing_raised_again_follows_the_card_its_defect_note_held_and_an_open_one_is_changed_not_followed(self):
        held = [dict(Act="card.post", Key="land/b7", By=self.OPS, Card="req_l1"),
                dict(Act="card.close", Card="req_l1", State="withdrawn")]
        assert built.follows_of("land", {"bolt": "b7"}, held, self.OPS) == "req_l1"
        assert built.follows_of("land", {"bolt": "b7"}, held[:1], self.OPS) is None

    def test_a_landing_raised_again_in_another_name_than_the_last_ones_follows_nothing(self):
        """rail-cards "A card follows only a card in its owner's name": b7's last landing card was posted in its
        conductor's name, before a bolt's landing was main-level ops's."""
        held = [dict(Act="card.post", Key="land/b7", By=self.CONDUCTOR, Card="req_l1"),
                dict(Act="card.close", Card="req_l1", State="withdrawn")]
        assert built.follows_of("land", {"bolt": "b7"}, held, self.OPS) is None

    def test_a_lost_card_is_followed_by_none_and_a_proposal_a_batch_and_a_record_follow_nothing(self):
        lost = [dict(Act="card.post", Key="land/b7", By=self.OPS, Card="req_l1"),
                dict(Act="card.close", Card="req_l1", State="lost")]
        assert built.follows_of("land", {"bolt": "b7"}, lost, self.OPS) is None
        assert [built.follows_of(k, {}, self.E, self.OPS) for k in ("proposal", "batch", "record")] == [None, None, None]

    def test_a_kits_landings_card_follows_its_last_only_once_answered_and_closed_with_rows_left(self):
        """rail-cards "An answered landings card closes once each bolt it ticked has landed, been held or stopped": a card the user answered, closed with a row left,
        is followed by the next; one closed with nothing left, or withdrawn, is followed by none."""
        post = dict(Act="card.post", Key="land/crew", By=self.OPS, Card="req_k1")
        left = [post, dict(Act="card.close", Card="req_k1", State="closed", Rows="1")]
        assert built.follows_of("land", {"kit": "crew"}, left, self.OPS) == "req_k1"
        assert built.follows_of("land", {"kit": "crew"}, left[:1], self.OPS) is None
        assert built.follows_of("land", {"kit": "crew"}, [post, dict(left[1], Rows="0")], self.OPS) is None
        assert built.follows_of("land", {"kit": "crew"}, [post, dict(left[1], State="withdrawn")], self.OPS) is None
        assert built.follows_of("land", {"kit": "crew"}, left, self.CONDUCTOR) is None
        assert built.follows_of("land", {"kit": "swancloud"}, left, self.OPS) is None

    D1 = dict(Act="card.post", Key="deploy/srv", By="swancloud-ops", Card="req_d1")

    @pytest.mark.parametrize("entries, key", [
        ([D1], "deploy/srv"),
        ([D1, dict(Act="card.close", Card="req_d1", Key="deploy/srv", State="closed")], None),
        ([D1, dict(Act="card.close", Card="req_d1")], None),
        ([dict(D1, By="swb-1-conductor")], None),
        ([D1, dict(Act="card.close", Card="req_d1", Refused="Pending You refused the close: This request is already closed.")], "deploy/srv"),
        ([dict(D1, Card=None, Refused="Pending You refused post_request: x")], None),
        ([dict(Act="card.post", Key="land/b1", By="swancloud-ops", Card="req_l1")], None)])
    def test_the_key_a_followed_card_is_still_open_under_is_read_from_the_record_alone(self, entries, key):
        assert built.followed_open(entries, "req_d1", "swancloud-ops") == key


def replied(answer, turn="agent", status="answered"):
    return {"status": status, "turn": turn, "version": 3, "answer": answer}


class TestAnswerSaid:
    """rail-cards "An answered card's close records what the user answered from names alone": what the user answered, in crew's words made from
    names alone (cards.answer_said), which the close of the card keeps as Answer for the card that follows it, and none
    of the words they typed (record.3)."""

    @pytest.mark.parametrize("answer, offered, said", [
        ({"approved": True}, (), "approved"),
        ({"approved": False, "note": {"text": "not tonight"}}, (), "declined, with a note"),
        ({"approved": False, "text": "not tonight"}, (), "declined, with a note"),
        ({"choiceIds": ["land:y"], "note": "y first, z after the fix"}, ("land:y", "land:z"), "ticked y, left z, with a note"),
        ({"choiceIds": ["land:y", "land:z"]}, ("land:y", "land:z", "land:w"), "ticked y and z, left w"),
        ({"answers": {"rows-1": {"choiceIds": ["land:y"]}, "rows-2": {"choiceIds": []}}}, ("land:y", "land:z"), "ticked y, left z"),
        ({"choiceIds": []}, ("land:y", "land:z"), "ticked none, left y and z"),
        ({"choiceIds": ["add:a-1", "add:a-2"]}, (), "ticked a-1 and a-2"),
        ({"choiceIds": ["quiet"]}, (), "picked quiet"),
        ({"choiceIds": ["unticked"]}, (), "left it out"),
        ({"done": True}, (), "done"),
        ({"failedStep": 2, "note": "the key was refused"}, (), "said step 2 did not work, with a note"),
        ({"handled": True}, (), "said you will handle it yourself"),
        ({"note": "why this one?"}, (), "answered with a note")])
    def test_the_answer_is_said_in_crews_words_from_names_alone(self, answer, offered, said):
        got = built.answer_said(replied(answer), offered)
        assert got == said
        assert not any(w in got for w in ("tonight", "first", "refused", "why"))

    @pytest.mark.parametrize("got", [replied({}), replied({"choiceIds": ["land:y"]}, turn="you", status="pending"),
                                     {"status": "pending", "turn": "you"}, {}, None])
    def test_a_reply_holding_no_answer_says_none(self, got):
        assert built.answer_said(got, ("land:y",)) is None

    def test_a_card_picked_up_in_pending_you_still_says_the_answer_its_reply_carries(self):
        assert built.answer_said({"status": "resolved", "answer": {"approved": True}}) == "approved"


class TestAnsweredBefore:
    """rail-cards "A follow-on card gives the answer crew recorded at the earlier card's close": the card the user answered that a post
    comes after (cards.answered_before), from the run record alone, and the paragraph the post opens with
    (cards.answered_opening), or none when nothing changed, so the post is withheld."""
    DESIGN, KEY = "swancloud-design", "record/crew/0019"
    POST = dict(Act="card.post", Key=KEY, By=DESIGN, Card="req_1", At="2026-10-23T13:10:04Z")
    CLOSE = dict(Act="card.close", Key=KEY, By=DESIGN, Card="req_1", State="closed", At="2026-10-23T14:02:41Z",
                 Answer="declined, with a note")
    EARLIER = {"card": "req_1", "posted": "2026-10-23T13:10:04Z", "answered": "2026-10-23T14:02:41Z", "answer": "declined, with a note"}

    def test_a_post_following_a_card_the_user_answered_finds_it_with_its_times_and_answer(self):
        assert built.answered_before([self.POST, self.CLOSE], "req_1", self.KEY, self.DESIGN) == self.EARLIER
        declined = dict(self.CLOSE, State="declined")
        assert built.answered_before([self.POST, declined], "req_1", self.KEY, self.DESIGN)["card"] == "req_1"

    @pytest.mark.parametrize("state", ["withdrawn", "lost"])
    def test_a_post_following_a_card_withdrawn_or_lost_or_still_open_follows_no_answered_card(self, state):
        assert built.answered_before([self.POST, dict(self.CLOSE, State=state)], "req_1", self.KEY, self.DESIGN) is None
        assert built.answered_before([self.POST], "req_1", self.KEY, self.DESIGN) is None
        assert built.answered_before([self.POST, dict(self.CLOSE, Refused="x")], "req_1", self.KEY, self.DESIGN) is None
        assert built.answered_before([self.POST, self.CLOSE], None, self.KEY, self.DESIGN) is None

    def test_a_key_whose_newest_post_was_withheld_comes_after_the_card_whose_answer_stands(self):
        stood = dict(Act="card.post", Key=self.KEY, By=self.DESIGN, Card="req_1", State="stands", Refused="Not posted: …")
        entries = [self.POST, self.CLOSE, stood]
        assert built.standing(entries, self.KEY, self.DESIGN) == "req_1"
        assert built.answered_before(entries, None, self.KEY, self.DESIGN) == self.EARLIER
        refused = dict(Act="card.post", Key=self.KEY, By=self.DESIGN, Refused="Pending You refused post_request: x")
        assert built.answered_before(entries + [refused], None, self.KEY, self.DESIGN) == self.EARLIER
        posted = dict(Act="card.post", Key=self.KEY, By=self.DESIGN, Card="req_2")
        assert built.answered_before(entries + [posted], None, self.KEY, self.DESIGN) is None
        assert built.standing(entries, self.KEY, "crw-1-conductor") is None and built.standing(entries, "record/crew/0020", self.DESIGN) is None

    def test_the_opening_says_when_the_card_was_answered_with_what_and_what_changed_since(self):
        said = built.answered_opening(self.EARLIER, ["Revised at 4be21c0: docs(adr): 0019 takes the user's note"])
        assert said == ("You answered the card before this one, posted 2026-10-23 13:10 UTC, by 14:02 UTC: declined, with a note. "
                        "Since then: revised at 4be21c0: docs(adr): 0019 takes the user's note.")
        later = dict(self.EARLIER, answered="2026-10-24T09:00:00Z")
        assert ", by 2026-10-24 09:00 UTC: " in built.answered_opening(later, ["x"])
        assert built.answered_opening(self.EARLIER, ["GitHub's main moved", "y waits"]).endswith("Since then: GitHub's main moved. y waits.")

    def test_an_answer_crew_holds_no_record_of_is_said_so(self):
        said = built.answered_opening(dict(self.EARLIER, answer=None), ["The offer is now e104bcf, where you answered on ddcf2cb."])
        assert said == ("You answered the card before this one, posted 2026-10-23 13:10 UTC, by 14:02 UTC: crew holds no record of "
                        "what you answered. Since then: the offer is now e104bcf, where you answered on ddcf2cb.")

    @pytest.mark.parametrize("since", [None, [], ["", "  "]])
    def test_nothing_changed_since_makes_no_opening_and_the_withheld_post_says_the_answer_stands(self, since):
        assert built.answered_opening(self.EARLIER, since) is None
        assert built.stands_said(self.EARLIER) == ("Not posted: nothing has changed since the user answered req_1 by "
                                                   "2026-10-23 14:02 UTC, so their answer stands")

    def test_a_card_opened_so_says_it_first_in_its_summary_and_details_and_follows_the_answered_card(self):
        card = built.record_card(dict(kit="crew", number=19, title="T", opening="The record's own opening.", quoted=[],
                                      text="# 19. T\n\nBody.", alternatives=None))["card"]
        out = built.opened(card, "You answered the card before this one: approved. Since then: x.", "req_1")
        assert out["summary"].startswith("You answered the card before this one: approved. Since then: x.\n\nThe record's own opening.")
        assert out["context"]["background"].startswith("You answered the card before this one") and out["follows"] == "req_1"
        assert built.opened(dict(card, follows="req_0"), "o.", "req_1")["follows"] == "req_0"


class TestStranded:
    """rail-cards, "A batch's card the main level's host can't reach is raised again there": which of the planner's
    cards under a batch's key the main level's host, deneb, can't reach (cards.stranded), from the run record alone."""
    POST = dict(Act="card.post", Key="batch/13", By="swancloud-planner", Card="req_b13", Host="mac-studio")

    def lost(self, host="mac-studio"):
        return dict(Act="card.close", Key="batch/13", By="swancloud-planner", Card="req_b13", State="lost", Host=host)

    @pytest.mark.parametrize("entries, card", [
        ([POST], "req_b13"),
        ([dict(POST, Host="deneb")], None),
        ([POST, dict(Act="card.close", Card="req_b13", State="closed")], None),
        ([POST, dict(Act="card.close", Card="req_b13", State="withdrawn", Host="mac-studio")], None),
        ([POST, dict(Act="card.close", Card="req_b13", State="lost", Host="mac-studio")], "req_b13"),
        ([dict(POST, Host="deneb"), dict(Act="card.close", Card="req_b13", State="lost", Host="deneb")], "req_b13"),
        ([POST, dict(Act="card.close", Card="req_b13", State="lost"), dict(POST, Card="req_b14", Host="deneb")], None),
        ([POST, dict(Act="card.close", Card="req_b13", State="closed", Refused="Pending You refused the close: x")], "req_b13"),
        ([dict(POST, Host="deneb"), dict(POST, Card=None, Refused="Pending You refused post_request: x")], None),
        ([dict(POST, By="swancloud-design")], None),
        ([dict(POST, Key="batch/12")], None),
        ([dict(POST, Host=None)], None),
        ([], None)])
    def test_the_owners_newest_card_held_on_another_host_or_lost_is_the_one_this_host_cant_reach(self, entries, card):
        assert built.stranded(entries, "batch/13", "swancloud-planner", "deneb") == card



class TestTheRefusedDeployCards:
    """The run record of 2026-10-19 23:54Z to 2026-10-20 00:16Z on swancloud/main (runs/mac-studio/2026-10-19.rec and
    2026-10-20.rec, signal 2026-10-20-swancloud-planner-c422e742/01): swc-2-conductor's landing card for
    the-box-works-in-wrnl-prod, the landing leaving swancloud's main at ddcf2cb, and the deployer's offers of ddcf2cb to
    five environments, whose every card swancloud-ops posted followed that landing card and was refused as another
    agent's. Each now follows no card; and a post Pending You refuses is recorded refused in its words."""
    OPS, HEAD = "swancloud-ops", "ddcf2cb4e5ad15281a11fe1e636d17dfed9c66b9"
    LANDING = "req_5de89eb68b7c495fbb36"
    ENVS = ("deneb", "mac-studio", "macbook-pro", "chuck-herdr-alpha", "swancloud-srv")
    WORDS = "This is swc-2-conductor’s card; leave it. You’re “swancloud-ops”: act only on the cards you posted."
    WHERE = ("/kit/main", "github.com/agentplot/swancloud")
    ENTRIES = ([dict(Act="card.post", At="2026-10-19T18:02:11Z", On=["env/deneb"], By=OPS, Key="deploy/deneb", Card="req_deneb1"),
                dict(Act="card.close", At="2026-10-19T18:40:03Z", On=["env/deneb"], By=OPS, Key="deploy/deneb", Card="req_deneb1",
                     State="closed"),
                dict(Act="card.post", At="2026-10-19T21:50:41Z", On=["bolt/the-box-works-in-wrnl-prod"], By="swc-2-conductor",
                     Key="land/the-box-works-in-wrnl-prod", Card=LANDING),
                dict(Act="bolt.land", At="2026-10-19T23:36:27Z", On=["bolt/the-box-works-in-wrnl-prod"], By="swancloud-ops",
                     Head=HEAD, Repo="swancloud")]
               + [dict(Act="ops.offer", At=f"2026-10-19T23:5{4 + i}:39Z", On=[f"env/{env}"], By="swancloud-deployer", Head=head,
                       Base="d46500a" + "0" * 33) for i, env, head in zip(range(5), ENVS, [HEAD] * 5)]
               + [dict(Act="card.close", At="2026-10-19T23:57:19Z", On=["bolt/the-box-works-in-wrnl-prod"], By="swc-2-conductor",
                       Key="land/the-box-works-in-wrnl-prod", Card=LANDING, State="closed")])

    def facts(self, follows):
        return dict(env="deneb", head=self.HEAD, base="d46500a" + "0" * 33,
                    landings=[{"pr": None, "subject": "the-box-works-in-wrnl-prod"}], notes=None, steps=[], before=[], after=[],
                    follows=follows)

    def test_none_of_the_five_environments_deploy_cards_follows_the_conductors_landing_card(self):
        """rail-cards "Five environments offered that head"."""
        assert [built.follows_of("deploy", {"env": env, "head": self.HEAD}, self.ENTRIES, self.OPS) for env in self.ENVS] == [None] * 5

    def test_a_post_pending_you_refuses_is_recorded_refused_in_its_words_and_refuses_nothing_else(self, capsys):
        """rail-cards "Pending You refuses a deploy card"."""
        from test_card_commands import Acts, MATCHED
        acts = Acts({"match_area": (MATCHED, None), "post_request": (None, self.WORDS)}, entries=self.ENTRIES, caller=self.OPS)
        follows = built.follows_of("deploy", {"env": "deneb", "head": self.HEAD}, self.ENTRIES, self.OPS)
        assert plan.row_card_post(None, "swancloud", self.OPS, built.deploy_card, self.facts(follows), self.WHERE, acts) is None
        assert acts.emitted == [{"Act": "card.post", "On": ["env/deneb"], "label": "swancloud", "by": self.OPS, "Key": "deploy/deneb",
                                 "refused": f"Pending You refused post_request: {self.WORDS}"}]
        assert f"card deploy/deneb not posted: Pending You refused post_request: {self.WORDS}" in capsys.readouterr().err

    def test_the_post_sends_no_follows_and_its_face_names_the_landing(self):
        """rail-cards "A deploy of the head a landing left"."""
        from test_card_commands import Acts, MATCHED, POSTED
        acts = Acts({"match_area": (MATCHED, None), "post_request": (dict(POSTED, requestId="req_deneb2"), None)},
                    entries=self.ENTRIES, caller=self.OPS)
        follows = built.follows_of("deploy", {"env": "deneb", "head": self.HEAD}, self.ENTRIES, self.OPS)
        assert plan.row_card_post(None, "swancloud", self.OPS, built.deploy_card, self.facts(follows), self.WHERE, acts) == "req_deneb2"
        sent = next(a for t, a in acts.calls if t == "post_request")
        assert sent["idempotencyKey"] == "deploy/deneb@swancloud:2" and "follows" not in sent
        assert sent["artifacts"][0]["lines"] == ["the-box-works-in-wrnl-prod"]
        assert [(e["Act"], e["Card"], e["Key"], e["by"]) for e in acts.emitted] == [("card.post", "req_deneb2", "deploy/deneb", self.OPS)]


class TestStep:
    def test_the_users_step_is_a_do_with_its_commands_whole_where_and_done_when(self):
        b = built.step_card(dict(env="srv", n=1, text="rotate the kanidm admin password", doer="user", held=False,
                                 why="Only you can: the password is in your vault, and no check can tell it was done.",
                                 where="a terminal on mac-studio", done="kanidm's login page takes the new password.",
                                 commands=["clan vars generate swancloud-srv --generator kanidm-admin --regenerate",
                                           "clan machines update swancloud-srv"], follows="req_d1", to="c882cff" + "0" * 33))
        c = b["card"]
        assert b["key"] == "op/srv/1" and (c["kind"], c["intent"], c["follows"]) == ("action", "do", "req_d1")
        assert c["title"] == "rotate the kanidm admin password, after srv's deploy" and b["heads"] == ["srv@c882cff" + "0" * 33]
        assert c["summary"] == "Only you can: the password is in your vault, and no check can tell it was done. It waits on you on srv."
        assert c["action"]["where"] == "a terminal on mac-studio" and c["action"]["done"] == "kanidm's login page takes the new password."
        assert [s["command"] for s in c["action"]["steps"]] == ["clan vars generate swancloud-srv --generator kanidm-admin --regenerate",
                                                                "clan machines update swancloud-srv"]

    RUN = "https://github.com/WrenleyGroup/switchboard-kit/actions/runs/38612817613"

    def gate(self, **f):
        """swb-4's break-glass stand at dev's gate, 2026-10-14, as ops.step_facts gives it (plan.14)."""
        return built.step_card(dict(dict(env="dev", n=1, text=self.RUN, doer="user", held=False, commands=[], gate=self.RUN,
                                         to="4f2a9c1" + "0" * 33, follows="req_d1"), **f))

    def test_a_deploy_waiting_at_its_gate_is_the_users_do_to_approve_it_there_its_one_step_and_where_the_gates_link(self):
        b = self.gate()
        c = b["card"]
        assert b["key"] == "op/dev/1" and (c["kind"], c["intent"], c["urgency"], c["follows"]) == ("action", "do", "today", "req_d1")
        assert c["title"] == "Approve the deploy of 4f2a9c1 to dev at its gate"
        assert c["summary"] == ("The deploy of 4f2a9c1 to dev waits at its gate for your approval there. Approving it at the gate is "
                                "the word to deploy; nothing else asks for it.")
        assert c["action"] == {"steps": [{"text": self.RUN}], "where": self.RUN, "done": "The run goes on past its gate."}
        assert c["context"]["links"] == [{"label": "The gate", "url": self.RUN}] and "approve" not in c

    def test_a_gate_whose_step_names_no_commit_and_one_with_a_why(self):
        c = self.gate(to=None)["card"]
        assert c["title"] == "Approve the deploy to dev at its gate"
        assert c["summary"].startswith("The deploy to dev waits at its gate for your approval there.")
        c = self.gate(why="The break-glass stand, while the tenant is down.")["card"]
        assert c["summary"].endswith("nothing else asks for it. The break-glass stand, while the tenant is down.")

    def test_a_users_step_with_no_gate_keeps_its_card(self):
        c = built.step_card(dict(env="srv", n=1, text="Open https://example.com and rotate the key", doer="user", held=False,
                                 gate=None, to="4f2a9c1" + "0" * 33))["card"]
        assert c["title"] == "Open https://example.com and rotate the key, after srv's deploy"
        assert c["action"] == {"steps": [{"text": "Open https://example.com and rotate the key"}]}

    LONG = ("Sign Herdr in to Pending You again on this host, so it holds the scope 0.41.0 asks for (`presence:focus`): "
            "run `pendingyou app login herdr` there, on the box over ssh (`ssh chuck-herdr-alpha pendingyou app login "
            "herdr`), and approve it in the browser or by code on the phone. Then `pendingyou herdr doctor` says "
            "\"Holding cards:\", not \"Sign Herdr in again to hold cards\".")

    def users(self, **f):
        return built.step_card(dict(dict(env="deneb", n=20, text=self.LONG, doer="user", held=False, commands=[]), **f))["card"]

    def test_a_users_step_longer_than_a_step_holds_does_its_first_sentences_its_words_whole_on_the_face(self):
        """deneb's op/deneb/20 of 2026-11-06, which Pending You refused: "Keep each step’s words under 300 characters."."""
        c = self.users(why="The scope is granted only by a sign-in you approve.")
        first = built.SENTENCE.split(self.LONG)[0].replace("`", "")
        assert len(self.LONG) == 370 and c["action"]["steps"] == [{"text": first}] and len(first) <= built.STEP
        assert c["artifacts"] == [{"kind": "code", "lang": "markdown", "title": "The step", "ref": "op-deneb-20.md", "lines": [self.LONG]}]
        assert c["title"].startswith("Sign Herdr in") and c["title"].endswith("…, on deneb") and len(c["title"]) <= built.TITLE
        assert c["summary"] == "The scope is granted only by a sign-in you approve. It waits on you on deneb."

    def test_a_long_step_whose_summary_holds_its_words_whole_carries_no_face(self):
        c = self.users()
        assert c["summary"] == self.LONG.replace("`", "") + " It waits on you on deneb." and "artifacts" not in c
        assert len(c["action"]["steps"][0]["text"]) <= built.STEP

    def test_a_long_first_sentence_is_cut_at_whole_words_in_its_step_and_a_step_past_any_summary_is_whole_on_the_face(self):
        words = " ".join(["word"] * 120) + "."
        c = self.users(text=words)
        assert c["action"]["steps"][0]["text"].endswith("…") and len(c["action"]["steps"][0]["text"]) <= built.STEP
        assert c["artifacts"][0]["lines"] == [words]

    def test_a_command_longer_than_a_step_holds_is_run_whole_its_words_short(self):
        long = "clan machines update " + " ".join(f"swancloud-host-{i}" for i in range(20))
        c = self.users(text="update every host", commands=[long, "clan machines update swancloud-srv"])
        assert c["action"]["steps"] == [{"text": "Run this command.", "command": long},
                                        {"text": "clan machines update swancloud-srv", "command": "clan machines update swancloud-srv"}]
        assert "artifacts" not in c and c["title"] == "update every host, on deneb"

    def test_a_short_step_with_commands_and_a_why_is_whole_in_its_title_and_carries_no_face(self):
        c = self.users(text="rotate the key", why="Only you hold it.", commands=["rotate-key"])
        assert c["title"] == "rotate the key, on deneb" and "artifacts" not in c

    def test_a_gates_link_longer_than_a_step_holds_is_its_where_its_step_saying_to_open_it(self):
        run = self.RUN + "?" + "x" * 300
        c = self.gate(gate=run, text=run)["card"]
        assert c["action"]["steps"] == [{"text": "Open the gate at this card's link and approve the deploy there."}] and c["action"]["where"] == run

    def test_a_held_steps_long_words_keep_its_question_in_the_title_and_ride_the_face_whole(self):
        c = built.step_card(dict(env="deneb", n=20, text=self.LONG, doer="swancloud-ops", held=True))["card"]
        assert c["title"].endswith("…, now or when the host is quiet?") and len(c["title"]) <= built.TITLE
        assert c["artifacts"][0]["lines"] == [self.LONG]

    def test_a_step_card_changed_to_words_its_title_holds_empties_its_face(self):
        assert built.change_args(self.users(text="rotate the key"), "Recorded again: its words changed")["artifacts"] == []
        long = self.users(why="Only you can.")
        assert built.change_args(long, "Recorded again: its words changed")["artifacts"] == long["artifacts"] != []

    def test_a_held_step_is_a_choice_of_when_quiet_recommended(self):
        c = built.step_card(dict(env="mac-studio", n=2, text="restart crew's teams", doer="swancloud-ops", held=True,
                                 why="It ends swc-1's code stage mid-unit.", consequences={"now": "swc-1's stage starts again"}))["card"]
        assert (c["kind"], c["intent"], c["recommendedIds"]) == ("choice", "decide", ["quiet"])
        assert c["title"] == "After mac-studio's deploy: restart crew's teams, now or when the host is quiet?"
        assert [(o["id"], o["label"]) for o in c["options"]] == [("quiet", "When the host is quiet"), ("now", "Now"), ("skip", "Skip it")]
        assert c["options"][1]["consequence"] == "swc-1's stage starts again"
        assert c["summary"] == "swancloud-ops can do it. It ends swc-1's code stage mid-unit. Held for your word."


RECORD = "# 32. switchboard runs GitHub's workflows itself\n\nStatus: proposed\n\n## Context\n\nThe runners cost."


class TestRecord:
    def test_a_documents_substance_on_a_card_is_the_record_as_markdown_and_no_file(self):
        b = built.record_card(dict(kit="switchboard-kit", number=32, title="switchboard runs GitHub's workflows itself",
                                   opening="switchboard runs the workflows. A fleet costs more.", quoted=["I don't want a fleet"],
                                   text=RECORD))
        c = b["card"]
        assert b["key"] == "record/switchboard-kit/0032"
        assert c["artifacts"] == [{"kind": "code", "lang": "markdown", "title": "Record 0032", "ref": "record-0032.md", "lines": RECORD.split("\n")}]
        assert c["approve"] == {"action": "Accept record 0032", "risk": "low", "reversible": True}
        assert c["title"] == "Accept record 0032 in switchboard-kit: switchboard runs GitHub's workflows itself"
        assert c["summary"] == "switchboard runs the workflows. A fleet costs more.\n\nYour own words, recorded as your decision: “I don't want a fleet”"

    def test_a_record_a_rule_decided_between_alternatives_is_one_choice_loosen_accept_or_send_back(self):
        c = built.record_card(dict(kit="switchboard-kit", number=32, title="a CodeBuild fleet runs the workflows", opening="x.",
                                   text=RECORD, alternatives={"rules": ["ops.3", "ops.7"], "other": "switchboard runs them itself",
                                                              "text": "## Where your rules decided\n\nops.3", "recommended": "loosen"}))["card"]
        assert (c["kind"], c["intent"], c["recommendedIds"]) == ("choice", "decide", ["loosen"])
        assert [o["id"] for o in c["options"]] == ["loosen", "accept", "back"] and c["options"][0]["label"] == "Loosen ops.3 and ops.7 as drafted"
        assert [a["title"] for a in c["artifacts"]] == ["Where your rules decided, and the rules loosened", "Record 0032"]

    def test_an_amendments_card_is_titled_by_its_own_first_words_cut_at_whole_words_and_not_the_records_title(self):
        """Record 0031 as amended 2026-10-24: record/swancloud/0019 was asked three times on 2026-10-22 and 23 under its
        one title, so three amendments read as one question asked again."""
        f = dict(kit="crew", number=31, title="crew raises six cards at fixed points of its process", opening="Amended 2026-10-24: x.",
                 text=RECORD, amendment="a card asked again says what changed, a landing's approval stands through taking main in, "
                                        "and an amendment's card is titled by the amendment")
        c = built.record_card(f)["card"]
        assert c["title"] == ("Accept an amendment to record 0031 in crew: a card asked again says what changed, a landing's approval "
                              "stands through taking main in, and…")
        assert len(c["title"]) <= built.TITLE and c["approve"]["action"] == "Accept record 0031"
        c = built.record_card(dict(f, amendment="the deployer's host is deneb", alternatives={
            "rules": ["deploy.9"], "other": "mac-studio", "text": "## Where\n\ndeploy.9", "recommended": "accept"}))["card"]
        assert c["title"] == "An amendment to record 0031 in crew: the deployer's host is deneb"


# crew record (briefs.15, record 0031 §1): the record's facts read from its Markdown at a commit, whether the file holds
# the status recorded, the alternatives a rule decided between, the refusals made before anything is read, and the raise
# on the act's stand-in.
MADR = """---
number: 32
title: switchboard runs GitHub's workflows itself
status: proposed
date: 2026-10-16
---

# switchboard runs GitHub's workflows itself

Status: proposed to the user on 2026-10-16, as `briefs.15` has it; accepted only on their yes.

Deciders: the user, in the design talk (“I don't want a fleet”); wrnl-design.

## Context and problem statement

The runners cost. A fleet costs more.

## Decision outcome

Switchboard runs them.
"""
ACCEPTED = (MADR.replace("status: proposed", "status: accepted")
            .replace("Status: proposed to the user on 2026-10-16, as `briefs.15` has it; accepted only on their yes.",
                     "Status: accepted by the user on 2026-10-17, on their card."))
AMENDED = ACCEPTED + "\n- **Rented.** The runners are rented by the hour. Status: proposed to the user on 2026-10-18, as `briefs.15` has it; accepted only on their yes.\n"
ALTERNATIVES = """---
rules: ops.3, ops.7
other: switchboard runs the workflows itself
recommended: loosen
---

## Where your rules decided

ops.3 (prefer managed services) chose a CodeBuild fleet.
"""


def recorded(text, status, before=None, alternatives=None):
    return plan.record_facts("switchboard-kit", 32, text, status, before, alternatives)


def heard(asserted_by="user", grade="verified", uuid="u-32", reason=None):
    """A verdict on the user's yes in the design agent's transcript, as transcript.check gives it."""
    if grade == "unverified":
        return transcript.unverified(reason)
    return transcript.Verdict(grade, raw=b'{"type": "user"}', n=4, value={"uuid": uuid} if uuid else {},
                              asserted_by=asserted_by if grade == "verified" else "unknown")


SETTLED = "crew records record 0032 in switchboard-kit as settled in no pane"
TO_CARD = "run crew record switchboard-kit 32 --proposed without --settled-in-pane, and the user answers on its card"


class TestRecordCommand:
    def test_a_record_proposed_is_put_on_its_card_in_its_own_words_with_the_users_own(self):
        f = recorded(MADR, "proposed")
        assert (f["title"], f["opening"], f["quoted"]) == ("switchboard runs GitHub's workflows itself", "The runners cost. A fleet costs more.",
                                                           ["I don't want a fleet"])
        assert f["text"].startswith("# switchboard runs GitHub's workflows itself") and "status: proposed" not in f["text"]
        assert f["amendment"] is None
        b = built.record_card(f)
        assert b["key"] == "record/switchboard-kit/0032" and re.fullmatch(plan.RECORD_KEY, b["key"])
        assert (b["card"]["kind"], b["card"]["approve"]["risk"], b["card"]["approve"]["reversible"]) == ("approve", "low", True)
        assert b["card"]["summary"] == "The runners cost. A fleet costs more.\n\nYour own words, recorded as your decision: “I don't want a fleet”"

    def test_a_record_a_rule_decided_is_a_choice_its_alternatives_file_on_its_face_before_the_record(self):
        f = recorded(MADR, "proposed", alternatives=ALTERNATIVES)
        assert f["alternatives"] == {"rules": ["ops.3", "ops.7"], "other": "switchboard runs the workflows itself", "recommended": "loosen",
                                     "text": "## Where your rules decided\n\nops.3 (prefer managed services) chose a CodeBuild fleet."}
        c = built.record_card(f)["card"]
        assert (c["kind"], c["recommendedIds"], [o["id"] for o in c["options"]]) == ("choice", ["loosen"], ["loosen", "accept", "back"])
        assert [a["lines"][0] for a in c["artifacts"]] == ["## Where your rules decided", "# switchboard runs GitHub's workflows itself"]
        unrecommended = recorded(MADR, "proposed", alternatives=ALTERNATIVES.replace("recommended: loosen\n", ""))
        assert built.record_card(unrecommended)["card"]["recommendedIds"] == ["accept"]

    def test_a_status_the_file_does_not_hold_is_refused_naming_what_it_holds(self):
        with pytest.raises(crew.Refusal, match="crew refuses record 0032 in switchboard-kit as accepted: its file on main says proposed"):
            recorded(MADR, "accepted")
        with pytest.raises(crew.Refusal, match="as proposed: its file on main says accepted. Commit it proposed"):
            recorded(ACCEPTED, "proposed")
        with pytest.raises(crew.Refusal, match="as rejected: its file on main says no status in its frontmatter"):
            recorded(MADR.split("---\n", 2)[2], "rejected")
        assert recorded(ACCEPTED, "accepted", before=MADR)["opening"] == "The runners cost. A fleet costs more."

    def test_an_amendment_is_proposed_while_marked_and_accepted_or_rejected_once_its_mark_is_gone(self):
        f = recorded(AMENDED, "proposed", before=ACCEPTED)
        assert (f["opening"], f["amendment"]) == ("- **Rented.** The runners are rented by the hour.", "Rented")
        with pytest.raises(crew.Refusal, match="its file on main says accepted, with an amendment still marked proposed"):
            recorded(AMENDED, "accepted", before=ACCEPTED)
        taken = AMENDED.replace(" Status: proposed to the user on 2026-10-18, as `briefs.15` has it; accepted only on their yes.", "")
        assert recorded(taken, "accepted", before=AMENDED) and recorded(ACCEPTED, "rejected", before=AMENDED)
        with pytest.raises(crew.Refusal, match="as rejected: its file on main says accepted"):
            recorded(ACCEPTED, "rejected", before=MADR)

    @pytest.mark.parametrize("words, said", [
        ("Amended 2026-10-22: what “no row worse than before” and “every row added ok” read. Eight deploys failed their suite.",
         "what no row worse than before and every row added ok read"),
        ("Amended 2026-10-23: the deployer's host is deneb. The user chose it on the design agent's card.", "the deployer's host is deneb"),
        ("Amended 2026-10-23: a break-glass deploy is known to the deployer as a deploy is. On 2026-10-23 ops deployed the box.",
         "a break-glass deploy is known to the deployer as a deploy is")])
    def test_each_amendment_of_one_record_titles_its_card_by_its_own_first_words(self, words, said):
        """record/swancloud/0019's three amendments of 2026-10-22 and 23, each a paragraph that opens with its proposed
        mark as the design agent writes them, asked under the record's one title until record 0031 as amended 2026-10-24."""
        mark = "Status: proposed to the user on 2026-10-23, as `briefs.15` has it; accepted only on their yes."
        f = recorded(ACCEPTED + f"\n{mark} {words.replace('“', '').replace('”', '')}\n", "proposed", before=ACCEPTED)
        assert f["amendment"] == said
        assert built.record_card(f)["card"]["title"] == f"Accept an amendment to record 0032 in switchboard-kit: {said}"

    def test_an_amendment_with_no_words_of_its_own_is_refused_and_nothing_raised(self):
        mark = "Status: proposed to the user on 2026-10-23, as `briefs.15` has it; accepted only on their yes."
        with pytest.raises(crew.Refusal, match="it has no words of its amendment. Nothing is raised."):
            recorded(ACCEPTED + f"\n{mark} Amended 2026-10-23:\n", "proposed", before=ACCEPTED)

    @pytest.mark.parametrize("alternatives, said", [
        ("## Where\n\nops.3", "their frontmatter names no rules that decided, as rules: <rule ids, separated by commas>"),
        ("---\nrules: ops.3\n---\n\n## Where", "their frontmatter names no other path, as other: <the path the rules ruled out>"),
        ("---\nrules: ops.3\nother: x\nrecommended: both\n---\n\n## Where", "their frontmatter recommends both, where it takes loosen or accept"),
        ("---\nrules: ops.3\nother: x\n---\n", "the file holds nothing under its frontmatter for the card")])
    def test_alternatives_crew_cannot_put_on_the_card_are_refused_and_nothing_raised(self, alternatives, said):
        with pytest.raises(crew.Refusal) as e:
            recorded(MADR, "proposed", alternatives=alternatives)
        assert str(e.value) == f"crew refuses the alternatives for record 0032 in switchboard-kit: {said}. Nothing is raised."

    @pytest.mark.parametrize("kit, n, status, more, said", [
        ("flywheel-next", 32, "proposed", {}, "wrnl's main level runs on mac-studio, and the teams file keeps no flywheel-next there, so crew can't read its records"),
        ("atlas-kit", 0, "proposed", {}, "a record's number is its one to four digits, not 0"),
        ("atlas-kit", 21, "accepted", {"settled_in_pane": True}, "--settled-in-pane and --alternatives go with --proposed"),
        ("atlas-kit", 21, "rejected", {"alternatives": "a.md"}, "--settled-in-pane and --alternatives go with --proposed"),
        ("atlas-kit", 21, "proposed", {"settled_in_pane": True, "alternatives": "a.md"}, "a record settled in the pane raises no card"),
        ("atlas-kit", 21, "proposed", {"settled_in_pane": True}, "--settled-in-pane needs --excerpt"),
        ("atlas-kit", 21, "proposed", {"settled_in_pane": True, "excerpt": " "}, "--settled-in-pane needs --excerpt"),
        ("atlas-kit", 21, "proposed", {"excerpt": "Yes, accept 21"}, "--excerpt goes with --settled-in-pane")])
    def test_a_kit_its_main_level_host_keeps_none_of_or_flags_that_do_not_go_together_are_refused_reading_nothing(self, kit, n, status, more, said):
        a = argparse.Namespace(**dict(dict(kit=kit, number=n, status=status, settled_in_pane=False, excerpt=None, alternatives=None,
                                           label="wrnl"), **more))
        with pytest.raises(crew.Refusal, match=re.escape(said)):
            plan.record_status(FLEET, a)

    def test_the_users_yes_in_the_callers_own_pane_settles_the_record(self):
        assert plan.settled_refusal(32, "switchboard-kit", heard()) is None
        assert plan.settled_refusal(32, "switchboard-kit", heard(uuid=None)) is None

    @pytest.mark.parametrize("caller", ["wrnl-design", "wrnl-planner", "wrnl-operator", "swb-1-conductor", "madswan-design", "chuck@mac-studio"])
    def test_no_caller_is_refused_by_who_it_is_the_users_yes_read_in_its_own_transcript(self, monkeypatch, caller):
        """roles.2: crew records who ran it and in which session, and refuses no caller; the words are still read."""
        asked = []
        monkeypatch.setattr(crew, "this_host", lambda: FLEET["drives"]["wrnl"]["machine"])
        monkeypatch.setenv("CREW_AGENT", caller)
        monkeypatch.setattr(plan.CardActs, "heard", lambda self, words: asked.append(words) or (heard(), "s-9"))
        a = argparse.Namespace(kit="switchboard-kit", number=32, status="proposed", settled_in_pane=True, excerpt="Yes, accept 32",
                               alternatives=None, label="wrnl")
        monkeypatch.setattr(plan, "record_read", lambda *args: plan.fail("read in the kit's checkout"))
        with pytest.raises(crew.Refusal, match="^read in the kit's checkout$"):
            plan.record_status(FLEET, a)
        assert asked == ["Yes, accept 32"]

    @pytest.mark.parametrize("v, words", [
        (heard(grade="refused"), "the words are not in a record your session received; only the user's own words settle a "
                                 "record, quoted as they wrote them in your pane, never your own"),
        (heard("agent:swancloud-planner"), "the words are swancloud-planner's, passed on with crew tell, and not the user's; "
                                           "tell swancloud-planner that the user settles a record in your pane or on its card"),
        (heard("crew"), "the words are crew's own message, not the user's"),
        (heard("tool"), "the words are a tool's output, not the user's"),
        (heard(grade="found"), "the words are in a record of your transcript crew can't read as anyone's, so it can't tell they are the user's"),
        (heard(grade="unverified", reason="session s-9 is on deneb, not mac-studio"),
         "crew can't read your session's transcript, so it can't tell the words are the user's: session s-9 is on deneb, not mac-studio")])
    def test_words_crew_does_not_read_as_the_users_are_refused_naming_who_said_them_and_sent_to_the_card(self, v, words):
        assert plan.settled_refusal(32, "switchboard-kit", v) == f"{SETTLED}: {words}; {TO_CARD}"

    def test_the_records_card_is_raised_in_the_design_agents_name_changed_at_a_new_commit_and_followed_once_answered(self, capsys):
        from test_card_commands import Acts, MATCHED, POSTED
        where, f = ("/kit/main", "github.com/WrenleyGroup/switchboard-kit"), recorded(MADR, "proposed")
        acts = Acts({"match_area": (MATCHED, None), "post_request": (POSTED, None)}, caller="wrnl-design")
        assert plan.raise_record(None, "wrnl", f, where, "Revised at abc1234: x", acts) == "req_c1"
        sent = acts.calls[1][1]
        assert (acts.names, sent["idempotencyKey"], sent["session"]["label"]) == (["wrnl-design"], "record/switchboard-kit/0032@wrnl", "wrnl-design")
        assert acts.emitted[0]["On"] == ["record/switchboard-kit/0032"] and acts.told == []
        held = [dict(Act="card.post", Key="record/switchboard-kit/0032", By="wrnl-design", Card="req_c1")]
        acts = Acts({"get_request": ({"status": "pending", "version": 2}, None), "update_request": ({"version": 3}, None)}, entries=held,
                    caller="wrnl-design")
        assert plan.raise_record(None, "wrnl", f, where, "Revised at def5678: ops.3 loosened", acts) == "req_c1"
        assert acts.calls[1][0] == "update_request" and acts.calls[1][1]["changeNote"] == "Revised at def5678: ops.3 loosened"
        assert capsys.readouterr().out.splitlines()[-1] == "card record/switchboard-kit/0032: req_c1 changed, now version 3"
        acts = Acts({"get_request": ({"status": "answered", "version": 3}, None), "ack_answer": ({"version": 4}, None),
                     "match_area": (MATCHED, None), "post_request": (dict(POSTED, requestId="req_c2"), None)}, entries=held, caller="wrnl-design")
        assert plan.raise_record(None, "wrnl", f, where, "Revised at 9ab0123: ops.7 loosened", acts) == "req_c2"
        assert acts.calls[1] == ("ack_answer", {"requestId": "req_c1", "name": "wrnl-design", "expectedVersion": 3,
                                                "outcome": "Revised at 9ab0123: ops.7 loosened"})
        assert (acts.calls[3][1]["idempotencyKey"], acts.calls[3][1]["follows"]) == ("record/switchboard-kit/0032@wrnl:2", "req_c1")
        # rail-cards "A record revised after the user's note": the card that follows says first what they answered
        assert re.match(r"You answered the card before this one, by [0-9-]+ [0-9:]+ UTC: crew holds no record of what you answered\. "
                        r"Since then: revised at 9ab0123: ops\.7 loosened\.\n\n", acts.calls[3][1]["summary"])

    def test_the_sweeps_raise_of_a_record_posts_it_again_from_its_record_saying_an_older_copy_was_lost(self, monkeypatch):
        """rail-cards, "A record's card left on the host the main level left": the record read with status proposed on
        the kit's main, as crew record reads it, and its card posted in the design agent's name; one raised with
        alternatives refused naming the command that raises it again, nothing read or posted."""
        from test_card_commands import Acts, MATCHED, POSTED
        where, reads = ("/kit/main", "github.com/WrenleyGroup/switchboard-kit"), []

        def read(fleet, label, kit, number, status, alternatives=None):
            reads.append((label, kit, number, status, alternatives))
            return recorded(MADR, status), where, "abc1234" + "0" * 33, "switchboard runs GitHub's workflows itself"
        monkeypatch.setattr(plan, "record_read", read)
        row = dict(label="wrnl", key="record/switchboard-kit/0032", group="records", alternatives=False, dead="req_c0")
        acts = Acts({"match_area": (MATCHED, None), "post_request": (POSTED, None)}, caller="wrnl-design")
        assert plan.raise_record_again(None, row, acts) == "req_c1"
        assert reads == [("wrnl", "switchboard-kit", 32, "proposed", None)]
        sent = next(a for t, a in acts.calls if t == "post_request")
        assert (acts.names, sent["idempotencyKey"]) == (["wrnl-design"], "record/switchboard-kit/0032@wrnl")
        assert sent["summary"] == f"{built.DEAD}\n\n" + built.record_card(recorded(MADR, "proposed"))["card"]["summary"]
        acts = Acts({}, caller="wrnl-design")
        with pytest.raises(crew.Refusal) as e:
            plan.raise_record_again(None, dict(row, alternatives=True), acts)
        assert str(e.value) == ("crew keeps no copy of record 0032's alternatives, so wrnl-design raises it again with "
                                "crew record switchboard-kit 32 --proposed --alternatives <file>")
        assert (acts.calls, len(reads)) == ([], 1)

    def test_a_card_pending_you_ended_already_is_recorded_closed_and_followed_never_changed_or_closed_again(self, capsys):
        from test_card_commands import Acts, MATCHED, POSTED
        where, f = ("/kit/main", "github.com/WrenleyGroup/switchboard-kit"), recorded(MADR, "proposed")
        held = [dict(Act="card.post", Key="record/switchboard-kit/0032", By="wrnl-design", Card="req_c1")]
        for status, state, follows in (("resolved", "closed", "req_c1"), ("closed", "closed", "req_c1"), ("cancelled", "withdrawn", None),
                                       ("expired", "withdrawn", None)):
            acts = Acts({"get_request": ({"status": status, "version": 4}, None), "match_area": (MATCHED, None),
                         "post_request": (dict(POSTED, requestId="req_c2"), None)}, entries=held, caller="wrnl-design")
            assert plan.raise_record(None, "wrnl", f, where, "Revised at 9ab0123: ops.7 loosened", acts) == "req_c2"
            assert [c[0] for c in acts.calls] == ["get_request", "match_area", "post_request"]
            assert (acts.emitted[0]["Act"], acts.emitted[0]["State"], acts.emitted[0]["Outcome"]) == ("card.close", state, plan.ENDED_ELSEWHERE)
            assert acts.calls[2][1]["idempotencyKey"] == "record/switchboard-kit/0032@wrnl:2"
            assert acts.calls[2][1].get("follows") == follows
        for status in ("resolved", "closed"):
            acts = Acts({"get_request": ({"status": status, "version": 4}, None)}, entries=held, caller="wrnl-design")
            assert plan.row_card_close(None, "wrnl", "wrnl-design", "record/switchboard-kit/0032", outcome="Accepted", acts=acts) == "req_c1"
            assert [c[0] for c in acts.calls] == ["get_request"]
            assert (acts.emitted[0]["State"], acts.emitted[0]["Outcome"]) == ("closed", plan.ENDED_ELSEWHERE)

    def test_a_record_accepted_or_rejected_closes_its_card_under_either_key_form(self, capsys):
        """swancloud's record 0029, rejected on 2026-10-22 by crew record, whose card the design agent had posted
        before record 0031 under record/swancloud/0029/5eba218 stayed open: crew record closes each card its design
        agent holds open under the record's key or the key with the commit after it, and none of another record's."""
        from test_card_commands import Acts
        held = [dict(Act="card.post", Key="record/switchboard-kit/0032/5eba218", By="wrnl-design", Card="req_c0"),
                dict(Act="card.post", Key="record/switchboard-kit/0031/abc1234", By="wrnl-design", Card="req_c9"),
                dict(Act="card.post", Key="record/switchboard-kit/0032/def5678", By="wrnl-design", Card="req_c8"),
                dict(Act="card.close", Key="record/switchboard-kit/0032/def5678", By="wrnl-design", Card="req_c8"),
                dict(Act="card.post", Key="record/switchboard-kit/0032", By="wrnl-design", Card="req_c1")]
        acts = Acts({"get_request": ({"status": "pending", "version": 2}, None)}, entries=held, caller="wrnl-design")
        assert plan.record_card_close(None, "wrnl", "wrnl-design", "record/switchboard-kit/0032", "Rejected at 447980b", acts) == ["req_c0", "req_c1"]
        assert [(e["Act"], e["On"], e["Card"], e["Key"], e["State"], e["Outcome"]) for e in acts.emitted] == [
            ("card.close", ["record/switchboard-kit/0032"], "req_c0", "record/switchboard-kit/0032/5eba218", "withdrawn", "Rejected at 447980b"),
            ("card.close", ["record/switchboard-kit/0032"], "req_c1", "record/switchboard-kit/0032", "withdrawn", "Rejected at 447980b")]
        acts = Acts(entries=held[1:4], caller="wrnl-design")
        assert plan.record_card_close(None, "wrnl", "wrnl-design", "record/switchboard-kit/0032", "Accepted at 447980b", acts) == []
        assert (acts.calls, capsys.readouterr().out.splitlines()[-1]) == (
            [], "card record/switchboard-kit/0032: wrnl-design holds none open on this host, so none is closed")


class TestPickedUp:
    """mac-studio's run record of 2026-10-19 (signal 2026-10-19-swancloud-ops-5b7775dd/01): the user approved
    deploy/mac-studio's card, its deploy recorded a step that is the user's, and crew posted op/mac-studio/1's card
    following the deploy's card, which Pending You then resolved. The deploy's end was refused "This request is already
    closed.", and the offer of d35fbf2 went to the resolved card as a change, refused "This was already answered"."""
    OWNER, WHERE = "swancloud-ops", ("/kit/main", "github.com/agentplot/swancloud")
    STEP = dict(env="mac-studio", n=1, text="restart crew's teams on mac-studio", doer="user", held=False, gate=None, follows="req_d1")
    OFFER = dict(env="mac-studio", head="d35fbf2" + "0" * 33, base="97e54d5" + "0" * 33,
                 landings=[{"pr": 48, "subject": "A deploy card resolved under its step card reads closed"}],
                 notes=None, steps=[], before=[{"env": "deneb", "policy": "manual"}], after=[])

    def held(self, entries, acts):
        """The run record after an act: what it held, and each entry the act emitted, as record.emit writes it."""
        return entries + [dict({k: v for k, v in e.items() if k not in ("by", "label", "refused")}, By=e["by"],
                               **({"Refused": e["refused"]} if "refused" in e else {})) for e in acts.emitted]

    def test_a_deploy_card_picked_up_by_its_steps_card_then_the_deploys_end_and_the_next_offer_to_that_environment(self):
        from test_card_commands import Acts, MATCHED, POSTED
        entries = [dict(Act="card.post", Key="land/b48", By="crw-2-conductor", Card="req_l48"),
                   dict(Act="bolt.land", On=["bolt/b48"], Head=self.OFFER["head"]),
                   dict(Act="card.close", Card="req_l48", Key="land/b48", By="crw-2-conductor", State="closed"),
                   dict(Act="card.post", Key="deploy/mac-studio", By=self.OWNER, Card="req_d1")]
        acts = Acts({"match_area": (MATCHED, None), "post_request": (dict(POSTED, requestId="req_s1"), None),
                     "get_request": ({"status": "resolved", "version": 5}, None)}, entries=entries, caller=self.OWNER)
        assert plan.row_card_change(None, "swancloud", self.OWNER, built.step_card, self.STEP, "x", self.WHERE, acts) == "req_s1"
        assert acts.calls[2] == ("get_request", {"requestId": "req_d1", "name": self.OWNER})
        assert [(e["Act"], e["Card"], e["Key"], e.get("State"), e.get("Outcome")) for e in acts.emitted] == [
            ("card.post", "req_s1", "op/mac-studio/1", None, None), ("card.close", "req_d1", "deploy/mac-studio", "closed", plan.FOLLOWED)]
        entries = self.held(entries, acts)
        assert built.card_under(entries, "deploy/mac-studio", self.OWNER) is None

        acts = Acts({"get_request": ({"status": "resolved", "version": 5}, None),
                     "cancel_request": (None, "This request is already closed.")}, entries=entries, caller=self.OWNER)
        assert plan.row_card_close(None, "swancloud", self.OWNER, "deploy/mac-studio",
                                   outcome="Deployed 97e54d5 to mac-studio: machine ok, suite ok.", acts=acts) is None
        assert acts.calls == [] and acts.emitted == []

        follows = built.follows_of("deploy", {"env": "mac-studio", "head": self.OFFER["head"]}, entries, self.OWNER)
        assert follows is None
        acts = Acts({"match_area": (MATCHED, None), "post_request": (dict(POSTED, requestId="req_d2"), None),
                     "update_request": (None, "This was already answered; follow up with reply_in_thread.")},
                    entries=entries, caller=self.OWNER)
        assert plan.row_card_change(None, "swancloud", self.OWNER, built.deploy_card, dict(self.OFFER, follows=follows),
                                    "Now d35fbf2", self.WHERE, acts) == "req_d2"
        assert [t for t, _ in acts.calls] == ["match_area", "post_request"]
        assert acts.calls[1][1]["idempotencyKey"] == "deploy/mac-studio@swancloud:2" and "follows" not in acts.calls[1][1]
        entries = self.held(entries, acts)
        assert built.card_under(entries, "deploy/mac-studio", self.OWNER) == "req_d2"


class TestBatch:
    def test_six_units_named_with_their_bolts_and_paragraphs_as_prose_and_one_link_to_its_session(self):
        b = built.batch_card(dict(n=2, previous=1, units=BATCH_UNITS, link="http://mac-studio:19432"))
        c, back = b["card"], b["card"]["context"]["background"]
        assert b["key"] == "batch/2" and (c["kind"], c["intent"]) == ("fyi", "tell")
        assert back.startswith("Read it all in one crit reading: http://mac-studio:19432\n\n")
        for u in BATCH_UNITS:
            assert f"{u['unit']} ({u['bolt']})\n{u['paragraph']}" in back
        assert "```" not in back and "reaches the planner as your words, who hands it on to the unit's work" in back
        assert c["context"]["links"] == [{"label": "Read batch 2", "url": "http://mac-studio:19432"}]
        assert [a for a in c["artifacts"] if a["kind"] == "url"] == [{"kind": "url", "title": "Read batch 2", "ref": "http://mac-studio:19432"}]

    def test_its_title_is_what_the_batch_is_about_and_its_body_opens_with_what_it_asks(self):
        c = built.batch_card(dict(n=7, previous=6, units=BATCH_UNITS[:4], link="http://mac-studio:19432"))["card"]
        assert c["title"] == "The deployer holds at a failure, questions reach you and cards reach you (batch 7)"
        assert c["summary"].startswith("4 changes to read, nothing to approve, since batch 6.\n\ntenant-zones · u1: What u1 does")

    def test_a_batch_cards_summary_holds_each_units_paragraph_as_prose_and_the_reviewers_summary_rides_the_face_as_markdown(self):
        c = built.batch_card(dict(n=7, previous=6, units=BATCH_UNITS[:4], link="http://mac-studio:19432"))["card"]
        md = c["artifacts"][0]
        assert (md["kind"], md["lang"], md["title"]) == ("code", "markdown", "The reviewer's summary")
        assert md["lines"][:3] == ["**tenant-zones · u1**", "", "What u1 does, in the reviewer's words. It does it well."]
        assert "**" not in c["summary"] and "`" not in c["summary"]

    def test_a_change_too_long_for_the_summary_ends_at_the_last_whole_sentence_and_the_background_holds_every_paragraph(self):
        long = [dict(u, paragraph=" ".join(f"Sentence {k} of {u['unit']} says a little more." for k in range(8))) for u in BATCH_UNITS]
        c = built.batch_card(dict(n=8, previous=7, units=long, link=None))["card"]
        assert len(c["summary"]) <= 400 and c["summary"].endswith("says a little more.")
        assert all(u["paragraph"] in c["context"]["background"] for u in long)

    def test_a_review_card_carries_the_reviewers_paragraph_in_its_words(self):
        c = built.batch_card(dict(n=3, previous=2, units=BATCH_UNITS[:1], link=None))["card"]
        assert BATCH_UNITS[0]["paragraph"] in c["summary"]

    PAGE = '{"name": "spike", "kind": "page", "address": "https://example.test/spike"}'
    DEMO = '{"name": "demo", "kind": "preview", "branch": "bolt/y", "revision": "abc1234"}'

    def test_each_units_made_lines_are_under_its_paragraph_on_the_face_and_in_the_details(self):
        """rail-cards "A spike recorded by a code stage", "A thing that must run" and "Nothing recorded" (record 0043):
        the lines as written, under their unit, and how to bring a thing that must run up, in the user's words."""
        units = [dict(BATCH_UNITS[0], made=[["code", [self.PAGE, self.DEMO]]]), BATCH_UNITS[1]]
        c = built.batch_card(dict(n=7, previous=6, units=units, link=None))["card"]
        face, back = c["artifacts"][0]["lines"], c["context"]["background"]
        spike = "- `code`: spike, page, at https://example.test/spike"
        demo = "- `code`: demo, preview, brought up from bolt/y at abc1234; write on this card naming u1/demo to bring it up"
        assert face[face.index("**tenant-zones · u1**"):face.index("**tenant-zones · u2**")] == [
            "**tenant-zones · u1**", "", BATCH_UNITS[0]["paragraph"], "", spike, demo, ""]
        assert f"u1 (tenant-zones)\n{BATCH_UNITS[0]['paragraph']}\n{spike}\n{demo}\n\nu2 (tenant-zones)" in back
        assert back.endswith(built.TRY) and face[-1] == built.TRY
        assert built.TRY == ("To try it running, write on this card naming it; it is put away when you write that you are "
                             "done, or when this card closes.")
        assert not any(a["kind"] == "url" and "example.test" in a["ref"] for a in c["artifacts"])

    @pytest.mark.parametrize("p, said", [
        ({"head": "abc1234", "host": "deneb", "state": "asked"}, "it is asked of the runner on deneb"),
        ({"head": "abc1234", "host": "deneb", "state": "held"}, "it waits for room on deneb"),
        ({"head": "abc1234", "name": "crew-a", "state": "starting", "addresses": {"web": "http://w"}}, "coming up at web http://w; it lands nothing"),
        ({"head": "abc1234", "host": "deneb", "state": "failed"}, "it could not be brought up: sluice on deneb lists it failed"),
        ({"head": "abc1234", "host": "deneb", "state": "refused", "words": "no [branches] table names unit/a."},
         "it could not be brought up: no [branches] table names unit/a"),
        ({"head": "abc1234", "host": "deneb", "state": "unlisted"}, "sluice on deneb no longer lists it"),
        ({"head": "abc1234", "why": "deneb's runner can't be read"}, "it could not be brought up: deneb's runner can't be read")])
    def test_a_lines_preview_says_what_the_runner_reports_of_it(self, p, said):
        """rail-cards "A line naming a branch sluice does not land" and the states under a batch line (Decision 4)."""
        assert built.made_said("u1", [["code", [self.DEMO]]], {"demo": p}) == [
            f"- `code`: demo, preview, brought up from bolt/y at abc1234; {said}"]

    def test_a_batch_whose_units_made_nothing_says_nothing_of_made_things(self):
        c = built.batch_card(dict(n=7, previous=6, units=[dict(u, made=[]) for u in BATCH_UNITS[:2]], link=None))["card"]
        assert built.batch_card(dict(n=7, previous=6, units=BATCH_UNITS[:2], link=None))["card"] == c
        assert "write on this card" not in c["context"]["background"] and "`code`" not in "\n".join(c["artifacts"][0]["lines"])

    def test_a_durable_thing_alone_says_nothing_of_bringing_one_up(self):
        c = built.batch_card(dict(n=7, units=[dict(BATCH_UNITS[0], made=[["code", [self.PAGE]]])], link=None))["card"]
        assert built.TRY not in c["context"]["background"]

    def test_the_raise_reads_each_units_lines_from_its_bolts_host_and_a_silent_host_is_named(self, capsys):
        """rail-cards "A batch's card carries what each unit's stages recorded as made" with a host that does not
        answer (read.3): one read a host, a silent one said on standard error, its units carrying none, nothing
        refused; a line's preview the runner's report of crew's ask of it on the unit's host."""
        import runner
        status = {"name": "crew-z1", "branch": "bolt/y", "revision": "abc1234", "state": "up", "addresses": {"web": "http://w"}}
        launch = plan.Rec("Request", runner.request_fields(1, "launch", "unit/z1", dict(
            Repo="atlas-kit", Kind="change", Name="z1", Base="bolt/atl-1", Priority=1, Intent="wrnl/atl-1", Recipient="wrnl/planner",
            Brief="Build z1."), "2026-11-08T11:00:00Z", "wrnl-dispatch"))
        ask = plan.Rec("Request", runner.request_fields(2, "preview", "unit/z1", runner.preview_fields(
            "mac-studio", "atlas-kit", "bolt/y", "abc1234"), "2026-11-08T12:00:00Z", "wrnl-planner"))
        files = {"runner.rec": plan.Plan(runner.RUNNER + "\nHost: mac-studio\nVersion: 0.6.0\nSince: 2026-11-08T11:00:00Z\n"),
                 "previews.rec": plan.Plan(runner.PREVIEWS + f"\nRequest: 2\nOutcome: done\nStatus: {json.dumps(status)}\n"
                                                             "Listed: yes\nAt: 2026-11-08T12:03:00Z\n")}
        acts = ReadingActs(made={"mac-studio": {"made": {"z1": [["code", [self.DEMO]]]}}},
                           run=([launch, ask], {"mac-studio": runner.host_read("wrnl", "mac-studio", "5" * 40, files, {})}))
        facts = dict(n=7, previous=None, link=None, units=[
            dict(unit="x1", bolt="swb-1", subject="x", paragraph="X."), dict(unit="z1", bolt="atl-1", subject="z", paragraph="Z."),
            dict(unit="y1", bolt="swb-2", subject="y", paragraph="Y."), dict(unit="w1", bolt="gone-9", subject="w", paragraph="W.")])
        assert plan.batch_made(FLEET, "wrnl", facts, acts) == {"2": "up"}
        assert acts.read == [("chuck-herdr-alpha", ["x1", "y1"]), ("mac-studio", ["z1"])]
        assert [u.get("made") for u in facts["units"]] == [None, [["code", [self.DEMO]]], None, None]
        up = {"host": "mac-studio", "head": "abc1234", "at": "2026-11-08T12:03:00Z", "state": "up", "name": "crew-z1",
              "addresses": {"web": "http://w"}}
        assert facts["units"][1]["up"] == {"demo": up}
        err = capsys.readouterr().err
        assert "batch 7's card carries nothing w1 made: no runner has reported taking bolt gone-9's work yet" in err
        assert ("batch 7's card carries nothing x1 and y1 made this raise: chuck-herdr-alpha did not answer (ssh: connect "
                "to host chuck-herdr-alpha port 22: Operation timed out)") in err
        lines = built.batch_card(facts)["card"]["artifacts"][0]["lines"]
        assert "- `code`: demo, preview, brought up from bolt/y at abc1234; up at web http://w; it lands nothing" in lines


class TestWords:
    def test_prose_keeps_the_documents_words_its_paragraphs_and_cuts_at_whole_sentences(self):
        assert built.prose("The **first** `thing`.  It  runs.\n\nA second  paragraph.") == "The first thing. It runs.\n\nA second paragraph."
        assert built.prose("One short. Two is a longer sentence than fits.", 20) == "One short."
        assert built.prose("A first sentence far longer than the budget it is given.", 20) == "A first sentence…"

    def test_a_list_is_one_thing_a_line_of_at_most_forty_a_long_name_wrapped_at_its_hyphens(self):
        lines = built.lines_of(["the-doctor-shows-the-hosts-pending-you-sign-in-at-last", ("1  a step", "you, after the deploy")])
        assert lines == ["the-doctor-shows-the-hosts-pending-", "  you-sign-in-at-last", "1  a step", "   you, after the deploy"]
        assert max(len(l) for l in lines) <= 40

    def test_no_card_of_crews_asks_a_question_in_words(self):
        cards_built = [landing()["card"], deploy()["card"], built.batch_card(dict(n=2, units=BATCH_UNITS, link=None))["card"],
                       built.record_card(dict(kit="k", number=1, title="t", opening="o.", text="r"))["card"],
                       built.step_card(dict(env="srv", n=1, text="do it", doer="user", held=False))["card"],
                       built.step_card(dict(env="srv", n=2, text="do it", doer="ops", held=True))["card"],
                       TestStep().gate(why="A why. " * 60)["card"]]
        assert not [c["title"] for c in cards_built if words_asked(c)]
        assert all(len(c["summary"]) <= 400 and 8 <= len(c["title"]) <= 140 for c in cards_built)

    def test_no_card_carries_a_path_but_a_steps_command(self):
        texts = json.dumps([landing()["card"], deploy()["card"]])
        assert "/Users/" not in texts and "~/" not in texts


class TestActDecisions:
    def test_the_line_that_adopts_a_card_and_whom_it_is_told_to(self):
        assert built.adopt_line("req_abc", "wrnl-ops") == "call get_request (requestId req_abc, name wrnl-ops)"
        assert built.told_to("wrnl-ops", "chuck@mac-studio") == "wrnl-ops"
        assert built.told_to("wrnl-planner", "wrnl-planner") is None

    @pytest.mark.parametrize("key, obj", [("proposal/4", "proposal/4"), ("batch/7", "batch/7"), ("land/b1", "bolt/b1"),
                                          ("deploy/srv", "env/srv"), ("op/srv/2", "env/srv"), ("record/crew/0031", "record/crew/0031"),
                                          ("record/crew/0029/e6fa15f", "record/crew/0029"), ("record/crew/0029/x", None),
                                          ("land/b1/abc1234", None), ("agent-note", None), ("verify/x/20261007-1412", None)])
    def test_each_of_crews_six_keys_is_recorded_on_its_rows_object_and_a_verify_report_has_none(self, key, obj):
        assert built.row_object(key) == obj

    def test_an_approval_the_user_declined_is_read_with_their_words(self):
        assert built.declined({"turn": "agent", "answer": {"approved": False, "note": {"text": "Not before Friday."}}}) == "Not before Friday."
        assert built.declined({"turn": "agent", "answer": {"approved": False}}) == ""
        assert built.declined({"turn": "agent", "answer": {"approved": True}}) is None
        assert built.declined({"turn": "you"}) is None
        assert built.declined_outcome("Not before Friday.") == "Declined: Not before Friday."

    def test_an_answered_card_is_acked_with_the_outcome_and_a_waiting_one_withdrawn(self):
        assert built.close_call({"status": "answered", "version": 3}, "req_a", "wrnl-ops", outcome="Deployed at 14:20") == (
            "ack_answer", {"requestId": "req_a", "name": "wrnl-ops", "expectedVersion": 3, "outcome": "Deployed at 14:20"}, "closed")
        assert built.close_call({"status": "pending", "version": 1}, "req_a", "wrnl-ops", reason="A newer head") == (
            "cancel_request", {"requestId": "req_a", "name": "wrnl-ops", "reason": "A newer head"}, "withdrawn")

    def test_a_card_the_user_answered_is_closed_with_the_reason_as_its_outcome_and_never_withdrawn(self):
        """rail-cards "A card the user answered is closed, never withdrawn": agentplot's land/sluice card, approved,
        closed by the sweep with a reason alone, its row gone (design Decision 4); a card still waiting is withdrawn."""
        why = "nothing waits to land on sluice's main"
        assert built.close_call({"status": "answered", "version": 3}, "req_5f", "agentplot-ops", reason=why) == (
            "ack_answer", {"requestId": "req_5f", "name": "agentplot-ops", "expectedVersion": 3, "outcome": why}, "closed")
        assert built.close_call({"status": "answered", "version": 3}, "req_5f", "agentplot-ops", outcome="Landed: a")[2] == "closed"
        assert built.close_call({"status": "pending", "version": 1}, "req_5f", "agentplot-ops", reason=why) == (
            "cancel_request", {"requestId": "req_5f", "name": "agentplot-ops", "reason": why}, "withdrawn")

    # madswan-planner's close of its batch/16 card, refused on 2026-10-26 and on every close after: the card was posted
    # under swancloud-planner's name (rail-cards "A card Pending You holds in another assistant's name is lost to its
    # owner", design Decision 6).
    HELD = "This is swancloud-planner's card; leave it. You're \"madswan-planner\": act only on the cards you posted."

    def test_a_card_held_in_another_assistants_name_is_lost_to_its_recorded_owner_alone(self):
        assert built.held_elsewhere(self.HELD, "madswan-planner") and built.lost(self.HELD, "madswan-planner")
        assert not built.held_elsewhere(self.HELD, "swancloud-planner") and not built.lost(self.HELD, "swancloud-planner")
        assert not built.lost(self.HELD), "crew's own ask, in its own name, is refused as the holder's card by design"
        for words in ["Pending You refused the close: the service is down", "This card is at version 3, not 2: read it again.",
                      "This request is already closed.", None]:
            assert not built.lost(words, "madswan-planner") and not built.held_elsewhere(words, "madswan-planner")
        assert built.lost("Not found: request:req_ea.", "madswan-planner") and built.lost("Not found: request:req_ea.")
        said = built.lost_said("batch/16", "req_ea", self.HELD)
        assert "Pending You holds it in swancloud-planner's name, not its owner's" in said

    def test_a_waiting_card_answered_in_a_conversation_is_cancelled_as_answered_there_and_closed(self):
        """plan.16: a landing said in ops's pane closes its card as answered in the conversation (Pending You's
        cancel_request answeredHere, read from its MCP schema on 2026-10-22); a card the user tapped is acked as before."""
        assert built.close_call({"status": "pending", "version": 1}, "req_a", "crw-5-conductor", outcome="Landed", here=True) == (
            "cancel_request", {"requestId": "req_a", "name": "crw-5-conductor", "reason": "Landed", "answeredHere": True}, "closed")
        assert built.close_call({"status": "answered", "version": 3}, "req_a", "crw-5-conductor", outcome="Landed", here=True) == (
            built.close_call({"status": "answered", "version": 3}, "req_a", "crw-5-conductor", outcome="Landed"))
        assert "answeredHere" not in built.close_call({"status": "pending", "version": 1}, "req_a", "crw-5-conductor", outcome="Landed")[1]

    def test_a_close_given_an_outcome_and_a_reason_acks_an_answered_card_with_the_outcome_and_withdraws_a_waiting_one_with_the_reason(self):
        both = dict(outcome="Dropped on your note", reason="Why now?")
        assert built.close_call({"status": "answered", "version": 3}, "req_a", "wrnl-planner", **both)[1]["outcome"] == "Dropped on your note"
        assert built.close_call({"status": "pending", "version": 1}, "req_a", "wrnl-planner", **both)[1]["reason"] == "Why now?"
        assert [built.close_words({"status": s}, **both) for s in ("answered", "pending")] == ["Dropped on your note", "Why now?"]

    @pytest.mark.parametrize("got, state", [
        ({"status": "resolved"}, "closed"), ({"status": "cancelled"}, "withdrawn"), ({"status": "expired"}, "withdrawn"),
        ({"status": "pending"}, None), ({"status": "snoozed"}, None), ({"status": "delegated"}, None),
        ({"status": "answered"}, None), ({"status": "closed"}, "closed"), ({}, None), (None, None), ("resolved", None)])
    def test_a_card_pending_you_resolved_reads_closed_and_one_it_cancelled_or_expired_withdrawn(self, got, state):
        """Pending You 0.35.1 ends a card as resolved, cancelled or expired, and gives no `closed` (its wake mod's
        CLOSED), which reads closed all the same: mac-studio's deploy card of 2026-10-19 was resolved by its step's
        card, which followed it."""
        assert built.ended(got) == state

    def test_a_change_carries_only_what_update_request_takes_and_a_card_posted_again_says_its_older_copy_is_dead(self):
        c = landing()["card"]
        ch = built.change_args(c, "Head is now 9ab12cd after the fix")
        assert set(ch) == {"title", "summary", "context", "artifacts", "approve", "recommendedIds", "rationale", "urgency", "blocking", "changeNote"}
        assert built.posted_again(c)["summary"].startswith("An older copy of this card was lost: dismiss it in the app.\n\n6 units land")


def test_a_picture_is_put_with_crews_own_agent(monkeypatch):
    """A card's picture is put with its content type and crew's User-Agent, never urllib's own, which Pending You's host
    refuses as a banned browser signature (403, "error code: 1010": every proposal card's picture, 2026-10-18)."""
    import urllib.request
    sent = []

    class Answer:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def urlopen(req, timeout):
        sent.append(req)
        return Answer()

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    assert plan.cards.put("https://pendingyou.test/up", b"png", "image/png") is None
    (req,) = sent
    assert req.get_method() == "PUT"
    assert req.get_header("Content-type") == "image/png"
    assert req.get_header("User-agent") == plan.cards.AGENT
    assert not req.get_header("User-agent").startswith("Python-urllib")


def test_a_row_whose_land_on_proof_was_stopped_says_so_and_that_a_send_lands_it():
    """rail-cards "A land on proof stopped" (Decision 3 of a-proven-bolt-lands-on-proof): the row says its land on proof
    was stopped, in the runner's words, and that ticked it lands on this send, no send of the user's having been spent;
    a stop of a land on a send says that send is spent, as before."""
    words = "flume refused it: a place on bolt/y is live"
    assert built.stopped_said({"stopped": ("abc1234" + "0" * 33, words), "stopped_on": "proof"}) == (
        f"Its land on proof at abc1234 was stopped, nothing of the bolt's: {words}. Ticked, it lands on this send.")
    assert built.stopped_said({"stopped": ("abc1234" + "0" * 33, words)}) == (
        f"Its last landing at abc1234 was stopped, nothing of the bolt's: {words}. Your send of it is spent: ticked again, it lands "
        "on this send.")


def waiting_batch(claim, shape, repositories, command=True, refused=None):
    """One batch of boom accept --waiting --json's boom-waiting/1 answer, in the shape boom gave on deneb on 2026-12-14."""
    name, version = claim.split("@")
    return {"shape": shape, "claim": name, "version": version, "kind": "decision", "title": f"The {name}.",
            "counts": "1 new version", "proposer": {"agent": {"provenance": "x"}}, "repositories": list(repositories),
            "refused": refused, "versions": [], "accepted": [], "closed": [], "notes": [],
            "command": f"boom accept {claim}" if command else None}


class TestClaimsCard:
    """cards.claims_card, Decision 5 of crews-design-role-keeps-each-decision-in-boom (rail-cards "The claims card gives
    each batch's accept command grouped by subject", "The claims card asks nothing and accepts nothing"): one fyi notice
    keyed claims/waiting, each batch's command or Boom's refusal grouped by subject, only the person's key accepting."""
    RULING = waiting_batch("a-hold-is-read-once@0123456789ab", "ruling", ["sluice"])
    NARRATIVE = waiting_batch("flume-runs-places@abcdef012345", "narrative", ["flume"])
    REFUSED = waiting_batch("weir-checks-and-publishes-each-schema-set@eb083fbcb6bb", "revision", [], command=False,
                            refused="weir-checks-and-publishes-each-schema-set@eb083fbcb6bb is superseded")

    def card(self, *groups, follows=None):
        return built.claims_card(dict(groups=list(groups), at="2026-12-14T10:00:00Z", follows=follows))

    def test_claims_card_is_one_notice_keyed_claims_waiting_that_asks_nothing(self):
        b = self.card((("sluice",), [self.RULING]), follows="req_c0")
        c = b["card"]
        assert b["key"] == "claims/waiting"
        assert (c["kind"], c["intent"], c["urgency"], c["follows"], c["blocking"]) == ("fyi", "tell", "whenever", "req_c0", False)
        assert not any(k in c for k in ("options", "approve", "questions", "highStakes", "recommendedIds"))

    def test_claims_card_counts_its_batches_and_subjects_and_says_only_the_key_accepts(self):
        c = self.card((("sluice",), [self.RULING, self.RULING]), (("flume",), [self.NARRATIVE]))["card"]
        assert c["title"] == "3 batches wait on you in Boom, on 2 subjects"
        assert c["summary"] == (
            "3 batches of proposals wait on your accept in Boom. Your key signs each accept, run in a terminal on a machine "
            "that holds it: each batch's command is below, and boom page shows each batch to read. By subject: 2 on "
            "sluice; 1 on flume.")
        assert c["context"]["background"] == (
            "An answer on this card accepts nothing in Boom: it tells you what waits there, and only your key accepts. "
            "crew read Boom at 2026-12-14T10:00:00Z; boom accept --waiting lists what waits now.")
        one = self.card((("sluice",), [self.RULING]))["card"]
        assert one["title"] == "1 batch waits on you in Boom, on 1 subject"

    def test_claims_card_gives_each_batch_s_command_grouped_by_subject(self):
        c = self.card((("sluice",), [self.RULING]), (("flume", "sluice"), [self.NARRATIVE]))["card"]
        assert [(x["kind"], x["lang"], x["title"], x["ref"]) for x in c["artifacts"]] == [
            ("code", "text", "Waiting on you in Boom", "boom-waiting.txt")]
        assert c["artifacts"][0]["lines"] == [
            "sluice:", "ruling: The a-hold-is-read-once.", "   1 new version",
            "   boom accept a-hold-is-read-once@0123456789ab",
            "flume and sluice:", "narrative: The flume-runs-places.", "   1 new version",
            "   boom accept flume-runs-places@abcdef012345"]

    def test_claims_card_gives_a_refused_batch_boom_s_words_and_no_command(self):
        lines = self.card(((), [self.REFUSED]))["card"]["artifacts"][0]["lines"]
        assert lines[0] == "the whole system:"
        assert lines[-4:] == ["   1 new version", "   Boom refuses it:", "   weir-checks-and-publishes-each-",
                              "   schema-set@eb083fbcb6bb is superseded"]
        assert not any("boom accept" in l for l in lines)


class TestClaimsKey:
    """plan.card_refusal, Decision 8 of crews-design-role-keeps-each-decision-in-boom (rail-cards "The claims card is
    crew's"): an agent's post, change or close under claims/waiting is refused before it reaches Pending You."""

    @pytest.mark.parametrize("name", ["wrnl-design", "wrnl-planner", "wrnl-ops"])
    @pytest.mark.parametrize("k", ["claims/waiting", "claims/waiting@wrnl", "claims/waiting:2"])
    def test_a_claims_key_is_crews_and_no_agent_posts_changes_or_closes_under_it(self, name, k):
        for tool, verb in (("post_request", "post"), ("update_request", "change"), ("ack_answer", "close"), ("cancel_request", "close")):
            assert key(name, k, tool) == (
                f"crew refuses {name}'s {verb} of the card under {k}: the claims card is crew's, raised by crew claims and "
                f"closed when nothing waits in Boom. Ask a question of your own under a key of your own, ask/{name}/<what it is about>.")

    def test_a_claims_key_is_the_users_own_to_close(self):
        assert key("chuck@mac-studio", "claims/waiting", "cancel_request") is None

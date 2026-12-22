"""Who writes the plan directly (roles.1): plan.may_write for each kind of agent and command. The user writes
everything, and alone starts a bolt directly; the planner only through proposals; the design agent queues; the main
level's ops lands; any other agent is refused, naming the planner. A role's run, named from its Flume place, writes as
its role, and any other place names nobody (role-runs "A run is named as its role"). That a refused write leaves a
Refused entry is the proposals journey's (t-journey-plan)."""
import argparse
import getpass

import pytest

from facts import FLEET

import crew
import plan
import record


def may(monkeypatch, agent, key, bolt=None):
    monkeypatch.setenv("CREW_AGENT", agent)
    try:
        plan.may_write(FLEET, key, argparse.Namespace(bolt=bolt))
        return None
    except plan.Refusal as e:
        return str(e)


@pytest.mark.parametrize("agent, key, bolt", [
    ("chuck@mac-studio", ("bolt", "new"), None), ("chuck@mac-studio", ("bolt", "start"), None),
    ("wrnl-design", ("unit", "add"), None), ("wrnl-ops", ("bolt", "land"), None)])
def test_each_writes_what_its_role_writes(monkeypatch, agent, key, bolt):
    assert may(monkeypatch, agent, key, bolt) is None


@pytest.mark.parametrize("key", [("unit", "add"), ("bolt", "new"), ("bolt", "start")])
def test_the_planner_writes_through_a_proposal(monkeypatch, key):
    assert may(monkeypatch, "wrnl-planner", key) == f"the planner changes the plan through a proposal: crew plan propose, not crew {' '.join(key)}"


@pytest.mark.parametrize("agent, key, bolt, said", [
    ("wrnl-design", ("unit", "add"), "console-pages", "wrnl-design does not write the plan with crew unit add --bolt: tell wrnl-planner, who proposes it"),
    ("wrnl-design", ("bolt", "new"), None, "wrnl-design does not write the plan with crew bolt new: tell wrnl-planner, who proposes it"),
    ("wrnl-operator", ("unit", "drop"), None, "wrnl-operator does not write the plan with crew unit drop: tell wrnl-planner, who proposes it"),
    ("wrnl-ops", ("bolt", "new"), None, "wrnl-ops does not write the plan with crew bolt new: tell wrnl-planner, who proposes it"),
    ("wrnl-ops", ("bolt", "start"), None, "wrnl-ops does not start a bolt: the user starts it, or approves wrnl-planner\'s proposal holding crew bolt start; tell wrnl-planner, who proposes it"),
    ("stranger", ("unit", "order"), None, "stranger does not write the plan with crew unit order: tell the drive's planner, who proposes it"),
    ("stranger", ("bolt", "start"), None,
     "stranger does not start a bolt: the user starts it, or approves the drive's planner\'s proposal holding crew bolt start; tell the drive's planner, who proposes it")])
def test_any_other_write_is_refused_naming_the_planner(monkeypatch, agent, key, bolt, said):
    assert may(monkeypatch, agent, key, bolt) == said


@pytest.mark.parametrize("agent, said", [
    ("chuck@mac-studio", None),
    ("wrnl-planner", "the planner changes the plan through a proposal: crew plan propose, not crew kit rename"),
    ("wrnl-design", "wrnl-design does not write the plan with crew kit rename: tell wrnl-planner, who proposes it"),
    ("wrnl-ops", "wrnl-ops does not write the plan with crew kit rename: tell wrnl-planner, who proposes it"),
    ("wrnl-operator", "wrnl-operator does not write the plan with crew kit rename: tell wrnl-planner, who proposes it")])
def test_a_kits_rename_is_the_users_at_a_shell_and_the_planners_by_proposal(monkeypatch, agent, said):
    """Decision 2 of a-kit-renamed-on-its-host-is-renamed-across-the-plan (roles.1): the user runs crew kit rename at a
    shell; the planner proposes it, and its direct run is refused naming crew plan propose; any other agent's is refused
    naming the planner."""
    assert may(monkeypatch, agent, ("kit", "rename")) == said


def test_a_proposal_holding_a_rename_is_the_planners_to_make_and_the_users_to_approve(monkeypatch):
    """plan.3: the planner proposes a rename, its Do read by the command line's grammar, and its approval, by the user on
    the card, applies it by the same function as a direct run (plan.apply_all), which asks may_write nothing."""
    assert may(monkeypatch, "wrnl-planner", ("plan", "propose")) is None
    assert may(monkeypatch, "chuck@mac-studio", ("plan", "approve")) is None
    assert plan.OPS[(lambda a: (a.cmd, a.sub))(plan.do_args("wrnl", "kit rename tailrace timber"))] is plan.op_kit_rename


# wrnl running its planner, design agent and ops as their kinds, and its reviewer and operator standing.
RUNS = dict(FLEET, drives={"wrnl": dict(FLEET["drives"]["wrnl"], runs=dict(
    dict.fromkeys(crew.KIND_ROLES, "standing"), planner="on-demand", design="on-demand", ops="on-demand"))})
PLACES = "/Users/chuck/.local/state/flume/places/Users%chuck%Code%github_afterthought%blueprints"


def in_place(monkeypatch, place, fleet=RUNS):
    """A crew command in a Flume place, with nothing of crew's in its environment, the teams file read as fleet."""
    monkeypatch.setenv("CREW_AGENT", "")
    monkeypatch.setenv("CREW_LABEL", "")
    monkeypatch.setenv("FLUME_PLACE", place)
    monkeypatch.setattr(crew, "load", lambda: fleet)
    monkeypatch.setattr(crew, "this_host", lambda: "mac-studio")
    monkeypatch.setattr(plan, "CONTEXT", {})


class TestARunIsItsRole:
    def test_the_planners_run_writes_cards_and_entries_as_the_planner(self, monkeypatch):
        """role-runs, The planner's run proposes: its proposal and card are the planner's, and a direct write is refused
        as the planner's is."""
        in_place(monkeypatch, f"{PLACES}/crew-planner--wrnl")
        assert (plan.agent(), record.who(), plan.role(RUNS, crew.caller(RUNS))) == ("wrnl-planner", "wrnl-planner", ("planner", "wrnl"))
        assert plan.default_label(RUNS, argparse.Namespace(label=None)) == "wrnl"
        assert plan.card_asker(RUNS, argparse.Namespace(label=None, sub="list")) == ("wrnl", "wrnl-planner")
        with pytest.raises(plan.Refusal, match="the planner changes the plan through a proposal: crew plan propose, not crew unit add"):
            plan.may_write(RUNS, ("unit", "add"), argparse.Namespace(bolt=None))

    @pytest.mark.parametrize("role, key, bolt", [("design", ("unit", "add"), None), ("ops", ("bolt", "land"), None)])
    def test_each_run_writes_what_its_role_writes(self, monkeypatch, role, key, bolt):
        in_place(monkeypatch, f"{PLACES}/crew-{role}--wrnl")
        plan.may_write(RUNS, key, argparse.Namespace(bolt=bolt))

    def test_a_runs_write_beyond_its_role_is_refused_in_its_roles_name(self, monkeypatch):
        in_place(monkeypatch, f"{PLACES}/crew-design--wrnl/")
        with pytest.raises(plan.Refusal, match="wrnl-design does not write the plan with crew unit add --bolt: tell wrnl-planner"):
            plan.may_write(RUNS, ("unit", "add"), argparse.Namespace(bolt="console-pages"))

    @pytest.mark.parametrize("place", ["/kit/places/fix-console-pages--one", "/kit/places/change--a", "/kit/places/chore--record-0053", ""])
    def test_a_place_of_another_kind_names_nobody_and_reads_no_teams_file(self, monkeypatch, place):
        """role-runs, A place of another kind: a fix's place with no CREW_AGENT names no role as its caller."""
        in_place(monkeypatch, place)
        monkeypatch.setattr(crew, "load", lambda: pytest.fail("the teams file read for a place no run is named by"))
        assert (crew.caller(), crew.caller_label(), plan.agent()) == (None, None, f"{getpass.getuser()}@mac-studio")

    @pytest.mark.parametrize("place", ["crew-reviewer--wrnl", "crew-operator--wrnl", "crew-planner--madswan", "crew-boss--wrnl", "crew-planner--wrnl-x"])
    def test_a_place_named_as_a_run_whose_role_stands_or_is_none_names_nobody(self, monkeypatch, place):
        in_place(monkeypatch, f"{PLACES}/{place}")
        assert crew.caller() is None and crew.caller_label() is None and plan.may_write(RUNS, ("bolt", "new"), argparse.Namespace(bolt=None)) is None

    def test_crew_agent_names_the_caller_before_the_place(self, monkeypatch):
        in_place(monkeypatch, f"{PLACES}/crew-planner--wrnl")
        monkeypatch.setenv("CREW_AGENT", "wrnl-design")
        monkeypatch.setenv("CREW_LABEL", "wrnl")
        assert (plan.agent(), crew.caller_label()) == ("wrnl-design", "wrnl")

    def test_a_command_forwarded_from_a_run_carries_its_name_and_drive(self, monkeypatch):
        """code.3: plugin/bin/crew sets them from crew.py run-name before it forwards, and crew_argv carries them."""
        in_place(monkeypatch, f"{PLACES}/crew-planner--wrnl")
        monkeypatch.setattr(record, "_session", None)
        assert crew.crew_argv(RUNS, "mac-studio", "bolts")[:3] == ["env", "CREW_AGENT=wrnl-planner", "CREW_LABEL=wrnl"]
        assert crew.run_exports(crew.run_of(RUNS, f"{PLACES}/crew-ops--wrnl")) == "export CREW_AGENT=wrnl-ops CREW_LABEL=wrnl CREW_SESSION=''"
        assert crew.run_exports(crew.run_of(RUNS, f"{PLACES}/crew-reviewer--wrnl")) == ""


@pytest.mark.parametrize("agent, key", [
    ("wrnl-planner", ("answer", None)), ("wrnl-design", ("answer", None)), ("wrnl-ops", ("answer", None)), ("chuck@mac-studio", ("answer", None)),
    ("wrnl-ops", ("main", "fix")), ("chuck@mac-studio", ("main", "fix"))])
def test_the_planner_design_and_ops_answer_a_crossed_place_and_ops_fixes_main(monkeypatch, agent, key):
    """Decision 16 of teams-cross-to-flume-as-their-bolts-land: crew answer is the planner's, the design agent's,
    main-level ops's and the user's; crew main fix, its --send among it, main-level ops's and the user's."""
    assert may(monkeypatch, agent, key) is None


@pytest.mark.parametrize("agent, key, said", [
    ("wrnl-operator", ("answer", None), "wrnl-operator does not run crew answer: the planner, the design agent, main-level ops and the user do; tell wrnl-planner"),
    ("wrnl-planner", ("main", "fix"), "wrnl-planner does not run crew main fix: main-level ops and the user do; tell wrnl-ops"),
    ("stranger", ("answer", None), "stranger does not run crew answer: the planner, the design agent, main-level ops and the user do; tell the drive's planner")])
def test_any_other_caller_of_a_request_is_refused_naming_who_runs_it(monkeypatch, agent, key, said):
    assert may(monkeypatch, agent, key) == said


@pytest.mark.parametrize("agent, said", [
    ("wrnl-planner", None), ("wrnl-ops", None), ("chuck@mac-studio", None),
    ("wrnl-design", "wrnl-design does not run crew fix: the planner, main-level ops and the user do; tell wrnl-planner"),
    ("stranger", "stranger does not run crew fix: the planner, main-level ops and the user do; tell the drive's planner")])
def test_a_fix_on_a_crossed_teams_bolt_is_the_planners_ops_or_the_users(monkeypatch, agent, said):
    """crew fix of a bolt given through Flume is checked once its bolt is found (plan.flume_fix)."""
    monkeypatch.setenv("CREW_AGENT", agent)
    try:
        plan.may_request(FLEET, "fix")
        got = None
    except plan.Refusal as e:
        got = str(e)
    assert got == said

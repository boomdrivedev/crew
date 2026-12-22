"""A unit amended in flight (plan.6, roles.1): crew unit amend on a plan in memory with the unit's stage given, who
may write it (plan.may_write), and plan.in_step for a plan whose descriptors predate the mark. An amendment reaching a
started bolt's place is tests/py/test_live_place.py's; through a proposal, the proposals journey's (t-journey-plan)."""
import pytest

from facts import FLEET, FactsWrite, apply, known, plan_text

import plan

KIT, TE = "switchboard-kit", "tenant-environments"


@pytest.fixture(autouse=True)
def writer(monkeypatch):
    """An amendment of a started bolt's unit reaches its place by requests, which name their writer."""
    monkeypatch.setenv("CREW_AGENT", "chuck@mac-studio")


def fresh():
    return FactsWrite(plan_text(bolts=[(TE, KIT, "swb-1")], units=[("coding", KIT, TE, []), ("later", KIT, None, [])]))


def amend(unit, stage, n=None):
    w = fresh()
    apply(w, f'unit amend {unit} "Done another way."', ctx=known(w, stages={unit: stage}, n=n))
    u = w.plan.unit(unit)
    return u.get("Intent"), u.get("Amended")


class TestAmend:
    def test_a_queued_units_intent_is_replaced_and_nothing_else(self):
        assert amend("later", "ready") == ("Done another way.", None)

    @pytest.mark.parametrize("stage, said", [("merged", "has merged into its bolt"), ("landed", "has landed on main")])
    def test_merged_work_is_not_amended(self, stage, said):
        with pytest.raises(plan.Refusal, match=f"unit coding {said}, so it is not amended: a defect in it is a fix, and new work is a new unit"):
            amend("coding", stage)

    def test_a_unit_whose_stage_crew_cannot_tell_is_refused(self):
        with pytest.raises(plan.Refusal, match="cannot tell unit coding's stage: its host did not answer"):
            amend("coding", "unknown")


class TestWho:
    @pytest.mark.parametrize("agent, said", [
        ("wrnl-planner", "the planner changes the plan through a proposal: crew plan propose, not crew unit amend"),
        ("wrnl-design", "wrnl-design does not write the plan with crew unit amend: tell wrnl-planner, who proposes it")])
    def test_only_the_user_amends_directly(self, monkeypatch, agent, said):
        monkeypatch.setenv("CREW_AGENT", agent)
        with pytest.raises(plan.Refusal, match=said):
            plan.may_write(FLEET, ("unit", "amend"), None)

    def test_the_user_does(self, monkeypatch):
        monkeypatch.setenv("CREW_AGENT", "chuck@mac-studio")
        assert plan.may_write(FLEET, ("unit", "amend"), None) is None


def test_a_plan_from_before_the_mark_is_brought_in_step_once():
    old = plan.HEADER.replace(" Was", "").replace(" Amended", "").replace(" Cancel", "")
    p = plan.Plan(old + "\n%rec: Bolt\n\n")
    assert plan.in_step(p) is True
    assert "%allowed: Unit Repo Bolt Kind Intent Was After Source Amended Cancel" in p.text()
    assert plan.in_step(p) is False

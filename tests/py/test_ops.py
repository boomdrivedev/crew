"""The operations on a drive's environments, a deploy being one kind (plan.14): ops.state on the run record's ops
entries, the rail rows ops.rows makes of them, the approval's refusal and the arguments crew ops refuses; and the
deploy's and the step's cards crew raises (record 0031): the steps and notes an offer is handed, the deploy card's
facts, whether its card is posted or changed, what it closes with, a step's card's facts from its text, and which
step's card is raised, one at a time. That each act is an entry of the run record on the drive's main level's
host, that crew ops word and steps read them back, that quiet reads the host's agents and test slots, that each card
is posted, changed and closed, and that a command run elsewhere runs there are the ops journey's (t-journey-ops)."""
import io
import re

import pytest

from facts import FLEET

import ops

S1, S2 = "a" * 40, "b" * 40
N = iter(range(1, 1000))


def e(act, env="mac-studio", minutes=0, **f):
    return dict(Id=f"20261012T10{minutes:02d}00Z-mac-studio-1-{next(N)}", At=f"2026-10-12T10:{minutes:02d}:00Z", Act=act, On=[f"env/{env}"], From=[],
                Commit=[], **f)


OFFER = e("ops.offer", minutes=1, Head=S1, Base="none")


class TestState:
    def test_an_offer_is_open_until_approved_and_the_word_holds_until_that_deploy_ends(self):
        approve = e("ops.approve", minutes=2, Head=S1)
        offers, words, _ = ops.state([OFFER])
        assert offers == {"mac-studio": OFFER} and words == {}
        offers, words, _ = ops.state([OFFER, approve])
        assert offers == {} and words == {"mac-studio": approve}
        _, words, _ = ops.state([OFFER, approve, e("ops.deploy", minutes=3, Head=S1, Phase="start"), e("ops.deploy", minutes=4, Head=S1, Phase="step")])
        assert words == {"mac-studio": approve}
        assert ops.state([OFFER, approve, e("ops.deploy", minutes=5, Head=S1, Phase="end")])[1] == {}

    def test_a_newer_offer_replaces_the_open_one_and_waits_beside_an_approved_one(self):
        newer = e("ops.offer", minutes=3, Head=S2, Base="none")
        offers, words, _ = ops.state([OFFER, e("ops.approve", minutes=2, Head=S1), newer, e("ops.deploy", minutes=4, Head=S1, Phase="end")])
        assert offers == {"mac-studio": newer} and words == {}
        assert ops.state([OFFER, newer])[0] == {"mac-studio": newer}

    def test_a_word_for_an_older_deploy_ends_at_the_end_of_a_newer_one_started_after_it_was_given(self):
        """macbook-pro and mac-studio, 2026-10-26 to 31: the word for 3b12e8f, approved at 01:26, stood with its card
        open as the agent's turn after the deployer started 8651be6 at 03:06 and ended it at 03:10, and through every
        deploy since; ops.state ended a word only at the end of a deploy of its own head (signal 2026-10-31-swancloud-ops-edced2f9/01)."""
        approve = e("ops.approve", minutes=2, Head=S1)
        newer = [OFFER, approve, e("ops.deploy", minutes=3, Head=S2, Phase="start"), e("ops.deploy", minutes=4, Head=S2, Phase="end", Outcome="done")]
        assert ops.state(newer[:3])[1] == {"mac-studio": approve}
        assert ops.state(newer)[1] == {}
        assert ops.state(newer[:3] + [e("ops.deploy", minutes=4, Head=S2, Phase="end", Outcome="failed")])[1] == {}

    def test_a_word_stands_through_the_end_of_a_deploy_running_when_it_was_given_or_one_with_no_start_or_another_environments(self):
        approve = e("ops.approve", minutes=2, Head=S1)
        running = [OFFER, e("ops.deploy", minutes=1, Head=S2, Phase="start"), approve, e("ops.deploy", minutes=4, Head=S2, Phase="end", Outcome="done")]
        unstarted = [OFFER, approve, e("ops.deploy", minutes=4, Head=S2, Phase="end", Outcome="done")]
        elsewhere = [OFFER, approve, e("ops.deploy", env="box", minutes=3, Head=S2, Phase="start"),
                     e("ops.deploy", env="box", minutes=4, Head=S2, Phase="end", Outcome="done")]
        for es in (running, unstarted, elsewhere):
            assert ops.state(es)[1] == {"mac-studio": approve}

    def test_a_deploys_card_outlives_its_row_until_a_deploys_end_spends_its_word(self):
        word = [OFFER, e("ops.approve", minutes=2, Head=S1)]
        assert ops.word_stands("deploy/mac-studio", word)
        assert not ops.word_stands("deploy/mac-studio", word + [e("ops.deploy", minutes=3, Head=S2, Phase="start"),
                                                                 e("ops.deploy", minutes=4, Head=S2, Phase="end", Outcome="done")])

    def test_a_refused_approval_is_no_word(self):
        assert ops.state([OFFER, e("ops.approve", minutes=2, Head=S2, Refused="the deploy of mac-studio offered is to aaaaaaa, not bbbbbbb")])[1] == {}

    def test_each_steps_latest_entry_is_its_state(self):
        steps = [e("ops.step", minutes=1, Head=S1, Key="restart-herdr/1", State="waiting", Doer="user"),
                 e("ops.step", minutes=2, Head=S1, Key="restart-teams/1", State="handed", Doer="dispatcher"),
                 e("ops.step", minutes=3, Head=S1, Key="restart-herdr/1", State="done", Note="restarted at 10:02")]
        got = [(key, x["State"]) for (env, to, key), x in ops.ordered(ops.state(steps)[2])]
        assert got == [("restart-teams/1", "handed"), ("restart-herdr/1", "done")]


class TestRows:
    def test_an_open_offer_is_a_deploy_row_keyed_by_its_environment_whose_card_crew_raises_in_main_level_opss_name(self):
        row, = ops.rows(None, "swancloud", [OFFER])
        assert row["key"] == "deploy/mac-studio" and row["group"] == "operations"
        assert row["what"] == ["deploy mac-studio (swancloud) to aaaaaaa, from nothing deployed: crew raises its card in swancloud-ops's name, "
                               "and holding it is the word to deploy"]
        newer, = ops.rows(None, "swancloud", [OFFER, e("ops.offer", minutes=2, Head=S2, Base="none")])
        assert newer["key"] == "deploy/mac-studio" and newer["cmds"] == [("answer", f"crew ops approve mac-studio --to {S2} --label swancloud")]
        assert row["cmds"] == [("answer", f"crew ops approve mac-studio --to {S1} --label swancloud")]

    def test_a_step_the_user_is_to_take_that_waits_is_a_row_until_marked_counted_among_its_environments_steps(self):
        steps = [e("ops.step", minutes=1, Head=S1, Key="restart-teams/1", State="handed", Doer="dispatcher"),
                 e("ops.step", minutes=2, Head=S1, Key="restart-herdr/1", State="waiting", Doer="user", Text="Restart the herdr server\nonce the teams are quiet."),
                 e("ops.step", minutes=3, Key="rotate-tailnet-key", State="waiting", Doer="user", Note="due this week")]
        rows = ops.rows(None, "swancloud", steps)
        assert [r["key"] for r in rows] == ["op/mac-studio/2", "op/mac-studio/3"]
        assert rows[0]["what"] == [f"an operation after the deploy of mac-studio to aaaaaaa (swancloud), yours to do: Restart the herdr server\nonce the teams are quiet."]
        assert rows[0]["cmds"][0] == ("done", "crew ops settle op/mac-studio/2 --state done --label swancloud")
        assert rows[0]["heads"] == [f"mac-studio@{S1}"]
        assert rows[1]["what"] == ["an operation on mac-studio (swancloud), yours to do: rotate-tailnet-key"]
        assert rows[1]["cmds"] == [("done", "crew ops settle op/mac-studio/3 --state done --label swancloud"),
                                   ("decline", "crew ops settle op/mac-studio/3 --state declined --label swancloud")]
        assert rows[1]["heads"] == ["mac-studio"]
        assert ops.rows(None, "swancloud", steps + [e("ops.step", minutes=4, Key="rotate-tailnet-key", State="declined", Doer="user")])[1:] == []

    def test_a_gates_step_is_a_row_saying_the_deploy_waits_at_its_gate_for_the_user_with_its_link(self):
        row, = ops.rows(None, "wldn", [gate()])
        assert row["key"] == "op/dev/1"
        assert row["what"] == [f"the deploy of dev to 4f2a9c1 waits at its gate (wldn), yours to approve there: {RUN}"]
        assert row["cmds"] == [("done", f"crew ops step dev --to {SHA4} --key gate-38612817613 --state done --label wldn"),
                               ("decline", f"crew ops step dev --to {SHA4} --key gate-38612817613 --state declined --label wldn")]
        bare, = ops.rows(None, "wldn", [gate(Head=None)])
        assert bare["what"] == [f"a deploy of dev waits at its gate (wldn), yours to approve there: {RUN}"]
        assert ops.rows(None, "wldn", [gate(), gate(State="done")]) == []

    def test_a_waiting_steps_row_keeps_its_key_when_an_earlier_steps_state_changes(self):
        steps = [e("ops.step", minutes=1, Key="restart-herdr", State="waiting", Doer="user"),
                 e("ops.step", minutes=2, Key="rotate-tailnet-key", State="waiting", Doer="user")]
        assert [r["key"] for r in ops.rows(None, "swancloud", steps)] == ["op/mac-studio/1", "op/mac-studio/2"]
        done = steps + [e("ops.step", minutes=3, Key="restart-herdr", State="done", Doer="user")]
        assert [r["key"] for r in ops.rows(None, "swancloud", done)] == ["op/mac-studio/2"]

    def test_an_agents_step_held_for_the_users_word_is_a_row_until_marked_and_one_it_runs_on_its_own_is_none(self):
        steps = [e("ops.step", minutes=1, Head=S1, Key="restart-teams/1", State="waiting", Doer="main-ops", Agent="swancloud-ops",
                   When="quiet held", Text="Restart crew's teams."),
                 e("ops.step", minutes=2, Head=S1, Key="restart-herdr/1", State="waiting", Doer="dispatcher", When="quiet")]
        row, = ops.rows(None, "swancloud", steps)
        assert row["key"] == "op/mac-studio/1"
        assert row["what"] == ["an operation after the deploy of mac-studio to aaaaaaa (swancloud), swancloud-ops's, held for your word: Restart crew's teams."]
        assert row["cmds"][1] == ("decline", f"crew ops step mac-studio --to {S1} --key restart-teams/1 --state declined --label swancloud")
        assert ops.rows(None, "swancloud", steps + [e("ops.step", minutes=3, Head=S1, Key="restart-teams/1", State="done")]) == []
        assert (ops.held(steps[0]), ops.held(steps[1])) == (True, False)


S3 = "c" * 40


def landed(bolt, head, repo="swancloud", minutes=0, units=()):
    """A landing as crew bolt land records it: the bolt and its units, the kit and the commit its main holds after."""
    return dict(Id=f"20261012T10{minutes:02d}00Z-mac-studio-1-{next(N)}", At=f"2026-10-12T10:{minutes:02d}:00Z", Act="bolt.land",
                On=[f"bolt/{bolt}"] + [f"unit/{u}" for u in units], From=[], Commit=[], Repo=repo, Head=head)


class TestEnvironments:
    def test_a_deploy_offered_approved_and_run_shows_its_word_steps_checks_outcome_and_the_bolts_it_carried(self):
        es = [landed("crew-thing", "d" * 40, repo="crew", minutes=0), landed("apex-zones", S1, minutes=0, units=["zone-one"]),
              landed("tenant-envs", S2, minutes=1), OFFER | {"Base": "none"}, e("ops.approve", minutes=2, Head=S1, By="swancloud-ops"),
              e("ops.deploy", minutes=3, Head=S1, Base="none", Phase="start"),
              e("ops.deploy", minutes=4, Head=S1, Phase="step", Step="machine", Outcome="ok"),
              e("ops.deploy", minutes=5, Head=S1, Phase="step", Step="suite", Outcome="ok",
                Rows='[{"name":"deployer","state":"ok","detail":"","before":"warn","verdict":"better"}]'),
              e("ops.deploy", minutes=6, Head=S1, Phase="end", Outcome="done"),
              e("ops.step", minutes=7, Head=S1, Key="restart-teams/1", State="handed", Doer="dispatcher", Agent="swancloud-dispatch-mac-studio")]
        d, = ops.environments(es)["mac-studio"]["deploys"]
        assert (d["to"], d["from"], d["answer"], d["word"], d["outcome"], d["row"]) == (S1, "none", "approved",
                                                                                      {"at": "2026-10-12T10:02:00Z", "by": "swancloud-ops"}, "done", None)
        assert [(x["step"], x["outcome"]) for x in d["steps"]] == [("machine", "ok"), ("suite", "ok")]
        assert d["checks"] == [{"name": "deployer", "state": "ok", "detail": "", "before": "warn", "verdict": "better"}]
        assert (d["bolts"], d["bolts_why"]) == (["apex-zones"], None)
        assert [(a["key"], a["state"], a["doer"]) for a in d["after"]] == [("restart-teams/1", "handed", "dispatcher")]

    def test_an_offer_waits_on_the_word_with_its_row_and_a_newer_one_replaces_it_unanswered(self):
        newer = e("ops.offer", minutes=3, Head=S2, Base=S1)
        deploys = ops.environments([OFFER, newer])["mac-studio"]["deploys"]
        assert [(d["to"], d["answer"], d["row"]) for d in deploys] == [(S2, "waiting", "deploy/mac-studio"), (S1, "replaced", None)]

    def test_a_newer_offer_waits_beside_an_approved_one_and_a_deploy_with_no_offer_is_unasked(self):
        es = [OFFER, e("ops.approve", minutes=2, Head=S1), e("ops.offer", minutes=3, Head=S2, Base="none"),
              e("ops.deploy", env="swancloud-srv", minutes=4, Head=S3, Base=S1, Phase="start")]
        envs = ops.environments(es)
        assert [(d["to"], d["answer"]) for d in envs["mac-studio"]["deploys"]] == [(S2, "waiting"), (S1, "approved")]
        d, = envs["swancloud-srv"]["deploys"]
        assert (d["answer"], d["from"], d["started"], d["ended"]) == ("unasked", S1, "2026-10-12T10:04:00Z", None)

    def test_an_approved_deploy_not_started_is_replaced_once_the_word_goes_to_a_newer_offer_as_state_reads_the_word(self):
        """mac-studio, 2026-10-15: 45eecf3 approved while the host already ran it, so the deployer never deployed it;
        291a4e6 offered from it, approved and deployed. ops.state dropped 45eecf3's word at 291a4e6's approval, and the
        board kept 45eecf3 approved, not yet deployed, above main-level ops's prompt for days."""
        es = [OFFER, e("ops.approve", minutes=2, Head=S1, By="swancloud-ops"), e("ops.offer", minutes=3, Head=S2, Base=S1),
              e("ops.approve", minutes=4, Head=S2), e("ops.deploy", minutes=5, Head=S2, Base=S1, Phase="start"),
              e("ops.deploy", minutes=6, Head=S2, Phase="end", Outcome="done")]
        new, old = ops.environments(es)["mac-studio"]["deploys"]
        assert (new["to"], new["answer"], new["outcome"]) == (S2, "approved", "done")
        assert (old["to"], old["answer"], old["word"], old["ended"], old["at"]) == (
            S1, "replaced", {"at": "2026-10-12T10:02:00Z", "by": "swancloud-ops"}, None, "2026-10-12T10:04:00Z")
        for n in range(1, len(es) + 1):  # at every point, the deploy approved and not ended is the word ops.state reads
            word = ops.state(es[:n])[1].get("mac-studio", {}).get("Head")
            assert [d["to"] for d in ops.environments(es[:n])["mac-studio"]["deploys"]
                    if d["answer"] == "approved" and not d["ended"]] == ([word] if word else [])

    def test_an_approved_deploy_not_started_is_replaced_naming_the_newer_deploy_whose_end_spent_its_word_as_state_reads_it(self):
        """macbook-pro, 2026-10-26: 3b12e8f approved at 01:26 and never deployed, the deployer starting 8651be6 at 03:06
        and ending it at 03:10, and the board kept 3b12e8f approved, not yet deployed (signal 2026-10-31-swancloud-ops-edced2f9/01)."""
        es = [OFFER, e("ops.approve", minutes=2, Head=S1, By="swancloud-ops"), e("ops.deploy", minutes=3, Head=S2, Base="none", Phase="start"),
              e("ops.deploy", minutes=4, Head=S2, Phase="end", Outcome="done")]
        new, old = ops.environments(es)["mac-studio"]["deploys"]
        assert (new["to"], new["answer"], new["spent"], new["outcome"]) == (S2, "unasked", None, "done")
        assert (old["to"], old["answer"], old["spent"], old["word"], old["ended"], old["at"]) == (
            S1, "replaced", S2, {"at": "2026-10-12T10:02:00Z", "by": "swancloud-ops"}, None, "2026-10-12T10:04:00Z")
        running = [OFFER, e("ops.deploy", minutes=1, Head=S2, Phase="start"), e("ops.approve", minutes=2, Head=S1),
                   e("ops.deploy", minutes=4, Head=S2, Phase="end", Outcome="done")]
        for got in (es, running):
            for n in range(1, len(got) + 1):  # at every point, the deploy approved and not ended is the word ops.state reads
                word = ops.state(got[:n])[1].get("mac-studio", {}).get("Head")
                assert [d["to"] for d in ops.environments(got[:n])["mac-studio"]["deploys"]
                        if d["answer"] == "approved" and not d["ended"]] == ([word] if word else [])

    def test_the_same_commit_offered_again_after_its_deploy_failed_is_a_new_deploy(self):
        es = [OFFER, e("ops.approve", minutes=2, Head=S1), e("ops.deploy", minutes=3, Head=S1, Phase="start"),
              e("ops.deploy", minutes=4, Head=S1, Phase="end", Outcome="failed"), e("ops.offer", minutes=5, Head=S1, Base="none")]
        assert [(d["answer"], d["outcome"]) for d in ops.environments(es)["mac-studio"]["deploys"]] == [("waiting", None), ("approved", "failed")]

    def test_since_leaves_out_a_deploy_that_last_moved_before_it_unless_still_open(self):
        es = [OFFER, e("ops.approve", minutes=2, Head=S1), e("ops.deploy", minutes=3, Head=S1, Phase="end", Outcome="done"),
              e("ops.offer", env="swancloud-srv", minutes=4, Head=S2, Base="none")]
        envs = ops.environments(es, since="2026-10-12T10:30:00Z")
        assert envs["mac-studio"]["deploys"] == [] and [d["to"] for d in envs["swancloud-srv"]["deploys"]] == [S2]

    def test_the_operations_waiting_are_those_waiting_handed_or_failed_the_users_with_its_row(self):
        es = [e("ops.step", minutes=1, Head=S1, Key="restart-teams/1", State="handed", Doer="dispatcher"),
              e("ops.step", minutes=2, Key="rotate-tailnet-key", State="waiting", Doer="user", Text="Rotate the key.\nBefore Friday."),
              e("ops.step", minutes=3, Key="check-backups", State="done", Doer="main-ops"),
              e("ops.step", minutes=4, Key="restart-herdr", State="failed", Doer="dispatcher", Note="herdr would not stop"),
              e("ops.step", minutes=5, Key="restart-teams/2", State="waiting", Doer="main-ops", When="held")]
        waiting = ops.environments(es)["mac-studio"]["waiting"]
        assert [(w["key"], w["state"], w["row"], w["text"], w["held"]) for w in waiting] == [
            ("restart-teams/1", "handed", None, None, False), ("rotate-tailnet-key", "waiting", "op/mac-studio/2", "Rotate the key.", False),
            ("restart-herdr", "failed", None, None, False), ("restart-teams/2", "waiting", "op/mac-studio/5", None, True)]
        assert ops.environments(es)["mac-studio"]["deploys"] == []

    def test_each_operation_waiting_says_whether_it_is_a_gate_and_gives_its_link(self):
        es = [gate(), e("ops.step", env="dev", minutes=2, Key="rotate-key", State="waiting", Doer="user", Text="Rotate the key."),
              e("ops.step", env="dev", minutes=3, Key="restart", State="handed", Doer="dispatcher", Text=RUN)]
        waiting = ops.environments(es)["dev"]["waiting"]
        assert [(w["key"], w["to"], w["gate"], w["row"]) for w in waiting] == [
            ("gate-38612817613", SHA4, RUN, "op/dev/1"), ("rotate-key", None, None, "op/dev/2"), ("restart", None, None, None)]


class TestCarried:
    LANDS = [dict(bolt="one", repo="swancloud", head=S1), dict(bolt="crew-one", repo="crew", head="d" * 40),
             dict(bolt="two", repo="swancloud", head=S2), dict(bolt="three", repo="swancloud", head=S3)]

    def test_a_deploy_carries_its_kits_landings_after_its_from_up_to_its_to(self):
        assert ops.carried(S3, S1, self.LANDS) == (["two", "three"], None)
        assert ops.carried(S2, "none", self.LANDS) == (["one", "two"], None)

    def test_a_commit_no_landing_left_main_at_is_said_rather_than_guessed(self):
        assert ops.carried("e" * 40, S1, self.LANDS) == (None, "eeeeeee is no landing's commit in the record")
        assert ops.carried(S3, "f" * 40, self.LANDS) == (None, "fffffff is no landing's commit in the record")


class TestRefusals:
    def test_an_approval_answers_only_the_offer_open_now(self):
        offers = {"mac-studio": OFFER}
        assert ops.approve_refusal(offers, "mac-studio", S1) is None
        assert ops.approve_refusal(offers, "mac-studio", S2) == "the deploy of mac-studio offered is to aaaaaaa, not bbbbbbb"
        assert ops.approve_refusal(offers, "macbook-pro", S1) == "no deploy of macbook-pro is offered"

    @pytest.mark.parametrize("argv, said", [
        (["offer", "mac-studio", "--label", "wldn", "--from", "none", "--to", "nothex"], "--to nothex is no commit: a sha in hex"),
        (["offer", "Bad_Env", "--label", "wldn", "--from", "none", "--to", S1], "Bad_Env is no environment's name: lowercase words and dashes"),
        (["word", "mac-studio", "--label", "nolabel"], "no drive nolabel in the teams file. drives: wldn"),
        (["step", "mac-studio", "--label", "wldn", "--key", "has space", "--state", "done"], "--key has space is no step key crew takes"),
        (["step", "mac-studio", "--label", "wldn", "--key", "k", "--state", "waiting", "--doer", "user", "--held"],
         "--held marks an agent's step held for the user's word: give its --doer, main-ops"),
        (["step", "mac-studio", "--label", "wldn", "--key", "k", "--state", "waiting", "--doer", "main-ops", "--when", "quiet", "--held"], None),
        (["offer", "mac-studio", "--label", "wldn", "--from", "none", "--to", S1, "--notes", "n.md", "--steps", "s.txt"], None),
        (["offer", "mac-studio", "--label", "wldn", "--from", "none", "--to", S1], None),
        (["approve", "mac-studio", "--label", "wldn", "--to", S1], None),
        (["settle", "op/mac-studio/7", "--label", "wldn", "--state", "done"], None),
        (["settle", "op/Mac/7", "--label", "wldn", "--state", "done"], "op/Mac/7 is no step card's key: op/<env>/<n>, as the rail shows it"),
        (["record", "mac-studio", "--label", "wldn", "--to", S1, "--act", "end", "--outcome", "failed", "--does", "read the log"], None),
        (["record", "mac-studio", "--label", "wldn", "--to", S1, "--act", "step", "--step", "guests", "--outcome", "failed",
          "--does", "read the log"], None)])
    def test_a_commit_an_environment_a_drive_or_a_key_crew_cant_take_is_refused(self, argv, said):
        assert ops.args_refusal(FLEET, ops.parser().parse_args(argv)) == said

    def test_approve_takes_no_ticks_and_settle_takes_done_or_declined_alone(self, capsys):
        """main-level "Ticks given": --ticked from an older brief is refused as an argument approve does not take."""
        for argv in (["approve", CHA, "--label", "afterthought", "--to", S2, "--ticked", "1"],
                     ["settle", "op/mac-studio/7", "--label", "afterthought", "--state", "failed"]):
            with pytest.raises(SystemExit) as x:
                ops.parser().parse_args(argv)
            assert x.value.code == 2
        assert "unrecognized arguments: --ticked 1" in capsys.readouterr().err

    def test_an_approval_while_a_step_it_waits_on_is_open_is_refused_naming_each_step_and_its_card(self):
        """main-level "An approval while a step it waits on is open"."""
        rowed = ops.keyed(CUTOVER)
        waits = ops.deploy_waits(CUTOVER, CHA, ops.handed_steps(WAITS.replace(SRV, CHA), CHA, "afterthought")[0])
        assert ops.waited_refusal(CHA, S2, waits, rowed) == (
            f'the deploy of {CHA} to bbbbbbb waits on your step "{MOVE}", asked on op/mac-studio/7: its card is raised, and your word '
            "given, once that step is done")
        unrecorded = ops.deploy_waits([CUTOVER_OFFER], CHA, ops.handed_steps(WAITS.replace(SRV, CHA), CHA, "afterthought")[0])
        assert ops.waited_refusal(CHA, S2, unrecorded, {}) == (
            f'the deploy of {CHA} to bbbbbbb waits on your step "{MOVE}", which its deployer has not recorded on {CHA} yet: its card is '
            "raised, and your word given, once that step is done")
        done = CUTOVER + [e("ops.step", env=CHA, minutes=9, Head=S2, Key=DISK, State="done", Doer="user")]
        assert ops.waited_refusal(CHA, S2, ops.deploy_waits(done, CHA), ops.keyed(done)) is None

    def test_the_refusal_is_recorded_and_no_word_given(self, monkeypatch, tmp_path):
        import plan
        emitted = []
        monkeypatch.setattr(ops, "entries", lambda label, days=ops.DAYS: CUTOVER)
        monkeypatch.setattr(ops, "kept", lambda label, env, to: tmp_path)
        monkeypatch.setattr(ops, "emit", lambda label, act, env, why, refused=None, **f: emitted.append((act, refused, f)))
        monkeypatch.setattr(plan, "CardActs", lambda fleet: type("Acts", (), {"entries": lambda self, label: []})())
        (tmp_path / "steps.txt").write_text(WAITS.replace(SRV, CHA))
        with pytest.raises(ops.Refusal, match="asked on op/mac-studio/7"):
            ops.approve(FLEET, ops.parser().parse_args(["approve", CHA, "--label", "afterthought", "--to", S2]))
        (act, refused, f), = emitted
        assert (act, f["Head"]) == ("ops.approve", S2) and refused.startswith(f"the deploy of {CHA} to bbbbbbb waits on your step")
        assert ops.state(CUTOVER)[1] == {}

    def test_crew_ops_answers_help_as_the_deployers_probe_reads_it(self, capsys):
        with pytest.raises(SystemExit) as x:
            ops.parser().parse_args(["--help"])
        assert x.value.code == 0 and "usage: crew ops" in capsys.readouterr().out


# ------------------------------------------------------------------------- the deploy's and the step's cards (record 0031)
import cards  # noqa: E402

STEPS = ("step\t1\tuser\t\tswancloud-srv\tOnly you hold the vault.\trotate the kanidm admin password\n"
         "step\t2\tmain-ops\tquiet held\t\tIt ends a stage mid-unit.\trestart crew's teams\n"
         "step\t1\tmain-ops\tdeployed\tmac-studio\tNo check sees it.\trestart the box's herdr\n")
NOTES = "## swancloud-srv-v0.3.0 (2026-10-15)\n### Fixes\n- deployer: crew reaches the boxes with the peer key (e5b8322)"


class TestOfferHanded:
    def test_the_steps_handed_are_those_for_the_environment_or_every_one_each_with_its_doer_as_a_card_names_it(self):
        steps, why = ops.handed_steps(STEPS, "swancloud-srv", "swancloud")
        assert why is None and steps == [dict(n="1", text="rotate the kanidm admin password", doer="user", held=False, before=False,
                                              why="Only you hold the vault."),
                                         dict(n="2", text="restart crew's teams", doer="swancloud-ops", held=True, before=False,
                                              why="It ends a stage mid-unit.")]
        assert [(x["n"], x["doer"]) for x in ops.handed_steps(STEPS, "mac-studio", "swancloud")[0]] == [
            ("2", "swancloud-ops"), ("1", "swancloud-ops")]
        assert ops.handed_steps(None, "mac-studio", "swancloud") == ([], None)

    def test_a_steps_file_crew_cant_read_is_named_by_its_line(self):
        assert ops.handed_steps("step\t1\tuser\t\t\twhy\trotate it\nfault\t2\tno why\tx\n", "srv", "swancloud") == (
            None, "line 2 is no step crew reads: step <n> <doer> <when> <environments> <why> <text>, tab-separated, "
                  "the doer main-ops or user")
        assert ops.handed_steps("step\t1\tthe-user\t\t\twhy\trotate it\n", "srv", "swancloud")[0] is None
        assert ops.handed_steps("step\t1\tdispatcher\tdeployed\tsrv\twhy\trestart it\n", "srv", "swancloud") == (
            None, "line 1 is no step crew reads: step <n> <doer> <when> <environments> <why> <text>, tab-separated, "
                  "the doer main-ops or user")

    def test_the_notes_release_is_the_one_git_cliff_heads_them_with(self):
        assert ops.release_of(NOTES) == "swancloud-srv-v0.3.0"
        assert ops.release_of("## [0.4.0] - 2026-10-16\n### Features\n- x") == "0.4.0"
        assert ops.release_of(NOTES + "\n\n## swancloud-srv-v0.2.9 (2026-10-14)\n- y") is None and ops.release_of(None) is None


DEPLOYED = [landed("deployer-holds", S1, minutes=0), e("ops.offer", minutes=1, Head=S1, Base="none"), e("ops.approve", minutes=2, Head=S1),
            e("ops.deploy", minutes=3, Head=S1, Phase="start", Base="none"), e("ops.deploy", minutes=4, Head=S1, Phase="step", Step="machine", Outcome="ok"),
            e("ops.deploy", minutes=5, Head=S1, Phase="step", Step="suite", Outcome="ok"), e("ops.deploy", minutes=6, Head=S1, Phase="end", Outcome="ok"),
            e("ops.deploy", env="box", minutes=7, Head=S2, Phase="end", Outcome="ok"),
            landed("doctor-names-step", S2, minutes=8), landed("retry-offered", S3, minutes=9)]


D = "d" * 40
# git log --first-parent of S1..S3 on the kit's main, in ops.RANGE's form: S3 sluice's landing of a branch whose head
# is D, S2 a commit made on main itself.
RANGE_LOG = (f"{S3}\x1f{S2} {D}\x1fchore(land): #69 pull/66\x1f69\x1frecovery (pull/66)\n"
             f"{S2}\x1f{S1}\x1ffix(docs): a commit on main itself\x1f\x1f\n")
MERGED = {D: "fix(timers): every timer job runs under a time limit"}


class TestRange:
    def test_git_names_each_first_parent_commit_and_for_sluices_landing_the_submission_and_pull_request(self):
        assert ops.first_parents(RANGE_LOG) == [
            dict(sha=S3, parents=[S2, D], subject="chore(land): #69 pull/66", landed="69", pr=66),
            dict(sha=S2, parents=[S1], subject="fix(docs): a commit on main itself", landed=None, pr=None)]
        assert ops.first_parents("") == [] and ops.first_parents("not git's\n") is None

    def test_a_landing_of_sluices_is_named_by_the_branch_it_merged_and_one_the_record_holds_by_its_bolt(self):
        commits = ops.first_parents(RANGE_LOG)
        assert ops.range_landings(commits, MERGED, []) == [{"pr": None, "subject": "fix(docs): a commit on main itself"},
                                                           {"pr": 66, "subject": "fix(timers): every timer job runs under a time limit"}]
        assert ops.range_landings(commits, MERGED, [dict(bolt="retry-offered", head=S3)])[1] == {"pr": 66, "subject": "retry-offered"}
        assert ops.range_landings(commits, {}, [])[1]["subject"] == "chore(land): #69 pull/66"


class TestRangesKits:
    """Where a deploy's range is read (Decision 8 of a-kept-repositorys-folder-is-the-runners-container; record 0064): in
    each repository the teams file keeps on the drive's main-level host (crew.kept), at the file's checkout where it
    names the repository for that host, else in the folder of a drive there that lists it."""
    DRIVE = {"label": "madswan", "machine": "deneb", "session": "madswan", "folder": "/d/agentplot",
             "repos": ["agentplot/crew", "agentplot/flume"]}
    FILE = {"host": "deneb", "named": {"agentplot/crew": {"dir": "/r/agentplot/crew", "checkout": "/v/agentplot/crew"}}}

    def test_a_drive_keeping_crew_and_flume_on_a_host_whose_file_names_crew_gives_crews_view_and_flumes_main(self):
        import crew
        fleet = {"hosts": {}, "drives": {"madswan": self.DRIVE}, "repositories": self.FILE}
        assert [k["main"] for k in crew.kept(fleet, "deneb")] == ["/v/agentplot/crew", "/d/agentplot/flume/main"]
        moved = {"hosts": {}, "drives": {"madswan": dict(self.DRIVE, machine="mac-studio")}, "repositories": self.FILE}
        assert [k["main"] for k in crew.kept(moved, "mac-studio")] == ["/d/agentplot/crew/main", "/d/agentplot/flume/main"]
        assert [k["main"] for k in crew.kept({"hosts": {}, "drives": {"madswan": self.DRIVE}}, "deneb")] == [
            "/d/agentplot/crew/main", "/d/agentplot/flume/main"]
        assert crew.kept({"hosts": {}, "drives": {"madswan": dict(self.DRIVE, repos=[])}}, "deneb") == []

    def test_the_range_is_read_in_the_checkouts_the_host_keeps(self, monkeypatch, tmp_path):
        """ops.kit_range probes the resolver's checkouts, here git standing in for the tool."""
        import pathlib
        import subprocess
        view = tmp_path / "v/agentplot/crew"
        view.mkdir(parents=True)
        fleet = {"hosts": {"deneb": {"ssh": "deneb", "kind": "darwin"}},
                 "drives": {"madswan": dict(self.DRIVE, folder=str(tmp_path / "d"))},
                 "repositories": {"host": "deneb", "named": {"agentplot/crew": {"dir": str(tmp_path / "r"), "checkout": str(view)}}}}
        asked = []

        def git(argv, **kw):
            asked.append((argv[2], argv[3]))
            return subprocess.CompletedProcess(argv, 0, stdout="", stderr="")
        monkeypatch.setattr(subprocess, "run", git)
        monkeypatch.setattr(pathlib.Path, "is_dir", lambda self: str(self) in (str(view), str(tmp_path / "d/flume/main")))
        assert ops.kit_range(fleet, "madswan", S1, S2) == (None, None, f"{S2[:7]} is a commit of 2 kits madswan's main level keeps on deneb")
        assert asked == [(str(view), "cat-file"), (str(tmp_path / "d/flume/main"), "cat-file")]

    def test_an_environments_host_is_checked_against_the_teams_files_hosts(self):
        """main-level: a host the teams file's `hosts` does not name is refused before anything is read of it."""
        import argparse
        import crew
        fleet = {"hosts": {"deneb": {"ssh": "deneb", "kind": "darwin"}}, "drives": {}}
        with pytest.raises(crew.Refusal, match="^macbook-pro is no host the teams file's hosts name. hosts: deneb$"):
            ops.quiet(fleet, argparse.Namespace(env="macbook-pro", label="madswan"))


class TestOfferedAgain:
    """An offer of the commit already offered (main-level "The same commit offered again after its card was refused"
    and "... while its card is open"): offer_move on the open offers, what changed and whether ops holds its card."""
    OPEN = {"deneb": e("ops.offer", env="deneb", minutes=1, Head=S1, Base=S2)}
    REFUSED = dict(Act="card.post", On=["env/deneb"], By="swancloud-ops", Key="deploy/deneb",
                   Refused="Pending You refused post_request: This is swc-2-conductor’s card; leave it.")

    def test_an_offer_of_the_commit_offered_changes_its_card_only_for_other_notes_or_steps(self):
        assert ops.handed_changed(NOTES, STEPS, NOTES, STEPS) == [] and ops.handed_changed(None, None, "", None) == []
        assert ops.handed_changed(None, STEPS, NOTES, STEPS) == ["its release notes"]
        assert ops.handed_changed(NOTES, STEPS, NOTES + "\n- one more", None) == ["its release notes", "its after-deploy steps"]

    def test_a_commit_other_than_the_open_offers_is_offered(self):
        assert ops.offer_move(self.OPEN, "deneb", "c" * 40, None, True) == "offer"
        assert ops.offer_move({}, "deneb", S1, None, False) == "offer"

    def test_the_commit_offered_handed_other_files_changes_its_card(self):
        assert ops.offer_move(self.OPEN, "deneb", S1, ["its release notes"], True) == "change"
        assert ops.offer_move(self.OPEN, "deneb", S1, ["its release notes"], False) == "change"

    def test_the_commit_offered_with_the_same_files_posts_its_card_when_ops_holds_none(self):
        assert ops.offer_move(self.OPEN, "deneb", S1, [], False) == "post"

    def test_the_commit_offered_with_the_same_files_while_its_card_is_held_does_nothing(self):
        assert ops.offer_move(self.OPEN, "deneb", S1, [], True) is None

    def test_an_offer_again_after_its_post_was_refused_raises_the_card_once_and_records_no_second_offer(self, monkeypatch, tmp_path):
        import argparse
        import plan
        held, raised, emitted = [self.REFUSED], [], []

        class Acts:
            def __init__(self, fleet):
                pass

            def entries(self, label):
                return held
        monkeypatch.setattr(ops, "entries", lambda label, days=ops.DAYS: [self.OPEN["deneb"]])
        monkeypatch.setattr(ops, "kit_holding", lambda fleet, label, to: ({"repo": "afterthought/swancloud"}, None))
        monkeypatch.setattr(ops, "kept", lambda label, env, to: tmp_path)
        monkeypatch.setattr(plan, "CardActs", Acts)
        monkeypatch.setattr(ops, "raise_deploy", lambda fleet, row, acts=None, note=None: raised.append((row, note)))
        monkeypatch.setattr(ops, "emit", lambda *a, **f: emitted.append(a))
        (tmp_path / "notes.md").write_text(NOTES)
        (tmp_path / "steps.txt").write_text(STEPS)
        a = argparse.Namespace(label="swancloud", env="deneb", to=S1, texts=(NOTES, STEPS), **{"from": S2})
        fleet = dict(FLEET, deployers=["afterthought/swancloud"])
        ops.offer(fleet, a)
        assert raised == [({"label": "swancloud", "key": "deploy/deneb"}, None)] and emitted == []
        assert ((tmp_path / "notes.md").read_text(), (tmp_path / "steps.txt").read_text()) == (NOTES, STEPS)
        held.append(dict(self.REFUSED, Refused=None, Card="req_d2"))
        ops.offer(fleet, a)
        assert len(raised) == 1 and emitted == []


class TestDeployers:
    """main-level, "A deploy offer comes only from a deployer the host names" (record 0071; code.12): ops.offer_refusal,
    and ops.offer refusing before anything is recorded or raised."""
    SITE = {"name": "site", "repo": "pat/site", "dir": "/pat/site", "main": "/pat/site/main"}

    def test_a_kit_whose_deployer_is_named_is_offered(self):
        assert ops.offer_refusal(["pat/site"], self.SITE) is None

    def test_a_kit_with_no_deployer_named_is_refused_naming_it_and_deployers(self):
        assert ops.offer_refusal([], self.SITE) == (
            "crew offers no deploy of pat/site: this host's teams file names no deployer for it in `deployers`, which names "
            "none; nothing is offered")
        assert "which names pat/blog" in ops.offer_refusal(["pat/blog"], self.SITE)

    def test_a_commit_no_kept_checkout_holds_is_refused_saying_so(self):
        why = "abc1234 is a commit of no kit pat's main level keeps on pats-mac"
        assert ops.offer_refusal(["pat/site"], None, why) == f"crew offers no deploy: {why}; nothing is offered"

    @pytest.mark.parametrize("deployers, held", [([], (SITE, None)), (["pat/site"], (None, "abc1234 is a commit of no kit pat's "
                                                                                     "main level keeps on pats-mac"))])
    def test_a_refused_offer_records_and_raises_nothing(self, monkeypatch, deployers, held):
        import argparse
        import crew
        done = []
        monkeypatch.setattr(ops, "kit_holding", lambda fleet, label, to: held)
        for name in ("emit", "raise_deploy", "entries", "kept"):
            monkeypatch.setattr(ops, name, lambda *a, **k: done.append(a) or pytest.fail("the refused offer went on"))
        a = argparse.Namespace(label="pat", env="prod", to="abc1234" + "0" * 33, texts=(None, None), **{"from": "none"})
        with pytest.raises(crew.Refusal, match="nothing is offered$"):
            ops.offer(dict(FLEET, deployers=deployers), a)
        assert done == []


class TestForwarded:
    ARGV = ["offer", "srv", "--label", "swancloud", "--to", S2, "--from", S1, "--notes", "/tmp/n.md", "--steps", "/tmp/s.txt"]

    def test_an_offer_run_away_from_the_main_level_carries_its_files_text_and_no_path(self):
        a = ops.parser().parse_args(self.ARGV)
        argv, carried = ops.forwarded(a, self.ARGV, NOTES, STEPS)
        assert argv == ["offer", "srv", "--label", "swancloud", "--to", S2, "--from", S1, "--handed", "-"]
        assert ops.carried_texts(carried) == (NOTES, STEPS, None)

    def test_any_other_command_and_an_offer_with_no_files_run_as_given(self):
        word = ["word", "srv", "--label", "swancloud"]
        assert ops.forwarded(ops.parser().parse_args(word), word, None, None) == (word, None)
        bare = self.ARGV[:8]
        assert ops.forwarded(ops.parser().parse_args(bare), bare, None, None) == (bare, None)

    def test_a_record_run_away_from_the_main_level_carries_its_rows_and_no_path(self):
        rows = '[{"name":"deployer","state":"ok"}]'
        for given in (["--rows", "/tmp/r.json"], ["--rows=/tmp/r.json"]):
            argv = ["record", "deneb", "--label", "swancloud", "--to", S2, "--act", "step", "--step", "suite", *given, "--outcome", "ok"]
            assert ops.forwarded(ops.parser().parse_args(argv), argv, None, None, rows=rows) == (
                ["record", "deneb", "--label", "swancloud", "--to", S2, "--act", "step", "--step", "suite", "--outcome", "ok", "--rows", "-"], rows)
        end = ["record", "deneb", "--label", "swancloud", "--to", S2, "--act", "end", "--outcome", "done"]
        assert ops.forwarded(ops.parser().parse_args(end), end, None, None) == (end, None)

    def test_a_records_rows_are_read_where_it_was_given_and_what_cant_be_read_is_named(self, tmp_path, monkeypatch):
        (tmp_path / "r.json").write_text('[ {"name": "deployer"} ]')
        a = ops.parser().parse_args(["record", "deneb", "--label", "swancloud", "--to", S2, "--act", "step", "--rows", str(tmp_path / "r.json")])
        assert ops.recorded_rows(a) == '[{"name":"deployer"}]'
        a.rows = str(tmp_path / "gone.json")
        with pytest.raises(ops.Refusal, match="the rows file .*gone.json can't be read as JSON"):
            ops.recorded_rows(a)
        a.rows = "-"
        monkeypatch.setattr(ops.sys, "stdin", io.StringIO("not json"))
        with pytest.raises(ops.Refusal, match="the rows carried on the stdin can't be read as JSON"):
            ops.recorded_rows(a)
        a.rows = None
        assert ops.recorded_rows(a) is None

    def test_a_step_run_away_from_the_main_level_carries_its_text_and_no_path(self):
        text = "https://github.com/WilldanGroup/switchboard-kit/actions/runs/38612817613\n"
        for given in (["--text", "/tmp/gate.txt"], ["--text=/tmp/gate.txt"]):
            argv = ["step", "deneb", "--label", "swancloud", "--to", S2, "--key", "gate-1", *given, "--doer", "user", "--state", "waiting"]
            assert ops.forwarded(ops.parser().parse_args(argv), argv, None, None, text=text) == (
                ["step", "deneb", "--label", "swancloud", "--to", S2, "--key", "gate-1", "--doer", "user", "--state", "waiting", "--text", "-"], text)
        done = ["step", "deneb", "--label", "swancloud", "--key", "gate-1", "--state", "done"]
        assert ops.forwarded(ops.parser().parse_args(done), done, None, None) == (done, None)

    def test_a_steps_text_is_read_where_it_was_given_and_what_cant_be_read_is_named(self, tmp_path, monkeypatch):
        (tmp_path / "gate.txt").write_text("- why: the gate is yours\n")
        a = ops.parser().parse_args(["step", "deneb", "--label", "swancloud", "--key", "gate-1", "--state", "waiting", "--text", str(tmp_path / "gate.txt")])
        assert ops.stepped_text(a) == "- why: the gate is yours\n"
        a.text = str(tmp_path / "gone.txt")
        with pytest.raises(ops.Refusal, match="the step's text .*gone.txt can't be read"):
            ops.stepped_text(a)
        a.text = "-"
        monkeypatch.setattr(ops.sys, "stdin", io.StringIO("carried\n"))
        assert ops.stepped_text(a) == "carried\n"
        a.text = None
        assert ops.stepped_text(a) is None

    def test_what_crew_cant_read_on_the_stdin_is_said(self):
        assert ops.carried_texts('{"notes": null, "steps": "x"}') == (None, "x", None)
        assert ops.carried_texts("")[2].startswith("it is not JSON")
        assert ops.carried_texts('{"notes": 1, "steps": null}')[2] == 'it is not {"notes", "steps"}, each text or null'

    def test_handed_text_is_given_in_place_of_the_files_never_beside_them(self):
        a = ops.parser().parse_args([x if x != "swancloud" else "wldn" for x in self.ARGV] + ["--handed", "-"])
        assert ops.args_refusal(FLEET, a) == "--handed carries the text of the files --notes and --steps name, so it is given in their place"


class TestDeployCard:
    def test_the_notes_and_steps_handed_are_on_its_face_with_the_landings_since_the_environments_last_deploy_in_its_details(self):
        offer = e("ops.offer", minutes=10, Head=S3, Base=S1)
        steps = ops.handed_steps(STEPS, "mac-studio", "swancloud")[0]
        f = ops.deploy_facts("mac-studio", offer, DEPLOYED + [offer], (ops.first_parents(RANGE_LOG), MERGED, None), NOTES, steps)
        assert (f["head"], f["base"], f["landings"], f["landings_why"]) == (S3, S1, [{"pr": None, "subject": "doctor-names-step"},
                                                                                       {"pr": 66, "subject": "retry-offered"}], None)
        assert (f["release"], f["before"], f["after"]) == ("swancloud-srv-v0.3.0", [], [])
        c = cards.deploy_card(f)["card"]
        assert c["summary"] == "2 landings since mac-studio's last deploy (aaaaaaa). After the deploy: 2 steps, 0 yours."
        notes, listed = c["artifacts"]
        assert (notes["lang"], notes["title"], notes["lines"]) == ("markdown", "What's in it: swancloud-srv-v0.3.0", NOTES.split("\n"))
        assert listed["lines"] == ["2  restart crew's teams", "   swancloud-ops, held for your word", "1  restart the box's herdr",
                                   "   swancloud-ops"]
        assert c["context"]["background"] == "Landings since mac-studio's last deploy:\ndoctor-names-step\n#66 retry-offered"

    def test_an_offer_handed_no_notes_gives_the_ranges_commits_from_git_though_the_record_holds_no_landing_of_them(self):
        offer = e("ops.offer", minutes=10, Head=S3, Base=S1)
        f = ops.deploy_facts("mac-studio", offer, [offer], (ops.first_parents(RANGE_LOG), MERGED, None))
        c = cards.deploy_card(f)["card"]
        assert c["summary"] == "2 landings since mac-studio's last deploy (aaaaaaa). The kit handed no release notes."
        assert [(a["lang"], a["title"], a["lines"]) for a in c["artifacts"]] == [
            ("text", "What's in it: 2 landings", ["fix(docs): a commit on main itself", "#66 fix(timers): every timer job runs",
                                                  "  under a time limit"])]

    def test_a_range_git_cant_read_is_said_rather_than_counted(self):
        offer = e("ops.offer", minutes=10, Head=D, Base=S1)
        why = "ddddddd is a commit of no kit swancloud's main level keeps on mac-studio"
        f = ops.deploy_facts("mac-studio", offer, DEPLOYED + [offer], (None, None, why))
        assert f["landings"] == [] and f["landings_why"] == why
        c = cards.deploy_card(f)["card"]
        assert c["summary"].startswith(f"Which landings it carries since mac-studio's last deploy (aaaaaaa) can't be read: {why}.")
        assert [(a["title"], a["lines"][0]) for a in c["artifacts"]] == [("What's in it", "ddddddd is a commit of no kit")]

    def test_the_first_deploy_carries_all_of_main_and_reads_no_range(self):
        offer = e("ops.offer", minutes=10, Head=S2, Base="none")
        f = ops.deploy_facts("mac-studio", offer, DEPLOYED + [offer], (None, None, "never read"))
        assert (f["base"], f["landings"], f["landings_why"]) == (None, [], None)
        c = cards.deploy_card(f)["card"]
        assert c["summary"] == "The first deploy to mac-studio, carrying all of main up to bbbbbbb. The kit handed no release notes. It comes after box."
        assert [(a["title"], a["lines"]) for a in c["artifacts"]] == [("What's in it", ["All of main up to bbbbbbb"])]

    def test_a_newer_offer_changes_the_card_of_one_unanswered_and_waits_on_an_approved_ones_deploy(self):
        newer = e("ops.offer", minutes=3, Head=S2, Base="none")
        assert ops.deploy_move([OFFER], "mac-studio", None) == ("post", None)
        assert ops.deploy_move([OFFER, newer], "mac-studio", "req_1") == ("change", "Now offering bbbbbbb, which includes aaaaaaa")
        approved = [OFFER, e("ops.approve", minutes=2, Head=S1), newer]
        assert ops.deploy_move(approved, "mac-studio", "req_1") == (
            None, "its card asks for the deploy of aaaaaaa, approved, and the offer of bbbbbbb is raised once that deploy ends")
        assert ops.deploy_move(approved, "mac-studio", None) == ("post", None)
        assert ops.deploy_move([OFFER, e("ops.approve", minutes=2, Head=S1)], "mac-studio", "req_1") == (None, "no deploy of mac-studio is offered")

    def test_its_card_closes_with_each_steps_outcome_or_the_step_that_failed_and_its_log(self):
        assert ops.deploy_outcome(DEPLOYED, "mac-studio", S1, "ok") == "Deployed aaaaaaa to mac-studio: machine ok, suite ok."
        failed = DEPLOYED + [e("ops.deploy", minutes=11, Head=S1, Phase="start"),
                             e("ops.deploy", minutes=12, Head=S1, Phase="step", Step="guests", Outcome="failed", Log="/var/log/deployer/guests.log")]
        assert ops.deploy_outcome(failed, "mac-studio", S1, "failed") == "The deploy of aaaaaaa to mac-studio failed at guests; its log: /var/log/deployer/guests.log."
        assert ops.deploy_outcome([], "srv", S2, "failed", "/tmp/run.log") == "The deploy of bbbbbbb to srv failed; its log: /tmp/run.log."

    def test_a_newer_deploys_end_closes_the_card_naming_that_deploy_and_the_head_the_user_approved(self):
        ran = [e("ops.deploy", minutes=3, Head=S2, Phase="start"), e("ops.deploy", minutes=4, Head=S2, Phase="step", Step="machine", Outcome="ok")]
        assert ops.deploy_outcome(ran, "mac-studio", S2, "done", word=S1) == "Deployed bbbbbbb to mac-studio, newer than the aaaaaaa you approved: machine ok."
        assert ops.deploy_outcome([], "srv", S2, "failed", "/tmp/run.log", word=S1) == (
            "The deploy of bbbbbbb to srv, newer than the aaaaaaa you approved, failed; its log: /tmp/run.log.")
        assert ops.deploy_outcome(DEPLOYED, "mac-studio", S1, "ok", word=S1) == "Deployed aaaaaaa to mac-studio: machine ok, suite ok."

    @pytest.mark.parametrize("before,closed", [
        ([OFFER, e("ops.approve", minutes=2, Head=S1), e("ops.deploy", minutes=3, Head=S2, Phase="start")],
         [("swancloud-ops", "deploy/mac-studio", "Deployed bbbbbbb to mac-studio, newer than the aaaaaaa you approved.")]),
        ([OFFER, e("ops.deploy", minutes=1, Head=S2, Phase="start"), e("ops.approve", minutes=2, Head=S1)], []),
    ])
    def test_a_deploys_end_closes_the_card_of_the_word_it_spends_and_no_other(self, monkeypatch, before, closed):
        import argparse
        import plan
        es, got = list(before), []
        monkeypatch.setattr(ops, "entries", lambda label, days=ops.DAYS: es)
        monkeypatch.setattr(ops, "emit", lambda label, act, env, why, refused=None, **f: es.append(
            e(act, env=env, minutes=5, **{k: v for k, v in f.items() if v is not None})))
        monkeypatch.setattr(plan, "row_card_close", lambda fleet, label, owner, key, outcome=None, **k: got.append((owner, key, outcome)))
        monkeypatch.setattr(ops, "raise_deploy", lambda fleet, row, acts=None, note=None: None)
        a = argparse.Namespace(label="swancloud", env="mac-studio", to=S2, act="end", step=None, outcome="done", log=None, rows_json=None,
                               does=None, **{"from": None})
        ops.record_cmd(FLEET, a)
        assert got == closed

    def test_a_failed_deploys_card_closes_naming_what_the_user_does_after_its_step_and_log_and_with_none_as_before(self):
        """swancloud deploy.6: the deployer's words of what the user does, handed with the end (--does), follow the step
        that failed and its log as it wrote them; handed none, or ending well, the close is as it was."""
        does = "run `clan vars generate srv`, land `vars/` on main, then ask ops to offer this deploy again"
        failed = [e("ops.deploy", minutes=11, Head=S1, Phase="start"),
                  e("ops.deploy", minutes=12, Head=S1, Phase="step", Step="guests", Outcome="failed", Log="/var/log/deployer/guests.log")]
        said = "The deploy of aaaaaaa to mac-studio failed at guests; its log: /var/log/deployer/guests.log."
        assert ops.deploy_outcome(failed, "mac-studio", S1, "failed", None, does) == f"{said} What you do: {does}."
        assert ops.deploy_outcome(failed, "mac-studio", S1, "failed", None, "Read the log.") == f"{said} What you do: Read the log."
        assert ops.deploy_outcome(failed, "mac-studio", S1, "failed", None, "  read\n the   log ") == f"{said} What you do: read the log."
        assert ops.deploy_outcome(failed, "mac-studio", S1, "failed") == said
        assert ops.deploy_outcome(failed, "mac-studio", S1, "failed", None, " \n") == said
        assert ops.deploy_outcome([], "srv", S2, "failed", "/tmp/run.log", "read the log") == (
            "The deploy of bbbbbbb to srv failed; its log: /tmp/run.log. What you do: read the log.")
        assert ops.deploy_outcome(DEPLOYED, "mac-studio", S1, "ok", None, does) == "Deployed aaaaaaa to mac-studio: machine ok, suite ok."

    def test_a_records_words_of_what_the_user_does_are_kept_on_its_entry_and_close_its_card(self, monkeypatch):
        """crew ops record --does, on a failed end: the words go on the ops.deploy entry as Does and into the close."""
        import plan
        es, got, closed = [OFFER, e("ops.approve", minutes=2, Head=S1)], [], []
        monkeypatch.setattr(ops, "entries", lambda label, days=ops.DAYS: es)

        def emit(label, act, env, why, **f):
            got.append((act, f))
            es.append(e(act, env=env, minutes=5, **{k: v for k, v in f.items() if v is not None}))
        monkeypatch.setattr(ops, "emit", emit)
        monkeypatch.setattr(plan, "row_card_close", lambda fleet, label, owner, key, outcome: closed.append((key, outcome)))
        monkeypatch.setattr(ops, "raise_deploy", lambda fleet, row: closed.append(("raised", row["key"])))
        argv = ["record", "mac-studio", "--label", "wldn", "--to", S1, "--act", "end", "--outcome", "failed", "--log", "/tmp/run.log",
                "--does", "read the log"]
        a = ops.parser().parse_args(argv)
        a.rows_json = None
        ops.record_cmd(FLEET, a)
        assert got == [("ops.deploy", dict(Head=S1, Base=None, Phase="end", Step=None, Outcome="failed", Log="/tmp/run.log", Rows=None,
                                            Does="read the log"))]
        assert closed == [("deploy/mac-studio", "The deploy of aaaaaaa to mac-studio failed; its log: /tmp/run.log. What you do: read the log.")]


ROTATE = """rotate the kanidm admin password
in its vault
- why: Only you hold the vault, and no check can tell it was done.
- where: a terminal on mac-studio
- command: clan vars generate swancloud-srv --generator kanidm-admin
    --regenerate
- command: clan machines update swancloud-srv
- done: kanidm's login page takes the new password.
"""


class TestStepCard:
    def test_the_users_step_is_a_do_with_its_words_where_each_command_whole_and_when_it_is_done(self):
        f = ops.step_facts("srv", 1, e("ops.step", env="srv", Key="rotate/1", State="waiting", Doer="user", Text=ROTATE), "swancloud")
        assert (f["text"], f["doer"], f["held"], f["where"]) == ("rotate the kanidm admin password in its vault", "user", False, "a terminal on mac-studio")
        assert f["commands"] == ["clan vars generate swancloud-srv --generator kanidm-admin --regenerate", "clan machines update swancloud-srv"]
        c = cards.step_card(f)["card"]
        assert (c["kind"], c["intent"], c["summary"]) == (
            "action", "do", "Only you hold the vault, and no check can tell it was done. It waits on you on srv.")
        assert c["title"] == "rotate the kanidm admin password in its vault, on srv"
        assert c["action"]["steps"][0]["command"] == "clan vars generate swancloud-srv --generator kanidm-admin --regenerate"
        assert c["action"]["done"] == "kanidm's login page takes the new password."
        assert ops.step_words(" ".join(ROTATE.split())) == ops.step_words(ROTATE)

    def test_the_cutovers_card_is_a_plain_sentence_of_the_step_and_the_hosts_it_releases(self):
        """rail-cards "The Archives disk's card": its words and the four hosts, its why, and no id of crew's."""
        g, = ops.groups(CUTOVER)
        f = ops.step_facts("mac-studio", 7, g["steps"][0][2], "afterthought", group=g["steps"])
        out = cards.step_card(dict(f, key="op/mac-studio/7"))
        c = out["card"]
        assert out["key"] == "op/mac-studio/7" and out["heads"] == CUTOVER_HEADS.split()
        assert c["title"] == f"Move the Archives disk from mac-studio to deneb, so mac-studio, macbook-pro, deneb and {CHA} can deploy"
        said = f"It releases the deploys of mac-studio, macbook-pro, deneb and {CHA}; one answer settles it on each."
        assert c["summary"] == f"{DISK_WHY} {said}"
        assert not re.search(r"record \d|[a-z]+\.\d+", said + c["title"]) and "artifacts" not in c

    def test_a_step_after_one_hosts_deploy_reads_after_its_deploy(self):
        f = ops.step_facts("srv", 1, e("ops.step", env="srv", Head="c882cff" + "0" * 33, Key="rotate", State="waiting", Doer="user",
                                       Text="Rotate the kanidm admin password."), "swancloud")
        out = cards.step_card(f)
        assert out["card"]["title"] == "Rotate the kanidm admin password, after srv's deploy"
        assert out["heads"] == ["srv@c882cff" + "0" * 33] and out["card"]["summary"].endswith("It waits on you on srv.")

    def test_nine_hosts_past_half_a_title_are_counted_and_named_in_the_summary(self):
        """rail-cards "More hosts than the title holds"."""
        hosts = [f"swancloud-host-{i}" for i in range(1, 10)]
        steps = [disk(x, i, When="before") for i, x in enumerate(hosts)]
        g, = ops.groups(steps)
        c = cards.step_card(ops.step_facts(hosts[0], 1, steps[0], "swancloud", group=g["steps"]))["card"]
        assert c["title"] == "Move the Archives disk from mac-studio to deneb, so 9 hosts can deploy"
        assert all(x in c["summary"] for x in hosts) and len(c["title"]) <= cards.TITLE
        long = [disk(x, i, When="before", Text="Move every disk " + "and every shelf " * 8 + "to deneb.") for i, x in enumerate(hosts)]
        g, = ops.groups(long)
        c = cards.step_card(ops.step_facts(hosts[0], 1, long[0], "swancloud", group=g["steps"]))["card"]
        assert c["title"].endswith("…, so 9 hosts can deploy") and len(c["title"]) <= cards.TITLE

    def test_a_held_steps_card_is_a_choice_of_when_saying_what_now_cuts(self):
        step = e("ops.step", Key="restart-teams/1", State="waiting", Doer="main-ops", When="quiet held", Text="restart crew's teams\n- why: It ends a stage.")
        f = ops.step_facts("mac-studio", 2, step, "swancloud", ["atl-1-unit-2"])
        assert (f["doer"], f["held"], f["consequences"]) == ("swancloud-ops", True, {"now": "It runs at once, cutting the stage of atl-1-unit-2"})
        c = cards.step_card(f)["card"]
        assert (c["kind"], c["recommendedIds"]) == ("choice", ["quiet"])
        assert [(o["id"], o["consequence"]) for o in c["options"]] == [("quiet", "No stage is cut; it could be hours"),
                                                                       ("now", "It runs at once, cutting the stage of atl-1-unit-2"), ("skip", "It is not done")]
        assert ops.step_facts("mac-studio", 2, step, "swancloud", [])["consequences"]["now"] == "It runs at once; no stage is working on mac-studio now"
        assert ops.step_facts("mac-studio", 2, step, "swancloud", "herdr did not answer")["consequences"]["now"] == (
            "It runs at once, whatever is working on mac-studio: crew could not tell what is (herdr did not answer)")
        assert ops.step_facts("mac-studio", 2, dict(step, Text=None), "swancloud")["text"] == "restart-teams/1"


RUN = "https://github.com/WilldanGroup/switchboard-kit/actions/runs/38612817613"
SHA4 = "4f2a9c1" + "0" * 33


def gate(text=RUN + "\n", **f):
    """swb-4's break-glass stand, 2026-10-14: switchboard-kit's run held at dev's gate, whose one reviewer is the user,
    recorded as the user's step with the gate's link as its text (plan.14)."""
    return e("ops.step", env="dev", minutes=1, Key="gate-38612817613", **dict(dict(Head=SHA4, State="waiting", Doer="user", Text=text), **f))


class TestGate:
    def test_a_users_step_whose_words_are_one_link_alone_is_a_gate_its_facts_carrying_the_link_and_the_commit(self):
        assert ops.gate_of(gate()) == RUN
        f = ops.step_facts("dev", 1, gate(), "wldn")
        assert (f["gate"], f["to"], f["text"], f["doer"], f["why"]) == (RUN, SHA4, RUN, "user", None)
        assert ops.step_facts("dev", 1, gate(Head=None), "wldn")["to"] is None

    def test_a_link_with_a_why_after_it_is_a_gate_with_its_why(self):
        f = ops.step_facts("dev", 1, gate(RUN + "\n- why: the break-glass stand, while the tenant is down.\n"), "wldn")
        assert (f["gate"], f["why"]) == (RUN, "the break-glass stand, while the tenant is down.")

    def test_words_around_a_link_or_an_agents_step_are_no_gate(self):
        assert ops.gate_of(gate("Open https://example.com and rotate the key")) is None
        assert ops.gate_of(gate(f"{RUN} {RUN}")) is None and ops.gate_of(gate("ftp://example.com/run")) is None
        assert ops.gate_of(gate(Doer="main-ops", Agent="wldn-ops", When="held")) is None
        assert ops.step_facts("dev", 1, gate(Text=None), "wldn")["gate"] is None

    def test_the_gates_card_is_the_users_do_to_approve_it_there_and_an_agents_step_held_with_a_link_is_the_choice_of_when(self):
        c = cards.step_card(ops.step_facts("dev", 1, gate(), "wldn"))["card"]
        assert (c["title"], c["kind"], c["action"]["steps"], c["action"]["where"]) == (
            "Approve the deploy of 4f2a9c1 to dev at its gate", "action", [{"text": RUN}], RUN)
        held = ops.step_facts("dev", 1, gate(Doer="main-ops", Agent="wldn-ops", When="held"), "wldn", [])
        assert cards.step_card(held)["card"]["kind"] == "choice"


def card(act, key, card_id, minutes, **f):
    return dict(Act=act, Key=key, Card=card_id, At=f"2026-10-12T11:{minutes:02d}:00Z", **f)


class TestOneStepCardAtATime:
    STEPS = [e("ops.step", minutes=1, Head=S1, Key="restart-teams/1", State="handed", Doer="dispatcher"),
             e("ops.step", minutes=2, Head=S1, Key="rotate/1", State="waiting", Doer="user"),
             e("ops.step", minutes=3, Head=S1, Key="restart-herdr/1", State="waiting", Doer="main-ops", When="held")]
    DEPLOY = [card("card.post", "deploy/mac-studio", "req_d", 1, By="wldn-ops")]

    def test_the_first_step_that_waits_on_the_user_is_raised_and_the_next_only_once_its_card_closes(self):
        due, open_ = ops.step_due(self.STEPS, self.DEPLOY, "mac-studio")
        assert (due["row"], due["steps"][0][1], open_) == ("op/mac-studio/2", ("mac-studio", S1, "rotate/1"), None)
        posted = self.DEPLOY + [card("card.post", "op/mac-studio/2", "req_s2", 2, By="wldn-ops")]
        assert ops.step_due(self.STEPS, posted, "mac-studio") == (None, "op/mac-studio/2")
        done = self.STEPS + [e("ops.step", minutes=4, Head=S1, Key="rotate/1", State="done")]
        closed = posted + [card("card.close", "op/mac-studio/2", "req_s2", 3, State="closed")]
        due, open_ = ops.step_due(done, closed, "mac-studio")
        assert (due["row"], due["steps"][0][1][2], open_) == ("op/mac-studio/3", "restart-herdr/1", None)
        follows = cards.follows_of("step", {"env": "mac-studio", "key": "op/mac-studio/3"}, closed, "wldn-ops")
        assert follows == "req_s2" and cards.follows_of("step", {"env": "mac-studio", "key": "op/mac-studio/2"}, self.DEPLOY, "wldn-ops") == "req_d"

    def test_a_step_whose_card_was_raised_is_not_raised_again_and_another_environments_card_holds_none(self):
        had = self.DEPLOY + [card("card.post", "op/mac-studio/2", "req_s2", 2), card("card.close", "op/mac-studio/2", "req_s2", 3),
                             card("card.post", "op/mac-studio/3", "req_s3", 4), card("card.close", "op/mac-studio/3", "req_s3", 5),
                             card("card.post", "op/box/1", "req_b1", 6)]
        assert ops.step_due(self.STEPS, had, "mac-studio") == (None, None)
        assert ops.step_due(self.STEPS, self.DEPLOY + had[-1:], "mac-studio")[0]["row"] == "op/mac-studio/2"

    def test_a_rows_point_has_come_when_it_is_next_due_or_its_card_is_the_one_open_as_the_rails_sweep_asks(self):
        assert ops.step_point(self.STEPS, self.DEPLOY, "op/mac-studio/2")[0]["row"] == "op/mac-studio/2"
        assert ops.step_point(self.STEPS, self.DEPLOY, "op/mac-studio/3") == (None, "its step waits on no one, or another's card comes first")
        posted = self.DEPLOY + [card("card.post", "op/mac-studio/2", "req_s2", 2)]
        assert ops.step_point(self.STEPS, posted, "op/mac-studio/2")[0]["steps"][0][1] == ("mac-studio", S1, "rotate/1")
        assert ops.step_point(self.STEPS, posted, "op/mac-studio/3") == (None, "card op/mac-studio/2 is open: this step's card is raised when it closes")
        done = self.STEPS + [e("ops.step", minutes=4, Head=S1, Key="rotate/1", State="done")]
        assert ops.step_point(done, posted, "op/mac-studio/2") == (None, "its step no longer waits on the user")

    SHARED = [card("card.post", "deploy/deneb", "req_dd", 1, By="afterthought-ops"),
              card("card.post", "op/mac-studio/1", "req_m1", 2, By="afterthought-ops", Heads=f"mac-studio@{S1} deneb@{S1}")]

    def test_a_shared_card_holds_a_hosts_own_step_back_and_its_card_then_follows_it(self):
        """rail-cards "A shared step's card holds a host's own step back"."""
        es = [disk("mac-studio", 1), disk("deneb", 2), disk("deneb", 3, key="rotate-kanidm", Text="Rotate the kanidm admin password.")]
        assert ops.step_due(es, self.SHARED, "deneb") == (None, "op/mac-studio/1")
        assert ops.step_point(es, self.SHARED, "op/deneb/2") == (None, "card op/mac-studio/1 is open: this step's card is raised when it closes")
        done = es + [e("ops.step", env=x, minutes=4, Head=S1, Key=DISK, State="done", Doer="user") for x in ("mac-studio", "deneb")]
        closed = self.SHARED + [card("card.close", "op/mac-studio/1", "req_m1", 5, State="closed")]
        due, _ = ops.step_due(done, closed, "deneb")
        assert due["row"] == "op/deneb/2"
        assert cards.follows_of("step", {"env": "deneb", "key": "op/deneb/2"}, closed, "afterthought-ops") == "req_m1"

    def test_two_shared_steps_recorded_in_opposite_orders_raise_one_then_the_other(self):
        """rail-cards "Two shared steps recorded in opposite orders"."""
        a, b = DISK, "rotate-kanidm"
        es = [disk("mac-studio", 1, key=a), disk("deneb", 2, key=b), disk("mac-studio", 3, key=b), disk("deneb", 4, key=a)]
        assert [ops.step_due(es, [], x)[0]["row"] for x in ("mac-studio", "deneb")] == ["op/mac-studio/1", "op/mac-studio/1"]
        posted = [card("card.post", "op/mac-studio/1", "req_a", 5, By="afterthought-ops", Heads=f"mac-studio@{S1} deneb@{S1}")]
        assert [ops.step_due(es, posted, x) for x in ("mac-studio", "deneb")] == [(None, "op/mac-studio/1")] * 2
        done = es + [e("ops.step", env=x, minutes=6, Head=S1, Key=a, State="done", Doer="user") for x in ("mac-studio", "deneb")]
        closed = posted + [card("card.close", "op/mac-studio/1", "req_a", 7, State="closed")]
        assert [ops.step_due(done, closed, x)[0]["row"] for x in ("mac-studio", "deneb")] == ["op/deneb/1", "op/deneb/1"]

    def test_a_step_a_host_records_after_the_answer_follows_the_answered_card_saying_so(self, monkeypatch):
        """rail-cards "A host records the step after the user answered"."""
        from test_card_commands import Acts, MATCHED, POSTED
        answered = [card("card.post", "op/mac-studio/7", "req_7", 6, By="afterthought-ops", Heads=CUTOVER_HEADS),
                    card("card.answer", "op/mac-studio/7", "req_7", 7, By="afterthought-ops"),
                    card("card.close", "op/mac-studio/7", "req_7", 8, By="afterthought-ops", State="closed", Answer="done")]
        settled = CUTOVER + [e("ops.step", env=x, minutes=9, Head=S2 if x == CHA else S1, Key=DISK, State="done", Doer="user")
                             for x in ("mac-studio", "macbook-pro", "deneb", CHA)] + [disk(SRV, 10)]
        due, _ = ops.step_due(settled, answered, SRV)
        assert due["row"] == f"op/{SRV}/1" and ops.answered_card(settled, answered, due, "afterthought-ops") == "req_7"
        monkeypatch.setattr(ops, "entries", lambda label, days=ops.DAYS: settled)
        monkeypatch.setattr(ops, "ops_where", lambda fleet, label: ("/b/main", "github.com/o/b"))
        a = Acts({"match_area": (MATCHED, None), "post_request": (dict(POSTED, requestId="req_srv"), None)}, entries=answered,
                 caller="afterthought-ops")
        a.kits = lambda label: ()
        assert ops.raise_step(FLEET, {"label": "afterthought", "key": f"op/{SRV}/1"}, a) == "req_srv"
        sent = a.calls[-1][1]
        assert sent["follows"] == "req_7" and sent["summary"].startswith(
            "You answered the card before this one, posted 2026-10-12 11:06 UTC, by 11:08 UTC: done. Since then: "
            f"{SRV} has recorded this step, which that answer did not settle.")


class TestStepRecordedAgain:
    """Read on mac-studio on 2026-10-18: the deployer recorded swancloud-srv's step bd0f8289b1d8 on 2026-10-16; a rail
    read raised its card, op/swancloud-srv/1, from that text; swancloud-ops recorded the step again with new text a
    minute later, and crew said only "card op/swancloud-srv/1 is open: the next step's card is raised when it closes",
    the card keeping the deployer's text."""
    K = ("swancloud-srv", S1, "bd0f8289b1d8")
    KEY = "op/swancloud-srv/1"
    WAS = "1. Sign in on deneb: tailscale up against headscale.\n- doer: user\n- why: each is a sign-in the user's hand approves"
    NOW = ("Sign in on deneb: tailscale against headscale.\n- why: only you can sign in on it.\n- where: at deneb\n"
           "- command: PORTLESS_LAN=0 portless service install")

    def step(self, minutes, text, key="bd0f8289b1d8", **f):
        return e("ops.step", env="swancloud-srv", minutes=minutes, Head=S1, Key=key, State="waiting", **dict(dict(Doer="user", Text=text), **f))

    def posted(self, act="card.post", key=KEY, card_id="req_2a16", minutes=4, **f):
        return card(act, key, card_id, minutes, By="swancloud-ops", **f)

    def again(self, *written, es=None):
        """step_again on this host's record as written, its ops entries the drive's unless es gives them, as (its card's
        key, its id, the change note, whether its kind changed)."""
        got = ops.step_again([x for x in written if x["Act"].startswith("ops.")] if es is None else es, list(written), self.K, "swancloud")
        return got and (got["key"], got["card"], got["note"], got["kind_changed"])

    def test_a_step_recorded_again_with_new_words_changes_its_open_card_in_place_naming_what_changed(self):
        assert self.again(self.step(1, self.WAS), self.posted(), self.posted(), self.step(5, self.NOW)) == (
            self.KEY, "req_2a16", "Recorded again: its words changed", False)

    def test_a_step_recorded_again_as_its_card_shows_it_changes_nothing_and_a_change_made_is_what_the_card_shows(self):
        assert self.again(self.step(1, self.WAS), self.posted(), self.step(5, self.WAS)) == (self.KEY, "req_2a16", None, False)
        written = [self.step(1, self.WAS), self.posted(), self.step(5, self.NOW), self.posted("card.update", minutes=6), self.step(7, self.NOW)]
        assert self.again(*written)[2] is None
        written[3] = dict(written[3], Refused="Pending You refused the change: Too many requests.")
        assert self.again(*written)[2] == "Recorded again: its words changed"

    def test_a_doer_changed_between_the_user_and_an_agent_held_changes_the_cards_kind(self):
        held = self.step(5, self.WAS, Doer="main-ops", When="held")
        assert self.again(self.step(1, self.WAS), self.posted(), held) == (self.KEY, "req_2a16", "Recorded again: its doer and its hold changed", True)
        other = dict(held, Agent="swancloud-dispatch-swancloud-srv")
        assert self.again(self.step(1, self.WAS), self.posted(), held, self.posted("card.update", minutes=6), other) == (
            self.KEY, "req_2a16", "Recorded again: its doer changed", False)

    def test_a_step_whose_own_card_is_not_open_has_no_card_changed(self):
        assert self.again(self.step(1, self.WAS)) is None
        assert self.again(self.step(1, self.WAS), self.posted(), card("card.close", self.KEY, "req_2a16", 5, State="withdrawn"), self.step(6, self.NOW)) is None
        first = self.step(0, "rotate the key", key="rotate/1")
        assert self.again(first, self.posted(), self.step(1, self.WAS), self.step(5, self.NOW)) is None

    def test_a_card_whose_steps_entry_this_hosts_record_no_longer_reaches_is_changed_to_the_step_as_recorded(self):
        assert self.again(self.posted(), self.step(5, self.NOW), es=[self.step(1, self.WAS), self.step(5, self.NOW)]) == (
            self.KEY, "req_2a16", "Recorded again", False)

    # rail-cards "A step's card changes as environments come to it or leave it" (Decision 7): step_again over a shared
    # card, and crew ops step's acts once it is recorded.
    SHARED = "op/mac-studio/7"

    def shared(self):
        return [card("card.post", self.SHARED, "req_7", 6, By="afterthought-ops", Heads=CUTOVER_HEADS)]

    def moved(self, es, k, cards_=None):
        return ops.step_again(es, self.shared() if cards_ is None else cards_, k, "afterthought")

    def test_a_fifth_host_recording_the_step_while_the_card_waits_changes_it_in_place(self):
        es = CUTOVER + [disk(SRV, 9)]
        got = self.moved(es, (SRV, S1, DISK))
        assert (got["key"], got["card"], got["note"], got["close"], got["left"]) == (self.SHARED, "req_7", f"{SRV} waits on it too", None, False)
        g, _ = ops.step_point(es, self.shared(), self.SHARED)
        assert [ops.head_word(k) for _, k, _ in g["steps"]] == CUTOVER_HEADS.split() + [f"{SRV}@{S1}"]

    def test_one_hosts_step_recorded_done_changes_it_to_name_the_rest(self):
        es = CUTOVER + [e("ops.step", env="deneb", minutes=9, Head=S1, Key=DISK, State="done", Doer="user")]
        got = self.moved(es, ("deneb", S1, DISK))
        assert (got["note"], got["close"], got["left"]) == ("deneb's is recorded done", None, True)
        g, _ = ops.step_point(es, self.shared(), self.SHARED)
        assert [k[0] for _, k, _ in g["steps"]] == ["mac-studio", "macbook-pro", CHA]

    def test_a_card_left_naming_no_step_is_closed_with_that_steps_state_and_an_answered_one_is_left(self):
        one = [card("card.post", f"op/{SRV}/1", "req_s", 6, By="afterthought-ops", Heads=f"{SRV}@{S1}")]
        for state, said in (("done", "Done."), ("declined", "Skipped."), ("failed", "Recorded failed.")):
            es = [disk(SRV, 1), e("ops.step", env=SRV, minutes=2, Head=S1, Key=DISK, State=state, Doer="user")]
            assert self.moved(es, (SRV, S1, DISK), one)["close"] == said
        answered = self.shared() + [card("card.answer", self.SHARED, "req_7", 7, By="afterthought-ops")]
        got = self.moved(CUTOVER + [disk(SRV, 9)], (SRV, S1, DISK), answered)
        assert (got["answered"], got["note"], got["close"]) == (True, None, None)

    @pytest.fixture
    def acts(self, monkeypatch):
        import plan
        got = {"es": list(CUTOVER), "cards": self.shared(), "raised": [], "closed": [], "heard": []}
        monkeypatch.setattr(ops, "entries", lambda label, days=ops.DAYS: got["es"])

        class Acts:
            def __init__(self, fleet):
                pass

            def entries(self, label):
                return got["cards"]
        monkeypatch.setattr(plan, "CardActs", Acts)
        monkeypatch.setattr(plan, "card_heard", lambda acts, key, card_, owner: got["heard"].append(key))
        monkeypatch.setattr(plan, "row_card_close", lambda fleet, label, owner, key, outcome=None, reason=None, acts=None, **k:
                            got["closed"].append((key, outcome)))
        monkeypatch.setattr(ops, "raise_step", lambda fleet, row, acts=None, note="Raised again", kind_changed=False:
                            got["raised"].append((row["key"], note)) or "req_new")
        return got

    def test_crew_ops_step_changes_the_card_and_raises_the_next_due_on_a_host_it_left(self, acts):
        acts["es"] += [disk("deneb", 9, key="rotate-kanidm", Text="Rotate the kanidm admin password."),
                       e("ops.step", env="deneb", minutes=10, Head=S1, Key=DISK, State="done", Doer="user")]
        ops.raise_next_step(FLEET, "afterthought", "deneb", ("deneb", S1, DISK))
        assert acts["raised"] == [(self.SHARED, "deneb's is recorded done")]
        acts["cards"].append(card("card.update", self.SHARED, "req_7", 11, By="afterthought-ops", Heads=CUTOVER_HEADS.replace(f"deneb@{S1} ", "")))
        acts["raised"].clear()
        ops.raise_next_step(FLEET, "afterthought", "deneb", ("deneb", S1, DISK))
        assert acts["raised"] == [("op/deneb/43", "Raised again")]

    def test_crew_ops_step_closes_a_card_left_naming_no_step(self, acts):
        acts["es"] += [e("ops.step", env=x, minutes=10, Head=S2 if x == CHA else S1, Key=DISK, State="declined", Doer="user")
                       for x in ("mac-studio", "macbook-pro", "deneb", CHA)]
        ops.raise_next_step(FLEET, "afterthought", CHA, (CHA, S2, DISK))
        assert acts["closed"] == [(self.SHARED, "Skipped.")]


class TestRaisedAgain:
    """rail-cards, "A deploy's and a step's card left behind": the rail's sweep hands a deploy's or a step's raise the
    older copy this host can't reach as the row's dead, and its card is built saying first that copy was lost; handed
    none, as the offer's and the step's own calls are, it is built as it is."""

    class Acts:
        def entries(self, label):
            return []

    @pytest.fixture
    def built(self, monkeypatch, tmp_path):
        import plan
        got = []

        def change(fleet, label, owner, build, facts, note, where, acts=None, kind_changed=False, anew=None, since=None):
            got.append((owner, build(facts)["card"]["summary"]))
            return "req_new"
        monkeypatch.setattr(plan, "row_card_change", change)
        monkeypatch.setattr(ops, "ops_where", lambda fleet, label: ("/b/main", "github.com/o/b"))
        monkeypatch.setattr(ops, "kept", lambda label, env, to: tmp_path)
        monkeypatch.setattr(ops.record, "gather", lambda fleet, labels, since: ([], {}))
        return got

    def test_a_deploys_card_handed_an_older_copy_is_posted_saying_it_was_lost(self, monkeypatch, built):
        monkeypatch.setattr(ops, "entries", lambda label, days=ops.DAYS: [OFFER])
        row = {"label": "swancloud", "key": "deploy/mac-studio", "group": "operations"}
        assert ops.raise_deploy(FLEET, dict(row, dead="req_old"), self.Acts()) == "req_new"
        assert ops.raise_deploy(FLEET, row, self.Acts()) == "req_new"
        (owner, dead), (_, plain) = built
        assert owner == "swancloud-ops" and dead.startswith(cards.DEAD) and not plain.startswith(cards.DEAD)

    def test_a_steps_card_handed_an_older_copy_is_posted_saying_it_was_lost(self, monkeypatch, built):
        monkeypatch.setattr(ops, "entries", lambda label, days=ops.DAYS: TestOneStepCardAtATime.STEPS)
        row = {"label": "swancloud", "key": "op/mac-studio/2", "group": "operations"}
        assert ops.raise_step(FLEET, dict(row, dead="req_old"), self.Acts()) == "req_new"
        assert ops.raise_step(FLEET, row, self.Acts()) == "req_new"
        (owner, dead), (_, plain) = built
        assert owner == "swancloud-ops" and dead.startswith(cards.DEAD) and not plain.startswith(cards.DEAD)


class TestAskedAgain:
    """rail-cards "A deploy offered again after the user declined it", "A deploy offered again at the head the user
    declined" and a step's card after its deploy's: the deploy's and the step's raises through the act on its stand-in
    for Pending You (test_card_commands.Acts), the card that follows one the user answered saying first what they
    answered and what changed, or withheld when nothing did."""
    OWNER, KEY = "swancloud-ops", "deploy/mac-studio"
    DECLINED = [dict(Act="card.post", Key=KEY, By=OWNER, Card="req_d1", Head=S1, At="2026-10-12T11:01:00Z"),
                dict(Act="card.close", Key=KEY, By=OWNER, Card="req_d1", State="declined", At="2026-10-12T11:02:00Z",
                     Answer="declined, with a note")]

    @pytest.fixture
    def acts(self, monkeypatch, tmp_path):
        from test_card_commands import Acts, MATCHED, POSTED
        monkeypatch.setattr(ops, "ops_where", lambda fleet, label: ("/b/main", "github.com/o/b"))
        monkeypatch.setattr(ops, "kept", lambda label, env, to: tmp_path)
        monkeypatch.setattr(ops.record, "gather", lambda fleet, labels, since: (self.DECLINED, {}))

        def made(entries):
            a = Acts({"match_area": (MATCHED, None), "post_request": (dict(POSTED, requestId="req_d2"), None)}, entries=entries,
                     caller=self.OWNER)
            a.kits = lambda label: ()
            return a
        return made

    def test_a_deploy_offered_again_at_a_newer_head_after_a_decline_opens_saying_what_they_declined_and_the_head_now(self, monkeypatch, acts):
        monkeypatch.setattr(ops, "entries", lambda label, days=ops.DAYS: [OFFER, e("ops.offer", minutes=5, Head=S2, Base="none")])
        a = acts(self.DECLINED)
        assert ops.raise_deploy(FLEET, {"label": "swancloud", "key": self.KEY}, a) == "req_d2"
        sent = a.calls[-1][1]
        assert sent["follows"] == "req_d1" and sent["summary"].startswith(
            "You answered the card before this one, posted 2026-10-12 11:01 UTC, by 11:02 UTC: declined, with a note. Since then: "
            "the offer is now bbbbbbb, where you answered on aaaaaaa.\n\n")

    def test_a_deploy_offered_again_at_the_head_declined_with_the_same_files_is_withheld_and_with_other_files_says_so(self, monkeypatch, acts):
        monkeypatch.setattr(ops, "entries", lambda label, days=ops.DAYS: [OFFER])
        a = acts(self.DECLINED)
        assert ops.raise_deploy(FLEET, {"label": "swancloud", "key": self.KEY}, a) is None
        assert a.calls == [] and [(x["Act"], x["Card"], x["State"]) for x in a.emitted] == [("card.post", "req_d1", "stands")]
        a = acts(self.DECLINED)
        assert ops.raise_deploy(FLEET, {"label": "swancloud", "key": self.KEY}, a, note="Offered again: its release notes changed") == "req_d2"
        assert "Since then: offered again: its release notes changed." in a.calls[-1][1]["summary"]

    def test_a_step_following_its_deploys_card_opens_with_the_deploys_answer_and_its_place(self, monkeypatch, acts):
        step = e("ops.step", minutes=6, Head=S1, Key="rotate/1", State="waiting", Doer="user", Text="Rotate the vault's key.")
        monkeypatch.setattr(ops, "entries", lambda label, days=ops.DAYS: [step])
        ran = [dict(self.DECLINED[0], Card="req_d3"), dict(Act="card.close", Key=self.KEY, By=self.OWNER, Card="req_d3", State="closed",
                                                           At="2026-10-12T11:30:00Z", Answer="approved")]
        a = acts(ran)
        assert ops.raise_step(FLEET, {"label": "swancloud", "key": "op/mac-studio/1"}, a) == "req_d2"
        sent = a.calls[-1][1]
        assert sent["follows"] == "req_d3" and sent["summary"].startswith(
            "You answered the card before this one, posted 2026-10-12 11:01 UTC, by 11:30 UTC: approved. Since then: the deploy of aaaaaaa "
            "to mac-studio ended, and this is its step 1.")

    def test_a_step_card_lost_after_its_deploys_answer_is_posted_again_never_withheld(self, monkeypatch, acts):
        """rail-cards "A row's card lost to its owner is posted again": the step's card follows its deploy's card the
        user approved, and Pending You no longer finds it; its copy is the row's card, no follow-on with nothing
        changed, so it is posted again following the deploy's card, saying what they answered, and the raise's note."""
        step = e("ops.step", minutes=6, Head=S1, Key="rotate/1", State="waiting", Doer="user", Text="Rotate the vault's key.")
        monkeypatch.setattr(ops, "entries", lambda label, days=ops.DAYS: [step])
        ran = [dict(self.DECLINED[0], Card="req_d3"), dict(Act="card.close", Key=self.KEY, By=self.OWNER, Card="req_d3", State="closed",
                                                           At="2026-10-12T11:30:00Z", Answer="approved"),
               dict(Act="card.post", Key="op/mac-studio/1", By=self.OWNER, Card="req_s1", At="2026-10-12T11:31:00Z")]
        a = acts(ran)
        a.answers["get_request"] = (None, "Not found: request:req_s1.")
        assert ops.raise_step(FLEET, {"label": "swancloud", "key": "op/mac-studio/1"}, a) == "req_d2"
        assert [(x["Act"], x.get("Card"), x.get("State")) for x in a.emitted] == [("card.close", "req_s1", "lost"), ("card.post", "req_d2", None)]
        sent = a.calls[-1][1]
        assert sent["follows"] == "req_d3" and sent["summary"].startswith(
            "You answered the card before this one, posted 2026-10-12 11:01 UTC, by 11:30 UTC: approved. Since then: raised again.\n\n"
            + cards.DEAD)

    def test_a_deploy_card_handed_over_as_dead_at_the_head_declined_is_posted_again_never_withheld(self, monkeypatch, acts):
        """The card offered after the decline, with other files, was lost on another host: the sweep hands it over as
        the row's dead, and its copy, at the head the user declined, is posted again following the declined card."""
        monkeypatch.setattr(ops, "entries", lambda label, days=ops.DAYS: [OFFER])
        lost = self.DECLINED + [dict(Act="card.post", Key=self.KEY, By=self.OWNER, Card="req_d4", Head=S1, At="2026-10-12T11:05:00Z"),
                                dict(Act="card.close", Key=self.KEY, By=self.OWNER, Card="req_d4", State="lost")]
        a = acts(lost)
        assert ops.raise_deploy(FLEET, {"label": "swancloud", "key": self.KEY, "dead": "req_d4"}, a) == "req_d2"
        assert [(x["Act"], x.get("Card"), x.get("State")) for x in a.emitted] == [("card.post", "req_d2", None)]
        sent = a.calls[-1][1]
        assert sent["follows"] == "req_d1" and sent["summary"].startswith(
            "You answered the card before this one, posted 2026-10-12 11:01 UTC, by 11:02 UTC: declined, with a note. Since then: "
            "raised again.\n\n" + cards.DEAD)

    def test_a_release_offered_after_the_environments_card_ended_raises_a_new_card_never_the_ended_one(self, monkeypatch, tmp_path):
        """The regression of afterthought's release bafb266 to chuck-herdr-alpha, 2026-12-04 (signal
        a-deploy-card-is-not-raised-for-a-new-release): req_d1 asked for aaaaaaa, the user approved it, and Pending
        You refused its ack asking for a card that follows it, so it stays open in the run record; req_d2 followed it
        under the key's revision :2 and closed at aaaaaaa's deploy's end. bbbbbbb is offered: the raise posts a new card
        under :3, the card Pending You gives for a key it has not given, and the run record holds it as the row's card.
        Asking :2 again, as crew did, Pending You gave back req_d2, ended, every time, and no card reached the user."""
        from test_card_commands import ASKED, Acts, MATCHED, keyed
        monkeypatch.setattr(ops, "ops_where", lambda fleet, label: ("/b/main", "github.com/o/b"))
        monkeypatch.setattr(ops, "kept", lambda label, env, to: tmp_path)
        monkeypatch.setattr(ops, "entries", lambda label, days=ops.DAYS: [
            OFFER, e("ops.approve", minutes=3, Head=S1), e("ops.deploy", minutes=4, Head=S1, Phase="start"),
            e("ops.deploy", minutes=5, Head=S1, Phase="end", Outcome="ok"), e("ops.offer", minutes=8, Head=S2, Base="none")])
        mine = [dict(Act="card.post", Key=self.KEY, By=self.OWNER, Card="req_d1", Head=S1, At="2026-10-12T10:01:30Z"),
                dict(Act="card.answer", Key=self.KEY, By=self.OWNER, Card="req_d1", At="2026-10-12T10:02:00Z", Answer="approved"),
                dict(Act="card.close", Key=self.KEY, By=self.OWNER, Card="req_d1", At="2026-10-12T10:02:30Z",
                     Refused=f"Pending You refused the close of the card the user answered: {ASKED}"),
                dict(Act="card.post", Key=self.KEY, By=self.OWNER, Card="req_d2", Head=S1, At="2026-10-12T10:02:40Z"),
                dict(Act="card.close", Key=self.KEY, By=self.OWNER, Card="req_d2", State="closed", At="2026-10-12T10:05:00Z",
                     Outcome="Deployed aaaaaaa to mac-studio.")]
        monkeypatch.setattr(ops.record, "gather", lambda fleet, labels, since: (mine, {}))
        given = {f"{self.KEY}@swancloud": ("req_d1", "answered"), f"{self.KEY}@swancloud:2": ("req_d2", "resolved")}
        a = Acts({"match_area": (MATCHED, None), "post_request": keyed(given)}, entries=mine, caller=self.OWNER)
        a.kits = lambda label: ()
        assert ops.raise_deploy(FLEET, {"label": "swancloud", "key": self.KEY}, a) == "req_new3"
        sent = [x for t, x in a.calls if t == "post_request"]
        assert [x["idempotencyKey"] for x in sent] == [f"{self.KEY}@swancloud:3"] and sent[0]["title"] == "Deploy main bbbbbbb to mac-studio"
        assert [(x["Act"], x["Card"], x.get("Head"), "refused" in x) for x in a.emitted] == [("card.post", "req_new3", S2, False)]
        after = mine + [dict(x, By=x["by"]) for x in a.emitted]
        assert cards.card_under(after, self.KEY, self.OWNER) == "req_new3"

    def test_a_step_after_the_step_before_says_that_one_is_behind_them(self):
        assert cards.step_since("op/mac-studio/1", "mac-studio", 2) == ["Step 1 is behind you, and this is step 2."]
        assert cards.step_since(None, "mac-studio", 1) == [] and cards.step_since("deploy/box", "mac-studio", 1) == []
        assert cards.deploy_since(S1, S1[:7]) == [] and cards.deploy_since("", S2) == [
            "The offer is now bbbbbbb, and crew holds no record of the head you answered on."]


# ------------------------------------------------------- the steps a deploy waits on (swancloud record 0038, record 0059)
SRV, MOVE = "swancloud-srv", "Move the Archives disk from mac-studio to deneb."
WHY = "srv's offsite job points at deneb, which holds no repository until the disk is there."
WAITS = (f"step\t1\tuser\tbefore\t{SRV}\t{WHY}\t{MOVE}\n"
         f"step\t2\tuser\t\t{SRV}\tOnly you hold the vault.\trotate the kanidm admin password\n")
SRV_OFFER = e("ops.offer", env=SRV, minutes=1, Head=S2, Base=S1)
DISK = "9c1f0e2a7b3d"


def waiting(minutes, text=MOVE, key=DISK, head=S2, **f):
    """The deployer's record of a step the deploy waits on, as swancloud's record_waited makes it, and crew marks it."""
    return e("ops.step", env=SRV, minutes=minutes, Head=head, Key=key, State="waiting", **dict(dict(Doer="user", Text=text, When="before"), **f))


def handed_waits():
    return ops.handed_steps(WAITS, SRV, "swancloud")[0]


class TestTheStepsADeployWaitsOn:
    def test_a_step_marked_before_is_the_users_with_its_why_and_one_marked_so_for_an_agent_or_numbered_twice_is_refused(self):
        assert handed_waits() == [dict(n="1", text=MOVE, doer="user", held=False, before=True, why=WHY),
                                  dict(n="2", text="rotate the kanidm admin password", doer="user", held=False, before=False,
                                       why="Only you hold the vault.")]
        assert ops.handed_steps("step\t1\tmain-ops\tbefore\tsrv\twhy\tmove it\n", "srv", "swancloud") == (
            None, "line 1 is a step the deploy waits on, which is the user's alone, with the doer main-ops")
        assert ops.handed_steps("step\t1\tuser\tbefore\t\twhy\tmove it\nstep\t1\tuser\tbefore\t\twhy\tplug it\n", "srv", "swancloud") == (
            None, "line 2 numbers a step the deploy waits on 1, as an earlier line does, so the two can't be told apart")

    def test_the_deploy_waits_on_each_step_marked_before_with_the_users_step_the_record_holds_in_its_words(self):
        assert ops.waited_on(handed_waits(), [SRV_OFFER], SRV) == [dict(n="1", text=MOVE, why=WHY, to=None, key=None, state=None)]
        recorded = waiting(2, text="Move the Archives disk\nfrom mac-studio to deneb.")
        assert ops.waited_on(handed_waits(), [SRV_OFFER, recorded], SRV) == [dict(n="1", text=MOVE, why=WHY, to=S2, key=DISK, state="waiting")]
        done = e("ops.step", env=SRV, minutes=3, Head=S2, Key=DISK, State="done")
        assert ops.waited_on(handed_waits(), [SRV_OFFER, recorded, done], SRV)[0]["state"] == "done"
        others = [SRV_OFFER, waiting(2, Doer="main-ops"), dict(waiting(3), On=["env/deneb"]), waiting(4, text="Move the disk.")]
        assert ops.waited_on(handed_waits(), others, SRV)[0]["key"] is None
        again = [SRV_OFFER, waiting(2, head=S1), e("ops.step", env=SRV, minutes=3, Head=S1, Key=DISK, State="declined"), waiting(4)]
        assert [(w["to"], w["state"]) for w in ops.waited_on(handed_waits(), again, SRV)] == [(S2, "waiting")]
        why = waiting(5, text=f"{MOVE}\n- why: {WHY}")
        assert ops.waited_on(handed_waits(), [SRV_OFFER, why], SRV)[0]["key"] == DISK  # tied by its words, before its fields

    def test_a_users_step_in_the_words_of_one_the_offer_waits_on_is_recorded_as_one(self):
        assert ops.marked_before("user", "Move the Archives disk\n from mac-studio to deneb.", handed_waits())
        assert ops.marked_before("user", f"{MOVE}\n- why: {WHY}", handed_waits())
        assert not ops.marked_before("main-ops", MOVE, handed_waits())
        assert not ops.marked_before("user", "rotate the kanidm admin password", handed_waits())
        assert not ops.marked_before("user", MOVE, []) and not ops.marked_before("user", None, handed_waits())

    def test_no_deploy_card_while_the_step_is_open_its_row_naming_the_steps_card_and_the_sweep_owing_it_none(self):
        """rail-cards "chuck-herdr-alpha's deploy waits on the step"."""
        import plan
        rows = ops.rows(None, "afterthought", CUTOVER)
        assert [r["key"] for r in rows] == [f"deploy/{CHA}", "op/mac-studio/7"]
        assert rows[0]["what"] == [f'deploy {CHA} (afterthought) to bbbbbbb, from aaaaaaa: it waits on your step "{MOVE}", asked on '
                                   "op/mac-studio/7, and crew raises its card in afterthought-ops's name once that is done"]
        assert rows[0]["asks"] is False and "asks" not in ops.rows(None, "afterthought", [CUTOVER_OFFER])[0]
        unrecorded, = ops.rows(None, "afterthought", [CUTOVER_OFFER], handed={CHA: ops.handed_steps(WAITS.replace(SRV, CHA), CHA, "afterthought")[0]})
        assert unrecorded["what"] == [f'deploy {CHA} (afterthought) to bbbbbbb, from aaaaaaa: it waits on your step "{MOVE}", which its '
                                      f"deployer has not recorded on {CHA} yet, and crew raises its card in afterthought-ops's name once that is done"]
        waits = ops.deploy_waits(CUTOVER, CHA)
        assert ops.deploy_move(CUTOVER, CHA, None, waits, ops.keyed(CUTOVER)) == (
            None, f'it waits on your step "{MOVE}", asked on op/mac-studio/7: its card is raised once that is done')
        owners = {r["key"]: ("afterthought-ops", "mac-studio") for r in rows}
        j = plan.sweep_judged("mac-studio", [dict(r, label="afterthought") for r in rows], [], list(CUTOVER), owners, set(), set(),
                              plan.utc("2026-10-12T12:00:00Z"))
        assert [r["key"] for r in j["none"]] == ["op/mac-studio/7"]
        assert ops.environments(CUTOVER)["mac-studio"]["waiting"][0]["row"] == "op/mac-studio/7"
        assert ops.environments(CUTOVER)[CHA]["waiting"][0]["row"] == "op/mac-studio/7"

    def test_an_unanswered_card_is_withdrawn_when_a_newer_offer_brings_a_step(self):
        """rail-cards "A newer offer brings a step while the deploy's card waits"."""
        newer = [e("ops.offer", env=SRV, minutes=0, Head=S1, Base="none"), SRV_OFFER]
        waits = ops.deploy_waits(newer, SRV, handed_waits())
        assert ops.deploy_move(newer, SRV, "req_1", waits, {}) == (
            "withdraw", f'It now waits on your step "{MOVE}", which its deployer has not recorded on {SRV} yet: its card is raised '
                        "again once that is done.")
        answered = ops.deploy_move(newer, SRV, "req_1", waits, {}, answered=True)
        assert answered[0] is None and ops.deploy_move(newer, SRV, "req_1", [], {})[0] == "change"

    @pytest.fixture
    def raised(self, monkeypatch, tmp_path):
        import plan
        got = {"es": [SRV_OFFER, waiting(2)], "closed": [], "changed": []}
        monkeypatch.setattr(ops, "entries", lambda label, days=ops.DAYS: got["es"])
        monkeypatch.setattr(ops, "kept", lambda label, env, to: tmp_path)
        monkeypatch.setattr(ops, "kit_range", lambda fleet, label, frm, to: (None, None, "not read"))
        monkeypatch.setattr(ops, "ops_where", lambda fleet, label: ("/b/main", "github.com/o/b"))
        monkeypatch.setattr(ops.record, "gather", lambda fleet, labels, since: (got["cards"], {}))
        monkeypatch.setattr(plan, "row_card_close", lambda fleet, label, owner, key, outcome=None, reason=None, acts=None, **k:
                            got["closed"].append((key, reason)))

        def change(fleet, label, owner, build, facts, note, where, acts=None, kind_changed=False, anew=None, since=None):
            c = build(facts)["card"]
            got["changed"].append((kind_changed, c["kind"], c.get("follows"), since))
            return "req_2"
        monkeypatch.setattr(plan, "row_card_change", change)
        (tmp_path / "steps.txt").write_text(WAITS)

        class Acts:
            def entries(self, label):
                return got["cards"]
        got["acts"] = Acts()
        got["cards"] = [dict(Act="card.post", Card="req_1", Key=f"deploy/{SRV}", By="swancloud-ops", Head=S2, Form="boxes",
                             At="2026-10-12T10:01:00Z")]
        return got

    def test_a_card_from_before_posted_as_boxes_is_withdrawn_while_its_step_is_open_or_followed_once_it_is_done(self, raised):
        """rail-cards "A deploy card of boxes from before this change"."""
        row = {"label": "swancloud", "key": f"deploy/{SRV}"}
        assert ops.raise_deploy(FLEET, row, raised["acts"]) is None
        assert raised["closed"] == [(f"deploy/{SRV}", f'It now waits on your step "{MOVE}", asked on op/{SRV}/1: its card is raised again once '
                                                        "that is done.")]
        raised["es"].append(e("ops.step", env=SRV, minutes=3, Head=S2, Key=DISK, State="done", Doer="user"))
        assert ops.raise_deploy(FLEET, row, raised["acts"]) == "req_2"
        assert [(moved, kind) for moved, kind, _, _ in raised["changed"]] == [(True, "approve")]

    def test_once_the_step_is_done_the_deploys_card_follows_the_steps_card(self, raised):
        """rail-cards "The step done"."""
        raised["cards"] = [dict(Act="card.post", Card="req_s", Key=f"op/{SRV}/1", By="swancloud-ops", Heads=f"{SRV}@{S2}", At="2026-10-12T10:03:00Z"),
                           dict(Act="card.close", Card="req_s", Key=f"op/{SRV}/1", By="swancloud-ops", State="closed", At="2026-10-12T10:05:00Z")]
        raised["es"].append(e("ops.step", env=SRV, minutes=4, Head=S2, Key=DISK, State="done", Doer="user"))
        assert ops.raise_deploy(FLEET, {"label": "swancloud", "key": f"deploy/{SRV}"}, raised["acts"]) == "req_2"
        (moved, kind, follows, since), = raised["changed"]
        assert (moved, kind, follows) == (False, "approve", "req_s")
        assert since == [f"Each step of yours the deploy of bbbbbbb to {SRV} waited on is done, and it waits on your word."]


class TestTheDeployCardOfAStepItWaitsOn:
    def facts(self, es):
        steps = handed_waits()
        return ops.deploy_facts(SRV, SRV_OFFER, es, (ops.first_parents(RANGE_LOG), MERGED, None), NOTES, steps, ops.waited_on(steps, es, SRV))

    def test_once_every_step_it_waits_on_is_done_its_card_is_the_hold_to_approve_listing_them_first_done(self):
        """rail-cards "The step done": the hold-to-approve of risk high, its face listing the step done, with no box."""
        f = self.facts([SRV_OFFER, waiting(2), e("ops.step", env=SRV, minutes=3, Head=S2, Key=DISK, State="done")])
        assert [s["n"] for s in f["steps"]] == ["2"]
        out = cards.deploy_card(f)
        c = out["card"]
        assert c["summary"].startswith("It waited on 1 step of yours, each done. 2 landings since")
        assert (c["kind"], c["intent"], c["approve"]["risk"], c["recommendedIds"]) == ("approve", "approve", "high", ["approve"])
        assert "highStakes" not in c and "options" not in c and "multi" not in c and "form" not in out
        assert [a["title"] for a in c["artifacts"]] == ["Before the deploy: 1 step, yours, done", "What's in it: swancloud-srv-v0.3.0",
                                                        "After the deploy: 1 step, 1 yours"]
        assert c["artifacts"][0]["lines"] == ["1 Move the Archives disk from", "  mac-studio to deneb.", "   done"]
        assert out["head"] == S2 and c["rationale"] == "swancloud-srv deploys only on your word, and a deploy is not undone."

    def test_a_deploy_that_waited_on_no_step_says_none_and_its_builder_makes_no_boxes_whatever_its_steps(self):
        f = self.facts([SRV_OFFER])
        assert cards.deploy_card(dict(f, waited=[]))["card"]["summary"].startswith("2 landings since")
        assert cards.deploy_card(f)["card"]["kind"] == "approve" and not hasattr(cards, "deploy_boxes") and not hasattr(cards, "deploy_form")

    def test_a_card_posted_as_boxes_before_is_read_by_its_form_and_no_post_records_one_now(self):
        import plan
        assert plan.built_fields(cards.deploy_card(self.facts([SRV_OFFER]))) == {}
        posted = [dict(Act="card.post", Card="req_1", Key=f"deploy/{SRV}", Form="boxes")]
        assert cards.form_asked(posted, "req_1") == "boxes" and cards.form_asked(posted, "req_2") is None
        assert cards.form_asked(posted + [dict(Act="card.update", Card="req_1", Refused="no")], "req_1") == "boxes"
        assert cards.form_asked(posted + [dict(Act="card.update", Card="req_1")], "req_1") is None


class TestAStepRecordedThatTheOfferWaitsOn:
    """crew ops step, its acts stood in for: the deployer's record of a step the open offer waits on is marked before,
    a card the deploy left unanswered withdrawn, and the step's done, the last the deploy waits on, raises its card."""

    @pytest.fixture
    def stepped(self, monkeypatch, tmp_path):
        got = {"emitted": [], "raised": []}
        es = [SRV_OFFER]
        monkeypatch.setattr(ops, "entries", lambda label, days=ops.DAYS: es)
        monkeypatch.setattr(ops, "kept", lambda label, env, to: tmp_path)

        def emit(label, act, env, why, refused=None, **f):
            got["emitted"].append(f)
            es.append(e(act, env=env, minutes=30, **{k: v for k, v in f.items() if v is not None}))
        monkeypatch.setattr(ops, "emit", emit)
        monkeypatch.setattr(ops, "raise_next_step", lambda *a: None)
        monkeypatch.setattr(ops, "raise_deploy", lambda fleet, row, acts=None, note=None: got["raised"].append((row["key"], note)))
        (tmp_path / "steps.txt").write_text(WAITS)
        got["es"] = es
        return got

    def run(self, *argv, text=None, key=DISK):
        a = ops.parser().parse_args(["step", SRV, "--label", "swancloud", "--to", S2, "--key", key, *argv])
        a.step_text = text
        ops.step(FLEET, a)

    def test_the_deployers_record_of_a_step_the_offer_waits_on_is_marked_before_and_the_deploys_card_withdrawn(self, stepped, capsys):
        self.run("--state", "waiting", "--doer", "user", text="Move the Archives disk\nfrom mac-studio to deneb.\n")
        assert stepped["emitted"][-1]["When"] == "before" and stepped["raised"] == [(f"deploy/{SRV}", None)]
        assert f"the deploy of {SRV} offered waits on it, so the deploy's card is raised once the step is done" in capsys.readouterr().out
        self.run("--state", "waiting", "--doer", "user", text="rotate the kanidm admin password", key="rotate")
        assert stepped["emitted"][-1]["When"] == "" and len(stepped["raised"]) == 1

    def test_the_last_step_it_waits_on_recorded_done_raises_the_deploys_card(self, stepped):
        stepped["es"].append(waiting(2))
        self.run("--state", "done")
        assert stepped["raised"] == [(f"deploy/{SRV}", None)]

    def test_a_step_done_while_another_it_waits_on_is_open_raises_nothing(self, stepped, tmp_path):
        (tmp_path / "steps.txt").write_text(WAITS + f"step\t3\tuser\tbefore\t{SRV}\t\tPlug the disk in.\n")
        stepped["es"] += [waiting(2), waiting(3, text="Plug the disk in.", key="plug")]
        self.run("--state", "done")
        assert stepped["raised"] == []


# ------------------------------------------- one step of the user's, however many hosts wait on it (record 0070)
CHA = "chuck-herdr-alpha"
DISK_WHY = "The job points at deneb, which holds no repository until the disk is there."
DISK_TEXT = f"{MOVE}\n- why: {DISK_WHY}"
CUTOVER_OFFER = e("ops.offer", env=CHA, minutes=1, Head=S2, Base=S1)


def done_before(env, k):
    """k steps of env's, each done, so the next step env records is its k+1th."""
    return [e("ops.step", env=env, Key=f"old-{env}-{i}", State="done", Doer="user") for i in range(k)]


def disk(env, minutes, key=DISK, **f):
    """The deployer's record of the Archives disk's step on env, as swancloud's record_waited makes it."""
    return e("ops.step", env=env, minutes=minutes, Head=S2 if env == CHA else S1, Key=key, State="waiting",
             **dict(dict(Doer="user", Text=DISK_TEXT), **f))


# Before swancloud's Willdan cutover: one step of the user's on four hosts, chuck-herdr-alpha's under its open offer.
CUTOVER = (done_before("mac-studio", 6) + done_before("macbook-pro", 7) + done_before("deneb", 41)
           + [CUTOVER_OFFER, disk("mac-studio", 2), disk("macbook-pro", 3), disk("deneb", 4), disk(CHA, 5, When="before")])
CUTOVER_HEADS = f"mac-studio@{S1} macbook-pro@{S1} deneb@{S1} {CHA}@{S2}"


def heads_of(g):
    return [(n, k[0]) for n, k, _ in g["steps"]]


class TestOneStepManyHosts:
    def test_the_cutovers_step_on_four_hosts_is_one_group_in_first_recorded_order(self):
        g, = ops.groups(CUTOVER)
        assert (g["key"], g["shared"]) == (DISK, True)
        assert heads_of(g) == [(7, "mac-studio"), (8, "macbook-pro"), (42, "deneb"), (1, CHA)]

    def test_a_held_step_on_two_hosts_is_two_groups_and_a_gate_is_one_of_its_own(self):
        held = [e("ops.step", env=x, minutes=i, Key="restart-teams", State="waiting", Doer="main-ops", When="held",
                  Text="Restart crew's teams.") for i, x in enumerate(("mac-studio", "deneb"))]
        assert [(g["shared"], heads_of(g)) for g in ops.groups(held)] == [(False, [(1, "mac-studio")]), (False, [(1, "deneb")])]
        assert [(g["shared"], heads_of(g)) for g in ops.groups([gate()])] == [(False, [(1, "dev")])]

    def test_a_step_done_on_one_host_leaves_its_group_and_two_keys_are_two_groups(self):
        g, = ops.groups(CUTOVER + [e("ops.step", env="deneb", minutes=6, Head=S1, Key=DISK, State="done", Doer="user")])
        assert [x for _, x in heads_of(g)] == ["mac-studio", "macbook-pro", CHA]
        two = CUTOVER + [disk("deneb", 7, key="rotate-kanidm")]
        assert [(g["key"], [x for _, x in heads_of(g)]) for g in ops.groups(two)] == [
            (DISK, ["mac-studio", "macbook-pro", "deneb", CHA]), ("rotate-kanidm", ["deneb"])]

    def test_the_group_has_one_row_keyed_by_its_first_recorded_step_answered_by_settle(self):
        rows = ops.rows(None, "afterthought", CUTOVER)
        assert [r["key"] for r in rows] == [f"deploy/{CHA}", "op/mac-studio/7"]
        row = rows[1]
        assert row["cmds"] == [("done", "crew ops settle op/mac-studio/7 --state done --label afterthought"),
                               ("decline", "crew ops settle op/mac-studio/7 --state declined --label afterthought")]
        assert row["heads"] == CUTOVER_HEADS.split() and row["step"] == DISK
        assert row["what"] == [f"an operation on mac-studio, macbook-pro, deneb and {CHA} (afterthought), yours to do, one answer "
                               f"settling it on each: {DISK_TEXT}"]

    def test_the_key_stays_with_the_open_card_once_the_first_hosts_step_is_done_on_its_own(self):
        posted = [card("card.post", "op/mac-studio/7", "req_7", 6, By="afterthought-ops", Heads=CUTOVER_HEADS)]
        done = CUTOVER + [e("ops.step", env="mac-studio", minutes=7, Head=S1, Key=DISK, State="done", Doer="user")]
        assert [r["key"] for r in ops.rows(None, "afterthought", done, posted)][1:] == ["op/mac-studio/7"]
        assert [r["key"] for r in ops.rows(None, "afterthought", done)][1:] == ["op/macbook-pro/8"]
        assert ops.card_steps(done, posted, "op/mac-studio/7", "req_7") == {
            ("mac-studio", S1, DISK), ("macbook-pro", S1, DISK), ("deneb", S1, DISK), (CHA, S2, DISK)}

    def test_a_card_from_before_recording_no_heads_names_its_keys_environment_alone(self):
        old = [card("card.post", "op/deneb/42", "req_42", 6, By="afterthought-ops")]
        assert ops.card_steps(CUTOVER, old, "op/deneb/42", "req_42") == {("deneb", S1, DISK)}
        g, = ops.groups(CUTOVER)
        assert ops.group_key(g, ops.step_cards(CUTOVER, old)) == "op/deneb/42"
        three = old + [card("card.post", "op/macbook-pro/8", "req_8", 7, By="afterthought-ops"),
                       card("card.post", "op/mac-studio/7", "req_7", 8, By="afterthought-ops")]
        assert ops.group_key(g, ops.step_cards(CUTOVER, three)) == "op/mac-studio/7"


class TestSettle:
    """crew ops settle, its acts stood in for: the user's answer on a step's card recorded on every step it named, each
    under its own environment, deploy and key, the card closed once, and what the step released raised (Decision 6)."""
    KEY = "op/mac-studio/7"
    HANDED = f"step\t1\tuser\tbefore\t{CHA}\t{DISK_WHY}\t{MOVE}\n"

    @pytest.fixture
    def settled(self, monkeypatch, tmp_path):
        import plan
        got = {"emitted": [], "closed": [], "next": [], "raised": [], "cards": []}
        es = list(CUTOVER)
        monkeypatch.setattr(ops, "entries", lambda label, days=ops.DAYS: es)
        monkeypatch.setattr(ops, "kept", lambda label, env, to: tmp_path / env)
        (tmp_path / CHA).mkdir()
        (tmp_path / CHA / "steps.txt").write_text(self.HANDED)

        def emit(label, act, env, why, refused=None, **f):
            got["emitted"].append(dict(f, env=env))
            es.append(e(act, env=env, minutes=30, **{k: v for k, v in f.items() if v is not None}))
        monkeypatch.setattr(ops, "emit", emit)
        monkeypatch.setattr(plan, "row_card_close", lambda fleet, label, owner, key, outcome=None, reason=None, acts=None, **k:
                            got["closed"].append((owner, key, outcome)))
        monkeypatch.setattr(ops, "raise_next_step", lambda fleet, label, env, k=None: got["next"].append(env))
        monkeypatch.setattr(ops, "raise_deploy", lambda fleet, row, acts=None, note=None: got["raised"].append(row["key"]))

        class Acts:
            def __init__(self, fleet):
                pass

            def entries(self, label):
                return got["cards"]
        monkeypatch.setattr(plan, "CardActs", Acts)
        return got

    def run(self, key, state):
        a = ops.parser().parse_args(["settle", key, "--label", "afterthought", "--state", state])
        ops.settle(FLEET, a)

    def posted(self, settled):
        settled["cards"].append(card("card.post", self.KEY, "req_7", 6, By="afterthought-ops", Heads=CUTOVER_HEADS))

    def test_done_is_recorded_on_each_of_the_four_under_its_own_deploy_and_key_the_card_closed_once_and_the_deploy_raised(self, settled):
        self.posted(settled)
        self.run(self.KEY, "done")
        assert [(x["env"], x["Head"], x["Key"], x["State"], x["Doer"], x["When"], x["Note"]) for x in settled["emitted"]] == [
            ("mac-studio", S1, DISK, "done", "user", "", f"answered on {self.KEY}"),
            ("macbook-pro", S1, DISK, "done", "user", "", f"answered on {self.KEY}"),
            ("deneb", S1, DISK, "done", "user", "", f"answered on {self.KEY}"),
            (CHA, S2, DISK, "done", "user", "before", f"answered on {self.KEY}")]
        assert settled["closed"] == [("afterthought-ops", self.KEY, "Done.")]
        assert settled["next"] == ["mac-studio", "macbook-pro", "deneb", CHA] and settled["raised"] == [f"deploy/{CHA}"]
        assert ops.state(ops.entries("afterthought"))[2][("deneb", S1, DISK)]["State"] == "done"

    def test_declined_is_recorded_on_each_the_card_closes_skipped_and_no_deploy_is_raised(self, settled):
        self.posted(settled)
        self.run(self.KEY, "declined")
        assert [x["State"] for x in settled["emitted"]] == ["declined"] * 4
        assert settled["closed"] == [("afterthought-ops", self.KEY, "Skipped.")] and settled["raised"] == []

    def test_a_key_no_row_or_card_holds_is_refused_and_nothing_is_recorded(self, settled):
        with pytest.raises(ops.Refusal, match="no step's row or card holds op/deneb/99"):
            self.run("op/deneb/99", "done")
        assert settled["emitted"] == [] and settled["closed"] == []

    def test_a_card_with_no_post_settles_the_rows_steps(self, settled):
        self.run(self.KEY, "done")
        assert [x["env"] for x in settled["emitted"]] == ["mac-studio", "macbook-pro", "deneb", CHA]
        assert settled["closed"] == [] and settled["raised"] == [f"deploy/{CHA}"]

    def test_only_the_steps_the_card_named_are_settled_a_host_recorded_since_waiting_for_its_own_card(self, settled):
        settled["cards"].append(card("card.post", self.KEY, "req_7", 6, By="afterthought-ops", Heads=f"mac-studio@{S1} deneb@{S1}"))
        self.run(self.KEY, "done")
        assert [x["env"] for x in settled["emitted"]] == ["mac-studio", "deneb"] and settled["raised"] == []

    def test_a_key_not_a_step_cards_is_refused_by_its_arguments(self):
        a = ops.parser().parse_args(["settle", "deploy/deneb", "--label", "wldn", "--state", "done"])
        assert ops.args_refusal(FLEET, a) == "deploy/deneb is no step card's key: op/<env>/<n>, as the rail shows it"

"""crew's carry writes the host's branch it reads (request-carry "A pass writes the host's branch in one commit", "A pass
carries nothing while a runner or another pass holds its lock"; Decisions 3 and 8 of crew-drops-the-runner), against
git and flock run for real in a scratch directory: a pass's commit makes <label>/runner/<host> on a bare repository
standing for the drive's state repository, by crew's one way of writing a branch (plan.land, state.1); a push refused
because another writer moved the branch is made again on the new tip, keeping that writer's records; and a pass carries
nothing while another process holds crew's lock of the drive or Boomdrive's runner's lock (plan.carry_locks), each
held with a real flock by a child process, as the runner holds `<data>/lock` (run.rs `lock` at v0.64.1)."""
import os
import subprocess
import sys

import pytest

import plan
import runner

HOST = "deneb"
BRANCH = "madswan/runner/deneb"
AT = "2026-12-18T10:00:00Z"


class Fake(plan.CarryTools):
    """The host's tools with no Flume, sluice or landings card: every command answers 0 with nothing, and the raise
    succeeds; the branch's write is plan.land's, for real."""

    def __init__(self, fleet, facts, before_push=None):
        super().__init__(fleet, facts)
        self.calls, self.said, self.before_push = [], [], before_push

    def run(self, cmd, limit=None):
        self.calls.append(cmd["argv"])
        return 0, "{}", ""

    def write(self, make):
        if self.before_push is None:
            return super().write(make)
        first = []

        def moved(tip):  # another writer pushes the branch between this pass's make and its push, once
            made = make(tip)
            if not first:
                first.append(tip)
                self.before_push()
            return made

        return super().write(moved)

    def raise_(self):
        return None

    def say(self, line):
        self.said.append(line)


def facts(state, requests=()):
    """What a pass on deneb reads of madswan, with nothing kept on the host and the branch's files as the cache holds
    them."""
    plan.tip_of(state.REPO, "madswan/main")
    return {"label": state.LABEL, "host": HOST, "repo": state.REPO, "units": set(), "bolts": set(),
            "requests": list(requests), "roles": [], "asks": "", "on_demand": set(),
            "old": plan.carry_files(state.REPO, plan.runner_tips(state.REPO, state.LABEL, fetch=False).get(HOST)),
            "kept": {}, "repositories": [], "drive": None, "version": "crew 0.80.0", "force": set(), "owed": False,
            "pending": set()}


def show(state, path):
    return state.git("show", f"refs/heads/{BRANCH}:{path}")


class TestTheWrite:
    def test_a_first_pass_makes_the_hosts_branch(self, state):
        assert plan.carry_pass(facts(state), Fake(state.fleet, {"repo": state.REPO, "label": state.LABEL, "host": HOST}),
                               now=AT)
        assert show(state, "runner.rec") == (runner.RUNNER + "\nHost: deneb\nVersion: crew 0.80.0\nSince: " + AT).strip()
        assert show(state, "drive.rec") == (runner.DRIVE + "\nDrive: madswan\nTarget: local").strip()
        assert state.git("log", "-1", "--format=%s", f"refs/heads/{BRANCH}") == "runner, drive madswan (crew)"

    def test_a_refused_push_is_made_again_on_the_new_tip(self, state):
        other = runner.ANSWERS + "\nRequest: 3\nOutcome: done\nAt: 2026-12-18T09:00:00Z\n"
        theirs = []

        def push():
            theirs.append(state.push(BRANCH, {"answers.rec": other}, "answers 3"))

        tools = Fake(state.fleet, {"repo": state.REPO, "label": state.LABEL, "host": HOST}, before_push=push)
        assert plan.carry_pass(facts(state), tools, now=AT)
        assert state.git("rev-parse", f"refs/heads/{BRANCH}^") == theirs[0]
        assert show(state, "answers.rec") == other.strip()
        assert "Host: deneb" in show(state, "runner.rec")


def hold(path):
    """A child process holding an exclusive flock on path until it is ended, as another pass or the runner holds it."""
    path.parent.mkdir(parents=True, exist_ok=True)
    child = subprocess.Popen(
        [sys.executable, "-c", "import fcntl, sys, time\nf = open(sys.argv[1], 'a')\nfcntl.flock(f, fcntl.LOCK_EX)\n"
         "print('held', flush=True)\ntime.sleep(600)\n", str(path)],
        stdout=subprocess.PIPE, text=True)
    assert child.stdout.readline().strip() == "held"
    return child


@pytest.fixture
def carried(state, monkeypatch):
    """crew _carry madswan on deneb, the drive's machine, with the pass's reads and its commands counted: whether a
    pass ran, and what it said."""
    import crew
    monkeypatch.setattr(crew, "this_host", lambda: HOST)
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    monkeypatch.setattr(plan, "CARRY_STATE", __import__("pathlib").Path(os.environ["HOME"]) / ".local/state/crew")
    state.fleet["drives"][state.LABEL]["machine"] = HOST
    ran = []
    monkeypatch.setattr(plan, "carry_facts", lambda fleet, label: ran.append(label) or facts(state))
    monkeypatch.setattr(plan, "CarryTools", lambda fleet, f: Fake(fleet, f))

    def go(capsys):
        plan.carry_cmd(state.fleet, type("A", (), {"label": state.LABEL})())
        return ran, capsys.readouterr().out
    return go


class TestTheLocks:
    def test_a_pass_with_both_locks_free_carries(self, carried, capsys, state):
        ran, _ = carried(capsys)
        assert ran == ["madswan"] and state.git("for-each-ref", f"refs/heads/{BRANCH}")

    def test_another_pass_holding_crews_lock_makes_it_carry_nothing(self, carried, capsys, state):
        child = hold(plan.carry_state(state.LABEL, "lock"))
        try:
            ran, out = carried(capsys)
        finally:
            child.kill()
            child.wait()
        assert ran == [] and "another carry pass of madswan holds" in out
        assert state.git("for-each-ref", f"refs/heads/{BRANCH}") == ""

    def test_a_runner_holding_its_lock_makes_it_carry_nothing(self, carried, capsys, state):
        child = hold(plan.runner_data() / "lock")
        try:
            ran, out = carried(capsys)
        finally:
            child.kill()
            child.wait()
        assert ran == [] and "a runner holds" in out and "still carries madswan's requests" in out
        assert state.git("for-each-ref", f"refs/heads/{BRANCH}") == ""

    def test_with_no_runners_data_folder_crews_lock_alone_is_taken(self, carried, capsys):
        assert not plan.runner_data().exists()
        ran, _ = carried(capsys)
        assert ran == ["madswan"]

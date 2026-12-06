"""What crew assumes of git when gather.py reads a kit, each case naming what assumes it: Stages reads a unit's
stage from the changes main and its bolt's branch hold, its place, and its fix (state.2, plan.12; crew bolts, crew
board and crew sites read every host's kits through gather.kit, once per host)."""
import json
import os
import re
import subprocess
from pathlib import Path

import pytest

import gather

# A kit whose bolts live on GitHub (plan.19): the policy names origin for its bolt branches.
ON_GITHUB = '[branches."bolt/*"]\nrequired = ["#check-full"]\nremote = "origin"\n'


def change(root, name, done=0, total=2):
    """An OpenSpec change as a construct stage commits it: proposal, design, one spec and its tasks."""
    c = root / "openspec" / "changes" / name
    (c / "specs" / "x").mkdir(parents=True, exist_ok=True)
    (c / "proposal.md").write_text(f"# Proposal\n\n## Touches\n\n```\nsrc/{name}/**\n```\n")
    (c / "design.md").write_text("# Design\n")
    (c / "specs" / "x" / "spec.md").write_text("## ADDED Requirements\n")
    (c / "tasks.md").write_text("## 1. Work\n\n" + "".join(f"- [{'x' if i < done else ' '}] 1.{i + 1} task\n" for i in range(total)))
    return f"openspec/changes/{name}"


class Kit:
    """A kit laid out as crew lays it out: <dir>/main, the bolt's worktree under bolts/, each unit's and fix's under places/."""

    def __init__(self, repo, tmp_path):
        self.repo, self.dir = repo, tmp_path / "kit"
        repo.commit("chore: start", {"README.md": "r\n"})
        repo.git("branch", "bolt/te")
        repo.git("worktree", "add", "-q", str(self.dir / "bolts" / "te"), "bolt/te")

    def place(self, unit, bolt="te", prefix="unit"):
        path = self.dir / "places" / unit.replace("/", "--")
        self.repo.git("worktree", "add", "-q", "--track", "-b", f"{prefix}/{unit}", str(path), f"bolt/{bolt}")
        return path

    def commit(self, path, message):
        self.repo.git("-C", str(path), "add", "-A")
        self.repo.git("-C", str(path), "commit", "-q", "-m", message)

    def read(self):
        return gather.kit({"main": str(self.repo.path), "dir": str(self.dir), "bolts": ["te"], "open": ["te"]})


def test_main_holds_its_open_and_archived_changes_an_archived_one_without_its_date(repo, tmp_path):
    """Stages: a unit whose change main holds, open or archived, has landed (the archive at merge, record 0006)."""
    k = Kit(repo, tmp_path)
    change(repo.path, "open-one")
    os.makedirs(repo.path / "openspec" / "changes" / "archive")
    change(repo.path, "archived")
    os.rename(repo.path / "openspec/changes/archived", repo.path / "openspec/changes/archive/2026-09-01-archived")
    k.commit(repo.path, "feat: two changes on main")
    assert k.read()["main"] == ["archived", "open-one"]


def test_a_unit_squashed_into_its_bolt_with_its_place_and_branch_gone_is_read_from_the_bolts_tree(repo, tmp_path):
    """Stages: a unit merged the way wt merge squashes by default reads merged, since the bolt's tree holds its change."""
    k = Kit(repo, tmp_path)
    p = k.place("squashed")
    change(p, "squashed", 2, 2)
    k.commit(p, "feat(squashed): one")
    (p / "two").write_text("2\n")
    k.commit(p, "feat(squashed): two")
    b = k.dir / "bolts" / "te"
    repo.git("-C", str(b), "merge", "-q", "--squash", "unit/squashed")
    repo.git("-C", str(b), "commit", "-q", "-m", "feat(squashed)")
    repo.git("worktree", "remove", str(p))
    repo.git("branch", "-qD", "unit/squashed")
    got = k.read()
    assert got["bolts"]["te"]["changes"] == ["squashed"] and got["places"] == {}
    assert got["bolts"]["te"]["worktree"] == str(b) and got["bolts"]["te"]["head"] == repo.git("rev-parse", "bolt/te")


def test_a_place_names_its_bolt_by_its_upstream_and_its_tasks_and_planning_from_its_change(repo, tmp_path):
    """Stages: a place's tasks say code or verify; its planning, whether construct finished (plan.12's direct reading)."""
    k = Kit(repo, tmp_path)
    p = k.place("coding")
    change(p, "coding", 4, 9)
    k.commit(p, "feat(coding)")
    q = k.place("constructing")
    got = k.read()["places"]
    assert (got["coding"]["bolt"], got["coding"]["branch"], got["coding"]["tasks"], got["coding"]["planning"]) == ("te", "unit/coding", [4, 9], True)
    assert got["coding"]["path"] == os.path.realpath(p)
    assert (got["constructing"]["tasks"], got["constructing"]["planning"]) == (None, False)
    assert got["constructing"]["head"] == repo.git("rev-parse", "bolt/te") != got["coding"]["head"]


def test_a_place_whose_merge_archived_its_change_reads_it_from_the_archive_and_the_bolt_then_holds_it_archived(repo, tmp_path):
    """Stages and the merge's deliverable: a unit's merge archives its change first (teams.17, record 0006), so its
    place reads the archived change's tasks, still waiting to merge, and gather.archived names the change
    once the bolt holds it so, and not while the bolt holds it open."""
    k = Kit(repo, tmp_path)
    p = k.place("merging")
    change(p, "merging", 2, 2)
    k.commit(p, "feat(merging)")
    os.makedirs(p / "openspec" / "changes" / "archive")
    repo.git("-C", str(p), "mv", "openspec/changes/merging", "openspec/changes/archive/2026-10-13-merging")
    k.commit(p, "docs(openspec): archive merging")
    got = k.read()["places"]["merging"]
    assert (got["tasks"], got["planning"], got["archived"], got["open"]) == ([2, 2], True, True, [])
    assert gather.archived(str(repo.path), "bolt/te") == []
    repo.git("-C", str(k.dir / "bolts" / "te"), "merge", "-q", "--no-ff", "-m", "merge", "unit/merging")
    assert gather.archived(str(repo.path), "bolt/te") == ["merging"] and "merging" in gather.changes(str(repo.path), "bolt/te")


def test_places_cut_from_the_bolt_on_github_name_it_by_their_upstream(repo, tmp_path):
    """Stages through gather.bolt_of (plan.19): a unit's and a chore's place cut from origin/bolt/<bolt> name that bolt,
    as one cut from the host's own bolt/<bolt> does, and the bolt is read from the host's own branch."""
    import subprocess
    k = Kit(repo, tmp_path)
    subprocess.run(["git", "clone", "-q", "--bare", str(repo.path), str(tmp_path / "github.git")], check=True)
    repo.git("remote", "add", "origin", str(tmp_path / "github.git")); repo.git("fetch", "-q", "origin")
    for prefix, name, path in (("unit", "u", "u"), ("chore", "c", "chore-c")):
        repo.git("worktree", "add", "-q", "--track", "-b", f"{prefix}/{name}", str(k.dir / "places" / path), "origin/bolt/te")
    got = k.read()
    assert (got["places"]["u"]["bolt"], got["chore_places"]["c"]["bolt"]) == ("te", "te")
    assert got["bolts"]["te"]["head"] == repo.git("rev-parse", "bolt/te")


def test_a_worktree_outside_places_or_off_a_unit_branch_is_no_place(repo, tmp_path):
    """read.4: crew reads, and so tidies, only the worktrees it made."""
    k = Kit(repo, tmp_path)
    repo.git("worktree", "add", "-q", "-b", "unit/elsewhere", str(tmp_path / "elsewhere"), "bolt/te")
    repo.git("worktree", "add", "-q", "-b", "scratch", str(k.dir / "places" / "scratch"), "bolt/te")
    got = k.read()
    assert got["places"] == {} and "fixes" not in got


def test_a_chore_is_read_from_the_trailer_of_its_commits_on_main_and_each_bolt(repo, tmp_path):
    """Stages, slot_stage and tidy: a chore has merged once its bolt's history holds a commit whose `Chore:` trailer names
    it, and landed once main's does, as git parses trailers; the words in a body that is not the last paragraph are no
    trailer (plan.11, state.2)."""
    k = Kit(repo, tmp_path)
    p = k.place("bump", prefix="chore")
    (p / "pin").write_text("1\n")
    repo.git("-C", str(p), "add", "-A")
    repo.git("-C", str(p), "commit", "-q", "-m", "chore: pin the shell", "--trailer", "Chore: bump")
    repo.git("-C", str(k.dir / "bolts" / "te"), "merge", "-q", "--ff-only", "chore/bump")
    repo.commit("docs: Chore: in a subject is no trailer\n\nChore: not-this-one\n\nA last paragraph of prose.")
    got = k.read()
    assert (got["chores"], got["bolts"]["te"]["chores"]) == ([], ["bump"])
    assert gather.chores(str(repo.path), "refs/heads/missing") == []


def test_a_chores_place_is_read_with_how_far_it_is_beyond_its_bolt(repo, tmp_path):
    """Stages: a chore with a place reads code until its place holds a commit beyond the bolt, and verify after; its place
    is directly in places/ as chore-<name> on chore/<name>, tracking its bolt (plan.11)."""
    k = Kit(repo, tmp_path)
    p = k.dir / "places" / "chore-bump"
    repo.git("worktree", "add", "-q", "--track", "-b", "chore/bump", str(p), "bolt/te")
    got = k.read()["chore_places"]["bump"]
    assert (got["ahead"], got["bolt"], got["branch"]) == (0, "te", "chore/bump")
    (p / "pin").write_text("1\n")
    k.commit(p, "chore: one")
    assert k.read()["chore_places"]["bump"]["ahead"] == 1
    assert "bump" not in k.read()["places"]


def test_a_kit_on_github_reads_what_has_landed_from_origin_main_not_the_hosts_own_main(repo, tmp_path):
    """Stages and the tidy through gather.kit (plan.18): a kit with an origin remote reads its landed changes and chores
    at origin/main as the host last fetched it, which a landing elsewhere moved and the host's own main lags; what
    only the host's own main holds has not landed. A kit with no origin reads its own main."""
    import subprocess
    k = Kit(repo, tmp_path)
    origin = tmp_path / "github.git"
    subprocess.run(["git", "clone", "-q", "--bare", str(repo.path), str(origin)], check=True)
    repo.git("remote", "add", "origin", str(origin))
    other = tmp_path / "other"
    subprocess.run(["git", "clone", "-q", str(origin), str(other)], check=True)
    change(other, "landed-elsewhere")
    subprocess.run(["git", "-C", str(other), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(other), "commit", "-qm", "chore(land): #1 bolt/x"], check=True)
    subprocess.run(["git", "-C", str(other), "push", "-q", "origin", "main"], check=True)
    change(repo.path, "only-here")
    k.commit(repo.path, "feat: only on the host's own main")
    repo.git("fetch", "-q", "origin")
    assert k.read()["main"] == ["landed-elsewhere"]
    repo.git("remote", "remove", "origin")
    assert k.read()["main"] == ["only-here"]


def test_a_kit_whose_main_now_is_missing_is_not_read(repo, tmp_path):
    """gather.kit (read.1): a kit with an origin that has no origin/main is named unread, never read at its own main."""
    k = Kit(repo, tmp_path)
    repo.git("remote", "add", "origin", str(tmp_path / "never-fetched.git"))
    got = k.read()
    assert got["ok"] is False and "has no origin/main to read" in got["error"]


def test_a_kit_names_the_revision_of_main_it_was_read_at(repo, tmp_path):
    """The rail's sweep through gather.kit's main_at (plan.landings_moved, rail-cards "Main moves under an open card"): a
    kit with an origin names origin/main's commit as the host last fetched it, not the host's own main; one with none
    names its own main's."""
    k = Kit(repo, tmp_path)
    origin = tmp_path / "github.git"
    subprocess.run(["git", "clone", "-q", "--bare", str(repo.path), str(origin)], check=True)
    repo.git("remote", "add", "origin", str(origin))
    repo.git("fetch", "-q", "origin")
    fetched = repo.git("rev-parse", "refs/remotes/origin/main")
    repo.commit("feat: only on the host's own main", {"here.txt": "h\n"})
    assert k.read()["main_at"] == fetched
    repo.git("remote", "remove", "origin")
    assert k.read()["main_at"] == repo.git("rev-parse", "refs/heads/main") != fetched


def on_github(repo, tmp_path, policy=ON_GITHUB):
    """A kit whose main and bolt/te carry policy, and its GitHub: a bare clone as origin, fetched; and a clone of
    GitHub on bolt/te, where sluice lands the bolt's merges from another host."""
    if policy is not None:
        repo.commit("chore: the kit's policy", {".config/sluice.toml": policy})
    k = Kit(repo, tmp_path)
    origin = tmp_path / "github.git"
    subprocess.run(["git", "clone", "-q", "--bare", str(repo.path), str(origin)], check=True)
    repo.git("remote", "add", "origin", str(origin))
    repo.git("fetch", "-q", "origin")
    other = tmp_path / "other"
    subprocess.run(["git", "clone", "-q", "-b", "bolt/te", str(origin), str(other)], check=True)
    return k, type(repo)(other)


def landed_on_github(other, files, message):
    """A merge sluice lands on GitHub's bolt/te, pushed from the other clone, its verdict a trailer on its commit."""
    other.commit(message, files)
    other.git("push", "-q", "origin", "HEAD:bolt/te")
    return other.git("rev-parse", "HEAD")


def test_a_bolt_on_github_that_merged_another_bolts_landing_carries_that_bolts_work(repo, tmp_path):
    """The landings card's rows, the rail and crew bolts (plan.8): bolt/te on GitHub merged bolt/cp's landing, which
    main lacks, so the kit's read says te carries cp's work, naming cp's landing, read at each bolt's copy on GitHub as
    the host last fetched it, cp's among them though the host holds no branch of it; cp carries nothing of te's."""
    k, other = on_github(repo, tmp_path)
    other.git("checkout", "-q", "-b", "bolt/cp", "origin/main")
    landing = other.commit("chore(land): #1 unit/c", {"c": "1\n"})
    other.git("push", "-q", "origin", "bolt/cp")
    other.git("checkout", "-q", "bolt/te")
    other.git("merge", "-q", "--no-ff", "-m", "chore(land): #2 unit/t", "bolt/cp")
    other.git("push", "-q", "origin", "bolt/te")
    repo.git("fetch", "-q", "origin")
    got = gather.kit({"main": str(repo.path), "dir": str(k.dir), "bolts": ["te", "cp"], "open": ["cp", "te"]})["bolts"]
    assert (got["te"]["carries"], got["cp"]["carries"]) == ({"cp": [landing]}, {})


def test_a_dropped_bolts_kept_branch_holds_no_bolt_and_an_open_bolts_still_holds(repo, tmp_path):
    """bolt-teams "A bolt carrying another bolt's work is asked no land" (plan.8): wldn's switchboard-kit, where bolt
    stack-reshape, with a commit of its own, was dropped from the plan and its branch kept as kept work, and bolt
    switchboard-deploys-as-four-boards-by-one-deployer, cut from main, landed a place cut from stack-reshape's branch,
    so it holds stack-reshape's commit off its own first-parent line. Read with the bolts the plan holds open, the
    dropped bolt has no line: switchboard is not held, names no carried bolt and its head's landing is read; the kept
    branch is still read as a branch, with no carries of its own. Read while the plan held both open, switchboard
    carries stack-reshape's commit as before. A kit read for no plan says of every bolt that it can't tell which are
    open, never that a bolt carries nothing (read.1)."""
    k = Kit(repo, tmp_path)
    repo.git("checkout", "-q", "-b", "bolt/stack-reshape")
    reshape = repo.commit("feat: the stack reshaped", {"stack.txt": "s\n"})
    repo.git("checkout", "-q", "-b", "unit/four-boards")
    repo.commit("feat: four boards", {"boards.txt": "b\n"})
    repo.git("checkout", "-q", "-b", "bolt/switchboard", "main")
    repo.git("merge", "-q", "--no-ff", "-m", "chore(land): #1 unit/four-boards", "unit/four-boards")
    landing = repo.git("rev-parse", "HEAD")
    repo.git("checkout", "-q", "main")

    def read(**req):
        return gather.kit({"main": str(repo.path), "dir": str(k.dir), "bolts": ["switchboard"], **req})

    got = read(open=["switchboard", "te"])
    b = got["bolts"]
    assert (b["switchboard"]["carries"], "carries_error" in b["switchboard"]) == ({}, False)
    assert b["switchboard"]["head"] == landing and b["switchboard"]["head_landing"] == {"submissions": [], "results": []}
    assert b["stack-reshape"]["exists"] and b["stack-reshape"]["head"] == reshape
    assert not {"carries", "carries_error", "head_landing"} & set(b["stack-reshape"])
    assert got["open"] == ["switchboard", "te"]
    b = read(open=["stack-reshape", "switchboard", "te"])["bolts"]
    assert (b["switchboard"]["carries"], b["stack-reshape"]["carries"]) == ({"stack-reshape": [reshape]}, {})
    got = read()
    assert "open" not in got
    assert all((x["carries_error"], x["head_landing"]) == (gather.NO_PLAN, {"error": gather.NO_PLAN}) for x in got["bolts"].values())


def test_a_bolts_head_names_the_verdict_sluice_landed_it_on_and_one_main_holds_names_none(repo, tmp_path):
    """gather.head_landing (merge-gate "A passed landing at the head that no piece names"; record 0062 as amended
    2026-11-10): bolt te on GitHub standing where main holds it, main's tip itself sluice's landing #69, reads no
    landing at its head; once a record's fix lands straight onto it as sluice's #70, its head reads that submission
    and its one verdict, as git parses the trailers sluice writes (sluice clause 23); a commit on it with no trailer
    reads neither; and a line git can't list is said, never read as no landing (read.1)."""
    k, other = on_github(repo, tmp_path)
    landed_on_github(other, {"m.txt": "m\n"}, "chore(land): #69 bolt/earlier\n\nSluice-Submission: 69\nSluice-Result: passed (5 run, 0 replayed)")
    other.git("push", "-q", "origin", "HEAD:main")
    repo.git("fetch", "-q", "origin")
    got = k.read()["bolts"]["te"]
    assert got["head"] == repo.git("rev-parse", "origin/main") and got["head_landing"] is None
    head = landed_on_github(other, {"docs/adr/0030.md": "r\n"}, (
        "chore(land): #70 design/record-0030-fix\n\nSluice-Submission: 70\nSluice-From: agentplot-design (pull/90)\n"
        f"Sluice-Tested: {'e' * 40}\nSluice-Result: passed (3 run, 0 replayed)"))
    repo.git("fetch", "-q", "origin")
    got = k.read()["bolts"]["te"]
    assert (got["head"], got["head_landing"]) == (head, {"submissions": ["70"], "results": ["passed (3 run, 0 replayed)"]})
    head = landed_on_github(other, {"x.txt": "x\n"}, "fix: pushed another way")
    repo.git("fetch", "-q", "origin")
    assert k.read()["bolts"]["te"]["head_landing"] == {"submissions": [], "results": []}
    assert gather.head_landing(str(repo.path), head, [head], "git could not list bolt/te's own commits beyond main") == {
        "error": "git could not list bolt/te's own commits beyond main"}


def test_a_bolts_ref_gone_while_the_lines_are_read_is_left_out_and_one_git_cant_list_is_named(repo):
    """gather.bolt_lines (read.1): a ref another command removed while the read ran, as a fetch prunes a landed bolt's,
    is no bolt; a ref that stands and git can't list beyond main is named, never read as no line."""
    head = repo.commit("main", {"README": "r\n"})
    repo.git("branch", "bolt/b", head)
    lines, why = gather.bolt_lines(str(repo.path), "refs/heads/main", {"b": "refs/heads/bolt/b", "gone": "refs/remotes/origin/bolt/gone"})
    assert (lines, why) == ({"b": []}, None)
    lines, why = gather.bolt_lines(str(repo.path), "refs/heads/no-main", {"b": "refs/heads/bolt/b"})
    assert lines is None and why == "git could not list bolt/b's own commits beyond main at bolt/b"


def test_a_merge_landed_on_github_is_read_there_with_the_hosts_copy_left_behind(repo, tmp_path):
    """Stages, crew bolts and the landing card (bolt-plan "A merge landed on GitHub while the host's copy stayed
    behind"): a bolt on GitHub is read at origin/bolt/<bolt> as the host last fetched it, its archived change, its
    chore and its head, never at the host's own bolt/<bolt>, sluice's copy."""
    k, other = on_github(repo, tmp_path)
    before = repo.git("rev-parse", "bolt/te")
    other.commit("chore: pin\n\nChore: c", {"pin": "1\n"})
    archive = "openspec/changes/archive/2026-10-23-u"
    head = landed_on_github(other, {f"{archive}/proposal.md": "# u\n", f"{archive}/tasks.md": "- [x] 1.1 t\n"},
                            "Merge unit/u into bolt/te\n\nSluice-Result: passed (9 run, 0 replayed)")
    repo.git("fetch", "-q", "origin")
    got = k.read()["bolts"]["te"]
    assert repo.git("rev-parse", "bolt/te") == before != head
    assert (got["at"], got["exists"], got["head"]) == ("origin/bolt/te", True, head)
    assert (got["archived"], got["chores"], "u" in got["changes"]) == (["u"], ["c"], True)
    assert gather.bolt_read(str(repo.path), "te") == ("refs/remotes/origin/bolt/te", None)


def test_a_gather_of_a_kit_with_a_held_bolt_runs_no_sluice(repo, tmp_path, monkeypatch):
    """crew-board "A gather of a kit with a held bolt" and merge-gate "Nothing of sluice's is read" (crew record 0056
    points 1 and 4; the change crew-reads-each-pieces-end-from-the-runners-report): bolt te on GitHub holds a merge
    sluice landed through its queue and, at its head, a take-main fix landed beside the queue with nothing run, each
    landing commit naming a place's branch in its Sluice-From, the second naming a submission and no combination tested
    as sluice 0.69.0 writes it (text.rs beside_message), and sluice's records on the host hold a merge decided and one
    standing. The gather, asked te and stamped as the host's follower asks it, reads te's head, and the submission and
    verdict its commit's trailers name (record 0062 as amended 2026-11-10), te being open in the plan, and runs no sluice: its answer carries no submissions, decided, overview, verdict or beside, nor the errors of their reads, and for te no
    landings, landed, landings_error or landed_error, and its stamp request no overviews. sluice here is a script first
    on the path that appends every call it gets to a file, which stays empty."""
    k, other = on_github(repo, tmp_path)
    covering = landed_on_github(other, {"src.txt": "s\n"}, (
        "chore(land): #1316 unit/u\n\nSluice-Submission: 1316\nSluice-From: swb-3-unit-1 (unit/u)\n"
        f"Sluice-Tested: {'f' * 40}\nSluice-Result: passed (141 run, 0 replayed)"))
    head = landed_on_github(other, {"docs/guide.md": "g\n"}, (
        "chore(land): #1319 fix/te/take-main\n\nSluice-Submission: 1319\nSluice-From: swb-3-unit-1 (fix/te/take-main)\n"
        "Sluice-Result: passed (0 run, 0 replayed) beside the queue: no required check reads its changes; covered by the "
        f"result at {covering}, passed (141 run, 0 replayed)"))
    records = repo.path / ".git" / "sluice" / "bolt" / "te" / "submissions"
    records.mkdir(parents=True)
    (records / "41.json").write_text(json.dumps({"id": 41, "branch": "bolt/te", "state": "landed", "from": {"worktree": "unit/a"}}))
    (records / "42.json").write_text(json.dumps({"id": 42, "branch": "bolt/te", "state": "queued", "from": {"worktree": "unit/b"}}))
    bin_, log = tmp_path / "bin", tmp_path / "sluice.log"
    bin_.mkdir()
    (bin_ / "sluice").write_text(f'#!/bin/sh\necho "$(pwd -P) $*" >> {log}\nexit 0\n')
    (bin_ / "sluice").chmod(0o755)
    log.write_text("")
    monkeypatch.setenv("PATH", f"{bin_}{os.pathsep}{os.environ['PATH']}")
    repo.git("fetch", "-q", "origin")
    req = {"main": str(repo.path), "dir": str(k.dir), "bolts": ["te"], "open": ["te"]}
    got = gather.read({"kits": [req], "stamped": True, "board": True})[str(repo.path)]
    assert got["ok"] and got["bolts"]["te"]["head"] == head
    assert not {"submissions", "decided", "overview", "submissions_error", "decided_error"} & set(got)
    assert not {"verdict", "beside"} & set(got["bolts"]["te"])
    assert not {"landings", "landed", "landings_error", "landed_error"} & set(got["bolts"]["te"])
    assert got["bolts"]["te"]["head_landing"] == {"submissions": ["1319"], "results": [(
        "passed (0 run, 0 replayed) beside the queue: no required check reads its changes; covered by the "
        f"result at {covering}, passed (141 run, 0 replayed)")]}
    stamps = gather.read({"kits": [req], "stamp": True, "labels": ["wldn"], "overview": [str(repo.path)]})
    assert set(stamps) == {"kits", "readings"}
    assert log.read_text() == "", f"the gather ran sluice: {log.read_text()}"


def test_a_chores_place_beside_a_bolt_on_github_is_read_against_githubs_copy(repo, tmp_path):
    """Stages and slot_stage (bolt-plan "A chore's place and a fix beside a bolt on GitHub"): a chore's place one
    commit of its own beyond GitHub's bolt reads ahead 1, which the host's copy two commits behind would read 3."""
    k, other = on_github(repo, tmp_path)
    f = k.place("te/edge", prefix="fix")
    (f / "edge").write_text("e\n")
    k.commit(f, "fix(te): the edge")
    repo.git("push", "-q", "origin", "fix/te/edge:bolt/te")
    other.git("pull", "-q", "--ff-only", "origin", "bolt/te")
    landed_on_github(other, {"one": "1\n"}, "feat: one")
    repo.git("fetch", "-q", "origin")
    cp = k.dir / "places" / "chore-bump"
    repo.git("worktree", "add", "-q", "--track", "-b", "chore/bump", str(cp), "origin/bolt/te")
    (cp / "pin").write_text("1\n")
    k.commit(cp, "chore: pin")
    got = k.read()
    assert repo.git("rev-list", "--count", "bolt/te..chore/bump") == "3"
    assert got["chore_places"]["bump"]["ahead"] == 1


def test_a_bolt_kept_on_its_host_is_read_at_its_own_branch_with_the_merges_github_lacks(repo, tmp_path):
    """Stages (bolt-plan "A bolt kept on its host"): a bolt made before gives went through sluice, whose copy on GitHub
    a refused landing's pull request pushed before the merge that brought its policy naming origin, is read at the
    host's bolt/<bolt>, where its later merges are."""
    k, _ = on_github(repo, tmp_path, policy=None)
    b = k.dir / "bolts" / "te"
    (b / ".config").mkdir()
    (b / ".config" / "sluice.toml").write_text(ON_GITHUB)
    k.commit(b, "Merge main into bolt/te")
    got = k.read()["bolts"]["te"]
    assert (got["at"], got["head"]) == ("bolt/te", repo.git("rev-parse", "bolt/te"))
    assert repo.git("rev-parse", "origin/bolt/te") != got["head"]


def test_a_bolt_whose_policy_on_github_is_not_toml_is_read_nowhere(repo, tmp_path):
    """Stages (bolt-plan "A policy crew can't read", read.1): the bolt is marked missing with why, naming the file and the
    bolt, and nothing is read from the host's bolt/<bolt>."""
    k, other = on_github(repo, tmp_path)
    landed_on_github(other, {".config/sluice.toml": "[branches\n"}, "chore: a broken policy")
    repo.git("fetch", "-q", "origin")
    got = k.read()["bolts"]["te"]
    assert (got["exists"], got["at"], got["head"], got["changes"]) == (False, None, None, [])
    assert got["error"].startswith(".config/sluice.toml at origin/bolt/te is not TOML, so crew can't read bolt te: ")


def test_a_read_that_asks_a_fetch_reads_what_github_holds_now_and_every_other_as_last_fetched(repo, tmp_path):
    """crew bolts, a give's proven check (plan.survey with fetch) and every other read (plan.18, plan.19): a request
    with fetch runs `git fetch -q origin` in the kit's main checkout first and reads a merge pushed to GitHub's bolt
    since; one without reads the bolt as the host last fetched it, before the sluice status it then asks for the bolt's
    record, which sluice 0.51.3 answers for a branch on a remote by fetching it there (read in a scratch repository on
    2026-10-28); a fetch that fails reads the kit unread, naming GitHub and git's words, and nothing from the host's
    copy."""
    k, other = on_github(repo, tmp_path)
    head = landed_on_github(other, {"one": "1\n"}, "Merge unit/u into bolt/te\n\nSluice-Result: passed (9 run, 0 replayed)")
    req = {"main": str(repo.path), "dir": str(k.dir), "bolts": ["te"]}
    last = repo.git("rev-parse", "origin/bolt/te")
    assert gather.kit(req)["bolts"]["te"]["head"] == last != head
    got = gather.kit(req, fetch=True)["bolts"]["te"]
    assert got["head"] == head
    repo.git("remote", "set-url", "origin", str(tmp_path / "gone.git"))
    got = gather.kit(req, fetch=True)
    assert got["ok"] is False and got["error"].startswith(f"cannot fetch {repo.path} from GitHub: ")
    assert "gone.git" in got["error"]
    assert gather.fetched(str(repo.path)).startswith("fatal:")
    repo.git("remote", "remove", "origin")
    assert gather.fetched(str(repo.path)) is None



def test_each_kit_of_a_request_is_fetched_as_its_own_entry_asks(repo, tmp_path):
    """plan.survey with fetch (drive-state "crew fetches nothing in the runner's clone"): a kit the request asks fetched
    reads what GitHub holds now; one asked with fetch false, the runner's clone, reads as last fetched and moves no ref."""
    k, other = on_github(repo, tmp_path)
    head = landed_on_github(other, {"one": "1\n"}, "Merge unit/u into bolt/te\n\nSluice-Result: passed (9 run, 0 replayed)")
    req = {"main": str(repo.path), "dir": str(k.dir), "bolts": ["te"]}
    last = repo.git("rev-parse", "origin/bolt/te")
    assert gather.read({"kits": [dict(req, fetch=False)]})[str(repo.path)]["bolts"]["te"]["head"] == last != head
    assert repo.git("rev-parse", "origin/bolt/te") == last
    assert gather.read({"kits": [dict(req, fetch=True)]})[str(repo.path)]["bolts"]["te"]["head"] == head

def test_sites_give_the_hosts_routes_and_no_worktree_a_name_of_its_own(repo, tmp_path, monkeypatch):
    """crew-sites "A started bolt's work shows no server" (record 0071): a read with sites gives the host's portless
    routes as they were read, and no worktree a name of its own; a devurl on the path is never run."""
    k = Kit(repo, tmp_path)
    k.place("a")
    tools = tmp_path / "tools"
    tools.mkdir()
    (tools / "devurl").write_text(f"#!/bin/sh\ntouch {tmp_path / 'devurl-ran'}\n")
    (tools / "devurl").chmod(0o755)
    monkeypatch.setenv("PATH", f"{tools}:{os.environ['PATH']}")
    routes = [{"name": "unit-a--kit", "url": "https://unit-a--kit.localhost"}]
    got = gather.kit({"main": str(repo.path), "dir": str(k.dir), "bolts": ["te"]}, sites=True, running=routes)
    assert got["routes"] == routes and "sites" not in got and not hasattr(gather, "devurl")
    assert not (tmp_path / "devurl-ran").exists()


class TestStamp:
    """What crew assumes of git and the file system when the host's follower checks that nothing moved (plan.12, read.1):
    a kit's stamp (gather.stamp), read with no process, moves on everything kit() reads of it moving, and on nothing
    else, the gather's own reads among them."""

    def kit(self, repo, tmp_path):
        k = Kit(repo, tmp_path)
        self.req = {"main": str(repo.path), "dir": str(k.dir), "bolts": ["te"]}
        return k

    def test_it_stays_while_nothing_changes_and_a_read_of_the_kit_moves_it_not(self, repo, tmp_path):
        """The follower's no-change refresh: a gather of the kit between two checks leaves its stamp where it was."""
        k = self.kit(repo, tmp_path)
        p = k.place("a")
        change(p, "a", 1, 2)
        k.commit(p, "feat(a)")
        s = gather.stamp(self.req)
        assert s and gather.stamp(self.req) == s
        gather.kit(self.req, board=True)
        assert gather.stamp(self.req) == s

    def test_a_commit_in_a_place_moves_it(self, repo, tmp_path):
        k = self.kit(repo, tmp_path)
        p = k.place("a")
        s = gather.stamp(self.req)
        (p / "x").write_text("x\n")
        k.commit(p, "feat(a): x")
        assert gather.stamp(self.req) != s

    def test_a_fetch_that_moves_a_remote_ref_moves_it(self, repo, tmp_path):
        """Stages read GitHub's bolt and main as this host last fetched them (plan.18, plan.19)."""
        k = self.kit(repo, tmp_path)
        origin = tmp_path / "origin.git"
        subprocess.run(["git", "clone", "-q", "--bare", str(repo.path), str(origin)], check=True)
        repo.git("remote", "add", "origin", str(origin))
        repo.git("fetch", "-q", "origin")
        s = gather.stamp(self.req)
        other = tmp_path / "other"
        subprocess.run(["git", "clone", "-q", str(origin), str(other)], check=True)
        subprocess.run(["git", "-C", str(other), "commit", "-q", "--allow-empty", "-m", "feat: landed"], check=True)
        subprocess.run(["git", "-C", str(other), "push", "-q", "origin", "HEAD:main"], check=True)
        repo.git("fetch", "-q", "origin")
        assert gather.stamp(self.req) != s

    def test_a_task_ticked_with_nothing_committed_moves_it(self, repo, tmp_path):
        """The bolt-plan spec's A wait sees what changes while it waits: tasks.md is read from the place's files."""
        k = self.kit(repo, tmp_path)
        p = k.place("a")
        change(p, "a", 0, 2)
        k.commit(p, "docs(a): the change")
        s = gather.stamp(self.req)
        tasks = p / "openspec/changes/a/tasks.md"
        tasks.write_text(tasks.read_text().replace("- [ ] 1.1", "- [x] 1.1"))
        assert gather.stamp(self.req) != s

    def test_a_place_made_and_one_removed_each_move_it(self, repo, tmp_path):
        k = self.kit(repo, tmp_path)
        s = gather.stamp(self.req)
        p = k.place("b")
        made = gather.stamp(self.req)
        assert made != s
        repo.git("worktree", "remove", str(p))
        assert gather.stamp(self.req) not in (made, None)

    def test_a_write_under_sluices_folder_leaves_it(self, repo, tmp_path):
        """The crew-board spec, sluice's folder moves: a submission's move is in its runner's report (crew record 0056
        points 1 and 4), so a branch's version written and a submission queued in the git folder's sluice/ leave the
        stamp as it was."""
        self.kit(repo, tmp_path)
        s = gather.stamp(self.req)
        r = repo.path / ".git" / "sluice"
        (r / "main").mkdir(parents=True)
        (r / "main" / "version").write_text("2\n")
        (r / "bolt" / "te" / "submissions").mkdir(parents=True)
        (r / "bolt" / "te" / "submissions" / "13.json").write_text("{}")
        assert gather.stamp(self.req) == s

    def test_nothing_of_crews_names_a_path_in_sluices_folder(self):
        """crew reads and names no folder of sluice's (the crew-board spec, The follower runs no sluice): no file of
        crew's joins a git folder to sluice/ or names a path under it."""
        plugin = Path(__file__).resolve().parents[2] / "plugin"
        named = re.compile(r"""(common|git[_-]?dir|\.git)\S*\s*,\s*["']sluice["']|\.git/sluice\b|sluice/(main|bolt)/|\.next-id""")
        found = [f"{p.relative_to(plugin)}:{n}" for p in sorted(plugin.rglob("*")) if p.is_file() and p.suffix in ("", ".py", ".sh", ".js", ".ts", ".md")
                 for n, line in enumerate(p.read_text(errors="replace").splitlines(), 1) if named.search(line)]
        assert found == []

    def test_it_starts_no_process(self, repo, tmp_path, monkeypatch):
        k = self.kit(repo, tmp_path)
        change(k.place("a"), "a", 1, 2)

        def refuse(*args, **kwargs):
            raise AssertionError(f"a stamp starts no process, and this one ran {args[0] if args else kwargs!r}")
        for name in ("run", "Popen", "call", "check_call", "check_output"):
            monkeypatch.setattr(subprocess, name, refuse)
        assert gather.stamp(self.req)

    def test_a_stamp_request_answers_each_kits_stamp_and_a_stamped_read_carries_the_same(self, repo, tmp_path):
        """plan.stamped's request, piped to another host as a gather is, and the follower's gather, whose answers carry
        the stamp their read was made at."""
        self.kit(repo, tmp_path)
        s = gather.stamp(self.req)
        assert gather.read({"kits": [self.req], "stamp": True, "labels": ["wldn"]}) == {"kits": {str(repo.path): s}, "readings": gather.readings_stamp(["wldn"])}
        got = gather.read({"kits": [self.req], "stamped": True, "board": True})[str(repo.path)]
        assert got["ok"] and got["stamp"] == s and "stamp" not in gather.read({"kits": [self.req]})[str(repo.path)]


class TestReadingsStamp:
    """What crew assumes of the file system when the host's follower checks whether a reading was sent back (the
    card-sessions spec, A reading sent on one host): a host's card readings folders' stamp (gather.readings_stamp),
    read with no process, moves when crit writes how a reading ended on its command's err, which is how the user's
    Finish Review reaches the host, or crew tells its owner, and on nothing else."""

    @pytest.fixture
    def cards(self, tmp_path, monkeypatch):
        monkeypatch.setenv("HOME", str(tmp_path))
        folder = tmp_path / ".local/state/crew/cards/wldn/batch/3"
        folder.mkdir(parents=True)
        (folder / "session.json").write_text('{"pid": 1}')
        (folder / "err").write_text("Started crit daemon at http://localhost:19432 (session 03bf009f5fae, PID 8238)\n")
        return folder

    def test_a_reading_ended_moves_it_and_nothing_written_leaves_it(self, cards):
        """crit's `approved: true` appended to the reading's err, as its command writes it at the user's Finish Review."""
        s = gather.readings_stamp(["wldn"])
        assert s and gather.readings_stamp(["wldn"]) == s
        with open(cards / "err", "a") as err:
            err.write("approved: true\n")
        assert gather.readings_stamp(["wldn"]) not in (s, None)

    def test_its_owner_told_moves_it(self, cards):
        s = gather.readings_stamp(["wldn"])
        (cards / "told.json").write_text("{}")
        assert gather.readings_stamp(["wldn"]) != s

    def test_another_drives_folder_moves_it_not(self, cards):
        s = gather.readings_stamp(["wldn"])
        other = cards.parents[2] / "swancloud" / "proposal" / "4"
        other.mkdir(parents=True)
        (other / "err").write_text("approved: false\n")
        assert gather.readings_stamp(["wldn"]) == s and gather.readings_stamp(["wldn", "swancloud"]) != s

    def test_a_missing_folder_stamps_alike_twice(self, tmp_path, monkeypatch):
        monkeypatch.setenv("HOME", str(tmp_path))
        s = gather.readings_stamp(["wldn"])
        assert s and gather.readings_stamp(["wldn"]) == s

    def test_it_starts_no_process(self, cards, monkeypatch):
        def refuse(*args, **kwargs):
            raise AssertionError("a readings stamp starts no process")
        for name in ("run", "Popen", "call", "check_call", "check_output"):
            monkeypatch.setattr(subprocess, name, refuse)
        assert gather.readings_stamp(["wldn"])

"""What crew assumes of git when it reads a checkout's version (host-holds-and-updates "A checkout reads each release tag
at the commit it was cut from"): crew.git_version lists the release tags by version with for-each-ref, peels each to
its commit, reads each commit's parents and subject with one git log, and takes the newest whose source, a release
commit's parent or else the tag's own commit, merge-base finds HEAD at or after, counting the commits past it with
rev-list. The history is the one CI's release job makes: a release commit cut from main's pushed commit, detached,
committed `chore(release): <tag>` and tagged, main moving on past it, and an older tag on main's own commit. The
release workflow's version step, release.sh, reckons the next release of main's line and of a maint line on such a
history (crew-release), below."""
import json
import pathlib
import subprocess

import pytest

import crew


def lock(ref):
    """A flake.lock whose input boomdrive is Boomdrive's flake at the tag `ref`, or at no tag where `ref` is None."""
    original = {"owner": "boomdrivedev", "repo": "boomdrive", "type": "github"}
    if ref is not None:
        original["ref"] = ref
    return json.dumps({
        "nodes": {
            "boomdrive": {
                "locked": {"owner": "boomdrivedev", "repo": "boomdrive", "rev": "5b58270", "type": "github"},
                "original": original,
            },
            "root": {"inputs": {"boomdrive": "boomdrive"}},
        },
        "root": "root",
        "version": 7,
    }, indent=2) + "\n"


@pytest.fixture
def history(repo):
    """Main A, P, P+1, P+2: v0.55.0 an annotated tag on A, as a release made before crew's release commits names main's
    own commit; v0.56.0 a lightweight tag on R, the release commit cut from P that writes plugin/release.json as
    set-version.sh does; and v9.9, a tag of v's that names no release, on main's tip. A's tree locks Boomdrive at
    v0.50.3."""
    a = repo.commit("feat: a", {
        "plugin/release.json": json.dumps({"version": "0.0.0"}) + "\n",
        "flake.lock": lock("v0.50.3"),
    })
    repo.git("tag", "-a", "-m", "v0.55.0", "v0.55.0", a)
    p = repo.commit("feat: p")
    repo.git("checkout", "-q", "--detach", p)
    r = repo.commit("chore(release): v0.56.0", {"plugin/release.json": json.dumps({"version": "0.56.0"}) + "\n"})
    repo.git("tag", "v0.56.0", r)
    repo.git("checkout", "-q", "main")
    repo.commit("fix: one past p")
    tip = repo.commit("feat: two past p")
    repo.git("tag", "v9.9", tip)
    return {"A": a, "P": p, "R": r, "tip": tip}


def at(repo, commit):
    repo.git("checkout", "-q", "--detach", commit)
    return crew.git_version(str(repo.path))


def test_main_past_a_release_reads_the_tag_and_the_commits_past_its_source(repo, history):
    """crew.git_version: git log's %P names the release commit's parent, and rev-list counts from it, not from the tag."""
    assert crew.git_version(str(repo.path)) == (history["tip"], "v0.56.0+2")


def test_main_at_the_commit_a_release_was_cut_from_reads_the_tag(repo, history):
    """crew.git_version: merge-base --is-ancestor holds for a commit and itself, and rev-list counts nothing."""
    assert at(repo, history["P"]) == (history["P"], "v0.56.0")


def test_a_checkout_of_the_tag_reads_the_tag(repo, history):
    """crew.git_version: for-each-ref gives a lightweight tag's commit as its objectname."""
    assert at(repo, history["R"]) == (history["R"], "v0.56.0")


def test_a_branch_past_a_tag_on_mains_own_commit_reads_that_tag(repo, history):
    """crew.git_version: --sort=-v:refname lists v0.56.0 first, merge-base finds its source no ancestor of the branch,
    and v0.55.0, an annotated tag, is peeled by %(*objectname) to the commit it names."""
    repo.git("checkout", "-q", "-b", "side", history["A"])
    head = [repo.commit(f"feat: side {n}") for n in range(3)][-1]
    assert crew.git_version(str(repo.path)) == (head, "v0.55.0+3")


def test_a_checkout_with_no_release_tag_reads_its_commit_and_no_version(repo):
    """crew.git_version: for-each-ref lists nothing, and HEAD's commit is still read."""
    head = repo.commit("feat: a")
    repo.git("tag", "v1.0", head)
    assert crew.git_version(str(repo.path)) == (head, None)


def test_a_prerelease_tag_is_passed_over(repo):
    """crew.git_version: RELEASE_TAG takes no prerelease's tag, so v0.78.1-pre.2 on HEAD, which timber's publish makes
    of a landing that is no feature or fix, reads as v0.78.0, two commits before it, with the commits past it."""
    m = repo.commit("feat: m")
    repo.git("tag", "v0.78.0", m)
    repo.commit("chore: one past m")
    head = repo.commit("chore: two past m")
    repo.git("tag", "v0.78.1-pre.2", head)
    assert crew.git_version(str(repo.path)) == (head, "v0.78.0+2")


def test_a_tag_timber_made_on_main_past_an_older_release_commit(repo, history):
    """crew.git_version: once main takes R, an older release commit off its history, by a merge that keeps main's tree,
    a tag timber's publish makes on a commit of main past it is its own source, its subject no release commit's, and
    rev-list counts the commits past it."""
    repo.git("merge", "-q", "-s", "ours", "--no-edit", history["R"])
    tagged = repo.commit("feat: q")
    repo.git("tag", "v0.57.0", tagged)
    head = repo.commit("fix: one past q")
    assert crew.git_version(str(repo.path)) == (head, "v0.57.0+1")


# The release workflow's version step (crew-release "CI reckons the next release from the newest tag by version"):
# release.sh, run in a checkout of main as the version and release jobs run it, or of maint/crew-0.41 as that line's
# release is cut, with crew's own cliff.toml beside it. What it assumes: git tag --sort=-v:refname lists the release
# tags by version; git-cliff over <newest>..HEAD reads only the commits the branch took since the commit its line's
# newest release was cut from; and --count-tags naming that release alone makes it the version git-cliff bumps, where
# git-cliff otherwise bumps from the tag on the latest-dated commit.
RELEASE = pathlib.Path(__file__).resolve().parents[2] / "release.sh"


@pytest.fixture
def released(repo, monkeypatch):
    """crew as it stood on 2026-12-03: v0.9.0 (annotated), v0.41.11 and v0.56.1 on main's own commits, as releases made
    before crew's release commits; v0.68.3 on R, the release commit cut from P on 2026-11-20; a landing on main since, a
    chore; and maint/crew-0.41, cut from v0.41.11's commit L, whose patch S, made later than R (2026-12-03 15:33Z),
    carries v0.41.12, the Willdan box's patch. main is checked out, its tree locking Boomdrive at v0.50.3. The returned
    commit(message, date, files) commits on the branch checked out at that date."""
    def commit(message, date="2026-12-03T23:55:00Z", files=None):
        monkeypatch.setenv("GIT_AUTHOR_DATE", date)
        monkeypatch.setenv("GIT_COMMITTER_DATE", date)
        return repo.commit(message, files)

    a = commit("feat: a", "2026-10-01T00:00:00Z", {"flake.lock": lock("v0.50.3")})
    repo.git("tag", "-a", "-m", "v0.9.0", "v0.9.0", a)
    l = commit("fix: l, which v0.41.11 releases", "2026-10-20T00:00:00Z")
    repo.git("tag", "v0.41.11")
    commit("feat: b", "2026-11-08T00:00:00Z")
    repo.git("tag", "v0.56.1")
    p = commit("feat: p, which v0.68.3 releases", "2026-11-20T21:48:00Z")
    repo.git("checkout", "-q", "--detach", p)
    commit("chore(release): v0.68.3", "2026-11-20T21:49:00Z")
    repo.git("tag", "v0.68.3")
    repo.git("checkout", "-q", "-b", "maint/crew-0.41", l)
    commit("fix(cards): the box's patch", "2026-12-03T15:33:26Z")
    repo.git("tag", "v0.41.12")
    repo.git("checkout", "-q", "main")
    commit("chore(land): #7 a landing", "2026-12-03T22:37:00Z")
    return commit


def release(repo, *args):
    r = subprocess.run(["sh", str(RELEASE), *args], cwd=repo.path, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


MAINT = "maint/crew-0.41"


def on_maint(repo):
    repo.git("checkout", "-q", MAINT)


def test_mains_newest_release_is_crews_highest_release_tag_by_version(repo, released):
    """release.sh newest main: --sort=-v:refname puts v0.68.3 before v0.56.1, v0.41.12, v0.41.11 and v0.9.0, the tag a
    later commit carries and a release commit off main's history among them; v9.9 is no release's tag."""
    repo.git("tag", "v9.9")
    assert release(repo, "newest", "main") == (0, "v0.68.3\n", "")


def test_a_maint_lines_newest_release_is_its_own_highest_release_tag(repo, released):
    """release.sh newest maint/crew-0.41: the line's tags alone, v0.41.12 before v0.41.11, and none of main's higher
    releases."""
    assert release(repo, "newest", MAINT) == (0, "v0.41.12\n", "")


def test_a_fix_on_main_is_the_patch_of_crews_newest_release_whatever_tag_a_later_commit_carries(repo, released):
    """release.sh version main: git-cliff bumps v0.68.3, which --count-tags names, where on its own it bumps from
    v0.41.12, the tag on the latest-dated commit, as the version job did from 2026-12-03."""
    released("fix: one past the release")
    code, out, err = release(repo, "version", "main")
    assert (code, out) == (0, "tag=v0.68.4\n"), err
    assert "v0.68.4 follows main's newest release, v0.68.3" in err


def test_a_feature_on_main_is_the_next_minor(repo, released):
    """release.sh version main: cliff.toml's features_always_bump_minor, read from crew's own cliff.toml."""
    released("fix: one past the release")
    released("feat: two past the release")
    code, out, err = release(repo, "version", "main")
    assert (code, out) == (0, "tag=v0.69.0\n"), err


def test_nothing_but_chores_on_main_cuts_no_release(repo, released):
    """release.sh version main: git-cliff gives the newest release's own version when it finds nothing to bump in the
    commits since it, a chore being skipped, and release.sh cuts no version that is not above it."""
    code, out, err = release(repo, "version", "main")
    assert (code, out) == (0, ""), err
    assert "v0.68.3 is not above main's newest release, v0.68.3, so no release is cut" in err


def test_mains_notes_are_the_commits_main_took_since_crews_newest_release_was_cut(repo, released):
    """release.sh notes main: <newest>..HEAD leaves out P, the commit v0.68.3 was cut from, the commits before it, and
    maint/crew-0.41's patch."""
    released("fix: one past the release")
    code, out, err = release(repo, "notes", "main", "v0.68.4")
    assert code == 0, err
    assert out.startswith("## v0.68.4 ") and "One past the release" in out, out
    assert "### Features" not in out and "box's patch" not in out, out


def test_a_fix_on_a_maint_line_is_the_patch_of_its_own_newest_release(repo, released):
    """release.sh version maint/crew-0.41: git-cliff bumps v0.41.12, the line's newest, never v0.68.3, crew's."""
    on_maint(repo)
    released("fix: the box's next patch")
    code, out, err = release(repo, "version", MAINT)
    assert (code, out) == (0, "tag=v0.41.13\n"), err
    assert "v0.41.13 follows maint/crew-0.41's newest release, v0.41.12" in err


def test_a_feature_on_a_maint_line_is_its_next_patch(repo, released):
    """release.sh version maint/crew-0.41: git-cliff's own bump of a feature, v0.42.0, would leave the line, so the
    version is the line's next patch."""
    on_maint(repo)
    released("feat: a feature carried to the box")
    code, out, err = release(repo, "version", MAINT)
    assert (code, out) == (0, "tag=v0.41.13\n"), err
    assert "a maint line takes patches alone, where git-cliff gave v0.42.0" in err


def test_nothing_but_chores_on_a_maint_line_cuts_no_release(repo, released):
    """release.sh version maint/crew-0.41: the patch is taken only once git-cliff finds something to release."""
    on_maint(repo)
    released("chore: tidy the box's line")
    code, out, err = release(repo, "version", MAINT)
    assert (code, out) == (0, ""), err
    assert "v0.41.12 is not above maint/crew-0.41's newest release, v0.41.12, so no release is cut" in err


def test_a_maint_lines_notes_are_the_commits_it_took_since_its_newest_release(repo, released):
    """release.sh notes maint/crew-0.41: v0.41.12..HEAD holds the line's new patch, and nothing of v0.41.12's patch, the
    commits before it or main's."""
    on_maint(repo)
    released("fix: the box's next patch")
    code, out, err = release(repo, "notes", MAINT, "v0.41.13")
    assert code == 0, err
    assert out.startswith("## v0.41.13 ") and "The box's next patch" in out, out
    assert "**cards**" not in out and "which v0.41.11 releases" not in out, out
    assert "which v0.68.3 releases" not in out and "### Features" not in out, out


def test_a_maint_line_with_no_release_of_its_own_is_refused(repo, released):
    """release.sh version maint/crew-0.42: no v0.42.<patch> tag, and none of another line's is taken in its place."""
    repo.git("checkout", "-q", "-b", "maint/crew-0.42")
    released("fix: a patch")
    code, out, err = release(repo, "version", "maint/crew-0.42")
    assert (code, out) == (1, ""), err
    assert "maint/crew-0.42 has no release v0.42.<patch> to follow" in err


@pytest.mark.parametrize("args, words", [
    (["version", "fix/a-fix"], "no release is cut from fix/a-fix"),
    (["version", "maint/crew-0"], "maint/crew-0 names no line"),
    (["version"], "usage: release.sh"),
    (["notes", MAINT, "v0.68.4"], "v0.68.4 is no release of maint/crew-0.41"),
])
def test_a_branch_or_tag_off_the_lines_is_refused(repo, released, args, words):
    """release.sh: a release is cut from main or a maint line alone, and a maint line's notes are for its own tags."""
    code, out, err = release(repo, *args)
    assert (code, out) == (2, ""), err
    assert words in err


def test_before_the_first_release_mains_version_is_cliffs_initial_tag(repo):
    """release.sh version main: with no release tag, git-cliff reads main's whole history and gives cliff.toml's
    initial_tag."""
    repo.commit("feat: a")
    code, out, err = release(repo, "version", "main")
    assert (code, out) == (0, "tag=v0.1.0\n"), err
    assert "v0.1.0 is the first release" in err


# The notes' two sections after git-cliff's groups (crew-release "The notes name each step a host takes by hand", "The
# notes name the Boomdrive release crew's flake takes"): cliff.toml's body reads each commit's footers, as git-cliff
# parses them, for a `Host-move` of any case; its parser of the footer keeps a skipped type's commit in the release; and
# release.sh reads flake.lock's boomdrive input with jq and sets it in git-cliff's context, which --from-context renders.
def test_two_steps(repo, released):
    """release.sh notes main: each Host-move footer, of any case, in the commits' order, each linked to its commit."""
    fix = released("fix(nix): a fix\n\nHost-move: Take boomdrive-crew.")
    feat = released("feat: a feature\n\nhost-move: Remove the old file.")
    code, out, err = release(repo, "notes", "main", "v0.69.0")
    assert code == 0, err
    moving = out.split("### Moving a host", 1)[1].split("###", 1)[0]
    assert moving.strip().splitlines() == [
        f"- Take boomdrive-crew. ([{fix[:7]}](https://github.com/afterthought/crew/commit/{fix}))",
        f"- Remove the old file. ([{feat[:7]}](https://github.com/afterthought/crew/commit/{feat}))",
    ], out


def test_no_step(repo, released):
    """release.sh notes main: with no Host-move footer, the section's one line says a host takes no step by hand."""
    released("fix: a fix")
    code, out, err = release(repo, "notes", "main", "v0.68.4")
    assert code == 0, err
    moving = out.split("### Moving a host", 1)[1].split("###", 1)[0]
    assert moving.strip() == "A host takes no step by hand to move to this release.", out


def test_a_chore_with_a_step(repo, released):
    """release.sh version main and notes: the footer's parser, before ^chore's skip, keeps the chore in the release,
    bumping the patch, in a group the body does not print."""
    chore = released("chore(nix): a chore\n\nHost-move: Switch the host again.")
    code, out, err = release(repo, "version", "main")
    assert (code, out) == (0, "tag=v0.68.4\n"), err
    code, out, err = release(repo, "notes", "main", "v0.68.4")
    assert code == 0, err
    assert f"- Switch the host again. ([{chore[:7]}]" in out.split("### Moving a host", 1)[1], out
    assert "A chore" not in out and "Host moves" not in out, out


def test_the_flakes_boomdrive(repo, released):
    """release.sh notes main: the notes end with ### Boomdrive, naming the tag flake.lock locks for boomdrive."""
    released("fix: a fix")
    code, out, err = release(repo, "notes", "main", "v0.68.4")
    assert code == 0, err
    assert out.rstrip().endswith(
        "### Boomdrive\n\n"
        "A crew host's runner and set tools run at Boomdrive v0.50.3, the release boomdrive-crew takes."
    ), out


@pytest.mark.parametrize("files", [
    {"flake.lock": lock(None)},
    {"flake.lock": lock("main")},
])
def test_no_boomdrive_in_the_lock(repo, released, files):
    """release.sh notes main: a flake.lock that locks boomdrive at no release tag is refused, naming flake.lock, with
    no notes printed."""
    released("fix: a fix", files=files)
    code, out, err = release(repo, "notes", "main", "v0.68.4")
    assert (code, out) == (1, ""), err
    assert "flake.lock" in err


def test_no_lock_at_all(repo, released):
    """release.sh notes main: a tree with no flake.lock is refused the same way."""
    repo.git("rm", "-q", "flake.lock")
    released("fix: a fix")
    code, out, err = release(repo, "notes", "main", "v0.68.4")
    assert (code, out) == (1, ""), err
    assert "flake.lock" in err

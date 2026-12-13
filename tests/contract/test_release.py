"""What crew assumes of git when it reads a checkout's version (host-holds-and-updates "A checkout reads each release tag
at the commit it was cut from"): crew.git_version lists the release tags by version with for-each-ref, peels each to
its commit, reads each commit's parents and subject with one git log, and takes the newest whose source, a release
commit's parent or else the tag's own commit, merge-base finds HEAD at or after, counting the commits past it with
rev-list. The history is the one crew's older release job made, a release commit cut from main's pushed commit,
detached, committed `chore(release): <tag>` and tagged, main moving on past it, and an older tag on main's own commit;
and the one timber's publish makes, a tag on a commit main landed, a prerelease's among them. And what timber's publish
assumes of git-cliff when it renders a version's notes under crew's cliff.toml from the version's commits since its last
release (crew-versioning "crew takes no release commit", "The notes name each step a host takes by hand"), below."""
import pathlib
import subprocess

import pytest

import crew


@pytest.fixture
def history(repo):
    """Main A, P, P+1, P+2: v0.55.0 an annotated tag on A, as a release made before crew's release commits names main's
    own commit; v0.56.0 a lightweight tag on R, the release commit cut from P that writes plugin/release.json as
    crew's older release job did; and v9.9, a tag of v's that names no release, on main's tip."""
    a = repo.commit("feat: a")
    repo.git("tag", "-a", "-m", "v0.55.0", "v0.55.0", a)
    p = repo.commit("feat: p")
    repo.git("checkout", "-q", "--detach", p)
    r = repo.commit("chore(release): v0.56.0", {"plugin/release.json": '{"version": "0.56.0"}\n'})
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


# A version's notes as timber's publish renders them (crew-versioning "crew takes no release commit", "The notes name
# each step a host takes by hand"): git-cliff over the version's commits since its last release, <last>..HEAD, under
# crew's own cliff.toml, headed by the version timber names, --tag, with nothing appended after. What it assumes:
# git-cliff parses each commit's footers, of any case, for cliff.toml's body; the footer's parser, before ^chore's
# skip, keeps a chore with a step among the version's commits in a group the body does not print; and the body ends
# with `### Moving a host`.
CLIFF = pathlib.Path(__file__).resolve().parents[2] / "cliff.toml"


@pytest.fixture
def released(repo):
    """crew's v0.77.2, a release tag on main's own commit, and main checked out at it."""
    repo.commit("feat: a")
    repo.git("tag", "v0.77.2")
    return repo


def notes(repo, tag, last="v0.77.2"):
    """The notes git-cliff renders under crew's cliff.toml for `tag` over the commits since `last`."""
    r = subprocess.run(["git-cliff", "--offline", "--config", str(CLIFF), "--tag", tag, f"{last}..HEAD", "--strip", "all"],
                       cwd=repo.path, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout


def moving(out):
    """The lines of the notes' `### Moving a host`, which ends them."""
    assert "### Moving a host" in out, out
    after = out.split("### Moving a host", 1)[1]
    assert "###" not in after, f"a section follows ### Moving a host:\n{out}"
    return after.strip().splitlines()


def test_a_releases_notes(repo, released):
    """git-cliff --tag heads the notes with the version timber names, puts the fix in its group, and ends them with
    ### Moving a host, nothing after it, no ### Boomdrive among them."""
    fix = released.commit("fix(cards): a fix")
    out = notes(repo, "v0.78.0")
    assert out.startswith("## v0.78.0 "), out
    fixes = out.split("### Fixes", 1)[1].split("###", 1)[0]
    assert fixes.strip() == f"- **cards**: A fix ([{fix[:7]}](https://github.com/afterthought/crew/commit/{fix}))", out
    assert moving(out) == ["A host takes no step by hand to move to this release."]
    assert "### Boomdrive" not in out and "Boomdrive" not in out, out


def test_two_steps(repo, released):
    """Each Host-move footer, of any case, in the commits' order, each linked to its commit."""
    fix = released.commit("fix(nix): a fix\n\nHost-move: Take boomdrive-crew.")
    feat = released.commit("feat: a feature\n\nhost-move: Remove the old file.")
    assert moving(notes(repo, "v0.78.0")) == [
        f"- Take boomdrive-crew. ([{fix[:7]}](https://github.com/afterthought/crew/commit/{fix}))",
        f"- Remove the old file. ([{feat[:7]}](https://github.com/afterthought/crew/commit/{feat}))",
    ]


def test_no_step(repo, released):
    """With no Host-move footer, the section's one line says a host takes no step by hand."""
    released.commit("fix: a fix")
    assert moving(notes(repo, "v0.77.3")) == ["A host takes no step by hand to move to this release."]


def test_a_chore_with_a_step(repo, released):
    """The footer's parser, before ^chore's skip, keeps the chore's step in the notes, in a group the body does not
    print."""
    chore = released.commit("chore(nix): a chore\n\nHost-move: Switch the host again.")
    released.commit("fix: a fix")
    out = notes(repo, "v0.77.3")
    assert moving(out) == [f"- Switch the host again. ([{chore[:7]}](https://github.com/afterthought/crew/commit/{chore}))"]
    assert "A chore" not in out and "Host moves" not in out, out

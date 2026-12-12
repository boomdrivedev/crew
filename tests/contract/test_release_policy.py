"""What crew's timber policy, .config/timber.toml, holds of crew's channels and installations: the `crew-channels`
spec (`the-persons-machines-take-beta-and-other-peoples-take-stable`). crew's GitHub release follows crew's stable and
is the one installation whose target is a GitHub release, so another person's Mac, which takes crew from GitHub's
latest release, takes only what stable held; no host key may claim a promotion, and stable stays timber's given, bound
to beta and moved by a promotion alone, so no agent on a host moves it; and crew names none of the person's machines, which take its beta through the
repository that keeps them. timber reads the policy only at a landed revision
(`the-policy-is-read-from-a-landed-revision`), so this reads the file as TOML, as the tree holds it: `findings` names
each break, and the cases run it on crew's file and on copies each case changes."""
import copy
import pathlib
import tomllib

ROOT = pathlib.Path(__file__).resolve().parents[2]


def policy():
    return tomllib.loads((ROOT / ".config/timber.toml").read_text())


def installations(table, path=("installations",)):
    """Every table under `installations`, at any depth, that names a target or a channel, with its dotted path."""
    for key, value in table.items():
        if isinstance(value, dict):
            here = (*path, key)
            if "target" in value or "channel" in value:
                yield ".".join(here), value
            yield from installations(value, here)


def findings(policy):
    """A line for each break of what `crew-channels` asks of crew's policy, each naming its table."""
    found = []
    github = policy.get("installations", {}).get("crew", {}).get("github")
    if not isinstance(github, dict):
        found.append("installations.crew.github: crew's GitHub release is no installation of crew's")
    else:
        if github.get("channel") != "stable":
            found.append(f"installations.crew.github follows {github.get('channel')!r}, and crew's GitHub release "
                         "follows stable")
        if github.get("runs") != {"ci": "github-actions"}:
            found.append(f"installations.crew.github runs {github.get('runs')!r}, not {{ci = \"github-actions\"}}")
        target = github.get("target")
        if target != {"github_release": {"credential": "crew-releases", "assets": []}}:
            found.append(f"installations.crew.github gives the target {target!r}, not a github_release with the "
                         "credential crew-releases and no assets")
    for name, table in installations(policy.get("installations", {})):
        target = table.get("target")
        if name != "installations.crew.github" and isinstance(target, dict) and "github_release" in target:
            found.append(f"{name} gives a target github_release, which only installations.crew.github gives")
    # Every agent on a host signs with the host's key, so a signer that may claim a promotion is a GitHub workflow's
    # identity or a member's passkey (`every-agent-on-a-host-runs-as-its-persons-user`).
    for name, signer in policy.get("signers", {}).items():
        if isinstance(signer, dict) and "promotion" in signer.get("kinds", []) and not (
                "workflow" in signer or "passkey" in signer):
            found.append(f"signers.{name} may claim a promotion and is no workflow's identity or member's passkey")
    channels = policy.get("channels", {})
    for name, stable in (("channels.stable", channels.get("stable")),
                         ("channels.crew.stable", channels.get("crew", {}).get("stable"))):
        if not isinstance(stable, dict):
            continue
        if "on_each_publish" in stable:
            found.append(f"{name} gives on_each_publish, and stable moves by a promotion alone")
        if stable.get("bound_to", "beta") != "beta":
            found.append(f"{name} is bound to {stable['bound_to']!r}, and stable is bound to beta")
    # The person's machines take crew's beta through the repository that keeps them, which orders them, so crew names
    # no host (`the-persons-machines-take-beta-and-other-peoples-take-stable`).
    for name, table in policy.get("installations", {}).get("crew", {}).items():
        if isinstance(table, dict) and (table.get("channel") == "beta" or "after" in table):
            found.append(f"installations.crew.{name} follows beta or comes after another, and crew names none of "
                         "the machines that take its beta")
    return found


def test_github_release_crews_policy_has_none_wrong():
    wrong = [f for f in findings(policy()) if "github_release" in f or "target" in f or "github" in f]
    assert not wrong, wrong


def test_github_release_a_second_of_beta_is_named():
    changed = copy.deepcopy(policy())
    changed["installations"]["crew"]["preview"] = {"channel": "beta", "target": {"github_release": {
        "credential": "crew-releases", "assets": []}}}
    assert any("preview" in f for f in findings(changed)), findings(changed)


def test_github_release_following_beta_is_named():
    changed = copy.deepcopy(policy())
    changed["installations"]["crew"]["github"]["channel"] = "beta"
    assert any("github" in f and "stable" in f for f in findings(changed)), findings(changed)


def test_stable_crews_policy_has_none_wrong():
    wrong = [f for f in findings(policy()) if f.startswith(("signers.", "channels."))]
    assert not wrong, wrong


def test_stable_a_host_key_that_may_promote_is_named():
    changed = copy.deepcopy(policy())
    changed.setdefault("signers", {})["host-a"] = {"ssh": "ssh-ed25519 AAAA host-a", "kinds": ["promotion"]}
    assert any("host-a" in f for f in findings(changed)), findings(changed)


def test_stable_that_moves_on_each_publish_is_named():
    changed = copy.deepcopy(policy())
    changed.setdefault("channels", {}).setdefault("crew", {}).setdefault("stable", {})["on_each_publish"] = True
    assert any("stable" in f for f in findings(changed)), findings(changed)


def test_stable_a_members_passkey_may_promote():
    changed = copy.deepcopy(policy())
    changed.setdefault("signers", {})["alice"] = {"passkey": "mbr_7Q2@acme", "kinds": ["promotion"]}
    assert not [f for f in findings(changed) if "alice" in f], findings(changed)


def test_machines_crews_policy_names_none():
    wrong = [f for f in findings(policy()) if "follows beta or comes after" in f]
    assert not wrong, wrong


def test_machines_a_hosts_installation_is_named():
    changed = copy.deepcopy(policy())
    changed["installations"]["crew"]["host-b"] = {"channel": "beta", "after": ["host-a"]}
    assert any("host-b" in f for f in findings(changed)), findings(changed)


def test_crews_policy_has_no_finding():
    assert findings(policy()) == []

"""The host's values in its teams file (host-configuration; record 0071; code.12): crew.link_host_of for the name its
review links open on and crew.deployers_of for the kits whose deployer offers deploys here, each optional, checked
before use and refused naming the file and its writer, and crew.load over a file naming them or neither."""
import json

import pytest

import crew

STANDING = {r: "standing" for r in crew.KIND_ROLES}


def data(**more):
    """A version-6 teams file of one drive on pats-mac, with more of the host's keys beside it."""
    return dict({"version": 6, "hosts": {"pats-mac": {"ssh": "pats-mac", "kind": "darwin"}},
                 "drives": [{"label": "pat", "machine": "pats-mac", "session": "pat", "folder": "/Users/pat/pat",
                             "blueprints": ["pat/blueprints"], "repos": ["pat/blueprints", "pat/site"],
                             "state": "pat/crew-state", "review": {"after_changes": 5, "after_hours": 4},
                             "runs": STANDING, "accounts": {r: "pat" for r in crew.KIND_ROLES}}]}, **more)


def loaded(tmp_path, monkeypatch, d):
    (tmp_path / "teams.json").write_text(json.dumps(d))
    monkeypatch.setattr(crew, "TEAMS", tmp_path / "teams.json")
    crew.load.cache_clear()
    try:
        return crew.load()
    finally:
        crew.load.cache_clear()


def refused(tmp_path, monkeypatch, d, key):
    """The file refused, naming the teams file, key and the file's writer."""
    with pytest.raises(crew.Refusal) as said:
        loaded(tmp_path, monkeypatch, d)
    words = str(said.value)
    assert "teams.json" in words and f"'{key}'" in words and crew.WRITER in words
    return words


class TestLinkHost:
    """host-configuration, The teams file may name this host's link host."""

    def test_none_named(self, tmp_path, monkeypatch):
        """None named: crew loads it with no link host."""
        assert crew.link_host_of({}) is None
        assert loaded(tmp_path, monkeypatch, data())["link_host"] is None

    @pytest.mark.parametrize("name", ["localhost", "pats-mac.tail1234.ts.net", "mac-studio"])
    def test_localhost_or_a_host_name_loads(self, tmp_path, monkeypatch, name):
        """A Tailscale name, and localhost."""
        assert crew.link_host_of({"link_host": name}) == name
        assert loaded(tmp_path, monkeypatch, data(link_host=name))["link_host"] == name

    @pytest.mark.parametrize("value", ["https://pats-mac.tail1234.ts.net", "localhost:19432", "pats mac", "", 19432, None,
                                       ["localhost"]])
    def test_a_url_a_number_or_anything_else_is_refused(self, tmp_path, monkeypatch, value):
        """A URL: every crew command refuses, naming the teams file, link_host and the file's writer."""
        words = refused(tmp_path, monkeypatch, data(link_host=value), "link_host")
        assert json.dumps(value) in words


class TestDeployers:
    """host-configuration, The teams file may name the kits whose deployer offers deploys here."""

    def test_none_named(self, tmp_path, monkeypatch):
        assert crew.deployers_of({}) == []
        assert loaded(tmp_path, monkeypatch, data())["deployers"] == []

    def test_one_kits_deployer(self, tmp_path, monkeypatch):
        """One kit's deployer: crew loads it with pat/site the one kit whose deploys are offered."""
        assert loaded(tmp_path, monkeypatch, data(deployers=["pat/site"]))["deployers"] == ["pat/site"]

    def test_a_kit_not_named_by_its_address_is_refused(self, tmp_path, monkeypatch):
        """A kit not named by its address: every crew command refuses, naming the file, deployers and its writer."""
        words = refused(tmp_path, monkeypatch, data(deployers=["site"]), "deployers")
        assert '"site"' in words

    @pytest.mark.parametrize("value", ["pat/site", {"pat/site": True}, None, [7]])
    def test_a_value_that_is_no_list_of_addresses_is_refused(self, tmp_path, monkeypatch, value):
        refused(tmp_path, monkeypatch, data(deployers=value), "deployers")


def test_a_file_with_neither_loads_as_before(tmp_path, monkeypatch):
    """The keys are optional: a file naming neither loads every drive and host as it did, and naming both changes
    nothing else of the fleet."""
    before = loaded(tmp_path, monkeypatch, data())
    after = loaded(tmp_path, monkeypatch, data(link_host="localhost", deployers=["pat/site"]))
    assert {k: v for k, v in after.items() if k not in ("link_host", "deployers")} == \
        {k: v for k, v in before.items() if k not in ("link_host", "deployers")}
    assert list(before["drives"]) == ["pat"]

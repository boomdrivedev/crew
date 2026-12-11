"""A cloud drive's repositories (the cloud-drives spec): crew reads the repositories the cloud registers to a drive that
names a `cloud_id` at each load from flume's `host.toml` files (crew.host_tomls, the one reader), decides them from the
files that name the drive (crew.registered, on plain tuples), loads the drive with them as its `repos` (crew.fleet_of,
handed a `tomls` that answers plain tuples) and keeps each in the runner's folders (crew.kept_at)."""

import json
import pathlib

import pytest

import crew


def write(folder, account, text):
    """An account's host.toml under flume's accounts folder, with text as its contents."""
    path = folder / "flume" / "accounts" / account / "host.toml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


# ---------------------------------------------------------------------------------------------- the reader


def test_flume_accounts_follows_xdg_config_home(tmp_path, monkeypatch):
    """flume's accounts folder is under $XDG_CONFIG_HOME where it names an absolute folder, else under ~/.config."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    assert crew.flume_accounts() == tmp_path / "config" / "flume" / "accounts"
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    for unset in ("", "config"):
        monkeypatch.setenv("XDG_CONFIG_HOME", unset)
        assert crew.flume_accounts() == tmp_path / "home" / ".config" / "flume" / "accounts"


def test_host_tomls_answers_each_files_data_or_why(tmp_path, monkeypatch):
    """Each account's host.toml, in path order: the data of one that reads, and why of one that does not, as TOML or as
    UTF-8; a file outside an account's folder is no account's."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    one = write(tmp_path, "acct-1", '[[drives]]\nid = "drv-a"\nname = "Elm"\n\n'
                                    '[registered_repositories]\ndrv-a = ["alice/notes"]\n')
    two = write(tmp_path, "acct-2", "not = [toml\n")
    three = write(tmp_path, "acct-3", "")
    three.write_bytes(b"name = \"\xff\"\n")
    (tmp_path / "flume" / "accounts" / "host.toml").write_text('not = "an account\'s"\n')
    files = crew.host_tomls()
    assert [f[0] for f in files] == [str(one), str(two), str(three)]
    assert files[0][1:] == ({"drives": [{"id": "drv-a", "name": "Elm"}],
                             "registered_repositories": {"drv-a": ["alice/notes"]}}, None)
    for path, data, why in files[1:]:
        assert data is None and why, f"{path} reads"


def test_host_tomls_with_no_accounts_folder(tmp_path, monkeypatch):
    """A host with no accounts folder has no host.toml."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    assert crew.host_tomls() == []


# ---------------------------------------------------------------------------------------------- the decision

FOLDER = "/Users/alice/.config/flume/accounts"
ONE, TWO = f"{FOLDER}/acct-1/host.toml", f"{FOLDER}/acct-2/host.toml"


def attached(*ids, **registered):
    """A host.toml's data naming each drive id of ids, with each key given registered as its `registered_repositories`;
    none where registered gives none."""
    data = {"drives": [{"id": i, "name": i.upper()} for i in ids]}
    if registered:
        data["registered_repositories"] = {k.replace("_", "-"): v for k, v in registered.items()}
    return data


def test_one_account_registers_the_drives_repositories():
    """cloud-drives, One account registers the drive's repositories: alice/app and alice/notes, in order of address."""
    files = [(ONE, attached("drv-a", drv_a=["alice/notes", "alice/app"]), None)]
    assert crew.registered("drv-a", files, FOLDER) == (["alice/app", "alice/notes"], None)


def test_a_repository_picked_later_on_the_page():
    """cloud-drives, A repository picked later on the page: each call reads the files it is handed, so the next gives
    alice/notes and alice/site."""
    assert crew.registered("drv-a", [(ONE, attached("drv-a", drv_a=["alice/notes"]), None)], FOLDER) == (["alice/notes"], None)
    later = [(ONE, attached("drv-a", drv_a=["alice/notes", "alice/site"]), None)]
    assert crew.registered("drv-a", later, FOLDER) == (["alice/notes", "alice/site"], None)


def test_two_accounts_name_the_drive():
    """cloud-drives, Two accounts name the drive: the union, each once."""
    files = [(ONE, attached("drv-a", drv_a=["alice/notes"]), None),
             (TWO, attached("drv-a", drv_a=["alice/notes", "alice/app"]), None)]
    assert crew.registered("drv-a", files, FOLDER) == (["alice/app", "alice/notes"], None)


def test_a_key_of_a_drive_the_file_does_not_name():
    """cloud-drives, A key of a drive the file does not name: drv-x's list is read nowhere, here or for drv-x."""
    files = [(ONE, attached("drv-a", drv_a=["alice/notes"], drv_x=["alice/other"]), None)]
    assert crew.registered("drv-a", files, FOLDER) == (["alice/notes"], None)
    repos, why = crew.registered("drv-x", files, FOLDER)
    assert repos is None and "drv-x" in why and FOLDER in why


def test_an_entry_that_is_no_address():
    """cloud-drives, An entry that is no address: notes is passed over."""
    files = [(ONE, attached("drv-a", drv_a=["alice/notes", "notes"]), None)]
    assert crew.registered("drv-a", files, FOLDER) == (["alice/notes"], None)


def test_a_mac_not_attached_to_the_drives_account():
    """cloud-drives, A Mac not attached to the drive's account: no file names drv-a, and why names the id and the
    folder; so too with no file at all."""
    for files in ([(ONE, attached("drv-b", drv_b=["alice/notes"]), None)], []):
        repos, why = crew.registered("drv-a", files, FOLDER)
        assert repos is None and "drv-a" in why and FOLDER in why and "not attached" in why


def test_repositories_the_cloud_has_not_sent():
    """cloud-drives, Repositories the cloud has not sent: acct-1 names drv-a and gives it no key."""
    for data in (attached("drv-a"), attached("drv-a", drv_b=["alice/notes"])):
        repos, why = crew.registered("drv-a", [(ONE, data, None)], FOLDER)
        assert repos is None and "drv-a" in why and ONE in why and "not yet sent" in why


def test_a_host_toml_that_does_not_read():
    """cloud-drives, A host.toml that does not read: acct-2's, named with why, though acct-1 gives drv-a its list."""
    files = [(ONE, attached("drv-a", drv_a=["alice/notes"]), None), (TWO, None, "Expected ']' (at line 1, column 13)")]
    repos, why = crew.registered("drv-a", files, FOLDER)
    assert repos is None and TWO in why and "Expected ']'" in why


def test_a_host_toml_whose_drives_or_table_is_not_of_the_form():
    """A file whose drives is no list of drives with an id, or whose table is no table, does not read as flume's."""
    for data in ({"drives": "drv-a"}, {"drives": [{"name": "Elm"}]},
                 {"drives": [{"id": "drv-a"}], "registered_repositories": ["alice/notes"]}):
        repos, why = crew.registered("drv-a", [(ONE, data, None)], FOLDER)
        assert repos is None and ONE in why


def test_a_value_that_is_not_a_list():
    """cloud-drives, A value that is not a list: the string alice/notes, or a list holding no string, named with the
    file and the id."""
    for value in ("alice/notes", ["alice/notes", 3]):
        repos, why = crew.registered("drv-a", [(ONE, attached("drv-a", drv_a=value), None)], FOLDER)
        assert repos is None and ONE in why and "drv-a" in why


# ---------------------------------------------------------------------------------------------- the load

CLOUD = json.loads((pathlib.Path(__file__).resolve().parents[2] / "nix/tests/files/developer-cloud.json").read_text())
CLONES, VIEWS = "/Users/alice/.local/share/boomdrive/repositories", "/Users/alice/Boomdrive/elm"


def cloud(change=lambda elm: elm):
    """The attached Mac's teams file (nix/tests/files/developer-cloud.json), elm changed by change."""
    data = json.loads(json.dumps(CLOUD))
    data["drives"] = [change(data["drives"][0])]
    return data


def tomls(*files):
    """A tomls for fleet_of that answers files, counting its calls in its `calls`."""
    def read():
        read.calls += 1
        return list(files)
    read.calls = 0
    return read


NOTES = tomls((ONE, attached("drv-a", drv_a=["alice/notes", "alice/app"]), None))


def refused(data, files, *words, here="host-a"):
    """fleet_of's refusal of data on here with files, which names each of words."""
    with pytest.raises(crew.Refusal) as e:
        crew.fleet_of(data, here, files)
    for w in words:
        assert w in str(e.value), f"the refusal names no {w}: {e.value}"
    return str(e.value)


def test_a_cloud_drive_loads_with_its_registered_repositories():
    """cloud-drives, One account registers the drive's repositories: elm loads with alice/app and alice/notes as its
    repos, its cloud_id, clones and views kept, the files read once."""
    files = tomls((ONE, attached("drv-a", drv_a=["alice/notes", "alice/app"]), None))
    elm = crew.fleet_of(cloud(), "host-a", files)["drives"]["elm"]
    assert elm["repos"] == ["alice/app", "alice/notes"]
    assert (elm["cloud_id"], elm["clones"], elm["views"]) == ("drv-a", CLONES, VIEWS)
    assert files.calls == 1


def test_a_repository_picked_later_reaches_the_next_load():
    """cloud-drives, A repository picked later on the page: the next load gives alice/notes and alice/site, from the
    same teams file."""
    data = cloud()
    first = crew.fleet_of(data, "host-a", tomls((ONE, attached("drv-a", drv_a=["alice/notes"]), None)))
    later = crew.fleet_of(data, "host-a", tomls((ONE, attached("drv-a", drv_a=["alice/notes", "alice/site"]), None)))
    assert (first["drives"]["elm"]["repos"], later["drives"]["elm"]["repos"]) == (["alice/notes"], ["alice/notes", "alice/site"])
    assert data == cloud()


def test_a_drive_that_gives_both():
    """cloud-drives, A drive that gives both: refused naming elm, repos and cloud_id."""
    refused(cloud(lambda d: dict(d, repos=["alice/notes"])), NOTES, "drive elm", "'repos'", "'cloud_id'")


def test_no_folder_of_the_runners():
    """cloud-drives, No folder of the runner's: no clones, or views given as Code/elm, refused naming elm and the key."""
    refused(cloud(lambda d: {k: v for k, v in d.items() if k != "clones"}), NOTES, "drive elm", "'clones'")
    refused(cloud(lambda d: dict(d, views="Code/elm")), NOTES, "drive elm", "'views'", "Code/elm")


def test_a_cloud_drive_of_another_host():
    """cloud-drives, A cloud drive of another host: crew on host-b refuses elm, whose machine is host-a, saying it reads
    a cloud drive's repositories only on its own machine, and reads no host.toml."""
    data = cloud()
    data["hosts"]["host-b"] = {"ssh": "host-b", "kind": "nixos"}
    files = tomls()
    refused(data, files, "drive elm", "host-a", "only on its own machine", here="host-b")
    assert files.calls == 0


def test_a_drive_that_gives_neither():
    """cloud-drives, A drive that gives neither: refused naming elm and both keys."""
    refused(cloud(lambda d: {k: v for k, v in d.items() if k != "cloud_id"}), NOTES, "drive elm", "'repos'", "'cloud_id'")


def test_a_mac_not_attached_refuses_the_load(tmp_path, monkeypatch):
    """cloud-drives, A Mac not attached to the drive's account: refused naming elm, drv-a and the folder read."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    refused(cloud(), tomls((ONE, attached("drv-b", drv_b=["alice/notes"]), None)), "drive elm", "drv-a",
            str(tmp_path / "flume" / "accounts"))


def test_repositories_the_cloud_has_not_sent_refuse_the_load():
    """cloud-drives, Repositories the cloud has not sent: refused naming elm, drv-a and acct-1/host.toml."""
    refused(cloud(), tomls((ONE, attached("drv-a"), None)), "drive elm", "drv-a", "acct-1/host.toml", "not yet sent")


def test_a_host_toml_that_does_not_read_refuses_the_load():
    """cloud-drives, A host.toml that does not read: refused naming acct-2/host.toml and why."""
    refused(cloud(), tomls((ONE, attached("drv-a", drv_a=["alice/notes"]), None), (TWO, None, "Expected ']'")),
            "acct-2/host.toml", "Expected ']'")


def test_a_value_that_is_not_a_list_refuses_the_load():
    """cloud-drives, A value that is not a list: refused naming acct-1/host.toml and drv-a."""
    refused(cloud(), tomls((ONE, attached("drv-a", drv_a="alice/notes"), None)), "acct-1/host.toml", "drv-a")


def test_a_drive_with_no_cloud_id_reads_no_host_toml():
    """cloud-drives, A drive with no cloud id reads no host.toml: the developer's file loads as before, its tomls never
    called, though a file there does not read."""
    data = json.loads((pathlib.Path(__file__).resolve().parents[2] / "nix/tests/files/developer.json").read_text())
    files = tomls((TWO, None, "Expected ']'"))
    assert list(crew.fleet_of(data, "host-a", files)["drives"]) == ["elm"]
    assert files.calls == 0


def test_two_cloud_drives_read_the_files_once():
    """fleet_of reads the host.toml files at most once, however many cloud drives the file names."""
    data = cloud()
    oak = dict(data["drives"][0], label="oak", session="oak", cloud_id="drv-b", blueprints=["alice/site"])
    data["drives"].append(oak)
    files = tomls((ONE, attached("drv-a", "drv-b", drv_a=["alice/notes"], drv_b=["alice/site"]), None))
    fleet = crew.fleet_of(data, "host-a", files)
    assert (fleet["drives"]["elm"]["repos"], fleet["drives"]["oak"]["repos"]) == (["alice/notes"], ["alice/site"])
    assert files.calls == 1


def test_the_blueprints_repository_removed_on_the_page():
    """cloud-drives, The blueprints repository removed on the page: refused naming alice/notes, elm and drv-a."""
    refused(cloud(), tomls((ONE, attached("drv-a", drv_a=["alice/app"]), None)), "alice/notes", "drive elm", "drv-a")


# ---------------------------------------------------------------------------------------------- where each is kept


def test_the_main_levels_checkout():
    """cloud-drives, The main level's checkout: elm's checkout is the runner's view of alice/notes, and its folder the
    runner's clone."""
    fleet = crew.fleet_of(cloud(), "host-a", NOTES)
    assert fleet["drives"]["elm"]["checkout"] == f"{VIEWS}/alice/notes"
    assert crew.kit_kept(fleet, "host-a", "alice/notes") == {"name": "notes", "repo": "alice/notes",
                                                             "dir": f"{CLONES}/alice/notes", "main": f"{VIEWS}/alice/notes"}


def test_a_kit_of_the_cloud_drive():
    """cloud-drives, A kit of the cloud drive: app, by its name or its address, is checked in the runner's view of
    alice/app and kept in its clone."""
    fleet = crew.fleet_of(cloud(), "host-a", NOTES)
    app = {"name": "app", "repo": "alice/app", "dir": f"{CLONES}/alice/app", "main": f"{VIEWS}/alice/app"}
    assert crew.kit_kept(fleet, "host-a", "app") == app
    assert crew.kit_kept(fleet, "host-a", "alice/app") == app
    assert crew.kits_kept(fleet, "host-a", ["app", "alice/notes"]) == [app, crew.kit_kept(fleet, "host-a", "notes")]


def test_an_entry_of_repositories_wins():
    """cloud-drives, A cloud drive's repository is kept in the runner's folders where the teams file's repositories does
    not name it: an entry for alice/notes wins, its dir and checkout the drive's checkout too."""
    data = cloud()
    data["repositories"] = {"alice/notes": {"dir": "/r/alice/notes", "checkout": "/v/alice/notes"}}
    fleet = crew.fleet_of(data, "host-a", NOTES)
    assert crew.kit_kept(fleet, "host-a", "notes") == {"name": "notes", "repo": "alice/notes", "dir": "/r/alice/notes",
                                                       "main": "/v/alice/notes"}
    assert fleet["drives"]["elm"]["checkout"] == "/v/alice/notes"
    assert crew.kit_kept(fleet, "host-a", "app")["main"] == f"{VIEWS}/alice/app"

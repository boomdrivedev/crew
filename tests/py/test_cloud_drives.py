"""A cloud drive's repositories (the cloud-drives spec): crew reads the repositories the cloud registers to a drive that
names a `cloud_id` at each load from flume's `host.toml` files (crew.host_tomls, the one reader), decides them from the
files that name the drive (crew.registered, on plain tuples), loads the drive with them as its `repos` (crew.fleet_of,
handed a `tomls` that answers plain tuples) and keeps each in the runner's folders (crew.kept_at)."""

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

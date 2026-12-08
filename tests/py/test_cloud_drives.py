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

"""crew reads the teams file its flake's modules write (the crew-flake spec; record 0058, flake.3): the module's file
for a made-up fleet's drives, pinned byte for byte as nix/tests/files/fleet.json, and with its kept repositories as
nix/tests/files/runner.json (record 0061), its link host and deployers among it (record 0071), and the host module's
file for a made-up developer's Mac, pinned as nix/tests/files/developer.json, and for their attached Mac, as
nix/tests/files/developer-cloud.json, and for their Mac of two drives, as nix/tests/files/developer-drives.json, each
drive's folder the Boomdrive folder, /Users/alice/Boomdrive, which the project nix's test holds the modules to, each
loaded by crew.load as its teams file with no hosts file, since the file gives every fact crew reads of the hosts (record
0064), an attached drive's beside the host.toml that registers its cloud drive's repositories."""
import pathlib
import shutil

import crew

FILES = pathlib.Path(__file__).resolve().parents[2] / "nix/tests/files"
PINNED = FILES / "fleet.json"
MAC, BOX = "host-a", "host-b"
ALDER, BIRCH = "/Users/alice/Code/alder", "/Users/alice/Code/birch"
DOGWOOD = "/Users/alice/Code/clients/dogwood"


def loaded(tmp_path, monkeypatch, pinned):
    """crew.load over the pinned file as its teams file, and no other file."""
    shutil.copyfile(pinned, tmp_path / "teams.json")
    monkeypatch.setattr(crew, "TEAMS", tmp_path / "teams.json")
    crew.load.cache_clear()
    try:
        return crew.load()
    finally:
        crew.load.cache_clear()


def test_crew_reads_the_file_the_module_writes(tmp_path, monkeypatch):
    """crew-flake, crew reads the file the module writes: four drives, dogwood's planner and reviewer in dogwood-1 on
    account alice-review and its other roles on alice-work, every role of every drive standing by its `runs`, each
    drive's batch setting `after_changes` 5 and `after_hours` 4, and the four consoles on host-a."""
    fleet = loaded(tmp_path, monkeypatch, PINNED)
    assert fleet["repositories"] == {}
    assert fleet["hosts"] == {MAC: {"ssh": MAC, "kind": "darwin"}, BOX: {"ssh": BOX, "kind": "nixos"}}
    parts = fleet["drives"]
    assert list(parts) == ["alder", "birch", "cedar", "dogwood"]
    dogwood = parts["dogwood"]
    assert dogwood["sessions"] == {"design": "dogwood-2", "planner": "dogwood-1", "ops": "dogwood-2", "operator": "dogwood-2",
                                   "reviewer": "dogwood-1"}
    assert dogwood["accounts"] == {"design": "alice-work", "planner": "alice-review", "reviewer": "alice-review",
                                   "ops": "alice-work", "operator": "alice-work"}
    assert (dogwood["folder"], dogwood["checkout"]) == ("/home/alice/work", "/home/alice/work/blueprints/main")
    for label, p in parts.items():
        assert all(p["runs"][role] == "standing" for role in crew.KIND_ROLES), f"{label}'s roles do not all stand: {p['runs']}"
        assert p["review"] == {"after_changes": 5, "after_hours": 4}, f"{label}'s batch setting is {p['review']}"
    assert parts["cedar"]["checkout"] == f"{ALDER}/blueprints/main"
    assert len(parts["birch"]["repos"]) == 4
    assert fleet["consoles"] == {"alder": ALDER, "birch": BIRCH, "cedar": ALDER, "dogwood": DOGWOOD}
    monkeypatch.setattr(crew, "this_host", lambda: MAC)
    assert [crew.operator_session(fleet, l, MAC) for l in parts] == [ALDER, BIRCH, ALDER, DOGWOOD]
    assert crew.kit_kept(fleet, BOX, "tool")["main"] == "/home/alice/work/tool/main"


def test_crew_reads_the_kept_repositories_the_module_writes(tmp_path, monkeypatch):
    """crew-flake, crew reads the kept repositories the module writes: on host-a, birch/tool's and alder/site's folder
    and checkout are the file's, whether or not a drive lists them; host-b's are dogwood's folder's still."""
    monkeypatch.setattr(crew, "this_host", lambda: MAC)
    fleet = loaded(tmp_path, monkeypatch, FILES / "runner.json")
    assert list(fleet["drives"]) == ["alder", "birch", "cedar", "dogwood"]
    r, v = "/Users/alice/.local/share/runner/repositories", "/Users/alice/Code/views"
    assert crew.kit_kept(fleet, MAC, "tool") == {"name": "tool", "repo": "birch/tool", "dir": f"{r}/birch/tool",
                                                 "main": f"{v}/birch/tool"}
    assert crew.kit_kept(fleet, MAC, "alder/site") == {
        "name": "site", "repo": "alder/site", "dir": f"{r}/alder/site", "main": f"{v}/alder/site"}
    assert crew.kit_kept(fleet, BOX, "tool")["main"] == "/home/alice/work/tool/main"
    assert fleet["drives"]["cedar"]["checkout"] == f"{ALDER}/blueprints/main"


def test_crew_reads_the_link_host_and_deployers_the_module_writes(tmp_path, monkeypatch):
    """crew-flake, The module names the host's link host and The module names the kits whose deployer offers deploys
    on the host: runner.json gives host-a's Tailscale name and alder/site, which crew loads; fleet.json, which gives
    neither, loads with no link host and no deployers (record 0071)."""
    monkeypatch.setattr(crew, "this_host", lambda: MAC)
    fleet = loaded(tmp_path, monkeypatch, FILES / "runner.json")
    assert (fleet["link_host"], fleet["deployers"]) == ("host-a.tail1234.ts.net", ["alder/site"])
    fleet = loaded(tmp_path, monkeypatch, PINNED)
    assert (fleet["link_host"], fleet["deployers"]) == (None, [])


def test_crew_reads_the_file_the_host_module_writes(tmp_path, monkeypatch):
    """crew-flake, crew reads the file the host module writes: on host-a, the one drive elm, its blueprints repository
    alice/notes, every role standing in session elm on account alice-work, its console on host-a, and the folder and
    checkout of alice/notes and alice/app that the file names."""
    monkeypatch.setattr(crew, "this_host", lambda: MAC)
    fleet = loaded(tmp_path, monkeypatch, FILES / "developer.json")
    assert list(fleet["drives"]) == ["elm"]
    elm = fleet["drives"]["elm"]
    assert elm["blueprints"][0] == "alice/notes"
    assert all(elm["runs"][role] == "standing" for role in crew.KIND_ROLES), f"elm's roles do not all stand: {elm['runs']}"
    assert set(elm["sessions"].values()) == {"elm"}, f"elm's roles run in {elm['sessions']}"
    assert elm["accounts"] == {role: "alice-work" for role in crew.KIND_ROLES}
    assert elm["unit_kind"] == "change"
    assert fleet["hosts"] == {MAC: {"ssh": MAC, "kind": "darwin"}}
    folder = "/Users/alice/Boomdrive"
    assert fleet["consoles"] == {"elm": folder}
    assert crew.operator_session(fleet, "elm", MAC) == folder
    r = "/Users/alice/.local/share/boomdrive/repositories"
    for name in ("notes", "app"):
        assert crew.kit_kept(fleet, MAC, name) == {"name": name, "repo": f"alice/{name}", "dir": f"{r}/alice/{name}",
                                                   "main": f"{folder}/alice/{name}"}
    assert elm["checkout"] == f"{folder}/alice/notes"


def test_crew_reads_the_file_the_attached_macs_module_writes(tmp_path, monkeypatch):
    """crew-flake, crew reads the file the attached Mac's module writes: on host-a, with acct-1/host.toml naming drv-a
    and registering alice/notes and alice/app to it, the drive elm loads with alice/app and alice/notes, its checkout
    /Users/alice/Boomdrive/alice/notes, the runner's view of alice/notes in the Boomdrive folder."""
    monkeypatch.setattr(crew, "this_host", lambda: MAC)
    accounts = tmp_path / "flume" / "accounts"
    (accounts / "acct-1").mkdir(parents=True)
    (accounts / "acct-1" / "host.toml").write_text(
        '[[drives]]\nid = "drv-a"\nname = "Elm"\n\n[registered_repositories]\ndrv-a = ["alice/app", "alice/notes"]\n')
    monkeypatch.setattr(crew, "flume_accounts", lambda: accounts)
    fleet = loaded(tmp_path, monkeypatch, FILES / "developer-cloud.json")
    assert list(fleet["drives"]) == ["elm"]
    elm = fleet["drives"]["elm"]
    assert elm["unit_kind"] == "change"
    assert elm["repos"] == ["alice/app", "alice/notes"]
    assert elm["checkout"] == "/Users/alice/Boomdrive/alice/notes"
    r = "/Users/alice/.local/share/boomdrive/repositories"
    assert crew.kit_kept(fleet, MAC, "app") == {"name": "app", "repo": "alice/app", "dir": f"{r}/alice/app",
                                                "main": "/Users/alice/Boomdrive/alice/app"}


def test_crew_reads_the_file_of_a_mac_of_two_drives(tmp_path, monkeypatch):
    """crew-flake, crew reads the file of a Mac of two drives: on host-a, with acct-1/host.toml naming drv-b and
    registering acme/blueprints and acme/api to it, the drive elm loads with alice/notes and alice/app, and the drive
    oak with acme/api and acme/blueprints, its checkout /Users/alice/Boomdrive/acme/blueprints, each in its own session,
    and the console of each opens on host-a."""
    monkeypatch.setattr(crew, "this_host", lambda: MAC)
    accounts = tmp_path / "flume" / "accounts"
    (accounts / "acct-1").mkdir(parents=True)
    (accounts / "acct-1" / "host.toml").write_text(
        '[[drives]]\nid = "drv-b"\nname = "Oak"\n\n[registered_repositories]\n'
        'drv-b = ["acme/blueprints", "acme/api"]\n')
    monkeypatch.setattr(crew, "flume_accounts", lambda: accounts)
    fleet = loaded(tmp_path, monkeypatch, FILES / "developer-drives.json")
    assert list(fleet["drives"]) == ["elm", "oak"]
    elm, oak = fleet["drives"]["elm"], fleet["drives"]["oak"]
    assert elm["unit_kind"] == oak["unit_kind"] == "change"
    assert elm["repos"] == ["alice/notes", "alice/app"]
    assert oak["repos"] == ["acme/api", "acme/blueprints"]
    folder = "/Users/alice/Boomdrive"
    assert oak["checkout"] == f"{folder}/acme/blueprints"
    assert set(elm["sessions"].values()) == {"elm"}, f"elm's roles run in {elm['sessions']}"
    assert set(oak["sessions"].values()) == {"oak"}, f"oak's roles run in {oak['sessions']}"
    assert fleet["hosts"] == {MAC: {"ssh": MAC, "kind": "darwin"}}
    assert fleet["consoles"] == {"elm": folder, "oak": folder}
    assert [crew.operator_session(fleet, label, MAC) for label in ("elm", "oak")] == [folder, folder]

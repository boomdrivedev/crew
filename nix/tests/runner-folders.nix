# The host-runner spec's cases on the runner's folders and crew's kept
# repositories (Boom: a-host-that-runs-crew-takes-the-boomdrive-crew-flake),
# carried from Boomdrive v0.49.2's nix/tests/data-dir.nix, clone-dirs.nix
# and kept.nix with their tables, nix/tests/files/runner/data-dirs.json,
# clone-dirs.json and view-dirs.json, by the made-up fleet's names: the
# rules of nix/modules/runner/data-dir.nix, clone-dir.nix and view-dir.nix
# held to each row the runner's own tests held its rules to; the clone
# folders and crew's kept repositories in a system of boomdrive-crew; a
# root the runner refuses failing evaluation; and a host's own kept
# repository written beside the module's failing it too.
t:
let
  inherit (t) lib;
  dataDirOf = import ../modules/runner/data-dir.nix { inherit lib; };
  cloneDirOf = import ../modules/runner/clone-dir.nix;
  viewDirOf = import ../modules/runner/view-dir.nix { inherit lib; };
  table = name: builtins.fromJSON (builtins.readFile ./files/runner/${name}.json);
  settings = import ./settings.nix;

  # crew's module on with birch set up, and the account `own` keeping
  # birch/tool in its drive birch on this host, with `extra` beside it.
  keeping = extra: [
    {
      services.crew = {
        enable = true;
        settings = {
          inherit (settings.fleet) hosts;
          drives.birch = settings.own.birch;
        };
      };
      services.boomdrive.accounts.own = {
        control_plane = "crew";
        state_repository = "alder/crew-state";
        drives.birch.repositories.birch = [ "tool" ];
      };
    }
    extra
  ];
  darwin = t.runnerDarwin (keeping { });

  # A view the rule gives for a row, or the failure where it throws.
  viewOf =
    row:
    builtins.tryEval (
      builtins.deepSeq
        (viewDirOf {
          inherit (row) home address;
          root = row.repository_root;
        })
        (viewDirOf {
          inherit (row) home address;
          root = row.repository_root;
        })
    );
  named =
    row: "the home ${row.home}, the root ${builtins.toJSON row.repository_root} and ${row.address}";
in
{
  "The runner's own rule" =
    lib.concatMap (
      row:
      let
        gave = dataDirOf {
          home = row.HOME;
          dataHome = row.XDG_DATA_HOME;
        };
      in
      t.expect (gave == row.folder)
        "the home ${row.HOME} and XDG_DATA_HOME ${builtins.toJSON row.XDG_DATA_HOME} give ${gave}, not ${row.folder}"
    ) (table "data-dirs")
    ++ lib.concatMap (
      row:
      let
        gave = cloneDirOf { inherit (row) dataDir address; };
      in
      t.expect (
        gave == row.folder
      ) "the data folder ${row.dataDir} and ${row.address} give ${gave}, not ${row.folder}"
    ) (table "clone-dirs")
    ++
      t.expect (darwin.config.services.boomdrive.dataDir == "/Users/alice/.local/share/boomdrive")
        "the nix-darwin system's services.boomdrive.dataDir is ${darwin.config.services.boomdrive.dataDir}, not /Users/alice/.local/share/boomdrive"
    ++ t.expect (
      (t.runnerNixos (keeping { })).config.services.boomdrive.dataDir
      == "/home/alice/.local/share/boomdrive"
    ) "the NixOS system's services.boomdrive.dataDir is not /home/alice/.local/share/boomdrive";

  "The clone folders" =
    t.expect (
      darwin.config.services.boomdrive.cloneDirs == {
        "birch/tool" = "/Users/alice/.local/share/boomdrive/repositories/birch/tool";
      }
    ) "services.boomdrive.cloneDirs is ${builtins.toJSON darwin.config.services.boomdrive.cloneDirs}"
    ++ t.expect (
      (t.runnerDarwin (keeping {
        services.boomdrive.enable = lib.mkForce false;
      })).config.services.boomdrive.cloneDirs
        ? "birch/tool"
    ) "services.boomdrive.cloneDirs holds no birch/tool with the set's switch off";

  "crew's kept repositories" =
    let
      kept = darwin.config.services.crew.settings.repositories;
    in
    t.expect (t.failures darwin == [ ]) "the system fails: ${toString (t.failures darwin)}"
    ++ t.expect (
      kept == {
        "birch/tool" = {
          dir = "/Users/alice/.local/share/boomdrive/repositories/birch/tool";
          checkout = "/Users/alice/Code/birch/tool";
        };
      }
    ) "crew's kept repositories are ${builtins.toJSON kept}";

  "The runner's own view rule" = lib.concatMap (
    row:
    let
      read = viewOf row;
      gave = if read.success then read.value else null;
    in
    t.expect (gave == row.folder) "${named row} give ${builtins.toJSON gave}, not ${row.folder}"
  ) (lib.filter (row: row.folder != null) (table "view-dirs"));

  "A root the runner refuses" =
    lib.concatMap (
      row: t.expect (!(viewOf row).success) "${named row} give a view, where the runner refuses the root"
    ) (lib.filter (row: row.folder == null) (table "view-dirs"))
    ++ t.expect (
      !(builtins.tryEval (
        builtins.deepSeq
          (t.runnerDarwin (keeping {
            services.boomdrive.settings.repository_root = "Code";
          })).config.services.crew.settings.repositories
          true
      )).success
    ) "a system whose repository root is Code evaluates crew's kept repositories";

  "A host's own kept repository" =
    let
      own = t.runnerDarwin (keeping {
        services.crew.settings.repositories."birch/tool" = {
          dir = "/srv/birch/tool";
          checkout = "/srv/views/birch/tool";
        };
      });
    in
    t.expect (
      !(builtins.tryEval (builtins.deepSeq own.config.services.crew.settings.repositories true)).success
    ) "a host's own kept birch/tool beside the module's evaluates";
}

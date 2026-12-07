# The host-runner spec's case on the launcher's entries (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake), carried from
# Boomdrive v0.49.2's nix/tests/apps.nix: in a system of boomdrive-crew
# with the set's switch on and two drives of this host, the launcher is
# Boomdrive's, overridden with an entry for each, in the order of the
# drives' names, each opening its stream's session.
t:
let
  inherit (t) lib;
  evaluated = t.runnerDarwin [
    {
      services.boomdrive.accounts.own.drives = {
        birch.repositories.birch = [ "tool" ];
        alder.repositories.alder = [ "site" ];
      };
    }
  ];
  expected = t.inputs.boomdrive.packages.aarch64-darwin.boomdrive-launcher.override {
    drives = [
      {
        drive = "alder";
        session = "alder";
      }
      {
        drive = "birch";
        session = "birch";
      }
    ];
  };
  given = evaluated.config.services.boomdrive.launcher.package;
in
{
  "Two drives" =
    t.expect (t.failures evaluated == [ ]) "the system fails: ${toString (t.failures evaluated)}"
    ++
      t.expect (given.drvPath == expected.drvPath)
        "services.boomdrive.launcher.package is not Boomdrive's launcher with the entries alder and birch, in that order"
    ++ t.expect (
      given.drvPath != t.inputs.boomdrive.packages.aarch64-darwin.boomdrive-launcher.drvPath
    ) "services.boomdrive.launcher.package is Boomdrive's own, with no drive's entry";
}

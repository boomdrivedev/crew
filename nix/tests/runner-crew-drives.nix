# The host-runner spec's cases on crew's drives' machine and state from
# the runner's accounts (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake), carried from
# Boomdrive v0.49.2's nix/tests/crew-drives.nix by the made-up fleet's
# names: in a system of boomdrive-crew with crew's module on and the drive
# birch set up by crew's own keys, an account naming its state repository
# gives birch its machine and state, with the set's switch on or off; an
# account naming none gives it nothing; and a machine written in crew's
# settings beside the accounts' fails evaluation by crew's own check.
t:
let
  inherit (t) lib;
  settings = import ./settings.nix;

  # crew's module on, birch set up by crew's own keys, `extra` beside them.
  crewWith = extra: {
    services.crew = {
      enable = true;
      settings = {
        inherit (settings.fleet) hosts;
        drives.birch = settings.own.birch // extra;
      };
    };
  };

  # The account `own`, naming `state`, holding the drive birch keeping
  # birch/tool.
  accountWith = state: {
    services.boomdrive.accounts.own = {
      control_plane = "crew";
      state_repository = state;
      drives.birch.repositories.birch = [ "tool" ];
    };
  };

  birchOf = evaluated: evaluated.config.services.crew.settings.drives.birch;
  given = evaluated: {
    inherit (birchOf evaluated) machine state;
  };
in
{
  "Each drive's machine and state" =
    let
      evaluated = t.runnerDarwin [
        (crewWith { })
        (accountWith "alder/crew-state")
      ];
    in
    t.expect (t.failures evaluated == [ ]) "the system fails: ${toString (t.failures evaluated)}"
    ++
      t.expect
        (
          given evaluated == {
            machine = "host-a";
            state = "alder/crew-state";
          }
        )
        "crew's drive birch is given ${builtins.toJSON (given evaluated)}, not host-a and alder/crew-state";

  "Given without the runner" =
    let
      evaluated = t.runnerDarwin [
        (crewWith { })
        (accountWith "alder/crew-state")
        { services.boomdrive.enable = lib.mkForce false; }
      ];
    in
    t.expect
      (
        given evaluated == {
          machine = "host-a";
          state = "alder/crew-state";
        }
      )
      "with the set's switch off, crew's drive birch is given ${builtins.toJSON (given evaluated)}, not host-a and alder/crew-state";

  "An account naming no state repository" =
    let
      evaluated = t.runnerDarwin [
        (crewWith {
          machine = "host-b";
          state = "alder/other-state";
        })
        (accountWith null)
        { services.boomdrive.enable = lib.mkForce false; }
      ];
    in
    t.expect
      (
        given evaluated == {
          machine = "host-b";
          state = "alder/other-state";
        }
      )
      "crew's drive birch is ${builtins.toJSON (given evaluated)}, not the machine and state crew's own settings write";

  "A machine written twice" =
    let
      evaluated = t.runnerDarwin [
        (crewWith { machine = "host-b"; })
        (accountWith "alder/crew-state")
      ];
      machine = builtins.tryEval (builtins.deepSeq (birchOf evaluated).machine true);
    in
    t.expect (
      !machine.success
    ) "crew's drive birch's machine, written in crew's settings and given by the accounts, evaluates";
}

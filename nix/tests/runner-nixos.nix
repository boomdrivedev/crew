# The host-runner spec's cases on NixOS (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa), by
# the made-up fleet's names: in a system of boomdrive-crew with the set's
# switch on, alice the set's user as host-b, no user unit `boomdrive` is
# declared and no runner is in the profile; crew's user activation script
# removes crew's old link of the runner's file first and stops a runner
# unit still running last, as alice alone, after Boomdrive's own script;
# and crew's user is the set's user unless the host gives its own.
t:
let
  inherit (t) lib;
  plain = builtins.unsafeDiscardStringContext;

  base = t.runnerNixos [ ];
  runner = plain "${t.inputs.boomdrive.packages.x86_64-linux.boomdrive}";
  # The user activation's one script, and crew's snippet in it, after
  # Boomdrive's.
  whole = plain base.config.system.userActivationScripts.script;
  parts = lib.splitString "#### Activation script snippet boomdrive-crew:" whole;
  text = if builtins.length parts == 2 then builtins.elemAt parts 1 else "";
  unlinkAt = lib.strings.match "(.*)host-activate.sh unlink.*" text;
in
{
  "No unit" =
    t.expect (t.failures base == [ ]) "the system fails: ${toString (t.failures base)}"
    ++ t.expect (
      !(base.config.systemd.user.services ? boomdrive)
    ) "the system declares the user unit boomdrive"
    ++ t.expect (
      !builtins.elem runner (map (p: plain "${p}") base.config.environment.systemPackages)
    ) "the system profile holds Boomdrive's packages.x86_64-linux.boomdrive"
    ++ t.expect (!lib.hasInfix runner whole) "the user activation runs the runner";

  "The steps' lines" =
    t.expect (lib.hasInfix "host-activate.sh stop alice" text) "crew's user activation stops no unit as alice: ${text}"
    ++ t.expect (
      unlinkAt != null && !lib.hasInfix "host-activate.sh stop" (lib.head unlinkAt)
    ) "crew's user activation does not remove the old link before it stops the unit: ${text}"
    ++ t.expect (
      !lib.hasInfix "host-activate.sh link" text
    ) "crew's user activation links the runner's file: ${text}"
    ++ t.expect (
      !lib.hasInfix "host-activate.sh keep" text
    ) "crew's user activation keeps a unit: ${text}"
    ++ t.expect (lib.hasInfix "if [ \"$(id -un)\" = alice ]; then" text) "crew's user activation runs its steps for another user than alice: ${text}"
    ++ t.expect (
      builtins.length parts == 2
      && lib.hasInfix "#### Activation script snippet boomdrive:" (builtins.head parts)
    ) "the user activation does not run crew's snippet once, after Boomdrive's: ${whole}";

  "The set's user" = t.expect (
    base.config.services.crew.user == "alice"
  ) "services.crew.user is ${toString base.config.services.crew.user}, not the set's user alice";

  "The host's own user" =
    let
      own = t.runnerNixos [
        {
          users.users.bob.isNormalUser = true;
          services.crew.user = "bob";
        }
      ];
    in
    t.expect (
      own.config.services.crew.user == "bob"
    ) "services.crew.user is ${toString own.config.services.crew.user}, not the host's own bob";
}

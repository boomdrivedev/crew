# The host-runner spec's cases on the runner on NixOS (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake), carried from
# Boomdrive v0.49.2's nix/tests/nixos.nix by the made-up fleet's names: in a
# system of boomdrive-crew with the set's switch on, alice the set's user
# as host-b, the runner runs as alice's user unit `boomdrive`; crew's user
# activation script links the file first and keeps the unit on its file
# and package last, after Boomdrive's own script; and crew's user is the
# set's user unless the host gives its own.
t:
let
  inherit (t) lib;
  render = import "${t.inputs.boomdrive}/nix/modules/toml.nix" {
    inherit lib;
    root = "services.boomdrive.settings";
    header = "# Written by the boomdrive flake's module from services.boomdrive.accounts and services.boomdrive.settings; a change goes there.";
  };
  inherit (import ../modules/runner/accounts.nix { inherit lib; }) fileOf;
  plain = builtins.unsafeDiscardStringContext;

  base = t.runnerNixos [ ];
  inherit (base._module.args) utils;
  service = base.config.systemd.user.services.boomdrive;
  runner = plain "${t.inputs.boomdrive.packages.x86_64-linux.boomdrive}/bin/boomdrive";
  file = plain (base.pkgs.writeText "boomdrive-config.toml" (
    render (fileOf base.config.services.boomdrive)
  )).outPath;
  command = [
    runner
    "run"
    "--config"
    file
  ];
  # The user activation's one script, and crew's snippet in it, after
  # Boomdrive's.
  whole = plain base.config.system.userActivationScripts.script;
  parts = lib.splitString "#### Activation script snippet boomdrive-crew:" whole;
  text = if builtins.length parts == 2 then builtins.elemAt parts 1 else "";
  linkAt = lib.strings.match "(.*)host-activate.sh link .*" text;
  keepLine = plain "${lib.escapeShellArgs ([ "alice" ] ++ command)}";
in
{
  "The unit" =
    t.expect (t.failures base == [ ]) "the system fails: ${toString (t.failures base)}"
    ++
      t.expect (plain service.serviceConfig.ExecStart == plain (utils.escapeSystemdExecArgs command))
        "the unit runs ${plain service.serviceConfig.ExecStart}, not the runner with run --config and the module's file"
    ++ t.expect (service.serviceConfig.Restart == "always") "the unit is not restarted always"
    ++ t.expect (service.serviceConfig.RestartSec == "30s") "the unit is not restarted after 30 seconds"
    ++ t.expect (
      service.wantedBy == [ "default.target" ]
    ) "the unit is wanted by ${toString service.wantedBy}"
    ++ t.expect (
      (service.unitConfig.ConditionUser or null) == "alice"
    ) "the unit is not conditioned on alice";

  "The keep step's line" =
    t.expect (lib.hasInfix "host-activate.sh keep ${keepLine}" text) "crew's user activation keeps no unit of `${keepLine}`: ${text}"
    ++ t.expect (
      linkAt != null && !lib.hasInfix "host-activate.sh keep" (lib.head linkAt)
    ) "crew's user activation does not link the file before it keeps the unit: ${text}"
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

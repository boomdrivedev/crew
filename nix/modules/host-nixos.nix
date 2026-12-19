# The host module on NixOS, nixosModules.boomdrive-crew's own file (the
# crew-flake spec), given `crit`: host.nix for a NixOS machine, as
# services.crew.user, which the runner's options' module
# (nix/modules/runner) gives from Boomdrive's set's user, and
# crew's two jobs as systemd user services, wanted by the user's default
# target and run for that user alone, whose manager starts at boot, the
# set's switch making the user linger, and gives them HOME. crew's follower,
# `crew _follow` of services.crew.package, needs no wrapper: its crew is
# the store path, so it never waits for crew on the PATH; it is started
# again whenever it ends, no more than twice a minute (state.4). The
# revive script is a oneshot run once at each start of the user's
# manager, never on a timer, so an agent exited on purpose stays down
# (teams.2). Each runs with the PATH Boomdrive's runner's unit ran with,
# the profiles alone, then ~/.local/bin, where Claude Code's installer puts
# `claude`, which crew starts; so the follower's carry passes run the
# profiles' flume and sluice, as the runner did, since crew's flake runs no
# runner (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa).
{ crit }:
{
  config,
  lib,
  pkgs,
  utils,
  ...
}:
let
  cfg = config.services.boomdrive-crew;
  inherit (config.services.crew) user;
  inherit (config.users.users.${user}) home;

  # The PATH Boomdrive's runner's unit ran with on NixOS, then
  # ~/.local/bin.
  path = lib.concatStringsSep ":" [
    "/etc/profiles/per-user/${user}/bin"
    "${home}/.nix-profile/bin"
    "${home}/.local/state/nix/profile/bin"
    "/run/wrappers/bin"
    "/run/current-system/sw/bin"
    "/nix/var/nix/profiles/default/bin"
    "${home}/.local/bin"
  ];

  # A user service of services.crew.user's alone, with the PATH above.
  job = description: line: serviceConfig: {
    inherit description;
    wantedBy = [ "default.target" ];
    unitConfig.ConditionUser = user;
    enableDefaultPath = false;
    environment.PATH = path;
    serviceConfig = {
      ExecStart = utils.escapeSystemdExecArgs line;
    }
    // serviceConfig;
  };
in
{
  imports = [
    (import ./host.nix {
      inherit crit;
      kind = "nixos";
      userOf = c: c.services.crew.user;
    })
  ];

  config = lib.mkIf cfg.enable {
    systemd.user.services = {
      crew-follow =
        job "crew's follower"
          [
            "${config.services.crew.package}/bin/crew"
            "_follow"
          ]
          {
            Restart = "always";
            RestartSec = "30s";
          };
      crew-revive = job "crew's revive, once the drive's herdr sessions have restored their layout" (
        [
          pkgs.runtimeShell
          "${./revive.sh}"
          "${pkgs.jq}/bin/jq"
        ]
        ++ cfg.sessions
      ) { Type = "oneshot"; };
    };
  };
}

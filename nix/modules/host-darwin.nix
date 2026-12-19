# The host module on nix-darwin, darwinModules.boomdrive-crew's own file
# (the crew-flake spec), given `crit`: host.nix for a Mac, as nix-darwin's
# primary user, the set's user, whose home the drive's folder is under,
# and crew's two jobs as that user's launchd agents, which nix-darwin
# installs for the primary user alone. Each line waits for /nix/store, as
# nix-darwin's `command` has it, so an agent loaded at login before the
# store's volume is mounted waits for it. crew's follower, `crew _follow`
# of services.crew.package, needs no wrapper: its crew is the store path,
# so it never waits for crew on the PATH; it starts at load and again
# whenever it ends, no more than twice a minute (state.4). The revive
# script runs once at each load, never kept alive, so an agent exited on
# purpose stays down (teams.2). Each runs with the PATH Boomdrive's
# runner's agent ran with, the profiles and then the system's folders, then
# ~/.local/bin, where Claude Code's installer puts `claude`, which crew
# starts; so the follower's carry passes run the profiles' flume and
# sluice, as the runner did, since crew's flake runs no runner (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa).
{ crit }:
{
  config,
  lib,
  pkgs,
  ...
}:
let
  cfg = config.services.boomdrive-crew;
  user = config.system.primaryUser;
  home = if user == null then null else config.users.users.${user}.home or null;

  # The PATH Boomdrive's runner's agent ran with on nix-darwin, then
  # ~/.local/bin.
  path = lib.concatStringsSep ":" [
    "/etc/profiles/per-user/${user}/bin"
    "${home}/.nix-profile/bin"
    "${home}/.local/state/nix/profile/bin"
    "/run/current-system/sw/bin"
    "/nix/var/nix/profiles/default/bin"
    "/usr/local/bin"
    "/usr/bin"
    "/bin"
    "/usr/sbin"
    "/sbin"
    "${home}/.local/bin"
  ];

  # A job of the user's, its log under ~/Library/Logs.
  job = name: command: extra: {
    inherit command;
    serviceConfig = {
      WorkingDirectory = home;
      EnvironmentVariables = {
        HOME = home;
        PATH = path;
      };
      StandardOutPath = "${home}/Library/Logs/${name}.log";
      StandardErrorPath = "${home}/Library/Logs/${name}.log";
    }
    // extra;
  };
in
{
  imports = [
    (import ./host.nix {
      inherit crit;
      kind = "darwin";
      userOf = c: c.system.primaryUser;
    })
  ];

  config = lib.mkIf cfg.enable {
    system.requiresPrimaryUser = [ "services.boomdrive-crew.enable" ];

    launchd.user.agents = {
      crew-follow =
        job "crew-follow"
          (lib.escapeShellArgs [
            "${config.services.crew.package}/bin/crew"
            "_follow"
          ])
          {
            RunAtLoad = true;
            KeepAlive = true;
            ThrottleInterval = 30;
          };
      crew-revive =
        job "crew-revive"
          (lib.escapeShellArgs (
            [
              "/bin/sh"
              "${./revive.sh}"
              "${pkgs.jq}/bin/jq"
            ]
            ++ cfg.sessions
          ))
          {
            RunAtLoad = true;
            KeepAlive = false;
          };
    };
  };
}

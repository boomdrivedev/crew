# crew's companions on nix-darwin, which boomdrive-crew imports after
# Boomdrive's set module and crew's runner module (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake): Pending You's
# switch and package (options.nix), portless's (portless.nix) and Pending
# You's herdr plugin (herdr.nix), and the steps of Boomdrive v0.49.2's
# darwin.nix for them, carried. Where Pending You's switch is on with a
# package, each login's lines put its folder's wake mod on
# `CLAUDE_CODE_PLUGIN_DIRS` (plugin-dirs.sh), and the activation writes
# Pending You's folder as the primary user under their own home, with the
# set's switch or without; where the set's switch and Flume, with a
# package, are on, it then installs crew's marketplace, `boomdrive-crew`,
# into every Claude Code home of Flume's accounts and the default home by
# Claude Code's own commands, with Pending You's server where its folder
# is written, after uninstalling the plugins Boomdrive's marketplace listed
# before. Both run after Boomdrive's own steps and the runner's link,
# Flume's own link of its file among them, so Flume's status reads the
# switch's file, each `|| true`: a step that fails says why and stops
# nothing else. Given `packages`, crew's flake's.
{ packages }:
{
  config,
  lib,
  pkgs,
  ...
}:
let
  cfg = config.services.boomdrive;
  claudeStep = import ./claude.nix { inherit lib packages; };

  user = config.system.primaryUser;
  home = if user == null then null else config.users.users.${user}.home or null;

  # Pending You's folder, where Pending You is turned on and its package is
  # given.
  writingFolder = claudeStep.installs cfg.pendingyou;
  folder = pkgs.callPackage ./pendingyou-folder.nix {
    inherit home;
    inherit (cfg.pendingyou) package;
  };

  # The profiles, then the operating system's folders, then ~/.local/bin,
  # where Claude Code's own installer puts `claude`.
  claudePath = lib.concatStringsSep ":" [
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
  claude = lib.escapeShellArgs (
    [ "claude" ]
    ++ claudeStep.argumentsOf {
      inherit config pkgs folder;
      writing = writingFolder;
    }
  );
  installing = claudeStep.runs config;
in
{
  imports = [
    (import ./options.nix { inherit packages; })
    (import ./portless.nix { inherit packages; })
    (import ./herdr.nix { inherit packages; })
  ];

  config = lib.mkMerge [
    (lib.mkIf (writingFolder || installing) {
      assertions = [
        {
          assertion = user == null || home != null;
          message = "crew's companions' steps run as nix-darwin's primary user ${toString user}, whose home users.users.${toString user}.home is not set: set it, as the home Pending You's folder and Claude Code's plugins are set up under.";
        }
      ];
      system.requiresPrimaryUser =
        lib.optional writingFolder "services.boomdrive.pendingyou.enable"
        ++ lib.optional installing "services.boomdrive.enable";
    })

    (lib.mkIf writingFolder {
      environment.extraInit = builtins.readFile ./plugin-dirs.sh;
      system.activationScripts.postActivation.text = lib.mkAfter ''
        sudo --user=${lib.escapeShellArg user} -- /usr/bin/env HOME=${lib.escapeShellArg home} /bin/sh ${../host-activate.sh} pendingyou ${folder} ${lib.escapeShellArg folder.folder} || true
      '';
    })

    (lib.mkIf installing {
      system.activationScripts.postActivation.text = lib.mkAfter ''
        sudo --user=${lib.escapeShellArg user} -- /usr/bin/env HOME=${lib.escapeShellArg home} PATH=${lib.escapeShellArg claudePath} /bin/sh ${../host-activate.sh} ${claude} || true
      '';
    })
  ];
}

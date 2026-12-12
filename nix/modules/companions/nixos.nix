# crew's companions on NixOS, which boomdrive-crew imports after
# Boomdrive's set module and crew's runner module (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake): Pending You's
# switch and package (options.nix), portless's (portless.nix) and Pending
# You's herdr plugin (herdr.nix), and the steps of Boomdrive v0.49.2's
# nixos.nix for them, carried. Where Pending You's switch is on with a package, each
# login's lines put its folder's wake mod on `CLAUDE_CODE_PLUGIN_DIRS`
# (plugin-dirs.sh), and crew's user activation script, `boomdrive-crew`,
# writes Pending You's folder as the set's user, `services.boomdrive.user`,
# with the set's switch or without; where the set's switch and Flume, with
# a package, are on, it then installs crew's marketplace,
# `boomdrive-crew`, into every Claude Code home of Flume's accounts and the
# default home by Claude Code's own commands, with Pending You's server
# where its folder is written, after uninstalling the plugins Boomdrive's
# marketplace listed before. The script runs after Boomdrive's own,
# `boomdrive`, where that is declared, and after Flume's where the install
# runs, so Flume's status reads the switch's file; these steps come after
# the runner's link and before its keep step (../runner/nixos.nix), each
# by the set's user alone and `|| true`: a step that fails says why and
# stops nothing else. Given `packages`, crew's flake's.
{ packages }:
{
  config,
  lib,
  options,
  pkgs,
  ...
}:
let
  cfg = config.services.boomdrive;
  claudeStep = import ./claude.nix { inherit lib packages; };

  inherit (cfg) user;
  named = options.services.boomdrive.user.isDefined;
  account = config.users.users.${user};
  inherit (account) home;

  # Pending You's folder, where Pending You is turned on and its package is
  # given.
  writingFolder = claudeStep.installs cfg.pendingyou;
  folder = pkgs.callPackage ./pendingyou-folder.nix {
    inherit home;
    inherit (cfg.pendingyou) package;
  };

  # The install into Claude Code's homes, on the profiles' PATH and then
  # ~/.local/bin, where Claude Code's own installer puts `claude`.
  installing = claudeStep.runs config;
  claude = lib.escapeShellArgs (
    [ "claude" ]
    ++ claudeStep.argumentsOf {
      inherit config pkgs folder;
      writing = writingFolder;
    }
  );
  claudePath = lib.concatStringsSep ":" [
    "/etc/profiles/per-user/${user}/bin"
    "${home}/.nix-profile/bin"
    "${home}/.local/state/nix/profile/bin"
    "/run/wrappers/bin"
    "/run/current-system/sw/bin"
    "/nix/var/nix/profiles/default/bin"
    "${home}/.local/bin"
  ];

  # The steps, in order, each by the set's user alone.
  steps =
    lib.optional writingFolder "${pkgs.runtimeShell} ${../host-activate.sh} pendingyou ${folder} ${lib.escapeShellArg folder.folder} || true"
    ++ lib.optional installing "PATH=${lib.escapeShellArg claudePath} ${pkgs.runtimeShell} ${../host-activate.sh} ${claude} || true";

  # Whether a module declares the user activation script `name`: read from
  # the option's definitions, since its value is NixOS's one `script`.
  declared =
    name: lib.any (definition: definition ? ${name}) options.system.userActivationScripts.definitions;

  # The switches whose steps run as the set's user, which a failure names
  # where no user is.
  needing =
    lib.optional writingFolder "services.boomdrive.pendingyou.enable"
    ++ lib.optional installing "services.boomdrive.enable";
in
{
  imports = [
    (import ./options.nix { inherit packages; })
    (import ./portless.nix { inherit packages; })
    (import ./herdr.nix { inherit packages; })
  ];

  config = lib.mkMerge [
    (lib.mkIf writingFolder { environment.extraInit = builtins.readFile ./plugin-dirs.sh; })

    (lib.mkIf (steps != [ ]) {
      assertions = [
        {
          assertion = named && (account.isNormalUser || account.isSystemUser);
          message =
            if named then
              "services.boomdrive.user is ${user}, whom users.users.${user} does not declare: declare the user the set is set up for."
            else
              "services.boomdrive.user is not set, and ${lib.concatStringsSep " and " needing} run steps as the set's user: set services.boomdrive.user to the user the set is set up for.";
        }
      ];

      system.userActivationScripts.boomdrive-crew = {
        text = ''
          if [ "$(id -un)" = ${lib.escapeShellArg user} ]; then
          ${lib.concatMapStrings (step: "  ${step}\n") steps}fi
        '';
        deps = lib.optional (declared "boomdrive") "boomdrive" ++ lib.optional installing "flume";
      };
    })
  ];
}

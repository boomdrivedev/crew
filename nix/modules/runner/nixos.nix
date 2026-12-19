# The runner's options' NixOS module, which boomdrive-crew imports after
# Boomdrive's set module (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa,
# a-host-has-no-runner). crew's flake runs and installs no runner: crew
# carries each drive's requests into Flume itself, on the drive's machine,
# by crew's follower (request-carry), so this module declares no unit, no
# runner's file, no link of it and no runner's package. What stays, under
# the set's switch, `services.boomdrive.enable`: options.nix declares the
# accounts and the repository root, drives.nix gives Flume's module each
# drive's stream, clones.nix declares each kept repository's clone,
# sources.nix declares crew's source to Flume's module, crew-drives.nix
# gives crew's module each drive's machine and its account's state
# repository, and launcher.nix gives the launcher an entry for each drive
# of this host. The module declares `dataDir`, the folder Boomdrive's
# runner kept its clones in, `.local/share/boomdrive` under the set's
# user's home (data-dir.nix), read-only, read wherever a host names the
# folder or a clone's, and set by none. With crew's module on, it gives
# crew's kept repositories, `services.crew.settings.repositories`, one
# entry for each address of `cloneDirs`, its `dir` the clone's folder and
# its `checkout` the view under the set's user's home (kept.nix), at the
# module's own priority, so a host writes none; and, wherever the set's
# user is given, with the switch or without, crew's user,
# `services.crew.user`, by default, as Boomdrive v0.49.2's module gave it,
# a host's own winning. NixOS stops no user unit a configuration no longer
# declares, so crew's user activation script `boomdrive-crew`, after
# Boomdrive's own script `boomdrive` where that is declared, removes the
# link crew's flake made of the runner's file first and stops a runner
# unit still running last, by crew's host-activate.sh `unlink` and `stop`,
# as the set's user alone. Given `boomdrive`, crew's flake's input.
{ boomdrive }:
{
  config,
  lib,
  options,
  pkgs,
  ...
}:
let
  cfg = config.services.boomdrive;
  dataDirOf = import ./data-dir.nix { inherit lib; };
  keptOf = import ./kept.nix { inherit lib; };

  inherit (cfg) user;
  named = options.services.boomdrive.user.isDefined;
  inherit (config.users.users.${user}) home;

  # What the stop step runs, which the user's activation does not have.
  stopPath = lib.makeBinPath [ config.systemd.package ];

  # A step of the set's user's alone, in crew's user activation script.
  asUser = step: ''
    if [ "$(id -un)" = ${lib.escapeShellArg user} ]; then
      ${step}
    fi
  '';

  # Whether a module declares the user activation script `name`: read from
  # the option's definitions, since its value is NixOS's one `script`.
  declared =
    name: lib.any (definition: definition ? ${name}) options.system.userActivationScripts.definitions;
in
{
  imports = [
    ./options.nix
    (import ./launcher.nix { inherit boomdrive; })
    ./drives.nix
    ./clones.nix
    ./sources.nix
    ./crew-drives.nix
  ];

  options.services.boomdrive.dataDir = lib.mkOption {
    type = lib.types.path;
    readOnly = true;
    default = dataDirOf { inherit home; };
    defaultText = lib.literalMD "`.local/share/boomdrive` under the home of `services.boomdrive.user`, `users.users.\${config.services.boomdrive.user}.home`";
    description = ''
      The folder Boomdrive's runner kept its clones in, `.local/share/boomdrive`
      under the home of `services.boomdrive.user`. It is read-only: a host
      reads it wherever it names the folder, a clone's folder in it being
      `services.boomdrive.cloneDirs`'s, and sets it nowhere.
    '';
  };

  config = lib.mkMerge [
    # crew's user is the set's user wherever the host names one, a host's
    # own winning, as Boomdrive v0.49.2's module gave it.
    (lib.mkIf named { services.crew.user = lib.mkDefault user; })

    (lib.mkIf cfg.enable {
      # crew's kept repositories, where crew's module is on and the host
      # keeps a repository.
      services.crew.settings.repositories =
        lib.mkIf (config.services.crew.enable && cfg.cloneDirs != { })
          (keptOf {
            inherit (cfg) cloneDirs;
            inherit home;
            root = cfg.settings.repository_root;
          });

      # crew's user activation script, run by every user's
      # nixos-activation.service, inside which a job is never waited for,
      # its steps by the set's user's alone, after Boomdrive's own script
      # where that is declared: the old link's removal first, the
      # companions' steps between (../companions), and the stop last. A
      # step that fails says why and stops nothing else.
      system.userActivationScripts.boomdrive-crew = {
        text = lib.mkMerge [
          (lib.mkBefore (asUser "${pkgs.runtimeShell} ${../host-activate.sh} unlink || true"))
          (lib.mkAfter (
            asUser "PATH=${stopPath}:$PATH ${pkgs.runtimeShell} ${../host-activate.sh} stop ${lib.escapeShellArg user} || true"
          ))
        ];
        deps = lib.optional (declared "boomdrive") "boomdrive";
      };
    })
  ];
}

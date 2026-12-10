# The runner's NixOS module, which boomdrive-crew imports after Boomdrive's
# set module (Boom: a-host-that-runs-crew-takes-the-boomdrive-crew-flake,
# a-host-has-no-runner): the runner's parts of Boomdrive v0.49.2's
# nix/modules/nixos.nix, carried, under the set's switch,
# `services.boomdrive.enable`, as v0.49.2 had them under the runner's. The
# runner runs as the systemd user unit `boomdrive` of the set's user,
# `services.boomdrive.user`, Boomdrive's option, wanted by the user's
# default target, whose manager starts at boot since Boomdrive's module
# makes that user linger, with the runner in the system profile and the
# unit's PATH the profiles'. options.nix declares the runner's options,
# drives.nix gives Flume's module each drive's stream, clones.nix declares
# each kept repository's clone, sources.nix declares crew's source to
# Flume's module, crew-drives.nix gives crew's module each drive's machine
# and its account's state repository, and launcher.nix gives the launcher
# an entry for each drive of this host. The unit runs `boomdrive run
# --config` with the file rendered from `accounts` and `settings` by
# Boomdrive's own renderer, nix/modules/toml.nix of the input's tree, under
# the header line v0.49.2 wrote, and with no `inboxes`: the set's own job
# ticks each drive's inbox, and millpond refuses the runner's tick of an
# inbox by its name. NixOS restarts no changed user unit, so crew's user
# activation script `boomdrive-crew`, after Boomdrive's own script
# `boomdrive` where that is declared, links the file at the runner's own
# path first and keeps the unit on its file and package last, by crew's
# host-activate.sh, as the set's user alone. The module declares `dataDir`, the runner's data
# folder by the runner's own rule (data-dir.nix) from the set's user's home
# and the unit's own `XDG_DATA_HOME`, read-only, read wherever a host names
# the folder or a clone's, and set by none. With crew's module on, it gives
# crew's kept repositories, `services.crew.settings.repositories`, one
# entry for each address of `cloneDirs`, its `dir` the clone's folder and
# its `checkout` the runner's view under the set's user's home (kept.nix),
# at the module's own priority, so a host writes none; and, wherever the
# set's user is given, with the switch or without, crew's user,
# `services.crew.user`, by default, as Boomdrive v0.49.2's module gave it,
# a host's own winning. Given `boomdrive`, crew's flake's input.
{ boomdrive }:
{
  config,
  lib,
  options,
  pkgs,
  utils,
  ...
}:
let
  cfg = config.services.boomdrive;
  render = import "${boomdrive}/nix/modules/toml.nix" {
    inherit lib;
    root = "services.boomdrive.settings";
    header = "# Written by the boomdrive flake's module from services.boomdrive.accounts and services.boomdrive.settings; a change goes there.";
  };
  inherit (import ./accounts.nix { inherit lib; }) fileOf;
  dataDirOf = import ./data-dir.nix { inherit lib; };
  keptOf = import ./kept.nix { inherit lib; };
  file = pkgs.writeText "boomdrive-config.toml" (render (fileOf cfg));

  inherit (cfg) user;
  named = options.services.boomdrive.user.isDefined;
  inherit (config.users.users.${user}) home;

  # The unit's command line, which the keep step compares the running
  # runner's with.
  command = [
    "${cfg.package}/bin/boomdrive"
    "run"
    "--config"
    "${file}"
  ];

  # The profiles: never a package's own folder, so the runner, what Flume
  # launches and a person's shell run one copy of each tool.
  path = [
    "/etc/profiles/per-user/${user}/bin"
    "${home}/.nix-profile/bin"
    "${home}/.local/state/nix/profile/bin"
    "/run/wrappers/bin"
    "/run/current-system/sw/bin"
    "/nix/var/nix/profiles/default/bin"
  ];

  # What the keep step runs, which the user's activation does not have.
  keepPath = lib.makeBinPath [
    pkgs.procps
    config.systemd.package
  ];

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

  hosted = lib.any (account: account.control_plane == "hosted") (lib.attrValues cfg.accounts);
  systemd = config.systemd.package.version;
in
{
  imports = [
    (import ./options.nix { inherit boomdrive; })
    (import ./launcher.nix { inherit boomdrive; })
    ./drives.nix
    ./clones.nix
    ./sources.nix
    ./crew-drives.nix
  ];

  # The unit's own XDG_DATA_HOME, or null where the unit has none or the
  # set's switch is off; the user's manager gives the unit HOME, the user's
  # home.
  options.services.boomdrive.dataDir = lib.mkOption {
    type = lib.types.path;
    readOnly = true;
    default = dataDirOf {
      inherit home;
      dataHome = config.systemd.user.services.boomdrive.environment.XDG_DATA_HOME or null;
    };
    defaultText = lib.literalMD ''
      `$XDG_DATA_HOME/boomdrive` where the runner's unit is given an absolute
      `XDG_DATA_HOME` in `systemd.user.services.boomdrive.environment`, else
      `.local/share/boomdrive` under the home of `services.boomdrive.user`,
      `users.users.''${config.services.boomdrive.user}.home`
    '';
    description = ''
      The runner's data folder, where it keeps its clones, its lock and its
      report, by the runner's own rule: `$XDG_DATA_HOME/boomdrive` where the
      unit's own environment gives an absolute `XDG_DATA_HOME`, else
      `~/.local/share/boomdrive` under the home of `services.boomdrive.user`.
      It is read-only: a host reads it wherever it names the folder, a
      clone's folder in it being `services.boomdrive.cloneDirs`'s, and sets
      it nowhere. An `XDG_DATA_HOME` the unit takes
      from outside its declaration, such as the user manager's
      `environment.d`, is not seen: a host that moves the runner's data
      gives the unit its own `XDG_DATA_HOME` in
      `systemd.user.services.boomdrive.environment`.
    '';
  };

  config = lib.mkMerge [
    # crew's user is the set's user wherever the host names one, a host's
    # own winning, as Boomdrive v0.49.2's module gave it.
    (lib.mkIf named { services.crew.user = lib.mkDefault user; })

    (lib.mkIf cfg.enable {
      assertions = [
        {
          assertion = !hosted || lib.versionAtLeast systemd "256";
          message = "services.boomdrive.settings names a hosted control plane, whose partition's key systemd-creds of systemd 256 or later keeps for the user, and this system's systemd is ${systemd}.";
        }
      ];

      environment.systemPackages = [ cfg.package ];

      # crew's kept repositories, where crew's module is on and the runner
      # keeps a repository.
      services.crew.settings.repositories =
        lib.mkIf (config.services.crew.enable && cfg.cloneDirs != { })
          (keptOf {
            inherit (cfg) cloneDirs;
            inherit home;
            root = cfg.settings.repository_root;
          });

      systemd.user.services.boomdrive = {
        description = "Boomdrive, the runner";
        wantedBy = [ "default.target" ];
        unitConfig.ConditionUser = user;
        # The profiles' PATH alone; the user's manager gives HOME and
        # XDG_RUNTIME_DIR.
        enableDefaultPath = false;
        environment.PATH = lib.concatStringsSep ":" path;
        # Restarted by the keep step below, which compares command lines.
        restartIfChanged = false;
        serviceConfig = {
          ExecStart = utils.escapeSystemdExecArgs command;
          # An exit 2 is tried again no more than twice a minute, and never
          # given up on.
          Restart = "always";
          RestartSec = "30s";
          # A stop ends the runner alone: a `flume launch` in flight runs to
          # its end.
          KillMode = "process";
        };
        startLimitIntervalSec = 0;
      };

      # crew's user activation script, run by every user's
      # nixos-activation.service, inside which a job is never waited for,
      # its steps by the set's user's alone, after Boomdrive's own script
      # where that is declared: the runner's link first, the companions'
      # steps between (../companions), and the keep step last. A link that
      # fails says why and stops nothing else: the unit reads its own
      # --config either way.
      system.userActivationScripts.boomdrive-crew = {
        text = lib.mkMerge [
          (lib.mkBefore (asUser "${pkgs.runtimeShell} ${../host-activate.sh} link ${file} || true"))
          (lib.mkAfter (
            asUser "PATH=${keepPath}:$PATH ${pkgs.runtimeShell} ${../host-activate.sh} keep ${
              lib.escapeShellArgs ([ user ] ++ command)
            }"
          ))
        ];
        deps = lib.optional (declared "boomdrive") "boomdrive";
      };
    })
  ];
}

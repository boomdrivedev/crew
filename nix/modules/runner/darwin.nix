# The runner's nix-darwin module, which boomdrive-crew imports after
# Boomdrive's set module (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake, a-host-has-no-runner):
# the runner's parts of Boomdrive v0.49.2's nix/modules/darwin.nix,
# carried, under the set's switch, `services.boomdrive.enable`, as v0.49.2
# had them under the runner's. The runner runs as a launchd agent of the
# primary user's login, since nix-darwin installs user agents for that
# user alone, with the runner in the system profile and the agent's PATH
# the profiles'. options.nix declares the runner's options, drives.nix
# gives Flume's module each drive's stream, clones.nix declares each kept
# repository's clone, sources.nix declares crew's source to Flume's module,
# crew-drives.nix gives crew's module each drive's machine and its
# account's state repository, and launcher.nix gives the launcher an entry
# for each drive of this host. Once the Nix store is mounted, the agent runs
# `boomdrive run --config` with the file rendered from `accounts` and
# `settings` by Boomdrive's own renderer, nix/modules/toml.nix of the
# input's tree, under the header line v0.49.2 wrote, so a host's file is
# byte for byte what it was, and with no `inboxes`: the set's own job ticks
# each drive's inbox, and millpond refuses the runner's tick of an inbox
# by its name; nix-darwin reloads the agent when the package or the file
# changes, and leaves it running when neither does. Each activation runs,
# as root and before nix-darwin loads its agents, Boomdrive's own signing
# step, `activate.sh sign`, the one that signs Flume's copy, which keeps a
# copy of the package's runner at
# `/Library/Application Support/Boomdrive/boomdrive` signed with the host's
# own code-signing identity, Boomdrive runner, so a person's grant of macOS
# privacy access holds for every later build, and the agent runs that
# copy. After Boomdrive's own steps, the activation links the file at the
# runner's own path, as the primary user, for the commands a person runs
# by hand, by crew's host-activate.sh. Beside `logFile`, the agent's log,
# the module declares `dataDir`, the runner's data folder by the runner's
# own rule (data-dir.nix) from the primary user's home and the agent's own
# `XDG_DATA_HOME`: each read-only, read wherever a host names the folder or
# a clone's, and set by none. With crew's module on, the module gives
# crew's kept repositories, `services.crew.settings.repositories`, one
# entry for each address of `cloneDirs`, its `dir` the clone's folder and
# its `checkout` the runner's view under the primary user's home
# (kept.nix), at the module's own priority, so a host writes none.
# Given `boomdrive`, crew's flake's input.
{ boomdrive }:
{
  config,
  lib,
  pkgs,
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

  # The runner's copy signed with the host's own identity, in a folder only
  # root writes, made before the agents load, by Boomdrive's step, which
  # names the copy after the program's base name, `boomdrive`.
  runner = "${cfg.package}/bin/boomdrive";
  signedFolder = "/Library/Application Support/Boomdrive";
  signing = lib.escapeShellArgs [
    "sign"
    "/Library/Keychains/System.keychain"
    signedFolder
    runner
  ];
  # The agent's line: once the store's volume is mounted, the signed copy
  # where its source names this package's runner, and the package's own
  # runner otherwise, each holding the job's process by exec.
  running = [
    "run"
    "--config"
    "${file}"
  ];
  agentLine =
    "/bin/wait4path /nix/store && "
    + "if [ \"$(/bin/cat ${lib.escapeShellArg "${signedFolder}/boomdrive.source"} 2>/dev/null)\" = ${lib.escapeShellArg runner} ]; "
    + "then exec ${lib.escapeShellArgs ([ "${signedFolder}/boomdrive" ] ++ running)}; "
    + "else exec ${lib.escapeShellArgs ([ runner ] ++ running)}; fi";

  user = config.system.primaryUser;
  home = if user == null then null else config.users.users.${user}.home or null;

  # The profiles, then the operating system's folders: never a package's
  # own folder, so the runner, what Flume launches and a person's shell run
  # one copy of each tool.
  path = [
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
  ];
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

  options.services.boomdrive.logFile = lib.mkOption {
    type = lib.types.path;
    default = "${home}/Library/Logs/boomdrive.log";
    defaultText = lib.literalExpression ''"''${config.users.users.''${config.system.primaryUser}.home}/Library/Logs/boomdrive.log"'';
    description = "The file the runner's agent's standard output and standard error go to.";
  };

  # The agent's own XDG_DATA_HOME, or null where the agent has none or the
  # set's switch is off.
  options.services.boomdrive.dataDir = lib.mkOption {
    type = lib.types.path;
    readOnly = true;
    default = dataDirOf {
      inherit home;
      dataHome =
        config.launchd.user.agents.boomdrive.serviceConfig.EnvironmentVariables.XDG_DATA_HOME or null;
    };
    defaultText = lib.literalMD ''
      `$XDG_DATA_HOME/boomdrive` where the runner's agent is given an absolute
      `XDG_DATA_HOME` in `launchd.user.agents.boomdrive.serviceConfig.EnvironmentVariables`,
      else `.local/share/boomdrive` under the primary user's home,
      `users.users.''${config.system.primaryUser}.home`
    '';
    description = ''
      The runner's data folder, where it keeps its clones, its lock and its
      report, by the runner's own rule: `$XDG_DATA_HOME/boomdrive` where the
      agent's own environment gives an absolute `XDG_DATA_HOME`, else
      `~/.local/share/boomdrive` under the primary user's home. It is
      read-only: a host reads it wherever it names the folder, a clone's
      folder in it being `services.boomdrive.cloneDirs`'s, and sets it
      nowhere. An `XDG_DATA_HOME` the agent takes from
      outside its declaration, such as launchd's user domain, is not seen:
      a host that moves the runner's data gives the agent its own
      `XDG_DATA_HOME` in `launchd.user.agents.boomdrive.serviceConfig.EnvironmentVariables`.
    '';
  };

  config = lib.mkIf cfg.enable {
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

    launchd.user.agents.boomdrive = {
      # The line waits for /nix/store, so an agent loaded at boot before
      # the store's volume is mounted waits for it, and the runner then
      # holds the job's own process by exec, which a stop's signal reaches.
      # It names the package and the file, so nix-darwin reloads the agent
      # for a new build or a new file and for nothing else. It is declared
      # here with no `command`, whose line nix-darwin makes leaves no room
      # for the choice of the signed copy.
      serviceConfig = {
        ProgramArguments = [
          "/bin/sh"
          "-c"
          agentLine
        ];
        RunAtLoad = true;
        KeepAlive = true;
        # An exit 2 is tried again no more than twice a minute.
        ThrottleInterval = 30;
        ProcessType = "Interactive";
        # A stop ends the runner alone: a `flume launch` in flight runs to
        # its end.
        AbandonProcessGroup = true;
        EnvironmentVariables = {
          HOME = home;
          PATH = lib.concatStringsSep ":" path;
        };
        StandardOutPath = cfg.logFile;
        StandardErrorPath = cfg.logFile;
      };
    };

    system = {
      requiresPrimaryUser = [ "services.boomdrive.enable" ];

      # Run as root before nix-darwin loads its agents, beside the step that
      # signs Flume's copy, so a new build's agent starts from its signed
      # copy, with the operating system's own security, codesign and
      # openssl; a copy that cannot be signed says why and stops nothing,
      # the agent running the package's own runner.
      activationScripts.extraActivation.text = ''
        /usr/bin/env PATH=/usr/bin:/bin:/usr/sbin:/sbin /bin/sh ${boomdrive}/nix/modules/activate.sh ${signing} || true
      '';

      # After Boomdrive's own steps. Activation runs as root, with root's
      # HOME, so the link is made as the primary user under their own home.
      # A link that fails says why and stops nothing else: the agent reads
      # its own --config either way.
      activationScripts.postActivation.text = lib.mkAfter ''
        sudo --user=${lib.escapeShellArg user} -- /usr/bin/env HOME=${lib.escapeShellArg home} \
          /bin/sh ${../host-activate.sh} link ${file} || true
      '';
    };
  };
}

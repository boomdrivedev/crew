# The host-runner spec's cases on the runner on nix-darwin (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake), carried from
# Boomdrive v0.49.2's nix/tests/darwin.nix by the made-up fleet's names: in
# a system of boomdrive-crew with the set's switch on, alice the primary
# user at /Users/alice as host-a, a host's settings of the runner's options
# evaluate as Boomdrive v0.49.2's module took them; the module of the
# Boomdrive release the flake locks, alone, declares none; the runner is
# Boomdrive's build; its agent
# runs the signed copy of it once the store is mounted, with the file the
# module renders; Boomdrive's own step signs it beside Flume's; the
# activation links the file; and nothing of the runner's runs with the
# switch off.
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

  base = t.runnerDarwin [ ];
  runner = t.inputs.boomdrive.packages.aarch64-darwin.boomdrive;
  program = plain "${runner}/bin/boomdrive";

  # The file a system's module renders, by its path.
  fileOf' =
    evaluated:
    plain (evaluated.pkgs.writeText "boomdrive-config.toml" (
      render (fileOf evaluated.config.services.boomdrive)
    )).outPath;
  agentOf = evaluated: evaluated.config.launchd.user.agents.boomdrive.serviceConfig;
  lineOf = evaluated: plain (lib.last (agentOf evaluated).ProgramArguments);
  extraOf = evaluated: plain evaluated.config.system.activationScripts.extraActivation.text;
  postOf = evaluated: plain evaluated.config.system.activationScripts.postActivation.text;
  signing = plain "/usr/bin/env PATH=/usr/bin:/bin:/usr/sbin:/sbin /bin/sh ${t.inputs.boomdrive}/nix/modules/activate.sh sign /Library/Keychains/System.keychain '/Library/Application Support/Boomdrive' ${program} || true";
  signsRunner = text: lib.hasInfix "activate.sh sign" text && lib.hasInfix program text;

  # A host's settings of the runner's options, as one gave them to Boomdrive
  # v0.49.2's module: two accounts, a drive's machine, stream and cloud id,
  # and the runner's own keys and the App.
  settled = t.runnerDarwin [
    {
      services.boomdrive = {
        accounts = {
          own.drives.home = {
            machine = "host-a";
            stream.name = "own-home";
            cloud_id = "drv-a";
            repositories.birch = [ "tool" ];
          };
          work.drives.garden.repositories.alder = [ "site" ];
        };
        settings = {
          repository_root = "~/Code";
          fetch_interval = "2m";
          code_workspaces = true;
          forge = {
            app_id = 1;
            key_file = "~/.config/boomdrive/app.pem";
          };
        };
      };
    }
  ];

  # Boomdrive's module alone, in a system of nix-darwin.
  alone = t.inputs.nix-darwin.lib.darwinSystem {
    modules = [
      t.inputs.boomdrive.darwinModules.default
      {
        nixpkgs.hostPlatform = "aarch64-darwin";
        system.primaryUser = "alice";
        users.users.alice.home = "/Users/alice";
        system.stateVersion = 6;
      }
    ];
  };

  # The switch off, the accounts given.
  off = t.runnerDarwin [
    {
      services.boomdrive.enable = lib.mkForce false;
      services.boomdrive.accounts.own.drives.home.repositories.birch = [ "tool" ];
    }
  ];
in
{
  "A runner host's settings" =
    t.expect (
      t.failures settled == [ ]
    ) "the runner host's settings fail: ${toString (t.failures settled)}"
    ++ t.expect (builtins.tryEval settled.system.drvPath).success "the runner host's system does not evaluate";

  "Boomdrive's module alone" =
    t.expect (
      !(alone.options.services.boomdrive ? accounts)
    ) "Boomdrive's module alone declares services.boomdrive.accounts"
    ++ t.expect (
      base.options.services.boomdrive ? accounts
    ) "boomdrive-crew declares no services.boomdrive.accounts";

  "The runner's package" =
    lib.concatMap (
      evaluated:
      t.expect (
        evaluated.config.services.boomdrive.package.drvPath == runner.drvPath
      ) "services.boomdrive.package is not Boomdrive's packages.<system>.boomdrive"
      ++ t.expect (builtins.elem evaluated.config.services.boomdrive.package.drvPath (
        map (p: p.drvPath) evaluated.config.environment.systemPackages
      )) "the system profile holds no runner"
    ) [ base ]
    ++ (
      let
        nixos = t.runnerNixos [ ];
      in
      t.expect (
        nixos.config.services.boomdrive.package.drvPath
        == t.inputs.boomdrive.packages.x86_64-linux.boomdrive.drvPath
      ) "the NixOS system's services.boomdrive.package is not Boomdrive's packages.x86_64-linux.boomdrive"
    );

  "The agent" =
    let
      agent = agentOf base;
    in
    t.expect (t.failures base == [ ]) "the system fails: ${toString (t.failures base)}"
    ++ t.expect (
      lib.take 2 agent.ProgramArguments == [
        "/bin/sh"
        "-c"
      ]
    ) "the agent runs ${builtins.toJSON agent.ProgramArguments}, not a line of /bin/sh -c"
    ++ t.expect (lib.hasInfix "run --config ${fileOf' base}" (lineOf base)) "the agent's line runs no `run --config ${fileOf' base}`: ${lineOf base}"
    ++ t.expect agent.RunAtLoad "the agent does not run at load"
    ++ t.expect agent.KeepAlive "the agent is not kept alive"
    ++ t.expect (
      agent.ThrottleInterval == 30
    ) "the agent is tried again after ${toString agent.ThrottleInterval}, not 30"
    ++ t.expect (
      agent.EnvironmentVariables.HOME == "/Users/alice"
    ) "the agent's HOME is not /Users/alice"
    ++ t.expect (
      agent.StandardOutPath == "/Users/alice/Library/Logs/boomdrive.log"
      && agent.StandardErrorPath == "/Users/alice/Library/Logs/boomdrive.log"
    ) "the agent does not log to /Users/alice/Library/Logs/boomdrive.log";

  "The agent waits for the Nix store" =
    let
      line = lineOf base;
      compares = "if [ \"$(/bin/cat '/Library/Application Support/Boomdrive/boomdrive.source' 2>/dev/null)\" = ${program} ]; ";
    in
    t.expect (lib.hasPrefix "/bin/wait4path /nix/store && " line) "the agent's line does not wait for /nix/store first: ${line}"
    ++ t.expect (lib.hasInfix compares line) "the agent's line does not compare boomdrive.source with the package's bin/boomdrive: ${line}"
    ++ t.expect (lib.hasInfix "then exec '/Library/Application Support/Boomdrive/boomdrive' run --config ${fileOf' base}; " line) "the agent's line does not run the signed copy where boomdrive.source names its package: ${line}"
    ++ t.expect (lib.hasInfix "else exec ${program} run --config ${fileOf' base}; fi" line) "the agent's line does not run the package's runner otherwise: ${line}";

  "The signing step" =
    t.expect (lib.hasInfix signing (extraOf base)) "extraActivation runs no `${signing}`: ${extraOf base}"
    ++ t.expect (lib.hasInfix "activate.sh sign /Library/Keychains/System.keychain '/Library/Application Support/Boomdrive' ${plain (lib.getExe' base.config.services.flume.package "flume")}" (extraOf base)) "extraActivation does not sign Flume's copy beside the runner's: ${extraOf base}"
    ++ t.expect (!signsRunner (postOf base)) "postActivation signs the runner";

  "No signing with the switch off" =
    t.expect (t.failures off == [ ]) "a system with the switch off fails: ${toString (t.failures off)}"
    ++ t.expect (!signsRunner (extraOf off)) "extraActivation signs the runner with the switch off";

  "The activation links the file" =
    let
      link = plain "sudo --user=alice -- /usr/bin/env HOME=/Users/alice \\\n  /bin/sh ${../modules/host-activate.sh} link ${fileOf' base} || true";
    in
    t.expect (lib.hasInfix link (postOf base)) "postActivation runs no `${link}`: ${postOf base}";

  "Imported with the switch off" =
    t.expect (
      !(off.config.launchd.user.agents ? boomdrive)
    ) "the system declares the agent boomdrive with the switch off"
    ++ t.expect (
      !lib.hasInfix "host-activate.sh link" (postOf off)
    ) "the activation links the runner's file with the switch off"
    ++
      t.expect
        (builtins.elem (off.config.services.flume.settings.streams or null) [
          null
          { }
        ])
        "Flume's settings hold the streams ${
          builtins.toJSON (off.config.services.flume.settings.streams or { })
        } with the switch off"
    ++ t.expect (
      !builtins.elem program (map (p: plain "${p}/bin/boomdrive") off.config.environment.systemPackages)
    ) "the system profile holds the runner with the switch off";
}

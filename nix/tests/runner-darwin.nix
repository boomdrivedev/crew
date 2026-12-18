# The host-runner spec's cases on nix-darwin (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa), by
# the made-up fleet's names: in a system of boomdrive-crew with the set's
# switch on, alice the primary user at /Users/alice as host-a, a host's
# settings of the runner's options evaluate as Boomdrive v0.49.2's module
# took them; the module of the Boomdrive release the flake locks, alone,
# declares none; no agent `boomdrive` is declared, nothing signs or links
# a runner's file, and no runner is in the profile, with the switch on or
# off; the activation removes crew's old link of the runner's file; and
# with the switch off Flume is given no stream of the accounts' drives.
t:
let
  inherit (t) lib;
  plain = builtins.unsafeDiscardStringContext;

  base = t.runnerDarwin [ ];
  program = plain "${t.inputs.boomdrive.packages.aarch64-darwin.boomdrive}/bin/boomdrive";

  extraOf = evaluated: plain evaluated.config.system.activationScripts.extraActivation.text;
  postOf = evaluated: plain evaluated.config.system.activationScripts.postActivation.text;
  profileOf = evaluated: map (p: plain "${p}") evaluated.config.environment.systemPackages;

  # A host's settings of the runner's options, as one gave them to Boomdrive
  # v0.49.2's module: two accounts, a drive's machine and stream, and the
  # repository root.
  settled = t.runnerDarwin [
    {
      services.boomdrive = {
        accounts = {
          own.drives.home = {
            machine = "host-a";
            stream.name = "own-home";
            repositories.birch = [ "tool" ];
          };
          work.drives.garden.repositories.alder = [ "site" ];
        };
        settings.repository_root = "~/Code";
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

  # Nothing of a runner's in a system: no agent, no signing or link of a
  # runner's file, and no runner in the profile.
  runsNone =
    named: evaluated:
    t.expect (
      !(evaluated.config.launchd.user.agents ? boomdrive)
    ) "${named}: the system declares the agent boomdrive"
    ++ t.expect (
      !lib.hasInfix program (extraOf evaluated + postOf evaluated)
    ) "${named}: the activation signs or runs the runner"
    ++ t.expect (
      !lib.hasInfix "host-activate.sh link" (postOf evaluated)
    ) "${named}: the activation links the runner's file"
    ++ t.expect (
      !builtins.elem (plain "${t.inputs.boomdrive.packages.aarch64-darwin.boomdrive}") (
        profileOf evaluated
      )
    ) "${named}: the system profile holds Boomdrive's packages.aarch64-darwin.boomdrive";
in
{
  "A runner host's settings" =
    t.expect (
      t.failures settled == [ ]
    ) "the runner host's settings fail: ${toString (t.failures settled)}"
    ++ t.expect (
      !lib.any (lib.hasInfix "is read by nothing") settled.config.warnings
    ) "the runner host's settings warn: ${toString settled.config.warnings}"
    ++ t.expect (builtins.tryEval settled.system.drvPath).success "the runner host's system does not evaluate";

  "Boomdrive's module alone" =
    t.expect (
      !(alone.options.services.boomdrive ? accounts)
    ) "Boomdrive's module alone declares services.boomdrive.accounts"
    ++ t.expect (
      base.options.services.boomdrive ? accounts
    ) "boomdrive-crew declares no services.boomdrive.accounts";

  "Imported with the switch on" =
    t.expect (t.failures base == [ ]) "the system fails: ${toString (t.failures base)}"
    ++ runsNone "the switch on" base;

  "The activation removes crew's old link" =
    let
      unlink = plain "sudo --user=alice -- /usr/bin/env HOME=/Users/alice \\\n  /bin/sh ${../modules/host-activate.sh} unlink || true";
    in
    t.expect (lib.hasInfix unlink (postOf base)) "postActivation runs no `${unlink}`: ${postOf base}";

  "Flume's copy is still signed" =
    t.expect (lib.hasInfix "activate.sh sign /Library/Keychains/System.keychain '/Library/Application Support/Boomdrive' ${plain (lib.getExe' base.config.services.flume.package "flume")}" (extraOf base)) "extraActivation does not sign Flume's copy: ${extraOf base}";

  "Imported with the switch off" =
    t.expect (t.failures off == [ ]) "a system with the switch off fails: ${toString (t.failures off)}"
    ++ runsNone "the switch off" off
    ++
      t.expect
        (builtins.elem (off.config.services.flume.settings.streams or null) [
          null
          { }
        ])
        "Flume's settings hold the streams ${
          builtins.toJSON (off.config.services.flume.settings.streams or { })
        } with the switch off";
}

# The crew-flake spec's host module on NixOS: nixosModules.boomdrive-crew
# evaluated in the made-up developer's system of x86_64-linux, alice a
# normal user and the set's user, as host-b, with the drive elm
# (nix/tests/settings.nix `developer`): it evaluates, its teams file names
# this host and alice's folder, the Boomdrive folder /home/alice/Boomdrive,
# the repository root, the drive's account with no control plane and no
# `cloud_id`, one crew, the companions, no option of
# Plannotator's, a host's own Plannotator, the profile, and the two user
# services, run for crew's user, the set's user as the runner's module
# gives it.
t:
let
  inherit (t) lib;
  render = import ../modules/json.nix { inherit lib; };

  base = t.developerNixos { };
  inherit (base) config pkgs;
  inherit (base._module.args) utils;

  # Compared as text: a regular expression may not hold a store path.
  plain = builtins.unsafeDiscardStringContext;
  teams = builtins.fromJSON (render config.services.crew.settings);
  drive = lib.head teams.drives;

  profile = config.environment.systemPackages;
  named = name: lib.filter (p: lib.getName p == name) profile;

  # The developer's NixOS machine with a Plannotator of the host's own in
  # its profile.
  ownPlannotator = t.developerNixos (
    { pkgs, ... }:
    {
      environment.systemPackages = [ (pkgs.writeShellScriptBin "plannotator" "") ];
    }
  );
  ownPlannotators = lib.filter (
    p: lib.getName p == "plannotator"
  ) ownPlannotator.config.environment.systemPackages;

  service = name: config.systemd.user.services.${name};
  lineOf = name: plain (service name).serviceConfig.ExecStart;
  # A line as the module gives systemd one.
  line = words: plain (utils.escapeSystemdExecArgs words);
  crew = "${config.services.crew.package}/bin/crew";

  # What a user service of alice's alone, wanted by her default target,
  # fails.
  alices =
    name:
    t.expect (
      (service name).wantedBy == [ "default.target" ]
    ) "${name} is not wanted by the user's default target"
    ++ t.expect (
      ((service name).unitConfig.ConditionUser or null) == "alice"
    ) "${name} is not conditioned on the user alice"
    ++ t.expect (lib.hasInfix "/run/current-system/sw/bin" (
      (service name).environment.PATH or ""
    )) "${name}'s PATH holds no system profile";
in
{
  "A developer's NixOS machine" =
    t.expect (t.failures base == [ ]) "the system fails: ${toString (t.failures base)}"
    ++ t.expect (builtins.tryEval config.system.build.toplevel.drvPath).success "the system's toplevel does not evaluate";

  "The teams file on NixOS" =
    t.expect (
      teams.hosts == {
        host-b = {
          ssh = "host-b";
          kind = "nixos";
        };
      }
    ) "the file's hosts are not host-b of kind nixos alone"
    ++
      t.expect (config.services.boomdrive.settings.repository_root == "/home/alice/Boomdrive")
        "the runner's repository root is ${toString config.services.boomdrive.settings.repository_root}, not /home/alice/Boomdrive"
    ++ t.expect (
      drive.folder == "/home/alice/Boomdrive"
    ) "the drive elm's folder is ${drive.folder}, not /home/alice/Boomdrive"
    ++ t.expect (
      teams.consoles == { elm = "/home/alice/Boomdrive"; }
    ) "the console of elm is not /home/alice/Boomdrive"
    ++ t.expect (drive.machine == "host-b") "the drive elm runs on ${drive.machine}, not host-b"
    ++ t.expect (lib.all (kept: lib.hasPrefix "/home/alice/Boomdrive/" kept.checkout) (
      builtins.attrValues teams.repositories
    )) "a kept repository's checkout is not under /home/alice/Boomdrive";

  "The drive's account on NixOS" =
    let
      inherit (config.services.boomdrive) accounts;
    in
    t.expect config.services.boomdrive.enable "services.boomdrive.enable is false"
    ++ t.expect (
      builtins.attrNames accounts == [ "elm" ]
    ) "services.boomdrive.accounts names ${toString (builtins.attrNames accounts)}, not elm alone"
    ++ lib.optionals (accounts ? elm) (
      t.expect (accounts.elm.control_plane == null)
        "the account's control plane is ${toString accounts.elm.control_plane}, which only the runner read"
      ++
        t.expect (accounts.elm.state_repository == "alice/crew-state")
          "the account's state repository is ${toString accounts.elm.state_repository}, not alice/crew-state"
      ++
        t.expect ((accounts.elm.drives.elm.cloud_id or null) == null)
          "the drive elm names cloud_id ${
            toString (accounts.elm.drives.elm.cloud_id or null)
          }, which only the runner read"
    )
    ++ t.expect (
      !lib.any (lib.hasInfix "is read by nothing") config.warnings
    ) "the developer's NixOS machine warns: ${toString config.warnings}";

  "One crew on NixOS" =
    t.expect (
      config.services.crew.package.drvPath == t.outputs.packages.x86_64-linux.crew.drvPath
    ) "services.crew.package is not packages.x86_64-linux.crew"
    ++
      t.expect
        (
          map (p: p.drvPath) (named "crew") == [
            config.services.crew.package.drvPath
          ]
        )
        "the system profile holds ${toString (builtins.length (named "crew"))} packages named crew, not services.crew.package alone";

  "Crew's companions on NixOS" =
    t.expect config.services.boomdrive.enable "services.boomdrive.enable is false"
    ++ t.expect config.services.boomdrive.pendingyou.enable "services.boomdrive.pendingyou.enable is false"
    ++ t.expect config.services.boomdrive.portless.enable "services.boomdrive.portless.enable is false"
    ++ t.expect config.services.flume.enable "services.flume.enable is false"
    ++ t.expect config.services.sluice.enable "services.sluice.enable is false";

  "No option of Plannotator's on NixOS" =
    t.expect (
      !(base.options.services.boomdrive ? plannotator)
    ) "services.boomdrive declares plannotator"
    ++ t.expect (
      !(base.options.services.boomdrive ? plannotator-tui)
    ) "services.boomdrive declares plannotator-tui";

  "A host's own Plannotator on NixOS" =
    t.expect (
      t.failures ownPlannotator == [ ]
    ) "the system with its own Plannotator fails: ${toString (t.failures ownPlannotator)}"
    ++ t.expect (builtins.tryEval ownPlannotator.config.system.build.toplevel.drvPath).success "the system with its own Plannotator does not evaluate"
    ++
      t.expect (builtins.length ownPlannotators == 1)
        "the system profile holds ${toString (builtins.length ownPlannotators)} packages named plannotator, not the host's own alone";

  "The profile on NixOS" =
    t.expect (named "recutils" != [ ]) "the system profile holds no recutils, whose recsel agents run"
    ++
      t.expect (map lib.getVersion (named "crit") == [ t.critTested ])
        "the system profile holds crit [${toString (map lib.getVersion (named "crit"))}], not crit ${t.critTested} alone, the one tests/stubs/crit behaves as";

  # services.crew.user is the set's user, alice, as the runner's module
  # gives it: the developer's system gives none of crew's own.
  "crew's follower on NixOS" =
    t.expect (
      config.services.crew.user == "alice"
    ) "services.crew.user is ${config.services.crew.user}, not the set's user alice"
    ++ t.expect (
      lineOf "crew-follow" == line [
        crew
        "_follow"
      ]
    ) "crew-follow runs `${lineOf "crew-follow"}`, not the crew package's bin/crew _follow"
    ++ t.expect (
      ((service "crew-follow").serviceConfig.Restart or null) == "always"
    ) "crew-follow is not restarted whenever it ends"
    ++ alices "crew-follow";

  "crew's revive on NixOS" =
    t.expect (
      lineOf "crew-revive" == line [
        pkgs.runtimeShell
        "${../modules/revive.sh}"
        "${pkgs.jq}/bin/jq"
        "elm"
      ]
    ) "crew-revive runs `${lineOf "crew-revive"}`, not the revive script with the session elm"
    ++ t.expect (
      ((service "crew-revive").serviceConfig.Type or null) == "oneshot"
    ) "crew-revive is no oneshot"
    ++ t.expect (
      !((service "crew-revive") ? startAt) || (service "crew-revive").startAt == [ ]
    ) "crew-revive runs on a timer"
    ++ alices "crew-revive";
}

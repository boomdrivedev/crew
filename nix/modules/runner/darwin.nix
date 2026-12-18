# The runner's options' nix-darwin module, which boomdrive-crew imports after
# Boomdrive's set module (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa,
# a-host-has-no-runner). crew's flake runs and installs no runner: crew
# carries each drive's requests into Flume itself, on the drive's machine,
# by crew's follower (request-carry), so this module declares no agent, no
# runner's file, no link of it, no signing of a runner's copy and no
# runner's package; nix-darwin unloads the agent `boomdrive` an earlier
# configuration declared, since the system no longer declares it. What
# stays, under the set's switch, `services.boomdrive.enable`: options.nix
# declares the accounts and the repository root, drives.nix gives Flume's
# module each drive's stream, clones.nix declares each kept repository's
# clone, sources.nix declares crew's source to Flume's module,
# crew-drives.nix gives crew's module each drive's machine and its
# account's state repository, and launcher.nix gives the launcher an entry
# for each drive of this host. The module declares `dataDir`, the folder
# Boomdrive's runner kept its clones in, `.local/share/boomdrive` under the
# primary user's home (data-dir.nix), read-only, read wherever a host
# names the folder or a clone's, and set by none. With crew's module on,
# the module gives crew's kept repositories,
# `services.crew.settings.repositories`, one entry for each address of
# `cloneDirs`, its `dir` the clone's folder and its `checkout` the view
# under the primary user's home (kept.nix), at the module's own priority,
# so a host writes none. After Boomdrive's own steps, the activation
# removes, as the primary user, the link crew's flake made of the runner's
# file, `~/.config/boomdrive/config.toml`, where it still links into the
# store, by crew's host-activate.sh `unlink`. Given `boomdrive`, crew's
# flake's input.
{ boomdrive }:
{
  config,
  lib,
  ...
}:
let
  cfg = config.services.boomdrive;
  dataDirOf = import ./data-dir.nix { inherit lib; };
  keptOf = import ./kept.nix { inherit lib; };

  user = config.system.primaryUser;
  home = if user == null then null else config.users.users.${user}.home or null;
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
    defaultText = lib.literalMD "`.local/share/boomdrive` under the primary user's home, `users.users.\${config.system.primaryUser}.home`";
    description = ''
      The folder Boomdrive's runner kept its clones in, `.local/share/boomdrive`
      under the primary user's home. It is read-only: a host reads it
      wherever it names the folder, a clone's folder in it being
      `services.boomdrive.cloneDirs`'s, and sets it nowhere.
    '';
  };

  config = lib.mkIf cfg.enable {
    # crew's kept repositories, where crew's module is on and the host
    # keeps a repository.
    services.crew.settings.repositories =
      lib.mkIf (config.services.crew.enable && cfg.cloneDirs != { })
        (keptOf {
          inherit (cfg) cloneDirs;
          inherit home;
          root = cfg.settings.repository_root;
        });

    system = {
      requiresPrimaryUser = [ "services.boomdrive.enable" ];

      # After Boomdrive's own steps. Activation runs as root, with root's
      # HOME, so the step runs as the primary user under their own home. A
      # step that fails says why and stops nothing else.
      activationScripts.postActivation.text = lib.mkAfter ''
        sudo --user=${lib.escapeShellArg user} -- /usr/bin/env HOME=${lib.escapeShellArg home} \
          /bin/sh ${../host-activate.sh} unlink || true
      '';
    };
  };
}

# portless, which gives each worktree's dev server a `.localhost` address
# and whose routes crew's board reads, which boomdrive-crew installs on
# both platforms (Boom: a-host-that-runs-crew-takes-the-boomdrive-crew-flake):
# the switch and package of Boomdrive v0.49.2's nix/modules/apps.nix,
# carried at the same paths and defaults, since Boomdrive v0.55.12's set
# declares neither. `services.boomdrive.portless.enable` is on by default
# where the set's switch, `services.boomdrive.enable`, is, a host's own
# value winning, and portless's package, crew's flake's for the host's
# system by default, goes in the system profile wherever it is on; a
# host's own replaces it, and `null` installs none. The module starts no
# proxy of portless's and trusts no certificate of its, which are the
# person's. Given `packages`, crew's flake's.
{ packages }:
{
  config,
  lib,
  pkgs,
  ...
}:
let
  cfg = config.services.boomdrive.portless;
  inherit (pkgs.stdenv.hostPlatform) system;
in
{
  options.services.boomdrive.portless = {
    enable = lib.mkOption {
      type = lib.types.bool;
      default = config.services.boomdrive.enable;
      defaultText = lib.literalExpression "config.services.boomdrive.enable";
      description = "Whether to install portless, its `package`, with the set's switch or without: on by default where `services.boomdrive.enable` is, so a host without it turns it on here, and off installs none of it.";
    };
    package = lib.mkOption {
      type = lib.types.nullOr lib.types.package;
      default =
        packages.${system}.portless
          or (throw "crew's flake gives no portless for ${system}: it gives packages for ${lib.concatStringsSep ", " (builtins.attrNames packages)}");
      defaultText = lib.literalExpression "crew.packages.\${pkgs.stdenv.hostPlatform.system}.portless";
      description = "portless, which gives each worktree's dev server a `.localhost` address and whose routes crew's board reads, installed where `services.boomdrive.portless.enable` is on; a host's own replaces it, and `null` installs none. Its proxy and the trust of its certificate authority are the person's: `portless service install` or a first `portless run` at a terminal, and `portless trust`.";
    };
  };

  config = lib.mkIf cfg.enable {
    environment.systemPackages = lib.optional (cfg.package != null) cfg.package;
  };
}

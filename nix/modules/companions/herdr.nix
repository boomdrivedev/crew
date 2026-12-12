# The companion's herdr plugin, which boomdrive-crew adds to Boomdrive's
# list on both platforms (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake): Pending You for
# Herdr where Pending You's switch is on with a package, which runs the
# launcher in Pending You's folder, and no other. It joins
# `services.boomdrive.herdr.plugins`, Boomdrive's option, after the set's
# own plugins, as Boomdrive v0.49.2's default ordered them: at the option's
# default priority, so the module's list merges with Boomdrive's default,
# and a host's plain list replaces both. Boomdrive's activation links it
# with herdr's own command. Given `packages`, crew's flake's.
{ packages }:
{
  config,
  lib,
  pkgs,
  ...
}:
let
  inherit (config.services.boomdrive) pendingyou;
in
{
  config.services.boomdrive.herdr.plugins = lib.mkOptionDefault (
    lib.mkAfter (
      lib.optional (
        pendingyou.enable && pendingyou.package != null
      ) packages.${pkgs.stdenv.hostPlatform.system}.pendingyou-herdr-plugin
    )
  );
}

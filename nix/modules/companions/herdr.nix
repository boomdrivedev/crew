# The companions' herdr plugins, which boomdrive-crew adds to Boomdrive's
# list on both platforms (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake): Pending You for
# Herdr where Pending You's switch is on with a package, which runs the
# launcher in Pending You's folder, and Annotate where plannotator-tui's is
# on with a package, its bin holding the profile's plannotator-tui, crew's
# flake's build of it made with the host's own where the host gives one.
# They join `services.boomdrive.herdr.plugins`, Boomdrive's option, after
# the set's own plugins, as Boomdrive v0.49.2's default ordered them: at
# the option's default priority, so the module's list merges with
# Boomdrive's default, and a host's plain list replaces both. Boomdrive's
# activation links each with herdr's own command. Given `packages`, crew's
# flake's.
{ packages }:
{
  config,
  lib,
  pkgs,
  ...
}:
let
  cfg = config.services.boomdrive;
  flake = packages.${pkgs.stdenv.hostPlatform.system};

  # A companion the host installs: its switch on, with a package.
  installs = companion: cfg.${companion}.enable && cfg.${companion}.package != null;

  # Annotate holding the profile's plannotator-tui.
  annotate =
    if cfg.plannotator-tui.package == flake.plannotator-tui then
      flake.plannotator-herdr-plugin
    else
      flake.plannotator-herdr-plugin.override { plannotator-tui = cfg.plannotator-tui.package; };
in
{
  config.services.boomdrive.herdr.plugins = lib.mkOptionDefault (
    lib.mkAfter (
      lib.optional (installs "pendingyou") flake.pendingyou-herdr-plugin
      ++ lib.optional (installs "plannotator-tui") annotate
    )
  );
}

# The Boomdrive launcher's entries for the drives of this host, which
# boomdrive-crew imports on both platforms (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa): the drive entries
# of Boomdrive v0.49.2's nix/modules/apps.nix, carried, since Boomdrive
# v0.64.1's launcher is the set's own with `Default stream` alone, and a
# drive gives Flume its stream only where the runner runs (drives.nix).
# With the set's switch on and a drive of this host, the launcher is the
# set's made for this host's drives, by its override: each drive of this
# host, in the order of the drives' names, which are given once on the
# host, is an entry opening its stream's own session, the stream's
# `session` in Flume's settings (Flume's 107 and 186), else the stream's
# name, beside `Default stream`; a drive of another machine has none. It
# is given by `lib.mkDefault`, so a launcher the host gives wins. Given
# `boomdrive`, crew's flake's input, whose launcher it overrides.
#
# crew's flake runs no runner: crew carries each drive's requests into
# Flume itself (Boom: a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa).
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
  inherit (import ./accounts.nix { inherit lib; }) drivesOf hereOf;

  # This host, as crew names it, whether or not crew is on; null where it
  # is not set, as drives.nix reads it.
  host = if options.services.crew.host.isDefined then config.services.crew.host else null;

  # A drive's stream's own session, as Flume names it: its `session` in
  # Flume's settings where that is set, else the stream's name.
  streams = config.services.flume.settings.streams or null;
  sessionOf =
    drive:
    let
      named = if streams == null then null else streams.${drive.stream.name}.session or null;
    in
    if named == null then drive.stream.name else named;

  # The launcher's entries: each drive of this host, in the order of the
  # drives' names.
  entries = lib.sort (a: b: a.drive < b.drive) (
    map (drive: {
      drive = drive.name;
      session = sessionOf drive;
    }) (hereOf host (drivesOf cfg.accounts))
  );
in
{
  config = lib.mkIf (cfg.enable && entries != [ ]) {
    services.boomdrive.launcher.package = lib.mkDefault (
      boomdrive.packages.${pkgs.stdenv.hostPlatform.system}.boomdrive-launcher.override {
        drives = entries;
      }
    );
  };
}

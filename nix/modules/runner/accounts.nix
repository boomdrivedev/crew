# What services.boomdrive.accounts gives the others, the one place that
# reads it, so both platforms read one list of drives: Boomdrive v0.49.2's
# nix/modules/accounts.nix, unchanged but for these words, which crew's
# runner module carries since Boomdrive's set holds no runner (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa, a-host-has-no-runner; Boomdrive's change
# each-repository-is-named-once-by-its-owner, Decision 1; its record 0028).
# `drivesOf` lists each drive, in the accounts' and then the drives' name
# order, as `{ account, name, machine, stream, control_plane,
# state_repository, addresses }`, each carrying its account's control
# plane and crew state repository, each null where the account names none
# (Boomdrive's records 0032 and 0054), its addresses `<owner>/<name>`, owner
# by owner in the order of the owners' names, each owner's names in the
# order given: nix keeps no order of an attribute set's names, so the
# owners' names give it. `hereOf host` keeps the drives of this host, those
# that name no machine or name `host`, which Flume's streams and the
# launcher's entries are both made from (Boomdrive's change
# each-drive-opens-from-the-launcher, Decision 5). `crewDrivesOf host
# drives` gives, by the drive's name, each drive under an account that
# names its crew state repository as `{ machine, state }`: its machine, or
# `host` where it names none, and its account's state repository, which
# crew-drives.nix gives each drive crew's settings set up, and no other
# (Boomdrive's record 0032 as amended on 2026-11-18). `drivesOf` carries
# no `cloud_id`, which only the runner's file read, and crew's flake writes
# no runner's file (a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa).
#
# crew's flake runs no runner: crew carries each drive's requests into
# Flume itself (Boom: a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa).
{ lib }:
let
  addressesOf =
    drive:
    lib.concatLists (lib.mapAttrsToList (owner: map (name: "${owner}/${name}")) drive.repositories);
in
{
  drivesOf =
    accounts:
    lib.concatLists (
      lib.mapAttrsToList (
        account:
        {
          drives,
          control_plane ? null,
          state_repository ? null,
          ...
        }:
        lib.mapAttrsToList (name: drive: {
          inherit
            account
            name
            control_plane
            state_repository
            ;
          inherit (drive) machine stream;
          addresses = addressesOf drive;
        }) drives
      ) accounts
    );

  # What crew-drives.nix gives each drive crew's settings set up, by the
  # drive's name: its machine, `host` where the drive names none, and its
  # account's crew state repository as its `state`, of the drives under an
  # account that names one (Boomdrive's record 0032 as amended on 2026-11-18).
  crewDrivesOf =
    host: drives:
    lib.listToAttrs (
      map (
        drive:
        lib.nameValuePair drive.name {
          machine = if drive.machine == null then host else drive.machine;
          state = drive.state_repository;
        }
      ) (lib.filter (drive: drive.state_repository != null) drives)
    );

  # The drives of this host: those that name no machine, or `host`, this
  # host's name as services.crew.host gives it, null where it is not set.
  hereOf = host: lib.filter (drive: drive.machine == null || drive.machine == host);
}

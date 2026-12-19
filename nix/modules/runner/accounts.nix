# What services.boomdrive.accounts gives the others, the one place that
# reads it, so both platforms render one text: Boomdrive v0.49.2's
# nix/modules/accounts.nix, unchanged but for these words, which crew's
# runner module carries since Boomdrive's set holds no runner (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake, a-host-has-no-runner; Boomdrive's change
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
# (Boomdrive's record 0032 as amended on 2026-11-18). `fileOf` is the table
# the runner's file is rendered from: `settings`, with `accounts` from
# `accounts`, every account's `drives` and every drive's `repositories`
# always written, a drive's `cloud_id` where it names one
# (a-launch-goes-to-the-cloud-drive-its-repositorys-drive-names), and an
# account's `control_plane` where it names one (Boomdrive's record 0054). A
# drive's stream and machine are the modules' options, never keys of the
# runner's file (Boomdrive's core.5); `drivesOf` carries no `cloud_id`,
# which only the runner reads.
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

  fileOf =
    cfg:
    cfg.settings
    // {
      accounts = lib.mapAttrs (
        _: account:
        {
          drives = lib.mapAttrs (
            _: drive:
            {
              repositories = addressesOf drive;
            }
            // lib.optionalAttrs ((drive.cloud_id or null) != null) {
              inherit (drive) cloud_id;
            }
          ) account.drives;
        }
        // lib.optionalAttrs ((account.control_plane or null) != null) {
          inherit (account) control_plane;
        }
      ) cfg.accounts;
    };
}

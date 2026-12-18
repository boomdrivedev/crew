# The options both of crew's runner modules share, at the paths and types
# Boomdrive v0.49.2's nix/modules/options.nix declared them, since
# Boomdrive's set holds no runner and declares none of them (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa,
# a-host-has-no-runner). crew's flake runs and installs no runner: crew
# carries each drive's requests into Flume itself (request-carry), so the
# runner's package and its agent's log are no options, and a host that sets
# `package` or `logFile` fails evaluation, naming it and saying so.
# `enable` and, on NixOS, `user` stay Boomdrive's module's, the set's
# switch and the set's user, and are not declared again. `accounts` names
# the host's accounts, each account's crew state repository and its
# drives, each drive's machine and stream and its repositories by owner
# (Boomdrive's records 0028 and 0032): a drive's stream and machine are
# given to Flume's module (drives.nix), each drive's machine and its
# account's state repository to crew's drive of its name where crew's
# settings set it up (crew-drives.nix), each kept repository its clone's
# folder (clones.nix), and each drive of this host a launcher's entry
# (launcher.nix). An account and a drive hold no key the module does not
# declare, so one fails evaluation. `settings` is free-form, as the
# runner's file was, and holds the repository root, `repository_root`,
# each kept repository's view's base. A key of `settings` but
# `repository_root` and a drive's `cloud_id`, each of which only the
# runner's file read, is said in a warning as read by nothing, so a host's
# configuration that names one still evaluates and its operator sees what
# to remove. Where the set's switch is on, a repository that is no
# `<owner>/<name>`, one drive's name under two accounts, one repository in
# two drives, and, where an account names crew as its control plane, a
# drive crew's settings set up that no account names each fail
# evaluation, as do an account naming crew with a drive crew's settings
# set up and no state repository. An account's `control_plane` is read by
# those two checks alone: a host that writes its own accounts names crew
# where they hold, and boomdrive-crew's host module names no control
# plane, since it gives every drive of crew's settings an account with the
# host's state repository.
{
  config,
  lib,
  ...
}:
let
  inherit (lib) mkOption types;
  cfg = config.services.boomdrive;
  toml = types.attrsOf types.anything;

  unset =
    type: description:
    mkOption {
      type = types.nullOr type;
      default = null;
      inherit description;
    };

  # A drive's stream, which Flume's module is given (drives.nix): its name,
  # its room, its priority and the agents each label is owed, Boomdrive's
  # record 0028's keys, with that record's room and shares by default, each named
  # and ranged as Flume's own option is (flume record 0063). Each default
  # label's share is the module's own default, so a drive that sets
  # another label, or one of these, keeps the rest; a label's `owed` has
  # none of its own. Any other key of a stream, a label's `reserved` among
  # them, is Flume's own option, services.flume.settings.streams.<stream>.
  # A label's `reserve`, Flume's word before `owed`, is no option of the
  # drive's: setting it fails evaluation, naming `owed` (drives.nix).
  stream =
    drive:
    types.submodule {
      options = {
        name = mkOption {
          type = types.nonEmptyStr;
          default = drive;
          defaultText = lib.literalMD "the drive's name";
          description = "The name of the drive's stream in Flume, which each of the drive's repositories runs in.";
        };
        agents = mkOption {
          type = types.ints.positive;
          default = 4;
          description = "The stream's agents running at once, Flume's `agents`, a whole number from 1; it holds what its labels are owed together.";
        };
        priority = unset types.int "The stream's priority, Flume's `priority`; Flume's own where unset.";
        labels = mkOption {
          type = types.attrsOf (
            types.submodule {
              options = {
                owed = mkOption {
                  type = types.ints.unsigned;
                  description = "The stream's agents the label's places are first in line for, Flume's `owed`, a whole number of agents from 0, lent while the label has nothing waiting.";
                };
                reserve = mkOption {
                  type = types.nullOr types.unspecified;
                  default = null;
                  visible = false;
                  description = "Flume's word before `owed`, which fails evaluation, naming `owed`.";
                };
              };
            }
          );
          default = { };
          description = "The agents of the stream each label is owed; `operation` 1 and `planning` 2 unless the drive gives its own.";
        };
      };
      config.labels = {
        operation.owed = lib.mkDefault 1;
        planning.owed = lib.mkDefault 2;
      };
    };

  # A drive: its machine, its stream, its repositories by owner and the
  # `cloud_id` only the runner read, and nothing else, so a key the module
  # does not declare fails evaluation, naming its option (Boomdrive's
  # core.5).
  drive = types.submodule (
    { name, ... }:
    {
      options = {
        machine = unset (types.strMatching "[a-z0-9][a-z0-9-]*") "The host the drive's work runs on, as `hostname -s` names it; this host, `services.crew.host`, where unset. A drive of another host gives Flume nothing, and this host keeps its repositories to read. With crew's module on, crew's drive of this name, where crew's settings set it up, is given it as its `machine` (Boomdrive's record 0032 as amended on 2026-11-18).";
        stream = mkOption {
          type = stream name;
          default = { };
          description = "The drive's stream in Flume.";
        };
        repositories = mkOption {
          type = types.attrsOf (types.listOf (types.strMatching "[A-Za-z0-9._-]+"));
          default = { };
          example = lib.literalExpression ''{ boomdrivedev = [ "flume" "sluice" ]; }'';
          description = "Each repository the drive keeps, by its owner, the names of the owner's repositories in the order kept; a repository belongs to one drive.";
        };
        cloud_id = unset types.nonEmptyStr "The id of the drive's drive in the cloud, which only the runner's file read: read by nothing now, and said so in a warning. crew's teams file names a cloud drive's `cloud_id` itself, and crew's carry reads the drive a launch goes to from it and the host's `host.toml` files.";
      };
    }
  );

  # An account: its drives, its crew state repository, and its control
  # plane, under which crew's drives are checked against the accounts
  # (Boomdrive's records 0028, 0032 and 0054).
  account = types.submodule {
    options = {
      drives = mkOption {
        type = types.attrsOf drive;
        default = { };
        description = "Each of the account's drives by its name, which is given once on the host: one account's body of work.";
      };
      control_plane =
        unset
          (types.enum [
            "crew"
            "hosted"
          ])
          "The account's control plane, which the runner's file named: where it is `crew`, each drive crew's settings set up is named under an account, and an account holding one names its state repository, else evaluation fails. crew carries each drive's requests itself (request-carry).";
      state_repository = unset (types.strMatching "[A-Za-z0-9-]+/[A-Za-z0-9._-]+") "The account's crew state repository, `<owner>/<name>`, whose branch `<drive>/main` holds each of its drives' plan and run record: given to each drive of the account that crew's settings set up; none where unset, and the account's drives give crew nothing.";
    };
  };

  # crew's module as the host sets it, off where the system declares none,
  # as options.nix evaluated alone does.
  crew = config.services.crew or { enable = false; };

  # Each drive of the accounts, and each address of theirs that is no
  # GitHub repository's: an attribute set's names, the owners, take no
  # type.
  inherit (import ./accounts.nix { inherit lib; }) drivesOf;
  drives = drivesOf cfg.accounts;
  addresses = lib.concatMap (drive: drive.addresses) drives;
  noRepository = lib.filter (
    address: builtins.match "[A-Za-z0-9-]+/[A-Za-z0-9._-]+" address == null
  ) addresses;

  # What is given more than once, each by what gives it: a drive's name by
  # its accounts, and an address by its drives, a drive named again for
  # each time it keeps the address.
  twice =
    pairs:
    lib.filterAttrs (_: givers: lib.length givers > 1) (
      lib.mapAttrs (_: map (pair: pair.by)) (lib.groupBy (pair: pair.what) pairs)
    );
  said = givers: lib.concatStringsSep " and " givers;
  drivesTwice = twice (
    map (drive: {
      what = drive.name;
      by = drive.account;
    }) drives
  );
  addressesTwice = twice (
    lib.concatMap (
      drive:
      map (address: {
        what = address;
        by = drive.name;
      }) drive.addresses
    ) drives
  );

  # Whether an account names crew as its control plane, under which crew's
  # drives are checked against the accounts (Boomdrive's record 0054).
  crewPlane = lib.any (account: account.control_plane == "crew") (lib.attrValues cfg.accounts);

  # Under crew, the accounts that name crew and no state repository and
  # hold a drive crew's settings set up, and the drives crew's settings set
  # up that no account names, read only where crew's module is on
  # (Boomdrive's record 0032 as amended on 2026-11-18).
  stateless = lib.attrNames (
    lib.filterAttrs (
      _: account:
      account.control_plane == "crew"
      && account.state_repository == null
      && lib.any (drive: crew.settings.drives ? ${drive}) (lib.attrNames account.drives)
    ) cfg.accounts
  );
  unnamed = lib.subtractLists (map (drive: drive.name) drives) (lib.attrNames crew.settings.drives);

  # What only the runner's file read, each by its option's path: each key
  # of `settings` but `repository_root`, and each drive's `cloud_id`, where
  # the host gives it.
  readByNothing =
    map (key: "services.boomdrive.settings.${key}") (
      lib.attrNames (lib.filterAttrs (key: value: key != "repository_root" && value != null) cfg.settings)
    )
    ++ lib.concatLists (
      lib.mapAttrsToList (
        name: account:
        lib.concatLists (
          lib.mapAttrsToList (
            drive: given:
            lib.optional (given.cloud_id != null) "services.boomdrive.accounts.${name}.drives.${drive}.cloud_id"
          ) account.drives
        )
      ) cfg.accounts
    );
  carried = "crew's flake runs and installs no runner, and crew carries each drive's requests into Flume itself (a-host-that-runs-crew-takes-the-boomdrive-crew-flake)";
in
{
  imports = [
    (lib.mkRemovedOptionModule [ "services" "boomdrive" "package" ] "${carried}.")
    (lib.mkRemovedOptionModule [ "services" "boomdrive" "logFile" ] "${carried}.")
  ];

  options.services.boomdrive = {
    accounts = mkOption {
      type = types.attrsOf account;
      default = { };
      example = lib.literalExpression ''{ own.drives.home.repositories.boomdrivedev = [ "flume" "sluice" ]; }'';
      description = "Each account the host serves by its name, each naming its drives and each drive its repositories by owner.";
    };

    settings = mkOption {
      type = types.submodule {
        freeformType = toml;
        options.repository_root = unset types.str "The root each repository's view is kept under, an absolute path or one beginning with `~/`; `~/Code` where unset.";
      };
      default = { };
      description = "The repository root, `repository_root`; any other key is read by nothing, and said so in a warning.";
    };
  };

  config = lib.mkIf cfg.enable {
    warnings = map (option: "${option} is read by nothing: ${carried}; remove it.") readByNothing;

    assertions = [
      {
        assertion = noRepository == [ ];
        message = "services.boomdrive.accounts keeps ${lib.concatStringsSep ", " noRepository}, which is no GitHub repository's address, `<owner>/<name>`: each drive's repositories are named by their owner, repositories.<owner> = [ <names> ].";
      }
      {
        assertion = drivesTwice == { };
        message = "services.boomdrive.accounts names ${
          lib.concatStringsSep "; " (
            lib.mapAttrsToList (
              drive: accounts: "the drive ${drive} under the accounts ${said accounts}"
            ) drivesTwice
          )
        }: a drive's name is given once on the host (Boomdrive's record 0028).";
      }
      {
        assertion = addressesTwice == { };
        message = "services.boomdrive.accounts keeps ${
          lib.concatStringsSep "; " (
            lib.mapAttrsToList (address: drives: "${address} in the drives ${said drives}") addressesTwice
          )
        }: a repository belongs to one drive, which names it once (Boomdrive's record 0028).";
      }
      {
        assertion = !(crew.enable && stateless != [ ]);
        message = "an account of services.boomdrive.accounts names control_plane = crew, and ${
          lib.concatMapStringsSep ", " (
            account: "services.boomdrive.accounts.${account}.state_repository"
          ) stateless
        } ${
          if lib.length stateless == 1 then "is" else "are"
        } not set: under crew, an account with a drive crew's settings set up names its crew state repository, which the module gives that drive (Boomdrive's records 0028 and 0032 as amended on 2026-11-18).";
      }
      {
        assertion = !(crewPlane && crew.enable && unnamed != [ ]);
        message = lib.optionalString crew.enable "services.crew.settings.drives names ${lib.concatStringsSep ", " unnamed}, which no account of services.boomdrive.accounts names: under an account that names crew, each drive is named once, under its account in services.boomdrive.accounts.<account>.drives.<drive>, with its machine where it runs on another host, and the module gives crew its machine and its account's state_repository (Boomdrive's record 0032).";
      }
    ];
  };
}

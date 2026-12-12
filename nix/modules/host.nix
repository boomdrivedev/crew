# What the host module, boomdrive-crew, sets on both platforms where
# services.boomdrive-crew is on (the crew-flake spec; Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake), given `crit`, a
# function of the system giving crit's package, `kind`, the host's kind in
# crew's file, and `userOf`, the platform's user who runs crew from the
# system's configuration. Each part keeps its owner (roles.5): the set's
# tools are Boomdrive's module's; the runner's module, the companions,
# Pending You, Plannotator and plannotator-tui, and portless are this
# flake's (nix/modules/runner, nix/modules/companions), each turned on by
# its own switch, the runner by the set's, and the runner's module then
# gives crew the drive's `machine`, `state` and kept `repositories`, and
# Flume the drive's stream; crew's module is crew's own. The drive's
# repositories come in one of two forms (host-options.nix): its
# `repositories`, which the runner's drive keeps and crew's drive lists as
# its `repos`; or, on a Mac attached to Boomdrive Cloud, its `cloud_id`
# with `blueprints`, the runner's drive then taking the `cloud_id` and
# keeping no repository of its own, and crew's drive naming the
# `cloud_id`, its one blueprints repository and the runner's two folders,
# `clones` its clone folder and `views` its repository root, and no
# `repos`, crew reading the drive's repositories at each load from
# flume's `host.toml`. The module adds
# recutils and crit, which the set lacks, and writes the drive's keys into
# crew's teams file, each leaf at
# `mkDefault`, so a host's own value of any key wins: these are a
# developer host's values, the way a fleet's configuration writes its own,
# and no default of services.crew, which has none (flake.2). A whole
# attribute set at `mkDefault` would drop every leaf the module gives
# where a host gives one, and a list at the options' own priority would be
# joined with the host's, so each leaf is its own. The platform's file
# runs crew's follower and its revive (host-darwin.nix, host-nixos.nix).
{
  crit,
  kind,
  userOf,
}:
{
  config,
  lib,
  pkgs,
  ...
}:
let
  cfg = config.services.boomdrive-crew;
  crew = config.services.crew;
  inherit (cfg) drive;

  user = userOf config;
  home = if user == null then null else config.users.users.${user}.home or null;

  # The runner's repository root as the runner reads it, the base of
  # Boomdrive's view-dir.nix rule: an absolute root as written, `~/<rest>`
  # under the home, and `<home>/Code` where none is given. The drive's
  # folder and console are this root, so a host's own root moves them with
  # every checkout.
  given = config.services.boomdrive.settings.repository_root;
  root =
    if given == null then
      "${home}/Code"
    else if lib.hasPrefix "~/" given then
      "${home}/${lib.removePrefix "~/" given}"
    else
      given;

  # crew.py's KIND_ROLES, the roles `accounts` and `runs` name, and
  # MAIN_STANDING with the reviewer, the roles crew checks one account for
  # in each session, in crew's order.
  roles = [
    "design"
    "planner"
    "reviewer"
    "ops"
    "operator"
  ];
  checked = [
    "design"
    "planner"
    "ops"
    "operator"
    "reviewer"
  ];

  # The final drive crew's file holds, and each role's herdr session, as
  # crew.py's role_session reads it: its `roles.<role>.session` where
  # given, ops's under `main-ops`, else the drive's session, the reviewer's
  # the planner's.
  written = crew.settings.drives.${drive};
  named =
    role:
    let
      override = if written.roles == null then null else written.roles.${role} or null;
    in
    if override == null then null else override.session;
  sessionOf =
    role:
    let
      own = named (if role == "ops" then "main-ops" else role);
    in
    if own != null then
      own
    else if role == "reviewer" then
      sessionOf "planner"
    else
      written.session;

  # The sessions where roles of more than one account run, each with its
  # roles.
  bySession = lib.groupBy sessionOf checked;
  accountOf = role: written.accounts.${role};
  mixed = lib.filterAttrs (_: rs: lib.length (lib.unique (map accountOf rs)) > 1) bySession;
  said = lib.concatStringsSep "; " (
    lib.mapAttrsToList (
      session: rs:
      "${
        lib.concatMapStringsSep ", " (role: "${role} (${accountOf role})") rs
      } run in the herdr session ${session}"
    ) mixed
  );

  # The drive's repositories by owner, each owner's names in the order
  # given, as services.boomdrive.accounts names them.
  ownerOf = address: lib.head (lib.splitString "/" address);
  nameOf = address: lib.last (lib.splitString "/" address);
  byOwner = lib.mapAttrs (_: map nameOf) (lib.groupBy ownerOf cfg.repositories);

  # The two forms of the drive's repositories (host-options.nix), and the
  # options of each.
  listed = cfg.repositories != null;
  clouded = cfg.cloud_id != null || cfg.blueprints != null;
  listForm = "services.boomdrive-crew.repositories";
  cloudForm = "services.boomdrive-crew.cloud_id with services.boomdrive-crew.blueprints";
in
{
  imports = [ ./host-options.nix ];

  # Each herdr session the drive's roles run in on this host, which the
  # revive job is given: the drive's session, then each role's own.
  options.services.boomdrive-crew.sessions = lib.mkOption {
    type = lib.types.listOf lib.types.str;
    readOnly = true;
    internal = true;
    default = lib.unique ([ written.session ] ++ map sessionOf checked);
    description = "Each herdr session the drive's roles run in on this host, read from the final services.crew.settings: the drive's `session`, then each role's `roles.<role>.session`.";
  };

  config = lib.mkIf cfg.enable {
    assertions = [
      {
        assertion = !(listed && clouded);
        message = "services.boomdrive-crew gives the drive's repositories in both forms, services.boomdrive-crew.repositories and services.boomdrive-crew.cloud_id: give ${listForm} alone, or, on a Mac attached to Boomdrive Cloud, ${cloudForm} alone.";
      }
      {
        assertion = listed || clouded;
        message = "services.boomdrive-crew gives the drive's repositories in neither form: give ${listForm}, or, on a Mac attached to Boomdrive Cloud, ${cloudForm}.";
      }
      {
        assertion = listed || cfg.cloud_id == null || cfg.blueprints != null;
        message = "services.boomdrive-crew gives services.boomdrive-crew.cloud_id and no services.boomdrive-crew.blueprints: a cloud drive names its blueprints repository, one of those the cloud registers to it.";
      }
      {
        assertion = listed || cfg.blueprints == null || cfg.cloud_id != null;
        message = "services.boomdrive-crew gives services.boomdrive-crew.blueprints and no services.boomdrive-crew.cloud_id: a cloud drive names its id in Boomdrive Cloud.";
      }
      {
        assertion = mixed == { };
        message = "services.boomdrive-crew: the drive ${drive}'s ${said}, and a herdr session runs under one Claude account: give the roles of another account a session of their own, services.crew.settings.drives.${drive}.roles.<role>.session (main-ops for ops), or one account in services.boomdrive-crew.accounts.";
      }
    ];

    services = {
      # The runner, with one account named for the drive under crew, whose
      # drive keeps the drive's repositories; defined plainly, so a host
      # that also writes the account merges its keys with these.
      boomdrive = {
        enable = true;
        accounts.${drive} = {
          control_plane = "crew";
          state_repository = cfg.state;
          drives.${drive} =
            if listed then
              { repositories = byOwner; }
            else
              {
                repositories = { };
                inherit (cfg) cloud_id;
              };
        };
        # Every drive's checkouts in the one Boomdrive folder, each at
        # <owner>/<name>, since the runner keeps one root for a host, apart
        # from the person's own code under ~/Code.
        settings.repository_root = lib.mkDefault "${home}/Boomdrive";
        # The companions' and portless's switches, which the set's switch
        # and crew turn on by default (nix/modules/companions); set here so
        # the module's list holds whatever those defaults become.
        pendingyou.enable = lib.mkDefault true;
        plannotator.enable = lib.mkDefault true;
        plannotator-tui.enable = lib.mkDefault true;
        portless.enable = lib.mkDefault true;
      };

      # crew's module, its package crew's own (Boomdrive's set holds no
      # crew), with the drive's keys, this host and the link host. Its
      # `machine`, `state` and kept `repositories` are the runner's module's
      # to give, each written once.
      crew = {
        enable = true;
        settings = {
          drives.${drive} = {
            accounts = lib.genAttrs roles (role: lib.mkDefault cfg.accounts.${role});
            session = lib.mkDefault drive;
            folder = lib.mkDefault root;
            review = {
              after_changes = lib.mkDefault 5;
              after_hours = lib.mkDefault 4;
            };
            runs = lib.genAttrs roles (_: lib.mkDefault "standing");
          }
          // (
            if listed then
              {
                blueprints = lib.mkDefault [ (lib.head cfg.repositories) ];
                repos = lib.mkDefault cfg.repositories;
              }
            else
              {
                blueprints = lib.mkDefault [ cfg.blueprints ];
                cloud_id = lib.mkDefault cfg.cloud_id;
                clones = lib.mkDefault "${config.services.boomdrive.dataDir}/repositories";
                views = lib.mkDefault root;
              }
          );
          hosts.${crew.host} = {
            ssh = lib.mkDefault crew.host;
            kind = lib.mkDefault kind;
          };
          consoles.${drive} = lib.mkDefault root;
          link_host = lib.mkDefault cfg.link_host;
        };
      };
    };

    # recutils, whose recsel agents run in their own shells, the one crew's
    # wrapper puts on crew's path; and crit, from crit's own flake at the
    # release crew's reviews are built and tested against.
    environment.systemPackages = [
      pkgs.recutils
      (crit pkgs.stdenv.hostPlatform.system)
    ];
  };
}

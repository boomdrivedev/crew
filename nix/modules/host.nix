# What the host module, boomdrive-crew, sets on both platforms where
# services.boomdrive-crew is on (the crew-flake spec; Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake,
# a-macs-setup-runs-each-drive-the-person-picks), given `crit`, a function
# of the system giving crit's package, `kind`, the host's kind in crew's
# file, and `userOf`, the platform's user who runs crew from the system's
# configuration. It runs each of the host's drives: `drives`, each by its
# label, or the one drive `drive` with its repositories beside it, read as
# that drive under `drives`, so every part below reads the one set of
# drives and the one drive gives exactly what the same drive under
# `drives` gives. A label crew does not accept (code.4) reaches neither
# the runner nor crew's module, so its failure is this module's own
# assertion. Each part keeps its owner (roles.5): the set's tools are
# Boomdrive's module's; the runner's module, the companions, Pending You,
# Plannotator and plannotator-tui, and portless are this flake's
# (nix/modules/runner, nix/modules/companions), each turned on by its own
# switch, the runner by the set's, and the runner's module then gives crew
# each drive's `machine`, `state` and kept `repositories`, and Flume each
# drive's stream; crew's module is crew's own. A drive's repositories come
# in one of two forms (host-options.nix): its `repositories`, which the
# runner's drive keeps and crew's drive lists as its `repos`; or, on a Mac
# attached to Boomdrive Cloud, its `cloud_id` with `blueprints`, the
# runner's drive then taking the `cloud_id` and keeping no repository of
# its own, and crew's drive naming the `cloud_id`, its one blueprints
# repository and the runner's two folders, `clones` its clone folder and
# `views` its repository root, and no `repos`, crew reading the drive's
# repositories at each load from flume's `host.toml`. The runner gets one
# account for each drive, named by its label, and crew's teams file one
# drive for each, in a herdr session of its label. The module adds
# recutils and crit, which the set lacks, and writes each drive's keys
# into crew's teams file, each leaf at `mkDefault`, so a host's own value
# of any key wins: these are a developer host's values, the way a fleet's
# configuration writes its own, and no default of services.crew, which
# has none (flake.2). A whole attribute set at `mkDefault` would drop
# every leaf the module gives where a host gives one, and a list at the
# options' own priority would be joined with the host's, so each leaf is
# its own. The platform's file runs crew's follower and its revive
# (host-darwin.nix, host-nixos.nix).
{
  crit,
  kind,
  userOf,
}:
{
  config,
  options,
  lib,
  pkgs,
  ...
}:
let
  cfg = config.services.boomdrive-crew;
  crew = config.services.crew;
  prefix = "services.boomdrive-crew";

  user = userOf config;
  home = if user == null then null else config.users.users.${user}.home or null;

  # Whether the host gave the option `name` of services.boomdrive-crew:
  # neither `drive` nor `drives` takes a default (flake.2's practice).
  given = name: options.services.boomdrive-crew.${name}.isDefined;

  # The host's drives by label: `drives` where given, else the one drive
  # `drive` with its repositories beside it.
  hostDrives =
    if given "drives" then
      cfg.drives
    else if given "drive" then
      {
        ${cfg.drive} = {
          inherit (cfg) repositories cloud_id blueprints;
        };
      }
    else
      { };

  # The drives whose label crew accepts (code.4), which every part below
  # maps over.
  acceptable = label: builtins.match "[a-z0-9][a-z0-9-]*" label != null;
  accepted = lib.filterAttrs (label: _: acceptable label) hostDrives;

  # The runner's repository root as the runner reads it, the base of
  # Boomdrive's view-dir.nix rule: an absolute root as written, `~/<rest>`
  # under the home, and `<home>/Code` where none is given. Each drive's
  # folder and console are this root, so a host's own root moves them with
  # every checkout.
  rootSet = config.services.boomdrive.settings.repository_root;
  root =
    if rootSet == null then
      "${home}/Code"
    else if lib.hasPrefix "~/" rootSet then
      "${home}/${lib.removePrefix "~/" rootSet}"
    else
      rootSet;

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

  # The final drive of a label crew's file holds, and each of its roles'
  # herdr session, as crew.py's role_session reads it: its
  # `roles.<role>.session` where given, ops's under `main-ops`, else the
  # drive's session, the reviewer's the planner's.
  written = label: crew.settings.drives.${label};
  named =
    label: role:
    let
      overrides = (written label).roles;
      override = if overrides == null then null else overrides.${role} or null;
    in
    if override == null then null else override.session;
  sessionOf =
    label: role:
    let
      own = named label (if role == "ops" then "main-ops" else role);
    in
    if own != null then
      own
    else if role == "reviewer" then
      sessionOf label "planner"
    else
      (written label).session;

  # A drive's sessions where roles of more than one account run, each with
  # its roles, and the words that name them.
  accountOf = label: role: (written label).accounts.${role};
  mixed =
    label:
    lib.filterAttrs (_: rs: lib.length (lib.unique (map (accountOf label) rs)) > 1) (
      lib.groupBy (sessionOf label) checked
    );
  said =
    label:
    lib.concatStringsSep "; " (
      lib.mapAttrsToList (
        session: rs:
        "${
          lib.concatMapStringsSep ", " (role: "${role} (${accountOf label role})") rs
        } run in the herdr session ${session}"
      ) (mixed label)
    );

  # A drive's repositories by owner, each owner's names in the order
  # given, as services.boomdrive.accounts names them.
  ownerOf = address: lib.head (lib.splitString "/" address);
  nameOf = address: lib.last (lib.splitString "/" address);
  byOwner = repositories: lib.mapAttrs (_: map nameOf) (lib.groupBy ownerOf repositories);

  # Whether a drive gives its repositories as a list, the form that wins
  # where a drive gives both, which its assertion refuses.
  listed = drive: drive.repositories != null;

  # The four checks of a drive's form (host-options.nix), each naming its
  # options under `at`: services.boomdrive-crew for the one drive, and
  # services.boomdrive-crew.drives.<label> under `drives`.
  formChecks =
    at: drive:
    let
      clouded = drive.cloud_id != null || drive.blueprints != null;
      listForm = "${at}.repositories";
      cloudForm = "${at}.cloud_id with ${at}.blueprints";
    in
    [
      {
        assertion = !(listed drive && clouded);
        message = "${at} gives the drive's repositories in both forms, ${at}.repositories and ${at}.cloud_id: give ${listForm} alone, or, on a Mac attached to Boomdrive Cloud, ${cloudForm} alone.";
      }
      {
        assertion = listed drive || clouded;
        message = "${at} gives the drive's repositories in neither form: give ${listForm}, or, on a Mac attached to Boomdrive Cloud, ${cloudForm}.";
      }
      {
        assertion = listed drive || drive.cloud_id == null || drive.blueprints != null;
        message = "${at} gives ${at}.cloud_id and no ${at}.blueprints: a cloud drive names its blueprints repository, one of those the cloud registers to it.";
      }
      {
        assertion = listed drive || drive.blueprints == null || drive.cloud_id != null;
        message = "${at} gives ${at}.blueprints and no ${at}.cloud_id: a cloud drive names its id in Boomdrive Cloud.";
      }
    ];
  forms =
    if given "drives" then
      lib.concatLists (lib.mapAttrsToList (label: formChecks "${prefix}.drives.${label}") cfg.drives)
    else if given "drive" then
      formChecks prefix cfg
    else
      [ ];

  # The one drive's options given beside `drives`.
  beside = lib.filter (option: cfg.${option} != null) [
    "repositories"
    "cloud_id"
    "blueprints"
  ];
in
{
  imports = [ ./host-options.nix ];

  # Each herdr session each drive's roles run in on this host, which the
  # revive job is given: drive by drive in the order of their labels, the
  # drive's session, then each role's own, each session once.
  options.services.boomdrive-crew.sessions = lib.mkOption {
    type = lib.types.listOf lib.types.str;
    readOnly = true;
    internal = true;
    default = lib.unique (
      lib.concatMap (label: [ (written label).session ] ++ map (sessionOf label) checked) (
        builtins.attrNames accepted
      )
    );
    description = "Each herdr session each drive's roles run in on this host, read from the final services.crew.settings: drive by drive, the drive's `session`, then each role's `roles.<role>.session`, each session once.";
  };

  config = lib.mkIf cfg.enable {
    assertions = [
      {
        assertion = !(given "drive" && given "drives");
        message = "${prefix} gives both ${prefix}.drive and ${prefix}.drives: give the host's drives under ${prefix}.drives alone, the one drive among them, or the one drive ${prefix}.drive alone.";
      }
      {
        assertion = hostDrives != { };
        message = "${prefix} names no drive: give ${prefix}.drives, each drive by its label, or the one drive ${prefix}.drive with its repositories beside it.";
      }
      {
        assertion = !(given "drives") || beside == [ ];
        message = "${prefix} gives ${
          lib.concatMapStringsSep " and " (option: "${prefix}.${option}") beside
        } beside ${prefix}.drives: those belong to the one drive ${prefix}.drive, so give each drive's repositories under its label, ${prefix}.drives.<label>.";
      }
    ]
    ++ lib.mapAttrsToList (label: _: {
      assertion = acceptable label;
      message = "${prefix}.drives names the drive ${label}, which is no name crew accepts: a drive's label is lower-case letters, digits and hyphens, starting with a letter or a digit.";
    }) hostDrives
    ++ forms
    ++ lib.mapAttrsToList (label: _: {
      assertion = mixed label == { };
      message = "${prefix}: the drive ${label}'s ${said label}, and a herdr session runs under one Claude account: give the roles of another account a session of their own, services.crew.settings.drives.${label}.roles.<role>.session (main-ops for ops), or one account in ${prefix}.accounts.";
    }) accepted;

    services = {
      # The runner, with one account for each drive, named by its label,
      # under crew, whose drive of that label keeps the drive's
      # repositories; defined plainly, so a host that also writes an
      # account merges its keys with these.
      boomdrive = {
        enable = true;
        accounts = lib.mapAttrs (label: drive: {
          control_plane = "crew";
          state_repository = cfg.state;
          drives.${label} =
            if listed drive then
              { repositories = byOwner drive.repositories; }
            else
              {
                repositories = { };
                inherit (drive) cloud_id;
              };
        }) accepted;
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
      # crew), with each drive's keys, this host and the link host. Each
      # drive's `machine`, `state` and kept `repositories` are the runner's
      # module's to give, each written once.
      crew = {
        enable = true;
        settings = {
          drives = lib.mapAttrs (
            label: drive:
            {
              accounts = lib.genAttrs roles (role: lib.mkDefault cfg.accounts.${role});
              session = lib.mkDefault label;
              folder = lib.mkDefault root;
              review = {
                after_changes = lib.mkDefault 5;
                after_hours = lib.mkDefault 4;
              };
              runs = lib.genAttrs roles (_: lib.mkDefault "standing");
            }
            // (
              if listed drive then
                {
                  blueprints = lib.mkDefault [ (lib.head drive.repositories) ];
                  repos = lib.mkDefault drive.repositories;
                }
              else
                {
                  blueprints = lib.mkDefault [ drive.blueprints ];
                  cloud_id = lib.mkDefault drive.cloud_id;
                  clones = lib.mkDefault "${config.services.boomdrive.dataDir}/repositories";
                  views = lib.mkDefault root;
                }
            )
          ) accepted;
          hosts.${crew.host} = {
            ssh = lib.mkDefault crew.host;
            kind = lib.mkDefault kind;
          };
          consoles = lib.mapAttrs (_: _: lib.mkDefault root) accepted;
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

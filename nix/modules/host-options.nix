# services.boomdrive-crew, the settings of a crew host's module, the
# flake's boomdrive-crew (the crew-flake spec; Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake): what the host's
# flake chooses, each with no default (flake.2's practice), so a setting
# left out, or of another form, fails evaluation where the module is on.
# The drive's repositories come in one of two forms, each option of them
# null where not given: `repositories`, the list the host keeps, or, on a
# Mac attached to Boomdrive Cloud, `cloud_id` with `blueprints`, the
# repositories then being the ones the cloud registers to the drive;
# host.nix's assertion holds the host to one form, whole. The names are
# crew's teams file's, snake case, so `accounts`, `cloud_id` and
# `link_host` are written as the file names them. services.crew.host stays
# crew's module's option, which the host gives (read.1).
{ lib, ... }:
let
  inherit (lib) mkOption types;

  # A name crew mints or accepts (code.4), and a GitHub repository, as
  # options.nix types them.
  crewName = types.strMatching "[a-z0-9][a-z0-9-]*";
  repository = types.strMatching "[^/[:space:]]+/[^/[:space:]]+";

  # crew.py's KIND_ROLES, as options.nix names them.
  roles = [
    "design"
    "planner"
    "reviewer"
    "ops"
    "operator"
  ];
in
{
  options.services.boomdrive-crew = {
    enable = lib.mkEnableOption "a crew host: Boomdrive's set, the runner with one account for the drive, Pending You, Plannotator, plannotator-tui, portless and crew, with recutils, crit, crew's follower and its revive";

    drive = mkOption {
      type = crewName;
      example = "elm";
      description = "The drive's label, a name crew accepts: it names the runner's account, crew's drive, its herdr session and its folder under the runner's repository root.";
    };

    repositories = mkOption {
      type = types.nullOr (types.nonEmptyListOf repository);
      default = null;
      example = [
        "alice/notes"
        "alice/app"
      ];
      description = "The drive's repositories, each `owner/name`, in the order given, which the runner keeps for the drive; the first is the drive's blueprints repository, where its main level works. One form of the drive's repositories: given with neither `cloud_id` nor `blueprints`, and null where the Mac takes them from its cloud drive.";
    };

    cloud_id = mkOption {
      type = types.nullOr types.nonEmptyStr;
      default = null;
      example = "7c9e6679-7425-40de-944b-e07fc1f90ae7";
      description = "The id of the drive's drive in Boomdrive Cloud, as the Mac's attach named it: the runner keeps each repository the cloud registers to it, and crew reads them at each load from flume's `host.toml`. The other form of the drive's repositories, given with `blueprints` and no `repositories`; null where not given.";
    };

    blueprints = mkOption {
      type = types.nullOr repository;
      default = null;
      example = "alice/notes";
      description = "The cloud drive's blueprints repository, `owner/name`, where its main level works: one of the repositories the cloud registers to `cloud_id`. Given with `cloud_id` and no `repositories`; null where not given.";
    };

    state = mkOption {
      type = repository;
      example = "alice/crew-state";
      description = "The drive's state repository, `owner/name`, whose branch `<drive>/main` holds its plan and run record.";
    };

    accounts = mkOption {
      type = types.submodule {
        options = lib.genAttrs roles (
          role:
          mkOption {
            type = crewName;
            description = "The Claude account the ${role} runs under.";
          }
        );
      };
      example = lib.genAttrs roles (_: "alice-work");
      description = "The Claude account each of the drive's five main-level roles runs under, every role named; roles that share a herdr session name one account.";
    };

    link_host = mkOption {
      type = types.nonEmptyStr;
      example = "localhost";
      description = "The host review links name: `localhost`, or the host's Tailscale name.";
    };
  };
}

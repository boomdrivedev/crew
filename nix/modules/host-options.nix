# services.boomdrive-crew, the settings of a crew host's module, the
# flake's boomdrive-crew (the crew-flake spec; Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake): what the host's
# flake chooses, each with no default (flake.2's practice), so a setting
# left out, or of another form, fails evaluation where the module is on.
# The names are crew's teams file's, snake case, so `accounts` and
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
      type = types.nonEmptyListOf repository;
      example = [
        "alice/notes"
        "alice/app"
      ];
      description = "The drive's repositories, each `owner/name`, in the order given, which the runner keeps for the drive; the first is the drive's blueprints repository, where its main level works.";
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

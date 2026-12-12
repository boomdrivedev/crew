# services.boomdrive-crew, the settings of a crew host's module, the
# flake's boomdrive-crew (the crew-flake spec; Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake,
# a-macs-setup-runs-each-drive-the-person-picks): what the host's flake
# chooses, each with no default (flake.2's practice), so a setting left
# out, or of another form, fails evaluation where the module is on. A host
# gives its drives in one of two ways: `drives`, each drive by its label,
# or the one drive `drive` with its repositories beside it, which host.nix
# reads as that drive under `drives`. A drive's repositories come in one
# of two forms, each option of them null where not given: `repositories`,
# the list the host keeps, or, on a Mac attached to Boomdrive Cloud,
# `cloud_id` with `blueprints`, the repositories then being the ones the
# cloud registers to the drive; host.nix's assertions hold each drive to
# one form, whole. `state`, `accounts` and `link_host` are one each for
# the host, shared by every drive. The names are crew's teams file's,
# snake case, so `accounts`, `cloud_id` and `link_host` are written as the
# file names them. services.crew.host stays crew's module's option, which
# the host gives (read.1).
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

  # The two forms of a drive's repositories, each null where not given:
  # `whose` names the drive they belong to, and `aside` says where they
  # are given.
  capital = word: lib.toUpper (lib.substring 0 1 word) + lib.substring 1 (-1) word;
  forms = whose: aside: {
    repositories = mkOption {
      type = types.nullOr (types.nonEmptyListOf repository);
      default = null;
      example = [
        "alice/notes"
        "alice/app"
      ];
      description = "${capital whose} repositories, each `owner/name`, in the order given, which the runner keeps for the drive; the first is the drive's blueprints repository, where its main level works. One form of the drive's repositories: given with neither `cloud_id` nor `blueprints`, and null where the Mac takes them from its cloud drive.${aside}";
    };

    cloud_id = mkOption {
      type = types.nullOr types.nonEmptyStr;
      default = null;
      example = "7c9e6679-7425-40de-944b-e07fc1f90ae7";
      description = "The id of ${whose} drive in Boomdrive Cloud, as the Mac's attach named it: the runner keeps each repository the cloud registers to it, and crew reads them at each load from flume's `host.toml`. The other form of the drive's repositories, given with `blueprints` and no `repositories`; null where not given.${aside}";
    };

    blueprints = mkOption {
      type = types.nullOr repository;
      default = null;
      example = "alice/notes";
      description = "${capital whose} blueprints repository, `owner/name`, where its main level works, on a Mac attached to Boomdrive Cloud: one of the repositories the cloud registers to `cloud_id`. Given with `cloud_id` and no `repositories`; null where not given.${aside}";
    };
  };
in
{
  options.services.boomdrive-crew = {
    enable = lib.mkEnableOption "a crew host: Boomdrive's set, the runner with one account for each drive, Pending You, Plannotator, plannotator-tui, portless and crew, with recutils, crit, crew's follower and its revive";

    drives = mkOption {
      type = types.attrsOf (types.submodule { options = forms "the drive's" ""; });
      example = {
        elm.repositories = [
          "alice/notes"
          "alice/app"
        ];
        oak = {
          cloud_id = "7c9e6679-7425-40de-944b-e07fc1f90ae7";
          blueprints = "acme/blueprints";
        };
      };
      description = "The drives the host runs, each attribute a drive by its label, a name crew accepts, which names the runner's account, crew's drive and its herdr session, and each giving its repositories in one of two forms: `repositories`, or, on a Mac attached to Boomdrive Cloud, `cloud_id` with `blueprints`. Given where `drive` is not.";
    };

    drive = mkOption {
      type = crewName;
      example = "elm";
      description = "The label of the host's one drive, a name crew accepts, with its repositories beside it in `repositories`, or `cloud_id` and `blueprints`: the module reads it as `drives.<drive>` with those repositories. Given only where `drives` is not.";
    };
  }
  // forms "the one drive's" " It belongs to the one drive `drive`, and is refused beside `drives`."
  // {
    state = mkOption {
      type = repository;
      example = "alice/crew-state";
      description = "The state repository of every drive of the host, `owner/name`, whose branch `<drive>/main` holds each drive's plan and run record.";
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
      description = "The Claude account each of the five main-level roles of every drive of the host runs under, every role named; roles that share a herdr session name one account.";
    };

    link_host = mkOption {
      type = types.nonEmptyStr;
      example = "localhost";
      description = "The host review links name: `localhost`, or the host's Tailscale name.";
    };
  };
}

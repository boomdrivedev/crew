# The host-runner spec's cases on what the runner's options take now that
# crew's flake runs no runner (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa), by the
# made-up fleet's names (nix/tests/settings.nix): in a system of
# boomdrive-crew with the set's switch on, the runner's package and its
# agent's log, set by a host, fail evaluation, naming the option and that
# crew carries its requests itself; a key of `settings` but
# `repository_root` and a drive's `cloud_id` each evaluate and are named
# in a warning as read by nothing, an account's `control_plane` in none;
# a repository that is no `<owner>/<name>`, one drive's name under two
# accounts and one repository in two drives each fail evaluation, naming
# it; and, under an account naming crew, so do a drive crew's settings set
# up that no account names and an account with a drive crew's settings
# set up and no state repository, which pass where no account names crew.
t:
let
  inherit (t) lib;

  # The runner's options alone with the set's switch on, services.boomdrive
  # `given`, and crew's module stood in for, on with the drives `crew` set
  # up where `crew` is a list, beside a system's `assertions` and
  # `warnings`.
  evaluatedWith =
    given: crew:
    (lib.evalModules {
      modules = [
        ../modules/runner/options.nix
        {
          options = {
            assertions = lib.mkOption {
              type = lib.types.listOf lib.types.unspecified;
              default = [ ];
            };
            warnings = lib.mkOption {
              type = lib.types.listOf lib.types.str;
              default = [ ];
            };
            services.boomdrive.enable = lib.mkEnableOption "the set's switch, as Boomdrive's module declares it";
            services.crew = lib.mkOption {
              type = lib.types.unspecified;
              default = {
                enable = false;
              };
            };
          };
        }
        {
          services.boomdrive.enable = true;
          services.crew =
            if crew == null then
              { enable = false; }
            else
              {
                enable = true;
                host = "host-a";
                settings.drives = lib.genAttrs crew (_: { });
              };
        }
        { services.boomdrive = given; }
      ];
    }).config;
  failuresOf =
    given: crew:
    map (a: a.message) (lib.filter (a: !a.assertion) (evaluatedWith given crew).assertions);
  # A failure of the system names every word of `words`.
  namesAll =
    given: crew: words:
    lib.any (message: lib.all (word: lib.hasInfix word message) words) (failuresOf given crew);

  birch.accounts.own = {
    state_repository = "alder/crew-state";
    drives.birch.repositories.birch = [ "tool" ];
  };
  carries = "crew carries each drive's requests into Flume itself";

  # Each key only the runner's file read.
  runnerOnly = lib.recursiveUpdate birch {
    accounts.own = {
      control_plane = "crew";
      drives.birch.cloud_id = "drv-a";
    };
    settings = {
      repository_root = "~/Code";
      fetch_interval = "2m";
      forge = {
        app_id = 1;
        key_file = "~/.config/boomdrive/app.pem";
      };
    };
  };
  warned = (evaluatedWith runnerOnly [ "birch" ]).warnings;
  warns =
    option:
    lib.any (w: lib.hasPrefix "${option} is read by nothing" w && lib.hasInfix carries w) warned;
in
{
  "The runner's package set by a host" =
    t.expect
      (namesAll (birch // { package = "boomdrive"; }) null [
        "services.boomdrive.package"
        carries
      ])
      "no failure names services.boomdrive.package and that crew carries its requests itself: ${
        toString (failuresOf (birch // { package = "boomdrive"; }) null)
      }";

  "The runner's log set by a host" =
    t.expect
      (namesAll (birch // { logFile = "/tmp/boomdrive.log"; }) null [
        "services.boomdrive.logFile"
        carries
      ])
      "no failure names services.boomdrive.logFile and that crew carries its requests itself: ${
        toString (failuresOf (birch // { logFile = "/tmp/boomdrive.log"; }) null)
      }";

  "A key only the runner read" =
    t.expect (failuresOf runnerOnly [ "birch" ] == [ ])
      "the keys only the runner read fail: ${toString (failuresOf runnerOnly [ "birch" ])}"
    ++
      lib.concatMap
        (
          option: t.expect (warns option) "no warning names ${option} as read by nothing: ${toString warned}"
        )
        [
          "services.boomdrive.settings.forge"
          "services.boomdrive.settings.fetch_interval"
          "services.boomdrive.accounts.own.drives.birch.cloud_id"
        ]
    ++ t.expect (
      !lib.any (lib.hasInfix "repository_root") warned
    ) "a warning names repository_root: ${toString warned}"
    ++ t.expect (
      !lib.any (lib.hasInfix "control_plane") warned
    ) "a warning names control_plane, which the accounts' checks read: ${toString warned}";

  "An address of no repository" = t.expect (namesAll
    { accounts.own.drives.home.repositories."alder/inner" = [ "site" ]; }
    null
    [
      "alder/inner/site"
    ]
  ) "no failure names alder/inner/site";

  "A drive's name under two accounts" = t.expect (namesAll
    {
      accounts = {
        own.drives.home = { };
        work.drives.home = { };
      };
    }
    null
    [
      "drive home"
      "own"
      "work"
    ]
  ) "no failure names the drive home and the accounts own and work";

  "A repository in two drives" = t.expect (namesAll
    {
      accounts.own.drives = {
        home.repositories.birch = [ "tool" ];
        garden.repositories.birch = [ "tool" ];
      };
    }
    null
    [
      "birch/tool"
      "home"
      "garden"
    ]
  ) "no failure names birch/tool and the drives home and garden";

  "A drive no account names" =
    t.expect (failuresOf birch [ "birch" ] == [ ])
      "the account naming birch fails: ${toString (failuresOf birch [ "birch" ])}"
    ++ t.expect (namesAll (lib.recursiveUpdate birch { accounts.own.control_plane = "crew"; })
      [
        "birch"
        "cedar"
      ]
      [ "cedar" ]
    ) "no failure names cedar, which crew's settings set up and no account names"
    ++
      t.expect
        (
          failuresOf birch [
            "birch"
            "cedar"
          ] == [ ]
        )
        "with no account naming crew, cedar fails: ${
          toString (
            failuresOf birch [
              "birch"
              "cedar"
            ]
          )
        }";

  "An account naming crew with a drive crew sets up and no state repository" =
    let
      stateless = {
        accounts.own = {
          control_plane = "crew";
          drives.birch.repositories.birch = [ "tool" ];
        };
      };
    in
    t.expect (namesAll stateless
      [ "birch" ]
      [ "services.boomdrive.accounts.own.state_repository" ]
    ) "no failure names services.boomdrive.accounts.own.state_repository"
    ++ t.expect (
      failuresOf (lib.recursiveUpdate stateless { accounts.own.control_plane = "hosted"; }) [ "birch" ]
      == [ ]
    ) "under an account naming no crew, the account with no state repository fails";
}

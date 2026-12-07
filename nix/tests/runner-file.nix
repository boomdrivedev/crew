# The host-runner spec's cases on the runner's file and its refusals (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake), carried from
# Boomdrive v0.49.2's nix/tests/file.nix and settings.nix by the made-up
# fleet's names (runner-values.nix): the runner's options,
# nix/modules/runner/options.nix, evaluated alone with the set's switch on
# and crew's module stood in for, render each value by Boomdrive's own
# renderer, the input's nix/modules/toml.nix, under v0.49.2's header, to
# the bytes of its file under nix/tests/files/runner, which v0.49.2's
# renderer gave for it; each drive's owners are turned into addresses; the
# crew table is written from crew's drives on this host, a table written
# out winning; a key named for a credential, a key file in the store, an
# owner and a name that make no address, a drive's name under two
# accounts, an address kept twice, a drive of crew's no account names and
# a crew table that would name no drive each fail evaluation; and a system
# of boomdrive-crew with millpond's inboxes writes the file it renders,
# holding no `inboxes`.
t:
let
  inherit (t) lib;
  render = import "${t.inputs.boomdrive}/nix/modules/toml.nix" {
    inherit lib;
    root = "services.boomdrive.settings";
    header = "# Written by the boomdrive flake's module from services.boomdrive.accounts and services.boomdrive.settings; a change goes there.";
  };
  inherit (import ../modules/runner/accounts.nix { inherit lib; }) fileOf;
  values = import ./runner-values.nix;
  pkgs = t.inputs.nixpkgs.legacyPackages.x86_64-linux;

  # The runner's options with the set's switch on, services.boomdrive
  # `given`, and crew's module `crew`, beside a system's `assertions`.
  evaluatedWith =
    crew: given:
    (lib.evalModules {
      modules = [
        (import ../modules/runner/options.nix { inherit (t.inputs) boomdrive; })
        {
          options = {
            assertions = lib.mkOption {
              type = lib.types.listOf lib.types.unspecified;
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
          _module.args = { inherit pkgs; };
          services.boomdrive.enable = true;
          services.crew = crew;
        }
        { services.boomdrive = given; }
      ];
    }).config;

  # crew's module on host-a with the drives `drives` set up.
  crewOn = drives: {
    enable = true;
    host = "host-a";
    settings.drives = lib.genAttrs drives (_: { });
  };
  off = {
    enable = false;
  };
  evaluated = evaluatedWith off;

  # The messages of the assertions `given` fails, and the text it renders.
  failuresWith =
    crew: given:
    map (a: a.message) (lib.filter (a: !a.assertion) (evaluatedWith crew given).assertions);
  failures = failuresWith off;
  renderedWith = crew: given: render (fileOf (evaluatedWith crew given).services.boomdrive);
  rendered = renderedWith off;

  # A failure of `given` names every word of `words`.
  namesAllWith =
    crew: given: words:
    lib.any (message: lib.all (word: lib.hasInfix word message) words) (failuresWith crew given);
  namesAll = namesAllWith off;

  # The value `name`, under crew's module `crew`, held to its file.
  rendersAs =
    crew: name:
    let
      text = renderedWith crew values.${name};
    in
    t.expect (
      text == builtins.readFile ./files/runner/${name}.toml
    ) "${name}'s value renders ${builtins.toJSON text}, not nix/tests/files/runner/${name}.toml"
    ++
      t.expect (failuresWith crew values.${name} == [ ])
        "${name}'s value fails: ${toString (failuresWith crew values.${name})}";

  # Two owners, the first's names out of their order.
  owners.accounts.own.drives.home.repositories = {
    birch = [ "tool" ];
    alder = [
      "site"
      "ledger"
    ];
  };
  ownersLines = lib.splitString "\n" (rendered owners);
  ownersAt = lib.lists.findFirstIndex (line: line == "[accounts.own.drives.home]") null ownersLines;
  ownersDrive = if ownersAt == null then [ ] else lib.drop (ownersAt + 1) ownersLines;

  # An owner that makes no address; a drive's name under two accounts; a
  # repository in two drives.
  inner.accounts.own.drives.home.repositories."alder/inner" = [ "site" ];
  drivesTwice.accounts = {
    own.drives.home = { };
    work.drives.home = { };
  };
  inTwo.accounts.own.drives = {
    home.repositories.birch = [ "tool" ];
    garden.repositories.birch = [ "tool" ];
  };

  # The hosted value with a token in its table.
  token = lib.recursiveUpdate values.hosted { settings.control_plane.hosted.token = "stand-in"; };
  says = given: words: lib.hasInfix words (toString (failures given));

  # The crew value's App with its key file in the store.
  storeKey = lib.recursiveUpdate values.crew { settings.forge.key_file = "/nix/store/abc-app.pem"; };

  # The account `own` under crew with the drives `home` and `garden`, crew's
  # settings setting up `home` alone.
  unconfigured = {
    accounts.own = {
      control_plane = "crew";
      state_repository = "alder/crew-state";
      drives = {
        home.repositories.birch = [ "tool" ];
        garden.repositories.alder = [ "site" ];
      };
    };
  };
  unconfiguredTable =
    (evaluatedWith (crewOn [ "home" ]) unconfigured).services.boomdrive.settings.control_plane.crew;

  # The crew value with a crew table written out.
  writtenOut = lib.recursiveUpdate values.crew {
    settings.control_plane.crew = {
      host = "host-z";
      partitions = [
        {
          label = "own";
          state_repository = "alder/other-state";
        }
      ];
    };
  };

  # The crew value's drive on host-b, with crew on host-a.
  elsewhere = lib.recursiveUpdate values.crew { accounts.own.drives.home.machine = "host-b"; };

  # The crew value with crew setting up `cedar` too, which no account names.
  stray = crewOn [
    "home"
    "cedar"
  ];

  # A system of boomdrive-crew, crew on with the crew value's drive set up,
  # millpond on and naming two inboxes: the text its file is rendered from,
  # and the file its agent runs.
  inboxed = t.runnerDarwin [
    { services.boomdrive = values.crew; }
    {
      services.crew = {
        enable = true;
        settings = {
          inherit ((import ./settings.nix).fleet) hosts;
          drives.home = (import ./settings.nix).own.alder;
        };
      };
      services.boomdrive.millpond.settings.inbox = [
        {
          name = "first";
          repository = "/Users/alice/inboxes/first";
        }
        {
          name = "second";
          repository = "/Users/alice/inboxes/second";
        }
      ];
    }
  ];
  inboxedText = render (fileOf inboxed.config.services.boomdrive);
  inboxedFile = (inboxed.pkgs.writeText "boomdrive-config.toml" inboxedText).outPath;
  inboxedLine = builtins.unsafeDiscardStringContext (
    lib.last inboxed.config.launchd.user.agents.boomdrive.serviceConfig.ProgramArguments
  );
in
{
  "Only accounts" =
    rendersAs off "empty"
    ++ t.expect (
      lib.tail (lib.splitString "\n" (rendered values.empty)) == [
        ""
        "[accounts]"
        ""
      ]
    ) "the empty value renders more than an empty `[accounts]` after the header";

  "Owners turned into addresses" =
    t.expect (failures owners == [ ]) "the owners' drive fails: ${toString (failures owners)}"
    ++ t.expect (
      ownersDrive != [ ]
      && lib.head ownersDrive == ''repositories = ["alder/site", "alder/ledger", "birch/tool"]''
    ) "the owners' drive renders ${builtins.toJSON (rendered owners)}";

  "A host under crew" = rendersAs (crewOn [ "home" ]) "crew";

  "A host under a hosted control plane" = rendersAs off "hosted";

  "A drive with its cloud id beside a drive with none" = rendersAs off "cloud";

  "No inboxes" =
    t.expect (
      inboxed.config.services.boomdrive.millpond.text != null
    ) "millpond's module names no inbox in the case's system"
    ++ t.expect (
      !(inboxed.config.services.boomdrive.settings ? inboxes)
    ) "services.boomdrive.settings holds inboxes"
    ++ t.expect (!lib.hasInfix "inboxes" inboxedText) "the runner's file holds inboxes: ${inboxedText}"
    ++ t.expect (lib.hasInfix (builtins.unsafeDiscardStringContext inboxedFile) inboxedLine) "the runner's agent runs `${inboxedLine}`, not the file the module renders, ${inboxedFile}";

  "An address of no repository" =
    t.expect (failures inner != [ ]) "the owner alder/inner evaluates"
    ++ t.expect (says inner "alder/inner/site") "the failure names no alder/inner/site: ${toString (failures inner)}";

  "A drive's name under two accounts" =
    t.expect
      (namesAll drivesTwice [
        "drive home"
        "own"
        "work"
      ])
      "no failure names the drive home and the accounts own and work: ${toString (failures drivesTwice)}";

  "A repository in two drives" = t.expect (namesAll inTwo [
    "birch/tool"
    "home"
    "garden"
  ]) "no failure names birch/tool and the drives home and garden: ${toString (failures inTwo)}";

  "A token in the hosted table" =
    t.expect (failures token != [ ]) "settings.control_plane.hosted.token evaluates"
    ++ t.expect (says token "control_plane.hosted.token") "the failure names no control_plane.hosted.token: ${toString (failures token)}";

  "A key file in the store" =
    t.expect
      (namesAll storeKey [
        "services.boomdrive.settings.forge.key_file"
        "Nix store"
      ])
      "no failure names services.boomdrive.settings.forge.key_file and the Nix store: ${toString (failures storeKey)}";

  "A drive crew's settings do not configure" =
    t.expect (failuresWith (crewOn [ "home" ]) unconfigured == [ ])
      "the account with garden, which crew does not set up, fails: ${
        toString (failuresWith (crewOn [ "home" ]) unconfigured)
      }"
    ++ t.expect (
      unconfiguredTable == {
        host = "host-a";
        partitions = [
          {
            label = "home";
            state_repository = "alder/crew-state";
          }
        ];
      }
    ) "the crew table is ${builtins.toJSON unconfiguredTable}, not home's partition alone"
    ++
      t.expect (namesAllWith stray values.crew [ "cedar" ])
        "no failure names cedar, which crew's settings set up and no account names: ${toString (failuresWith stray values.crew)}";

  "A table written out wins" =
    let
      table =
        (evaluatedWith (crewOn [ "home" ]) writtenOut).services.boomdrive.settings.control_plane.crew;
    in
    t.expect (
      table == writtenOut.settings.control_plane.crew
    ) "the crew table is ${builtins.toJSON table}, not the one written out"
    ++
      t.expect (failuresWith (crewOn [ "home" ]) writtenOut == [ ])
        "the table written out fails: ${toString (failuresWith (crewOn [ "home" ]) writtenOut)}";

  "No crew drive on this host" =
    t.expect
      (namesAllWith (crewOn [ "home" ]) elsewhere [
        "services.crew.host"
        "host-b"
      ])
      "no failure names services.crew.host and the machine host-b: ${
        toString (failuresWith (crewOn [ "home" ]) elsewhere)
      }";
}

# The crew-flake spec's host module on nix-darwin: darwinModules.boomdrive-crew
# evaluated in the made-up developer's system of aarch64-darwin, alice at
# /Users/alice as host-a, with the drive elm (nix/tests/settings.nix
# `developer`): its teams file pinned byte for byte as
# nix/tests/files/developer.json, and the same developer's attached Mac
# (`developerCloud`), its teams file nix/tests/files/developer-cloud.json
# and its runner's drive the cloud drive's; the drive's checkouts in the
# Boomdrive folder, /Users/alice/Boomdrive; one crew, the runner's
# account, Pending You's and portless's switches, no option of
# Plannotator's, a host's own Plannotator, the profile, the two agents, the
# module off and imported twice, a host's own values, the one-account check,
# each setting left out, and the drive's repositories in both forms, neither
# or half the cloud form. Then the developer's Mac of two drives
# (`developerDrives`), elm keeping its repositories and oak the cloud
# drive drv-b, under `drives`: it evaluates, and a drive of both forms, of
# neither, half in the cloud form, or of a label crew does not accept
# fails; the one drive `drive` writes what the same drive under `drives`
# writes; and `drive` beside `drives`, repositories beside `drives`, or no
# drive fails. The Mac of two drives writes its teams file as
# nix/tests/files/developer-drives.json byte for byte, gives the runner an
# account for each drive, each with the one state repository, revive each
# drive's session, and each drive the Boomdrive folder; and the
# one-account check, failing for oak alone, names oak and nothing of elm.
t:
let
  inherit (t) lib;
  render = import ../modules/json.nix { inherit lib; };
  settings = import ./settings.nix;

  base = t.developerDarwin { };
  inherit (base) config pkgs;

  # Compared as text: a regular expression may not hold a store path.
  plain = builtins.unsafeDiscardStringContext;
  fileOf = evaluated: render evaluated.config.services.crew.settings;
  teamsOf = evaluated: builtins.fromJSON (fileOf evaluated);
  evaluates = evaluated: (builtins.tryEval evaluated.system.drvPath).success;

  # The pinned file, and the link crew's module makes of the same bytes.
  pinned = builtins.readFile ./files/developer.json;
  # The developer's attached Mac, its runner's account and its pinned file.
  attached = t.hostDarwin t.developerCloud { };
  attachedAccounts = attached.config.services.boomdrive.accounts;
  attachedDrive = attachedAccounts.elm.drives.elm or { };
  file = (pkgs.writeText "crew-teams.json" pinned).outPath;
  activation = plain config.system.activationScripts.script.text;
  link = plain "/bin/sh ${../modules/activate.sh} link ${file} host-a || true";

  # The system profile's packages by name.
  profile = config.environment.systemPackages;
  named = name: lib.filter (p: lib.getName p == name) profile;

  # The developer's Mac with a Plannotator of the host's own in its
  # profile.
  ownPlannotator = t.developerDarwin (
    { pkgs, ... }:
    {
      environment.systemPackages = [ (pkgs.writeShellScriptBin "plannotator" "") ];
    }
  );
  ownPlannotators = lib.filter (
    p: lib.getName p == "plannotator"
  ) ownPlannotator.config.environment.systemPackages;

  # A launchd user agent's line, its settings and its environment.
  agent = name: config.launchd.user.agents.${name}.serviceConfig;
  lineOf = name: plain (lib.last (agent name).ProgramArguments);
  crew = plain "${config.services.crew.package}/bin/crew";
  revive = plain "/bin/sh ${../modules/revive.sh} ${pkgs.jq}/bin/jq";

  # Every role on alice-work but the planner and the reviewer, on
  # alice-review.
  split = t.developer // {
    accounts = t.developer.accounts // {
      planner = "alice-review";
      reviewer = "alice-review";
    };
  };
  oneSession = t.hostDarwin split { };
  twoSessions = t.hostDarwin split {
    services.crew.settings.drives.elm.roles = {
      planner.session = "elm-review";
      reviewer.session = "elm-review";
    };
  };
  failures = toString (t.failures oneSession);

  # The module imported, and no setting given.
  off = t.hostDarwin { } { };
  # The module imported again inside another module's imports.
  twice = t.developerDarwin {
    imports = [ { imports = [ t.outputs.darwinModules.boomdrive-crew ]; } ];
  };

  ownReview = t.developerDarwin {
    services.crew.settings.drives.elm.review = {
      after_changes = 3;
      after_hours = 2;
    };
  };
  ownKind = t.developerDarwin {
    services.crew.settings.drives.elm.unit_kind = "boomdrive-alpha/change@1";
  };
  ownRoot = t.developerDarwin { services.boomdrive.settings.repository_root = "/Users/alice/views"; };
  rooted = teamsOf ownRoot;

  # The developer's settings but `setting`, and given `value` in its place.
  without = setting: t.hostDarwin (removeAttrs t.developer [ setting ]) { };
  given = setting: value: t.hostDarwin (t.developer // { ${setting} = value; }) { };
  undefined = evaluated: setting: !evaluated.options.services.boomdrive-crew.${setting}.isDefined;

  # The developer's settings with `change` made to their repositories'
  # form, and whether the system fails, naming each of `words`.
  form = change: t.hostDarwin (change (removeAttrs t.developer [ "repositories" ])) { };
  cloud = {
    cloud_id = "drv-a";
    blueprints = "alice/notes";
  };
  # The developer's Mac of two drives, and the same Mac with `oak` in place
  # of its drive oak.
  twoDrives = t.hostDarwin t.developerDrives { };
  withOak =
    oak:
    t.hostDarwin (
      t.developerDrives
      // {
        drives = t.developerDrives.drives // {
          inherit oak;
        };
      }
    ) { };
  twoTeams = teamsOf twoDrives;
  twoAccounts = twoDrives.config.services.boomdrive.accounts;
  # oak's planner and reviewer on alice-review, the rest on alice-work.
  oakSplit = t.hostDarwin t.developerDrives {
    services.crew.settings.drives.oak.accounts = {
      planner = "alice-review";
      reviewer = "alice-review";
    };
  };
  oakFailures = toString (t.failures oakSplit);
  # The developer's one drive under `drives`, and the developer's settings
  # with no drive.
  noDrive = removeAttrs t.developer [
    "drive"
    "repositories"
  ];
  underDrives = t.hostDarwin (noDrive // { drives.elm.repositories = t.developer.repositories; }) { };

  refused =
    what: evaluated: words:
    let
      said = toString (t.failures evaluated);
    in
    t.expect (!evaluates evaluated) "the system evaluates with ${what}"
    ++ lib.concatMap (
      word: t.expect (lib.hasInfix word said) "with ${what}, the failure names no ${word}: ${said}"
    ) words;
in
{
  "A developer's Mac" =
    t.expect (t.failures base == [ ]) "the system fails: ${toString (t.failures base)}"
    ++ t.expect (evaluates base) "the system's derivation does not evaluate";

  "A made-up developer's Mac" =
    t.expect (
      fileOf base == pinned
    ) "the teams file is not nix/tests/files/developer.json: ${fileOf base}"
    ++ t.expect (lib.hasInfix link activation) "the activation runs no `${link}`";

  "A made-up developer's attached Mac" =
    t.expect (t.failures attached == [ ]) "the attached Mac fails: ${toString (t.failures attached)}"
    ++ t.expect (evaluates attached) "the attached Mac's derivation does not evaluate"
    ++ t.expect (
      fileOf attached == builtins.readFile ./files/developer-cloud.json
    ) "the attached Mac's teams file is not nix/tests/files/developer-cloud.json: ${fileOf attached}"
    ++
      t.expect
        (
          builtins.attrNames attachedAccounts == [ "elm" ]
          && builtins.attrNames attachedAccounts.elm.drives == [ "elm" ]
        )
        "the attached Mac's runner names ${builtins.toJSON (builtins.attrNames attachedAccounts)}, not the account elm with the one drive elm"
    ++
      t.expect (attachedDrive.cloud_id or null == "drv-a")
        "the attached Mac's runner's drive elm gives cloud_id ${
          toString (attachedDrive.cloud_id or null)
        }, not drv-a"
    ++
      t.expect (attachedDrive.repositories or null == { })
        "the attached Mac's runner's drive elm keeps ${
          builtins.toJSON (attachedDrive.repositories or null)
        }, not no repository";

  "The host module keeps the drive's checkouts in the Boomdrive folder" =
    let
      teams = teamsOf base;
      folder = "/Users/alice/Boomdrive";
      notes = teams.repositories."alice/notes".checkout or null;
    in
    t.expect (config.services.boomdrive.settings.repository_root == folder)
      "the runner's repository root is ${toString config.services.boomdrive.settings.repository_root}, not ${folder}"
    ++ t.expect (
      (lib.head teams.drives).folder == folder
    ) "the drive elm's folder is ${(lib.head teams.drives).folder}, not ${folder}"
    ++ t.expect (teams.consoles == { elm = folder; }) "the console of elm is not ${folder}"
    ++ t.expect (
      notes == "${folder}/alice/notes"
    ) "alice/notes's checkout is ${toString notes}, not ${folder}/alice/notes";

  "One crew on nix-darwin" =
    t.expect (
      config.services.crew.package.drvPath == t.outputs.packages.aarch64-darwin.crew.drvPath
    ) "services.crew.package is not packages.aarch64-darwin.crew"
    ++
      t.expect
        (
          map (p: p.drvPath) (named "crew") == [
            config.services.crew.package.drvPath
          ]
        )
        "the system profile holds ${toString (builtins.length (named "crew"))} packages named crew, not services.crew.package alone";

  "The runner's account" =
    let
      inherit (config.services.boomdrive) accounts;
    in
    t.expect config.services.boomdrive.enable "services.boomdrive.enable is false"
    ++ t.expect (
      builtins.attrNames accounts == [ "elm" ]
    ) "services.boomdrive.accounts names ${toString (builtins.attrNames accounts)}, not elm alone"
    ++ lib.optionals (accounts ? elm) (
      t.expect (
        accounts.elm.control_plane == "crew"
      ) "the account's control plane is ${toString accounts.elm.control_plane}, not crew"
      ++
        t.expect (accounts.elm.state_repository == "alice/crew-state")
          "the account's state repository is ${toString accounts.elm.state_repository}, not alice/crew-state"
      ++ t.expect (
        builtins.attrNames accounts.elm.drives == [ "elm" ]
      ) "the account's drives are ${toString (builtins.attrNames accounts.elm.drives)}, not elm alone"
      ++ t.expect (
        (accounts.elm.drives.elm.repositories or null) == {
          alice = [
            "notes"
            "app"
          ];
        }
      ) "the drive elm does not keep alice's notes and app, in that order"
      ++ t.expect (!(accounts.elm.drives.elm ? unit_kind)) "the runner's drive elm names a unit kind"
    );

  "Crew's companions on nix-darwin" =
    t.expect config.services.boomdrive.pendingyou.enable "services.boomdrive.pendingyou.enable is false"
    ++ t.expect config.services.boomdrive.portless.enable "services.boomdrive.portless.enable is false"
    ++ t.expect config.services.flume.enable "services.flume.enable is false"
    ++ t.expect config.services.sluice.enable "services.sluice.enable is false";

  "No option of Plannotator's on nix-darwin" =
    t.expect (
      !(base.options.services.boomdrive ? plannotator)
    ) "services.boomdrive declares plannotator"
    ++ t.expect (
      !(base.options.services.boomdrive ? plannotator-tui)
    ) "services.boomdrive declares plannotator-tui";

  "A host's own Plannotator on nix-darwin" =
    t.expect (
      t.failures ownPlannotator == [ ]
    ) "the system with its own Plannotator fails: ${toString (t.failures ownPlannotator)}"
    ++ t.expect (evaluates ownPlannotator) "the system with its own Plannotator does not evaluate"
    ++
      t.expect (builtins.length ownPlannotators == 1)
        "the system profile holds ${toString (builtins.length ownPlannotators)} packages named plannotator, not the host's own alone";

  "The profile on nix-darwin" =
    t.expect (named "recutils" != [ ]) "the system profile holds no recutils, whose recsel agents run"
    ++
      t.expect (map lib.getVersion (named "crit") == [ t.critTested ])
        "the system profile holds crit [${toString (map lib.getVersion (named "crit"))}], not crit ${t.critTested} alone, the one tests/stubs/crit behaves as";

  "crew's follower on nix-darwin" =
    let
      follow = agent "crew-follow";
    in
    t.expect (lib.hasSuffix "exec ${crew} _follow" (lineOf "crew-follow")) "crew-follow runs `${lineOf "crew-follow"}`, not the crew package's bin/crew _follow"
    ++ t.expect (follow.RunAtLoad or false) "crew-follow does not run at load"
    ++ t.expect (follow.KeepAlive or false) "crew-follow is not kept alive"
    ++ t.expect (
      (follow.EnvironmentVariables.HOME or null) == "/Users/alice"
    ) "crew-follow's HOME is not /Users/alice"
    ++ t.expect (lib.hasInfix "/run/current-system/sw/bin" (
      follow.EnvironmentVariables.PATH or ""
    )) "crew-follow's PATH holds no system profile"
    ++ t.expect (lib.hasInfix "/etc/profiles/per-user/alice/bin" (
      follow.EnvironmentVariables.PATH or ""
    )) "crew-follow's PATH holds no profile of alice's";

  "crew's revive on nix-darwin" =
    let
      revival = agent "crew-revive";
    in
    t.expect (lib.hasSuffix "exec ${revive} elm" (lineOf "crew-revive")) "crew-revive runs `${lineOf "crew-revive"}`, not the revive script with the session elm"
    ++ t.expect (revival.RunAtLoad or false) "crew-revive does not run at load"
    ++ t.expect (!(revival.KeepAlive or false)) "crew-revive is kept alive"
    ++ t.expect (
      (revival.EnvironmentVariables.HOME or null) == "/Users/alice"
    ) "crew-revive's HOME is not /Users/alice";

  "Imported and off" =
    t.expect (evaluates off) "a system that imports the host module and leaves it off does not evaluate"
    ++ t.expect (!off.config.services.boomdrive.enable) "services.boomdrive.enable is true"
    ++ t.expect (!off.config.services.crew.enable) "services.crew.enable is true"
    ++ t.expect (
      !(off.config.launchd.user.agents ? crew-follow) && !(off.config.launchd.user.agents ? crew-revive)
    ) "the system declares crew-follow or crew-revive";

  "The host module imported twice" =
    let
      declared = builtins.length twice.options.services.boomdrive-crew.enable.declarations;
    in
    t.expect (evaluates twice) "a system importing the host module twice does not evaluate"
    ++ t.expect (declared == 1) "services.boomdrive-crew.enable is declared ${toString declared} times";

  "The host's batch setting" =
    t.expect (evaluates ownReview) "the system with the host's own review does not evaluate"
    ++ t.expect (
      (lib.head (teamsOf ownReview).drives).review == {
        after_changes = 3;
        after_hours = 2;
      }
    ) "the drive elm's batch setting is not the host's 3 and 2";

  "The host's unit kind" =
    t.expect (evaluates ownKind) "the system with the host's own unit kind does not evaluate"
    ++ t.expect (
      (lib.head (teamsOf ownKind).drives).unit_kind == "boomdrive-alpha/change@1"
    ) "the drive elm's unit kind is not the host's boomdrive-alpha/change@1";

  "The host's repository root" =
    t.expect (evaluates ownRoot) "the system with the host's own repository root does not evaluate"
    ++ t.expect (
      (lib.head rooted.drives).folder == "/Users/alice/views"
    ) "the drive elm's folder is ${(lib.head rooted.drives).folder}, not /Users/alice/views"
    ++ t.expect (
      rooted.consoles == { elm = "/Users/alice/views"; }
    ) "the console of elm is not /Users/alice/views"
    ++ t.expect (lib.all (kept: lib.hasPrefix "/Users/alice/views/" kept.checkout) (
      builtins.attrValues rooted.repositories
    )) "a kept repository's checkout is not under /Users/alice/views";

  "Two accounts in one session" =
    t.expect (
      t.failures oneSession != [ ]
    ) "the planner and the reviewer on alice-review in the session elm pass"
    ++
      lib.concatMap
        (words: t.expect (lib.hasInfix words failures) "the failure names no ${words}: ${failures}")
        [
          "planner (alice-review)"
          "reviewer (alice-review)"
          "services.crew.settings.drives.elm.roles.<role>.session"
        ];

  "Two accounts in two sessions" =
    t.expect (
      t.failures twoSessions == [ ]
    ) "the planner and the reviewer in elm-review fail: ${toString (t.failures twoSessions)}"
    ++ t.expect (evaluates twoSessions) "the system with two sessions does not evaluate"
    ++
      t.expect
        (
          twoSessions.config.services.boomdrive-crew.sessions == [
            "elm"
            "elm-review"
          ]
        )
        "revive is given ${toString twoSessions.config.services.boomdrive-crew.sessions}, not elm and elm-review";

  "Each setting left out" = lib.concatMap (
    setting:
    let
      evaluated = without setting;
    in
    t.expect (!evaluates evaluated) "the system evaluates with no services.boomdrive-crew.${setting}"
    ++ t.expect (undefined evaluated setting) "services.boomdrive-crew.${setting} is defined where it was left out"
  ) (lib.remove "repositories" (builtins.attrNames settings.developer));

  "Both forms" =
    refused "repositories and also cloud_id and blueprints"
      (form (d: d // { inherit (t.developer) repositories; } // cloud))
      [
        "services.boomdrive-crew.repositories"
        "services.boomdrive-crew.cloud_id"
        "both forms"
      ];

  "Neither form" = refused "none of repositories, cloud_id and blueprints" (form (d: d)) [
    "neither form"
    "services.boomdrive-crew.repositories"
    "services.boomdrive-crew.cloud_id with services.boomdrive-crew.blueprints"
  ];

  "A cloud drive with no blueprints repository" =
    refused "cloud_id and no blueprints" (form (d: d // { inherit (cloud) cloud_id; })) [
      "no services.boomdrive-crew.blueprints"
    ]
    ++ refused "blueprints and no cloud_id" (form (d: d // { inherit (cloud) blueprints; })) [
      "no services.boomdrive-crew.cloud_id"
    ];

  "A setting of another form" =
    t.expect (!evaluates (given "repositories" [ ])) "the system evaluates with no repository"
    ++ t.expect (
      !evaluates (given "repositories" [ "notes" ])
    ) "the system evaluates with a repository of no owner"
    ++ t.expect (
      !evaluates (given "accounts" (removeAttrs t.developer.accounts [ "reviewer" ]))
    ) "the system evaluates with no account for the reviewer"
    ++ t.expect (
      !evaluates (given "drive" "Elm")
    ) "the system evaluates with a drive crew does not accept";

  "A Mac of two drives" =
    t.expect (
      t.failures twoDrives == [ ]
    ) "the Mac of two drives fails: ${toString (t.failures twoDrives)}"
    ++ t.expect (evaluates twoDrives) "the Mac of two drives does not evaluate";

  "A drive of both forms" =
    refused "drives.oak in both forms"
      (withOak (t.developerDrives.drives.oak // { repositories = [ "acme/api" ]; }))
      [
        "services.boomdrive-crew.drives.oak.repositories"
        "services.boomdrive-crew.drives.oak.cloud_id"
      ];

  "A drive of neither form" = refused "drives.oak in neither form" (withOak { }) [
    "services.boomdrive-crew.drives.oak gives the drive's repositories in neither form"
    "services.boomdrive-crew.drives.oak.repositories"
    "services.boomdrive-crew.drives.oak.cloud_id with services.boomdrive-crew.drives.oak.blueprints"
  ];

  "A drive half in the cloud form" =
    refused "drives.oak with cloud_id and no blueprints" (withOak { cloud_id = "drv-b"; })
      [
        "no services.boomdrive-crew.drives.oak.blueprints"
      ];

  "A label crew does not accept" =
    refused "a drive labelled Oak"
      (t.hostDarwin (
        t.developerDrives
        // {
          drives = {
            inherit (t.developerDrives.drives) elm;
            Oak = t.developerDrives.drives.oak;
          };
        }
      ) { })
      [
        "the drive Oak"
        "services.boomdrive-crew.drives"
      ];

  "One drive either way" =
    t.expect (
      t.failures underDrives == [ ]
    ) "the drive elm under drives fails: ${toString (t.failures underDrives)}"
    ++ t.expect (
      fileOf base == pinned
    ) "the one drive elm's teams file is not nix/tests/files/developer.json: ${fileOf base}"
    ++
      t.expect (fileOf underDrives == pinned)
        "the drive elm under drives writes a teams file that is not nix/tests/files/developer.json: ${fileOf underDrives}"
    ++ t.expect (
      underDrives.config.services.boomdrive.accounts == config.services.boomdrive.accounts
    ) "the drive elm under drives gives the runner other accounts than the one drive elm";

  "Both ways" =
    refused "drive elm and also drives.oak"
      (t.hostDarwin (t.developer // { drives.oak = t.developerDrives.drives.oak; }) { })
      [
        "services.boomdrive-crew.drive "
        "services.boomdrive-crew.drives"
      ];

  "Repositories beside the drives" =
    refused "drives.elm and also repositories beside drives"
      (t.hostDarwin (
        noDrive
        // {
          inherit (t.developer) repositories;
          drives.elm.repositories = t.developer.repositories;
        }
      ) { })
      [
        "services.boomdrive-crew.repositories beside"
        "services.boomdrive-crew.drives"
      ];

  "No drive" = refused "no drive" (t.hostDarwin noDrive { }) [
    "services.boomdrive-crew.drives"
    "services.boomdrive-crew.drive "
  ];

  "A made-up developer's Mac of two drives" =
    t.expect (fileOf twoDrives == builtins.readFile ./files/developer-drives.json)
      "the Mac of two drives' teams file is not nix/tests/files/developer-drives.json: ${fileOf twoDrives}";

  "The runner's accounts on a Mac of two drives" =
    let
      drive = account: label: twoAccounts.${account}.drives.${label} or { };
    in
    t.expect (
      builtins.attrNames twoAccounts == [
        "elm"
        "oak"
      ]
    ) "services.boomdrive.accounts names ${toString (builtins.attrNames twoAccounts)}, not elm and oak"
    ++ lib.concatMap (
      account:
      t.expect (
        (twoAccounts.${account}.control_plane or null) == "crew"
      ) "the account ${account}'s control plane is not crew"
      ++ t.expect (
        (twoAccounts.${account}.state_repository or null) == "alice/crew-state"
      ) "the account ${account}'s state repository is not alice/crew-state"
      ++ t.expect (
        builtins.attrNames (twoAccounts.${account}.drives or { }) == [ account ]
      ) "the account ${account}'s drives are not ${account} alone"
    ) (builtins.attrNames twoAccounts)
    ++ t.expect (
      ((drive "elm" "elm").repositories or null) == {
        alice = [
          "notes"
          "app"
        ];
      }
    ) "the drive elm does not keep alice's notes and app, in that order"
    ++
      t.expect (((drive "oak" "oak").cloud_id or null) == "drv-b")
        "the drive oak gives cloud_id ${toString ((drive "oak" "oak").cloud_id or null)}, not drv-b"
    ++
      t.expect (((drive "oak" "oak").repositories or null) == { })
        "the drive oak keeps ${
          builtins.toJSON ((drive "oak" "oak").repositories or null)
        }, not no repository";

  "One state repository for two drives" =
    t.expect
      (
        map (drive: drive.label) twoTeams.drives == [
          "elm"
          "oak"
        ]
      )
      "the teams file's drives are ${
        toString (map (drive: drive.label) twoTeams.drives)
      }, not elm and oak"
    ++ t.expect (lib.all (
      drive: drive.state == "alice/crew-state"
    ) twoTeams.drives) "a drive of the teams file names no state repository alice/crew-state";

  "Two accounts in one session of the second drive" =
    t.expect (
      t.failures oakSplit != [ ]
    ) "oak's planner and reviewer on alice-review in the session oak pass"
    ++
      lib.concatMap
        (words: t.expect (lib.hasInfix words oakFailures) "the failure names no ${words}: ${oakFailures}")
        [
          "the drive oak's"
          "planner (alice-review)"
          "reviewer (alice-review)"
          "services.crew.settings.drives.oak.roles.<role>.session"
        ]
    ++ t.expect (!(lib.hasInfix "elm" oakFailures)) "the failure names elm: ${oakFailures}";

  "crew's revive on a Mac of two drives" =
    let
      line = plain (
        lib.last twoDrives.config.launchd.user.agents.crew-revive.serviceConfig.ProgramArguments
      );
    in
    t.expect (
      twoDrives.config.services.boomdrive-crew.sessions == [
        "elm"
        "oak"
      ]
    ) "revive is given ${toString twoDrives.config.services.boomdrive-crew.sessions}, not elm and oak"
    ++ t.expect (lib.hasSuffix "exec ${revive} elm oak" line) "crew-revive runs `${line}`, not the revive script with the sessions elm and oak";

  "The Boomdrive folder on a Mac of two drives" =
    let
      folder = "/Users/alice/Boomdrive";
      root = twoDrives.config.services.boomdrive.settings.repository_root;
    in
    t.expect (root == folder) "the runner's repository root is ${toString root}, not ${folder}"
    ++ t.expect (lib.all (
      drive: drive.folder == folder
    ) twoTeams.drives) "a drive's folder is not ${folder}"
    ++ t.expect (
      twoTeams.consoles == {
        elm = folder;
        oak = folder;
      }
    ) "the consoles of elm and oak are not ${folder}";
}

# The crew-flake spec's settings: a made-up fleet of four drives, keyed by
# label, on two made-up hosts, with home folders under the made-up user
# alice. It has the shape a host's teams file has (record 0064): host-a, a
# Mac, and host-b, a NixOS box; alder, birch and cedar on host-a, alder and
# birch sharing alder's state repository and cedar sharing alder's folder
# and naming two blueprints repos; dogwood on host-b in its own session,
# its planner in another and on another account; and host-a's consoles for
# the four, which nix/tests/files/fleet.json holds byte for byte. Then
# `runner`, the same drives with two kept repositories at the runner's
# container and view record 0060 lays out, which nix/tests/files/runner.json
# holds byte for byte, its link host host-a's Tailscale name and alder/site
# the one kit whose deployer offers deploys there (record 0071); and the
# fleet's drives split in two: `given`, each
# drive's `machine` and `state` alone, as another module gives them, and
# `own`, each drive's other keys, crew's own, which the host's settings
# keep. Each drive carries `runs` and `review` as record 0064's amendment
# of 2026-11-09 names them: every role `standing`, and a batch due after 5
# changes or 4 hours. Then `developer`, a made-up developer's settings of
# the host module, services.boomdrive-crew: the drive elm, keeping
# alice/notes and alice/app, its state repository alice/crew-state, every
# role on the account alice-work, and review links on localhost; and
# `developerCloud`, the same developer's attached Mac, which names the
# cloud drive drv-a and its blueprints repository alice/notes in place of
# the repositories; and `developerDrives`, the same developer's Mac of two
# drives under `drives`: elm, keeping alice/notes and alice/app, and oak,
# the cloud drive drv-b with its blueprints repository acme/blueprints.
let
  # Every role stands.
  standing = {
    design = "standing";
    planner = "standing";
    reviewer = "standing";
    ops = "standing";
    operator = "standing";
  };
  review = {
    after_changes = 5;
    after_hours = 4;
  };

  # Every role on one Claude account.
  every = account: {
    design = account;
    planner = account;
    reviewer = account;
    ops = account;
    operator = account;
  };
  alder = "/Users/alice/Code/alder";
  # The repositories alder's and cedar's folder keeps on host-a.
  alders = [
    "alder/blueprints"
    "alder/ledger"
    "alder/site"
  ];

  # A repository the runner keeps on host-a: its container and its view.
  kept = address: {
    dir = "/Users/alice/.local/share/runner/repositories/${address}";
    checkout = "/Users/alice/Code/views/${address}";
  };
in
rec {
  given = builtins.mapAttrs (_: drive: { inherit (drive) machine state; }) fleet.drives;
  own = builtins.mapAttrs (
    _: drive:
    builtins.removeAttrs drive [
      "machine"
      "state"
    ]
  ) fleet.drives;

  developer = {
    drive = "elm";
    repositories = [
      "alice/notes"
      "alice/app"
    ];
    state = "alice/crew-state";
    accounts = every "alice-work";
    link_host = "localhost";
  };

  developerCloud = removeAttrs developer [ "repositories" ] // {
    cloud_id = "drv-a";
    blueprints = "alice/notes";
  };

  developerDrives =
    removeAttrs developer [
      "drive"
      "repositories"
    ]
    // {
      drives = {
        elm.repositories = [
          "alice/notes"
          "alice/app"
        ];
        oak = {
          cloud_id = "drv-b";
          blueprints = "acme/blueprints";
        };
      };
    };

  runner = fleet // {
    repositories = {
      "birch/tool" = kept "birch/tool";
      "alder/site" = kept "alder/site";
    };
    link_host = "host-a.tail1234.ts.net";
    deployers = [ "alder/site" ];
  };

  fleet = {
    hosts = {
      host-a = {
        ssh = "host-a";
        kind = "darwin";
      };
      host-b = {
        ssh = "host-b";
        kind = "nixos";
      };
    };
    consoles = {
      inherit alder;
      birch = "/Users/alice/Code/birch";
      cedar = alder;
      dogwood = "/Users/alice/Code/clients/dogwood";
    };
    drives = {
      alder = {
        blueprints = [ "alder/blueprints" ];
        state = "alder/crew-state";
        machine = "host-a";
        session = "alder";
        folder = alder;
        repos = alders;
        accounts = every "alice";
        inherit review;
        runs = standing;
      };
      birch = {
        blueprints = [ "birch/blueprints" ];
        state = "alder/crew-state";
        machine = "host-a";
        session = "birch";
        folder = "/Users/alice/Code/birch";
        repos = map (name: "birch/${name}") [
          "blueprints"
          "engine"
          "pages"
          "tool"
        ];
        accounts = every "alice";
        inherit review;
        runs = standing;
      };
      cedar = {
        blueprints = [
          "alder/blueprints"
          "birch/blueprints"
        ];
        state = "alder/crew-state";
        machine = "host-a";
        session = "cedar";
        folder = alder;
        repos = alders;
        accounts = every "alice";
        inherit review;
        runs = standing;
      };
      dogwood = {
        blueprints = [ "dogwood/blueprints" ];
        state = "dogwood/crew-state";
        machine = "host-b";
        session = "dogwood-2";
        folder = "/home/alice/work";
        repos = [
          "birch/tool"
          "dogwood/api"
          "dogwood/blueprints"
          "dogwood/infra"
        ];
        accounts = every "alice-work" // {
          planner = "alice-review";
          reviewer = "alice-review";
        };
        inherit review;
        roles.planner.session = "dogwood-1";
        runs = standing;
      };
    };
  };
}

# What every case reads: flake.nix imported as an attribute set, and its
# outputs called with the lock's inputs and `self` as this tree, as
# flake-compat calls them (Boomdrive's nix/tests/lib.nix). An input that
# follows the root flake is this `self` too.
{ paths }:
let
  inherit ((import ../inputs.nix { inherit paths self; })) inputs;
  flake = import ../../flake.nix;
  outputs = flake.outputs (inputs // { inherit self; });
  # The tree by its path, never copied: the checks write nothing.
  self = outputs // {
    outPath = toString ../..;
    inherit inputs outputs;
    _type = "flake";
  };

  # A nix-darwin system of aarch64-darwin with the flake's host module for
  # the primary user alice, at /Users/alice, as host-a, its
  # services.boomdrive-crew `settings`, and the module `given`.
  hostDarwin =
    settings: given:
    inputs.nix-darwin.lib.darwinSystem {
      modules = [
        outputs.darwinModules.boomdrive-crew
        {
          nixpkgs.hostPlatform = "aarch64-darwin";
          system.primaryUser = "alice";
          users.users.alice.home = "/Users/alice";
          system.stateVersion = 6;
          services.crew.host = "host-a";
          services.boomdrive-crew = settings;
        }
        given
      ];
    };

  # A NixOS system of x86_64-linux with the flake's host module for the
  # normal user alice, the set's user, as host-b, its
  # services.boomdrive-crew `settings`, and the module `given`.
  hostNixos =
    settings: given:
    inputs.nixpkgs.lib.nixosSystem {
      modules = [
        outputs.nixosModules.boomdrive-crew
        {
          nixpkgs.hostPlatform = "x86_64-linux";
          users.users.alice.isNormalUser = true;
          boot.loader.grub.enable = false;
          fileSystems."/" = {
            device = "/dev/disk/by-label/nixos";
            fsType = "ext4";
          };
          system.stateVersion = "26.11";
          services = {
            crew.host = "host-b";
            boomdrive.user = "alice";
            boomdrive-crew = settings;
          };
        }
        given
      ];
    };

  # A nix-darwin system of aarch64-darwin that imports the flake's host
  # module, boomdrive-crew, and leaves services.boomdrive-crew off, for the
  # primary user alice, at /Users/alice, as host-a, with the set's switch
  # on, and the modules `given`: the runner's and the companions' modules
  # as a host that sets Boomdrive's options itself takes them.
  runnerDarwin =
    given:
    inputs.nix-darwin.lib.darwinSystem {
      modules = [
        outputs.darwinModules.boomdrive-crew
        {
          nixpkgs.hostPlatform = "aarch64-darwin";
          system.primaryUser = "alice";
          users.users.alice.home = "/Users/alice";
          system.stateVersion = 6;
          services.crew.host = "host-a";
          services.boomdrive.enable = true;
        }
      ]
      ++ given;
    };

  # A NixOS system of x86_64-linux that imports the flake's host module and
  # leaves services.boomdrive-crew off, for the normal user alice, the
  # set's user, as host-b, with the set's switch on, and the modules
  # `given`.
  runnerNixos =
    given:
    inputs.nixpkgs.lib.nixosSystem {
      modules = [
        outputs.nixosModules.boomdrive-crew
        {
          nixpkgs.hostPlatform = "x86_64-linux";
          users.users.alice.isNormalUser = true;
          boot.loader.grub.enable = false;
          fileSystems."/" = {
            device = "/dev/disk/by-label/nixos";
            fsType = "ext4";
          };
          system.stateVersion = "26.11";
          services = {
            crew.host = "host-b";
            boomdrive.enable = true;
            boomdrive.user = "alice";
          };
        }
      ]
      ++ given;
    };

  # The crit crew's reviews are built and tested against: the version
  # tests/stubs/crit says it behaves as, on its docstring's first line.
  critTested =
    let
      said = map (builtins.match ".*behaving as crit ([0-9]+[.][0-9]+[.][0-9]+) was read.*") (
        inputs.nixpkgs.lib.splitString "\n" (builtins.readFile ../../tests/stubs/crit)
      );
    in
    builtins.head (
      builtins.head (
        builtins.filter (m: m != null) said
        ++ [
          (throw "tests/stubs/crit says no crit it behaves as, `behaving as crit <x.y.z> was read`")
        ]
      )
    );

  # The made-up developer's settings, enabled, those of their attached
  # Mac, and those of their Mac of two drives.
  developer = (import ./settings.nix).developer // {
    enable = true;
  };
  developerCloud = (import ./settings.nix).developerCloud // {
    enable = true;
  };
  developerDrives = (import ./settings.nix).developerDrives // {
    enable = true;
  };
in
{
  inherit
    flake
    inputs
    outputs
    self
    ;
  inherit (inputs.nixpkgs) lib;

  # The systems the flake gives: Boomdrive's, since nixpkgs refuses
  # x86_64-darwin.
  systems = [
    "aarch64-darwin"
    "aarch64-linux"
    "x86_64-linux"
  ];

  # A failure where `holds` is false, as a list of what fails.
  expect = holds: what: if holds then [ ] else [ what ];

  # A nix-darwin system of aarch64-darwin with the flake's module enabled
  # for the primary user alice, at /Users/alice, as host-a with the made-up
  # fleet's drives, and the module `given`.
  darwinSystem =
    given:
    inputs.nix-darwin.lib.darwinSystem {
      modules = [
        outputs.darwinModules.default
        {
          nixpkgs.hostPlatform = "aarch64-darwin";
          system.primaryUser = "alice";
          users.users.alice.home = "/Users/alice";
          system.stateVersion = 6;
          services.crew = {
            enable = true;
            host = "host-a";
            settings = (import ./settings.nix).fleet;
          };
        }
        given
      ];
    };

  # A NixOS system of x86_64-linux with the flake's module enabled for the
  # normal user alice, beside the normal user bob, as host-b, the made-up
  # fleet's NixOS host, with its drives, and the module `given`.
  nixosSystem =
    given:
    inputs.nixpkgs.lib.nixosSystem {
      modules = [
        outputs.nixosModules.default
        {
          nixpkgs.hostPlatform = "x86_64-linux";
          users.users.alice.isNormalUser = true;
          users.users.bob.isNormalUser = true;
          boot.loader.grub.enable = false;
          fileSystems."/" = {
            device = "/dev/disk/by-label/nixos";
            fsType = "ext4";
          };
          system.stateVersion = "26.11";
          services.crew = {
            enable = true;
            user = "alice";
            host = "host-b";
            settings = (import ./settings.nix).fleet;
          };
        }
        given
      ];
    };

  inherit
    hostDarwin
    hostNixos
    runnerDarwin
    runnerNixos
    developer
    developerCloud
    developerDrives
    critTested
    ;

  # The made-up developer's systems with the module `given`: alice's Mac
  # and alice's NixOS machine, each with services.boomdrive-crew enabled
  # with the developer's settings.
  developerDarwin = hostDarwin developer;
  developerNixos = hostNixos developer;

  # The messages of the assertions a system fails.
  failures =
    evaluated: map (a: a.message) (builtins.filter (a: !a.assertion) evaluated.config.assertions);
}

# crew's flake (boomdrivedev/boomdrive record 0023; record 0058, flake.1): crew's
# package, built from this tree's plugin/, and its services.crew module for
# nix-darwin and NixOS, which writes crew's teams file and no other tool's.
# It takes Boomdrive's flake at its release tag, whose set holds no crew,
# no runner and none of crew's companions, and gives boomdrive-crew, a crew
# host's module: Boomdrive's set with crew and everything crew needs,
# chosen by a few settings (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake, a-host-has-no-runner).
# The runner's module, which runs Boomdrive's build of the runner, crew's
# companions, Pending You, Plannotator and plannotator-tui, and portless are
# this flake's, carried from Boomdrive v0.49.2, the last release whose set
# held them (nix/modules/runner, nix/modules/companions, nix/packages).
# The development shell is devenv's (devenv.nix); everything else of the
# flake's is under nix/, the moon project `nix` (flake.3).
{
  description = "crew: its package and the services.crew module that writes its teams file";

  inputs = {
    # Boomdrive's set at its release tag, whose module the host module
    # imports, and whose runner, `packages.<system>.boomdrive`, the runner's
    # module runs: v0.55.9, whose runner takes each drive's cloud drive from
    # the repositories host.toml registers and links none by its name, and
    # whose set's Flume, v0.51.4, writes those repositories into host.toml
    # and is each place's one submitter, claiming its worktree in sluice
    # host; a submit reads its base's records first, so a landed place is
    # never submitted again; its held start on Linux begins, under the PATH
    # a start with no hold has; `flume confirm` takes every key
    # `flume inbox` gives; and flume host's service PATH ends with the
    # user's ~/.local/bin, where Claude Code's own installer puts `claude`.
    # Its set's boom is v0.39.0, and where a host turns boom on,
    # services.boom.enable, the set gives Flume's agents boom's drive
    # variable, `services.flume.settings.agents.drive_variables =
    # [ "BOOM_DRIVE" ]`, so each agent runs boom against its place's drive
    # (flumes-agents-take-booms-drive-variable-where-boom-is-on); a host's
    # own list, `[ ]` among them, replaces it. Its sluice is v0.125.0, which
    # takes a claimed worktree's submission only from its claimant, and,
    # until its host answers a change, sends its client a `stderr` line
    # every ten seconds, which Flume's submit passes over, so a slow submit
    # reaches its answer; on a host attached to the cloud whose settings
    # name no `[forge]`, it pushes as the cloud's app, asking the cloud for
    # each repository's token, a `[forge]` winning. Its headwater is
    # v0.4.0. Its millpond, v0.2.0, keeps each drive's inbox in its store
    # for the drive, and the set ticks each drive
    # services.boomdrive.millpond.drives names, failing evaluation on
    # millpond's settings.inbox. Its timber, v0.16.0, keeps its records in
    # its store for each drive, naming what follows a channel an
    # installation, reads a repository's policy by its `[installations]`,
    # and fails evaluation on timber's settings.gate or settings.ledger;
    # its flake's sluice follows the set's. Where herdr is on, the set
    # writes herdr's configuration, `[terminal] shell_mode = "login"`, to
    # the set's user's ~/.config/herdr/config.toml where they have none, so
    # a pane Flume opens runs Flume's pane shell on Linux as on macOS.
    # Its set holds no crew, so the lock holds one crew, this flake's. Its
    # inputs stay as Boomdrive locks them.
    boomdrive.url = "github:boomdrivedev/boomdrive/v0.55.9";
    # Boomdrive's nixpkgs, so crew's package is built from the same nixpkgs
    # as the set's, whose paths the family's cache holds (Boomdrive core.47).
    nixpkgs.follows = "boomdrive/nixpkgs";
    # Boomdrive's nix-darwin, the one its module and the tests' systems are
    # made with. A host's configuration follows its own, which changes none
    # of the packages.
    nix-darwin.follows = "boomdrive/nix-darwin";
    # crit, which crew's readings run and Boomdrive's set does not install,
    # from its own flake at the release tag crew's reviews are built and
    # tested against, the version tests/stubs/crit behaves as, built with
    # Boomdrive's nixpkgs as crew is.
    crit = {
      url = "github:tomasz-tomczyk/crit/v0.23.3";
      inputs.nixpkgs.follows = "boomdrive/nixpkgs";
    };
    # crew's companions, which boomdrive-crew gives a crew host (Boom:
    # a-host-that-runs-crew-takes-the-boomdrive-crew-flake), each at the
    # source Boomdrive v0.49.2's set took. Pending You's command line as
    # Pending You publishes it on npm, since its source tags no release
    # and locks no dependency.
    pendingyou = {
      url = "https://registry.npmjs.org/pendingyou/-/pendingyou-0.41.0.tgz";
      flake = false;
    };
    # Plannotator and plannotator-tui, which publish no flake, through
    # numtide/llm-agents.nix's, which builds each from its source at its
    # release tag, at the commit Boomdrive v0.49.2's set took, which
    # carries Plannotator 0.28.61 and plannotator-tui 0.9.9, built with
    # Boomdrive's nixpkgs as crew is.
    llm-agents = {
      url = "github:numtide/llm-agents.nix/3c4f3e7ccf54c7279659536160f9c58de38073c1";
      inputs.nixpkgs.follows = "boomdrive/nixpkgs";
    };
    # Their herdr plugins, which tag no release of their own, each at the
    # commit Boomdrive v0.49.2's set took, which names that set's Pending
    # You and plannotator-tui.
    herdr-pendingyou = {
      url = "github:recordplane/herdr-pendingyou/d930a00715c2284254f8cb938fe683dca17163ac";
      flake = false;
    };
    herdr-annotate = {
      url = "github:plannotator/herdr-annotate/a9973b43c1fc90044a9f15755e310e12b8465abb";
      flake = false;
    };
    # portless publishes no flake, so crew builds it from its source at
    # its release tag by the recipe Boomdrive v0.49.2's set built it with,
    # nix/packages/portless.nix.
    portless = {
      url = "github:vercel-labs/portless/v0.17.0";
      flake = false;
    };
  };

  outputs =
    inputs@{
      self,
      nixpkgs,
      boomdrive,
      ...
    }:
    let
      inherit (nixpkgs) lib;
      # Boomdrive's systems: nixpkgs refuses x86_64-darwin.
      systems = [
        "aarch64-darwin"
        "aarch64-linux"
        "x86_64-linux"
      ];
      # The package's version is the one crew's release file in this tree
      # gives (nix/version.nix): a release's x.y.z at its tag, which the
      # release commit writes, and main's 0.0.0 as nixpkgs' form for an
      # untagged commit, of the tree's last change. Nothing else sets it.
      version = import ./nix/version.nix { inherit lib; } {
        release = lib.importJSON ./plugin/release.json;
        date = self.lastModifiedDate or "19700101";
      };

      packages = lib.genAttrs systems (
        system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
          crew = pkgs.callPackage ./nix/packages/crew.nix {
            inherit version;
            platforms = systems;
            # The commit the package's release file names; none for a tree
            # with uncommitted changes, whose build carries no release.
            commit = self.rev or null;
          };
          # crew's companions, which boomdrive-crew gives a crew host, each
          # by Boomdrive v0.49.2's recipe from the source its set took
          # (Boom: a-host-that-runs-crew-takes-the-boomdrive-crew-flake):
          # Pending You as it publishes it on npm, run on Node.js 24, and
          # Plannotator and plannotator-tui, unchanged, through
          # numtide/llm-agents.nix's flake, which builds each from its
          # source at its release tag, since neither publishes a flake.
          companions = {
            pendingyou = pkgs.callPackage ./nix/packages/pendingyou.nix { src = inputs.pendingyou; };
            inherit (inputs.llm-agents.packages.${system}) plannotator plannotator-tui;
          };
        in
        companions
        // {
          inherit crew;
          default = crew;
          # portless by Boomdrive v0.49.2's recipe from its source at its
          # release tag, as it publishes no flake.
          portless = pkgs.callPackage ./nix/packages/portless.nix { src = inputs.portless; };
          # The companions' herdr plugins, each at the commit the lock
          # names: Annotate's bin holds its runtime and the flake's
          # plannotator-tui, so herdr's link fetches nothing.
          pendingyou-herdr-plugin = pkgs.callPackage ./nix/packages/pendingyou-herdr-plugin.nix {
            src = inputs.herdr-pendingyou;
          };
          plannotator-herdr-plugin = pkgs.callPackage ./nix/packages/plannotator-herdr-plugin.nix {
            src = inputs.herdr-annotate;
            inherit (companions) plannotator-tui;
          };
          # crew's marketplace, boomdrive-crew, of crew's, Pending You's and
          # Plannotator's Claude Code plugins, which boomdrive-crew installs
          # by Claude Code's own commands.
          boomdrive-crew-claude-plugins = pkgs.callPackage ./nix/packages/claude-plugins.nix {
            inherit crew;
            inherit (companions) pendingyou plannotator;
            skill = ./nix/packages/pendingyou-skill.md;
          };
        }
      );

      # A module of a platform, keyed as Flume's flake keys its own, so a
      # configuration that imports it twice, directly and through
      # Boomdrive's module, declares services.crew once (flake.1).
      moduleOf = platform: file: {
        _file = file;
        key = "github:boomdrivedev/crew#${platform}Modules.crew";
        imports = [ (import file { inherit packages; }) ];
      };

      # crit for a system, from crit's own flake at its release tag.
      crit =
        system:
        inputs.crit.packages.${system}.crit
          or (throw "boomdrive-crew installs crit from crit's own flake, which gives no crit for ${system}");

      # A crew host's module of a platform, boomdrive-crew: Boomdrive's set
      # module of the platform, crew's own module, `crew`, the runner's
      # module and the companions' of the platform, each given Boomdrive's
      # input and this flake's packages, and the host module's file, keyed
      # as crew's own are, so a system that imports it twice declares
      # services.boomdrive-crew once (Boom:
      # a-host-that-runs-crew-takes-the-boomdrive-crew-flake).
      hostModuleOf = platform: crew: file: {
        _file = file;
        key = "github:boomdrivedev/crew#${platform}Modules.boomdrive-crew";
        imports = [
          boomdrive."${platform}Modules".default
          crew
          (import ./nix/modules/runner/${platform}.nix { inherit boomdrive; })
          (import ./nix/modules/companions/${platform}.nix { inherit packages; })
          (import file { inherit crit; })
        ];
      };
    in
    {
      inherit packages;

      # services.crew, which writes crew's teams file (flake.1, flake.2),
      # its package the flake's own above; and boomdrive-crew, a crew
      # host's module, services.boomdrive-crew.
      darwinModules = rec {
        crew = moduleOf "darwin" ./nix/modules/darwin.nix;
        default = crew;
        boomdrive-crew = hostModuleOf "darwin" crew ./nix/modules/host-darwin.nix;
      };
      nixosModules = rec {
        crew = moduleOf "nixos" ./nix/modules/nixos.nix;
        default = crew;
        boomdrive-crew = hostModuleOf "nixos" crew ./nix/modules/host-nixos.nix;
      };

      # An Apple silicon Mac's own flake, for `nix flake init -t`: one
      # nix-darwin system with boomdrive-crew and the host's choices in one
      # place, its crew input the release that made it (crew's setup skill,
      # setting-up-crew, starts from it).
      templates.darwin = {
        path = ./nix/templates/darwin;
        description = "An Apple silicon Mac's nix-darwin flake running a drive of crew's with crew's host module, boomdrive-crew";
      };
    };
}

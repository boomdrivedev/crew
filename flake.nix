# crew's flake (boomdrivedev/boomdrive record 0023; record 0058, flake.1): crew's
# package, built from this tree's plugin/, and its services.crew module for
# nix-darwin and NixOS, which writes crew's teams file and no other tool's.
# It takes Boomdrive's flake at its release tag, whose set holds no crew,
# no runner and none of crew's companions, and gives boomdrive-crew, a crew
# host's module: Boomdrive's set with crew and everything crew needs,
# chosen by a few settings (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake, a-host-has-no-runner).
# The runner's module, which runs Boomdrive's build of the runner, crew's
# companions, Pending You and portless, are this flake's, carried from
# Boomdrive v0.49.2, the last release whose set held them
# (nix/modules/runner, nix/modules/companions, nix/packages).
# The development shell is devenv's (devenv.nix); everything else of the
# flake's is under nix/, the moon project `nix` (flake.3).
{
  description = "crew: its package and the services.crew module that writes its teams file";

  inputs = {
    # Boomdrive's set at its release tag, whose module the host module
    # imports, and whose runner, `packages.<system>.boomdrive`, the runner's
    # module runs: v0.66.3, whose runner takes each drive's cloud drive
    # from the repositories host.toml registers and links none by its name,
    # and passes a crew part that a change of Flume's status wakes once in
    # each 15 seconds at most, reading Flume's status once in each pass;
    # whose runner reads Flume's version from flume host's answer to its
    # hello, not from `flume --version`, and launches nothing where that
    # answer names an older Flume than it runs with, or none, and on macOS
    # reads a line flume host wrote before it closed its end of the socket;
    # whose `boomdrive setup` gives `crew drive set` the kind each drive's
    # units launch as, `--unit-kind change`, which crew requires;
    # whose runner starts each of its processes through weir-resident's
    # child call, names its revision and its build and no version, and
    # builds from source with bindgen's libclang on every system; whose
    # set gives Flume's `[set]` the set's version and each tool's where
    # `services.boomdrive.version` holds the set's tag, a beta's with its
    # prerelease among them, which the host module gives from this flake's
    # lock; and whose set's
    # Flume, v0.60.0, is Flume's package, which names no version, given
    # the tag's by its `withVersion`, with `bin/flume.version` beside the
    # binary, which flume reads for its version; on nix-darwin the set's
    # signed copy of flume keeps that file beside it. Its Flume runs each
    # attached drive's places in a stream of the drive's own, names the
    # own work that holds an agent and reports it once past its limit,
    # reads the host's copy of each repository in its own process with no
    # git, takes an account up to 100 where a pool states no threshold,
    # writes those repositories into host.toml and is each place's one
    # submitter, claiming its worktree in sluice host; a submit reads its
    # base's records first, so a landed place is never submitted again;
    # a retry, by `flume retry` or by the answer to a decision, first ends
    # each agent that runs in the place, as a stop ends one, so a place
    # runs one stage entry's agents at a time; `flume clone <owner>/<name>`
    # prints where the host's clone of a repository is and each copy's last
    # fetch, fetching nothing; on NixOS a memory kill in flume host's unit
    # leaves flume host running, and status gives, as `unscoped`, why the
    # host held an agent in no scope of its own; its held start on Linux
    # begins, under the PATH a start with no hold has; `flume confirm`
    # takes every key `flume inbox` gives; flume host's service PATH ends
    # with the user's ~/.local/bin, where Claude Code's own installer puts
    # `claude`; its status, settles, wakes and binding read the host's
    # copy of each repository and give its age; it writes version 5 of its
    # drive's store; flume host records each standing follow of each drive
    # `[host] sources` names as the drive's source `headwater-follows`,
    # through the inbox `[host] inbox` names; and flume host takes the
    # work the cloud offers under a lease, its `[host] clones` unset unless
    # a host sets it. flume host keeps a main checkout of each repository a
    # drive of the accounts' host.toml keeps only where the managed layer
    # names both `[host] clones` and `[host] main_checkouts`, its module's
    # `host.main_checkouts`, which the set leaves unset and crew's modules
    # set nowhere, so a runner of this flake's keeps each view alone. Its Rex, which Flume's Rex profile drives, is 1.0.1.
    # Its set's boom is v0.45.2, whose package names no version, given the
    # tag's by its `withVersion`, with `bin/boom.version` beside the binary,
    # which boom reads, so a newer command asks an older `boom host` to end;
    # `boom --version` names its revision and its build; it commits only
    # version 1 of its store, as v0.39.0 did; a person signs an act with a
    # passkey or a security key through weir's signer; and `boom accept
    # --waiting --json`, which `crew claims` reads, still answers
    # `boom-waiting/1`. Where a host turns boom on,
    # services.boom.enable, the set gives Flume's agents boom's drive
    # variable, `services.flume.settings.agents.drive_variables =
    # [ "BOOM_DRIVE" ]`, so each agent runs boom against its place's drive
    # (flumes-agents-take-booms-drive-variable-where-boom-is-on); a host's
    # own list, `[ ]` among them, replaces it. Its sluice is v0.139.1, whose
    # package names no version, given the tag's by its `withVersion`, with
    # `bin/sluice.version` beside the binaries, which sluice reads, and
    # whose `sluice --version` names its revision and its build; its
    # store speaks versions 1 to 5 and 7, 7 the quarantine's events, by
    # which a branch's gate quarantines a flaky test under the policy's
    # `[quarantine]`; a policy's `[costs]` declares what each check costs a
    # host and `[place]` where each may run, and a run holds the cores and
    # memory its checks declare, crew's policy declaring neither; its
    # telemetry sends `sluice.host.cores.*` and `sluice.host.memory.*` in
    # place of `sluice.host.bound`; a refused write of a branch's state
    # fetches every signer's runs with it; on NixOS its unit sets
    # `OOMPolicy=continue` and delegates the memory controller, so a memory
    # kill ends only the run that caused it; a room's reserve keeps cores
    # for submissions' runs only while they hold less than it; `sluice
    # exec` runs only the checks that may run on its host's system, saying
    # `left out: <check> runs only on <systems>` of each other, crew's
    # policy requiring none on one system alone; a submission of a branch
    # to the base it follows is refused while a take of that base into the
    # branch is open, exiting 2, naming the take and queueing nothing,
    # unless that base's queue already holds the branch's own submission,
    # so neither withdraws the other; a candidate lands only with a result for
    # every check the gate in force requires; a check's toolchain, crew's
    # devenv, is sourced by the first bash of version 4 or later on the
    # run's PATH, one with none refused; a run's nix builds take its cores,
    # one build at a time; and its worktrunk, v0.85.1, is the one its tree
    # pins. It
    # keeps each worktree's claim in its store of the host, `sluice_host`,
    # and reads none in `sluice_local`; takes each landing on a base into
    # each branch it made from that base; runs the early check of each
    # held worktree where `[conflicts] early_check` is unset; fetches a
    # run's locked dependencies first where its policy holds it from the
    # network; gives a manual branch's gate its count of approvals; and
    # takes a claimed worktree's submission only from its claimant, and,
    # until its host answers a change, sends its client a `stderr` line
    # every ten seconds, which Flume's submit passes over, so a slow submit
    # reaches its answer; on a host attached to the cloud whose settings
    # name no `[forge]`, it pushes as the cloud's app, asking the cloud for
    # each repository's token, a `[forge]` winning; its host fetches a
    # repository only when an act asks, its overview giving the age of
    # each copy; and on nix-darwin its agent waits at a Mac's first switch
    # until the switch has put sluice in place. With the set's caches on,
    # `services.boomdrive.caches.enable`, sluice's configuration holds the
    # set's three `[[caches]]` entries, the compiler cache's, moon's and
    # Nix's, Nix's the folder `<home>/.cache/nix` with the nix daemon's
    # socket, `/nix/var/nix/daemon-socket/socket`, and no variable, so a
    # check that runs nix in sluice's sandbox writes Nix's fetcher cache
    # and builds through the daemon
    # (a-places-checks-share-the-hosts-caches-with-the-merge-queue). Its
    # headwater is v0.6.0, whose package names no version, so the set takes
    # headwater's version, and its plugin's, from the tag; it keeps each
    # repository's held state in its store for the drive, which it speaks
    # at version 1, named by `--drive`, else HEADWATER_DRIVE, else `local`.
    # Its Rollway, the family's planning tool, is v0.3.1, whose package
    # names no version, so the set takes Rollway's version from the tag;
    # it writes versions 1, 2, 4 and 5 of its store, and gives each bolt an
    # owner and a promotion policy. It is
    # installed by a switch of its own the set's switch turns on, and gives
    # Flume its plugin's kinds, `plan` as v0.2.2 had it, as the source
    # `rollway`, locking no kind. Its SecretSpec, from its nixpkgs, is installed by a switch of
    # its own the set's switch turns on, and its user-global file is
    # written only where a host names `services.boomdrive.secretspec.provider`
    # and a user has none. Its agents' two users,
    # `services.boomdrive.agentUsers.enable`, are off by default.
    # Its millpond, v0.2.0, keeps each drive's inbox in its store
    # for the drive, and the set ticks each drive
    # services.boomdrive.millpond.drives names, failing evaluation on
    # millpond's settings.inbox; where Flume is on, it gives Flume's
    # managed configuration `[host] inbox = "millpond"` and
    # `[host] sources`, those drives, each a default a host's own value
    # wins whole, so a host that names no drive there gets neither. Its
    # timber, v0.16.0, keeps its records in its store for each drive,
    # naming what follows a channel an installation, reads a repository's
    # policy by its `[installations]`, and fails evaluation on timber's
    # settings.gate or settings.ledger; its flake's sluice follows the
    # set's. Where herdr is on, the set
    # writes herdr's configuration, `[terminal] shell_mode = "login"`, to
    # the set's user's ~/.config/herdr/config.toml where they have none, so
    # a pane Flume opens runs Flume's pane shell on Linux as on macOS.
    # Its set holds no crew, so the lock holds one crew, this flake's. Its
    # inputs stay as Boomdrive locks them, `timber-publish` among them, a
    # file Boomdrive's own publish alone runs and no host takes.
    boomdrive.url = "github:boomdrivedev/boomdrive/v0.66.3";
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
    # a-host-that-runs-crew-takes-the-boomdrive-crew-flake), Pending You and
    # portless, each at the source Boomdrive v0.49.2's set took. Pending
    # You's command line as Pending You publishes it on npm, since its
    # source tags no release and locks no dependency.
    pendingyou = {
      url = "https://registry.npmjs.org/pendingyou/-/pendingyou-0.41.0.tgz";
      flake = false;
    };
    # Pending You for Herdr, which tags no release of its own, at the
    # commit Boomdrive v0.49.2's set took, which names that set's Pending
    # You.
    herdr-pendingyou = {
      url = "github:recordplane/herdr-pendingyou/d930a00715c2284254f8cb938fe683dca17163ac";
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
      packages = lib.genAttrs systems (
        system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
          # crew, with no version (nix/packages/crew.nix); its
          # `withVersion "<x.y.z>"` gives the same plugin at a version.
          crew = pkgs.callPackage ./nix/packages/crew.nix {
            platforms = systems;
            # The commit the package's release file and manifest name; none
            # for a tree with uncommitted changes, whose build names none.
            commit = self.rev or null;
          };
          # crew's companion Pending You, which boomdrive-crew gives a crew
          # host, by Boomdrive v0.49.2's recipe from the source its set took
          # (Boom: a-host-that-runs-crew-takes-the-boomdrive-crew-flake): as
          # Pending You publishes it on npm, run on Node.js 24.
          pendingyou = pkgs.callPackage ./nix/packages/pendingyou.nix { src = inputs.pendingyou; };
        in
        {
          inherit crew pendingyou;
          default = crew;
          # portless by Boomdrive v0.49.2's recipe from its source at its
          # release tag, as it publishes no flake.
          portless = pkgs.callPackage ./nix/packages/portless.nix { src = inputs.portless; };
          # Pending You for Herdr, at the commit the lock names.
          pendingyou-herdr-plugin = pkgs.callPackage ./nix/packages/pendingyou-herdr-plugin.nix {
            src = inputs.herdr-pendingyou;
          };
          # crew's marketplace, boomdrive-crew, of crew's and Pending You's
          # Claude Code plugins, which boomdrive-crew installs by Claude
          # Code's own commands.
          boomdrive-crew-claude-plugins = pkgs.callPackage ./nix/packages/claude-plugins.nix {
            inherit crew pendingyou;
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
          # The set's release tag, which the flake that pins the set fills
          # (Boomdrive's services.boomdrive.version,
          # the-set-gives-flume-its-versions-in-host-set): for a host that
          # takes the set through crew's lock, that flake is this one, so
          # the tag is read from this flake's own lock, and Flume's `[set]`
          # names the set's version and each tool's. At mkDefault, so a host
          # that pins the set itself, by a follows of crew's `boomdrive`
          # input onto its own, gives its own tag from its own lock. Given
          # whether services.boomdrive-crew is on or off, since it says
          # which set's module the system imports.
          { services.boomdrive.version = lib.mkDefault (boomdrive.lib.pinnedTag ./flake.lock "boomdrive"); }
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

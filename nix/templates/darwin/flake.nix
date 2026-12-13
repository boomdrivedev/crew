# This Mac's own flake: one nix-darwin system that runs a drive of crew's
# through crew's host module, boomdrive-crew. It started from crew's
# template, `nix flake init -t github:boomdrivedev/crew/<tag>#darwin`, and
# it is the one place this host's choices live: change the `let` below,
# commit, and switch with
# `sudo /run/current-system/sw/bin/darwin-rebuild switch --flake ~/.config/nix-darwin#<host>`.
# Keep it in its own git repository; it names your repositories and
# accounts, so push it nowhere you have not chosen to.
{
  description = "This Mac's nix-darwin flake, running a drive of crew's with crew's host module, boomdrive-crew";

  inputs = {
    # crew's flake, at the release this host runs. No release of crew
    # writes its tag here: this host's flake sets the tag of the release it
    # runs, `github:boomdrivedev/crew/v<x.y.z>`; to take a new release, set
    # the tag and run `nix flake update crew`.
    crew.url = "github:boomdrivedev/crew";
    # crew's nix-darwin and nixpkgs, so this host is built from the nixpkgs
    # whose paths the family's cache holds.
    nix-darwin.follows = "crew/nix-darwin";
    nixpkgs.follows = "crew/nixpkgs";
  };

  outputs =
    { crew, nix-darwin, ... }:
    let
      # This Mac's name, as `hostname -s` gives it, in crew's form:
      # lower-case letters, digits and hyphens. crew reads its host from
      # that name, and it keys the system below. Where the Mac's own name
      # is not in that form, the setup gives it one and sets
      # `networking.hostName` and `networking.localHostName` to it.
      host = "host-a";

      # The Mac's user who runs the drive, as `id -un` gives it; their home
      # is /Users/<user>.
      user = "alice";

      # The drive's label: lower-case letters, digits and hyphens, starting
      # with a letter or digit. It names the drive's herdr session and its
      # folder, ~/Boomdrive/<drive>, where each of its repositories has its
      # checkout, at ~/Boomdrive/<drive>/<owner>/<name>.
      drive = "elm";

      # The drive's repositories, in one of two forms. On a Mac with no
      # attach to Boomdrive Cloud: `repositories`, its GitHub repositories,
      # each `owner/name`, the first its blueprints repository, where its
      # main level works, with `cloud_id` and `blueprints` null. On a Mac
      # attached to Boomdrive Cloud: `repositories` null, `cloud_id` the id
      # of the drive in the cloud, and `blueprints` its blueprints
      # repository, `owner/name`; the drive's other repositories are the
      # ones picked on the cloud's page, which reach the Mac with no edit
      # here.
      repositories = [
        "alice/notes"
        "alice/app"
      ];
      cloud_id = null;
      blueprints = null;

      # The drive's state repository, `owner/name`, private, which holds
      # its plan and run record.
      state = "alice/crew-state";

      # The Claude account each of the drive's five roles runs under, by
      # the name crew gives the Claude sign-in, which the setup takes from
      # the GitHub login in lower case; roles in one herdr session share
      # one.
      accounts = {
        design = "alice-work";
        planner = "alice-work";
        reviewer = "alice-work";
        ops = "alice-work";
        operator = "alice-work";
      };

      # The host review links open on: localhost, or this Mac's Tailscale
      # name where Tailscale runs.
      link_host = "localhost";
    in
    {
      darwinConfigurations.${host} = nix-darwin.lib.darwinSystem {
        modules = [
          crew.darwinModules.boomdrive-crew
          (
            { pkgs, ... }:
            {
              nixpkgs.hostPlatform = "aarch64-darwin";
              system.primaryUser = user;
              users.users.${user}.home = "/Users/${user}";
              system.stateVersion = 6;

              # Flakes on, and the family's cache trusted, as Boomdrive's
              # install wrote them: nix-darwin writes the host's nix.conf.
              nix.settings = {
                experimental-features = [
                  "nix-command"
                  "flakes"
                ];
                extra-substituters = [ "https://boomdrive.cachix.org" ];
                extra-trusted-public-keys = [
                  "boomdrive.cachix.org-1:vHLgmasPg2jKqkvPXWOOrYzspoGL2xxsW4fAuHBtiag="
                ];
              };

              # git and GitHub's command line, which the drive's state and
              # this flake's upkeep need.
              environment.systemPackages = [
                pkgs.git
                pkgs.gh
              ];

              services.crew.host = host;
              services.boomdrive-crew = {
                enable = true;
                inherit
                  drive
                  repositories
                  cloud_id
                  blueprints
                  state
                  accounts
                  link_host
                  ;
              };
            }
          )
        ];
      };
    };
}

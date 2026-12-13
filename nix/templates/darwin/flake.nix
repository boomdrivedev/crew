# This Mac's own flake: one nix-darwin system that runs each drive of
# crew's its `let` names, through crew's host module, boomdrive-crew. It
# started from crew's template,
# `nix flake init -t github:boomdrivedev/crew/<tag>#darwin`, and it is the
# one place this host's choices live: change the `let` below, commit, and
# switch with
# `sudo /run/current-system/sw/bin/darwin-rebuild switch --flake ~/.config/nix-darwin#<host>`.
# Keep it in its own git repository; it names your repositories and
# accounts, so push it nowhere you have not chosen to.
{
  description = "This Mac's nix-darwin flake, running each of its drives of crew's with crew's host module, boomdrive-crew";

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

      # The Mac's user who runs the drives, as `id -un` gives it; their
      # home is /Users/<user>.
      user = "alice";

      # The drives this Mac runs, each by its label: lower-case letters,
      # digits and hyphens, starting with a letter or digit, which names
      # the drive's herdr session. Each gives its repositories in one of
      # two forms. On a Mac with no attach to Boomdrive Cloud:
      # `repositories`, the drive's GitHub repositories, each
      # `owner/name`, the first the one where the drive's own agents work.
      # On a Mac attached to Boomdrive Cloud: `cloud_id`, the drive's id in
      # the cloud, and `blueprints`, the repository, `owner/name`, its
      # agents work in; the drive's other repositories are the ones picked
      # on the cloud's page, which reach the Mac with no edit here. Every
      # drive's repositories have their checkouts in one folder, at
      # ~/Boomdrive/<owner>/<name>. To add a drive, remove one or change
      # one, edit `drives` alone, commit, and switch.
      drives = {
        elm = {
          repositories = [
            "alice/notes"
            "alice/app"
          ];
        };
      };

      # The state repository every drive shares, `owner/name`, private,
      # which holds each drive's plan and run record.
      state = "alice/crew-state";

      # The Claude account each of every drive's five roles runs under, by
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
                  drives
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

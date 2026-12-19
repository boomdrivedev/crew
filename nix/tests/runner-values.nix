# The runner's file's values for the host-runner spec's cases, by the
# made-up fleet's names (nix/tests/settings.nix): the accounts `own`,
# `home` and `work`, the drives `home` and `garden`, the repositories
# `birch/tool`, `alder/site` and `alder/ledger`, the state repository
# `alder/crew-state`, and crew's hosts `host-a` and `host-b`. Each is
# services.boomdrive less its `enable`, its `accounts` and `settings`, as
# Boomdrive v0.49.2's nix/tests/settings.nix gave its own; the files under
# nix/tests/files/runner hold, byte for byte, what Boomdrive v0.49.2's
# renderer gives for each, crew's module on for `crew` with `home` set up
# on `host-a`.
{
  # "Only accounts": nothing set.
  empty = { };

  # "A host under crew": the account `own`, under crew, naming its crew
  # state repository, whose drive `home` keeps two repositories, with the
  # runner's own keys and the App; the module writes the crew table.
  crew = {
    accounts.own = {
      control_plane = "crew";
      state_repository = "alder/crew-state";
      drives.home.repositories = {
        birch = [ "tool" ];
        alder = [ "site" ];
      };
    };
    settings = {
      repository_root = "~/Code";
      fetch_interval = "2m";
      code_workspaces = true;
      forge = {
        app_id = 1;
        key_file = "~/.config/boomdrive/app.pem";
      };
    };
  };

  # "A host under a hosted control plane": the account `home`, whose drive
  # `garden` keeps the one repository the host keeps, served it, and the
  # account `work`, with no drive, none.
  hosted = {
    accounts = {
      home = {
        control_plane = "hosted";
        drives.garden.repositories.birch = [ "tool" ];
      };
      work.control_plane = "hosted";
    };
    settings.control_plane.hosted = {
      url = "https://control.example";
      partitions = [
        {
          label = "home";
          repositories = [ "birch/tool" ];
        }
        {
          label = "work";
          repositories = [ ];
        }
      ];
    };
  };

  # "A drive with its cloud id beside a drive with none": the account
  # `own`, whose drive `home` keeps birch/tool and names the drive in the
  # cloud `drv-a`, and whose drive `garden` keeps alder/site and names none.
  cloud = {
    accounts.own.drives = {
      home = {
        repositories.birch = [ "tool" ];
        cloud_id = "drv-a";
      };
      garden.repositories.alder = [ "site" ];
    };
  };
}

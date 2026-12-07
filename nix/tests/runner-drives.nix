# The host-runner spec's cases on each drive's stream in Flume's own
# module (Boom: a-host-that-runs-crew-takes-the-boomdrive-crew-flake),
# carried from Boomdrive v0.49.2's nix/tests/drives.nix by the made-up
# fleet's names: what crew's runner module gives Flume's settings of each
# drive of this host, read from the system's
# `config.services.flume.settings`, in a system of boomdrive-crew with the
# set's switch on, on nix-darwin as host-a and on NixOS as host-b.
t:
let
  inherit (t) lib;

  # Each platform's system of the modules `given`, and its host.
  platforms = {
    "nix-darwin" = {
      of = t.runnerDarwin;
      host = "host-a";
    };
    NixOS = {
      of = t.runnerNixos;
      host = "host-b";
    };
  };
  onEach = check: lib.concatLists (lib.mapAttrsToList check platforms);

  # The drive `home` of the account `own`, keeping birch/tool, with
  # `extra`.
  home = extra: {
    services.boomdrive.accounts.own.drives.home = {
      repositories.birch = [ "tool" ];
    }
    // extra;
  };

  flumeOf = evaluated: evaluated.config.services.flume.settings;
  # A stream of Flume's settings as the module gives it: its room, its
  # priority and the agents each label is owed; null where there is none.
  streamOf =
    evaluated: name:
    let
      streams = (flumeOf evaluated).streams or null;
      stream = if streams == null then null else streams.${name} or null;
    in
    if stream == null then
      null
    else
      {
        inherit (stream) agents;
        priority = stream.priority or null;
        owed = lib.mapAttrs (_: label: label.owed) (stream.labels or { });
      };
  repoOf =
    evaluated: address:
    let
      repos = (flumeOf evaluated).repos or null;
    in
    if repos == null then null else repos.${address}.stream or null;
in
{
  "A drive's stream by default" = onEach (
    platform:
    { of, ... }:
    let
      evaluated = of [ (home { }) ];
      expected = {
        agents = 4;
        priority = null;
        owed = {
          operation = 1;
          planning = 2;
        };
      };
    in
    t.expect (
      t.failures evaluated == [ ]
    ) "the ${platform} system fails: ${toString (t.failures evaluated)}"
    ++
      t.expect (streamOf evaluated "home" == expected)
        "the ${platform} system's Flume stream home is ${builtins.toJSON (streamOf evaluated "home")}, not ${builtins.toJSON expected}"
    ++ t.expect (
      repoOf evaluated "birch/tool" == "home"
    ) "the ${platform} system runs birch/tool in ${toString (repoOf evaluated "birch/tool")}, not home"
  );

  "A drive of another machine" = onEach (
    platform:
    { of, ... }:
    let
      evaluated = of [ (home { machine = "host-z"; }) ];
    in
    t.expect (
      streamOf evaluated "home" == null
    ) "the ${platform} system gives Flume the stream of a drive of host-z"
    ++ t.expect (
      repoOf evaluated "birch/tool" == null
    ) "the ${platform} system gives Flume birch/tool, kept by a drive of host-z"
  );

  "One stream for two drives" = onEach (
    platform:
    { of, ... }:
    let
      evaluated = of [
        {
          services.boomdrive.accounts.own.drives = {
            home = {
              stream.name = "shared";
              repositories.birch = [ "tool" ];
            };
            garden = {
              stream.name = "shared";
              repositories.alder = [ "site" ];
            };
          };
        }
      ];
      said = toString (t.failures evaluated);
    in
    t.expect (lib.hasInfix "shared" said && lib.hasInfix "home" said && lib.hasInfix "garden" said)
      "the ${platform} system with two drives in the stream shared fails with ${said}, naming not the stream and both drives"
  );

  "A host's own room and rule" = onEach (
    platform:
    { of, ... }:
    let
      evaluated = of [
        (home {
          stream = {
            agents = 6;
            priority = 3;
            labels.operation.owed = 2;
          };
        })
        { services.flume.settings.streams.home.agents = 9; }
      ];
      expected = {
        agents = 9;
        priority = 3;
        owed = {
          operation = 2;
          planning = 2;
        };
      };
    in
    t.expect (streamOf evaluated "home" == expected)
      "the ${platform} system's Flume stream home is ${builtins.toJSON (streamOf evaluated "home")}, not ${builtins.toJSON expected}"
  );
}

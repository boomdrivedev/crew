# The host-runner spec's cases on crew's source to Flume (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake), carried from
# Boomdrive v0.49.2's nix/tests/sources.nix: in a system of boomdrive-crew,
# crew's module on gives Flume crew's source, its kinds folder and its
# roles file, a host's own value winning key by key; crew's module off
# gives none.
t:
let
  inherit (t) lib;
  settings = import ./settings.nix;

  crewOn = {
    services.crew = {
      enable = true;
      settings = {
        inherit (settings.fleet) hosts;
        drives.birch = settings.own.birch;
      };
    };
  };
  sourcesOf = evaluated: evaluated.config.services.flume.sources;
  expected = {
    kinds_dir = "~/.local/share/flume/kinds/crew";
    roles = "~/.local/state/crew/flume/roles.toml";
  };
  crewSource =
    evaluated:
    lib.filterAttrs (
      name: _:
      builtins.elem name [
        "kinds_dir"
        "roles"
      ]
    ) ((sourcesOf evaluated).crew or { });
in
{
  "crew's source with crew on" =
    lib.concatMap
      (
        of:
        let
          evaluated = of [ crewOn ];
        in
        t.expect (crewSource evaluated == expected)
          "services.flume.sources.crew is ${builtins.toJSON (crewSource evaluated)}, not ${builtins.toJSON expected}"
      )
      [
        t.runnerDarwin
        t.runnerNixos
      ];

  "No source with crew off" =
    lib.concatMap
      (
        of:
        let
          evaluated = of [ ];
        in
        t.expect (!(sourcesOf evaluated ? crew)) "services.flume.sources holds crew with crew's module off"
      )
      [
        t.runnerDarwin
        t.runnerNixos
      ];

  "A host's own kinds folder for crew" =
    let
      evaluated = t.runnerDarwin [
        crewOn
        { services.flume.sources.crew.kinds_dir = "/srv/kinds"; }
      ];
    in
    t.expect (crewSource evaluated == expected // { kinds_dir = "/srv/kinds"; })
      "services.flume.sources.crew is ${builtins.toJSON (crewSource evaluated)}, not the host's kinds folder beside crew's roles file";
}

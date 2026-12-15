# The crew-flake spec's cases on the set's release tag (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake;
# the-set-gives-flume-its-versions-in-host-set): a system that imports
# boomdrive-crew gives Boomdrive's `services.boomdrive.version` the tag
# flake.lock pins the `boomdrive` input at, at mkDefault, so Flume's
# `set.version` is that tag without its `v`, on nix-darwin as host-a and
# on NixOS as host-b with the set's switch on, and with the developer's
# host module on; and a host's own tag wins.
t:
let
  inherit (t) lib;

  lock = lib.importJSON ../../flake.lock;
  tag = lock.nodes.${lock.nodes.${lock.root}.inputs.boomdrive}.original.ref or null;

  platforms = {
    "nix-darwin" = t.runnerDarwin;
    NixOS = t.runnerNixos;
  };
  onEach = check: lib.concatLists (lib.mapAttrsToList check platforms);

  versionOf = evaluated: evaluated.config.services.boomdrive.version;
  setOf = evaluated: (evaluated.config.services.flume.settings.set or { }).version or null;

  own = "v0.1.0";
in
{
  "The set's release tag" =
    t.expect (
      builtins.isString tag && builtins.match "v[0-9]+[.][0-9]+[.][0-9]+" tag != null
    ) "the lock's boomdrive input is at ${builtins.toJSON tag}, no release tag"
    ++ onEach (
      platform: of:
      let
        evaluated = of [ ];
      in
      t.expect (versionOf evaluated == tag)
        "the ${platform} system's services.boomdrive.version is ${builtins.toJSON (versionOf evaluated)}, not the lock's ${tag}"
      ++
        t.expect (setOf evaluated == lib.removePrefix "v" tag)
          "the ${platform} system's Flume set.version is ${builtins.toJSON (setOf evaluated)}, not ${lib.removePrefix "v" tag}"
    );

  "The set's release tag with the host module on" =
    let
      evaluated = t.developerDarwin { };
    in
    t.expect (versionOf evaluated == tag)
      "the developer's Mac's services.boomdrive.version is ${builtins.toJSON (versionOf evaluated)}, not the lock's ${tag}";

  "A host's own release tag" = onEach (
    platform: of:
    let
      evaluated = of [ { services.boomdrive.version = own; } ];
    in
    t.expect (versionOf evaluated == own)
      "the ${platform} system's services.boomdrive.version is ${builtins.toJSON (versionOf evaluated)}, not the host's ${own}"
    ++ t.expect (
      setOf evaluated == "0.1.0"
    ) "the ${platform} system's Flume set.version is ${builtins.toJSON (setOf evaluated)}, not 0.1.0"
  );
}

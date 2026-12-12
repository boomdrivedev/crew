# The crew-flake spec's package, which names no version, and its release
# (flake.1): the flake's outputs called with `self` given a commit, each
# system's crew.release that commit alone, its install writing it to
# plugin/release.json and as the plugin manifest's `version`; with the
# tests' own `self`, which has no commit, as a tree with uncommitted
# changes has none, no release and neither written. The package is
# `crew` with no version, and `withVersion` gives the same plugin at a
# version, x.y.z, or fails. And the host-setup spec's skill: each
# system's package's source holds crew's setup skill by its path, found
# with no file read.
t:
let
  inherit (t) lib systems;
  rev = "fcedc22e6df6380f1f640efac5f796416b1fb4c9";
  committed = t.flake.outputs (
    t.inputs
    // {
      self = t.self // {
        inherit rev;
      };
    }
  );

  # A system's failures where its package carries `commit`'s release, or
  # none where `commit` is null, its install then writing no release file
  # and no manifest version.
  carries =
    outputs: commit: system:
    let
      crew = outputs.packages.${system}.crew;
      writes = lib.hasInfix "plugin/release.json" crew.installPhase;
      versions = lib.hasInfix ".version = $revision" crew.installPhase;
    in
    if commit == null then
      t.expect (
        crew.release == null
      ) "packages.${system}.crew.release is ${builtins.toJSON crew.release}, not null"
      ++ t.expect (!writes) "packages.${system}.crew's install writes plugin/release.json"
      ++ t.expect (!versions) "packages.${system}.crew's install writes the manifest's version"
    else
      t.expect (
        crew.release == { inherit commit; }
      ) "packages.${system}.crew.release is ${builtins.toJSON crew.release}, not ${commit} alone"
      ++ t.expect writes "packages.${system}.crew's install writes no plugin/release.json"
      ++ t.expect (lib.hasInfix (builtins.toJSON crew.release) crew.installPhase) "packages.${system}.crew's install writes another release than its own"
      ++ t.expect (
        versions && lib.hasInfix commit crew.installPhase
      ) "packages.${system}.crew's install writes no ${commit} as the manifest's version";

  # A system's failures where its package has a version or another name.
  unversioned =
    system:
    let
      inherit (t.outputs.packages.${system}) crew;
    in
    t.expect (crew.name == "crew") "packages.${system}.crew.name is ${crew.name}, not crew"
    ++ t.expect (!(crew ? version)) "packages.${system}.crew gives the version ${crew.version or ""}";

  # A system's failures where `withVersion "0.78.0"` on the committed
  # outputs is not the same plugin at 0.78.0 naming the commit, with its
  # own wrapper.
  versioned =
    system:
    let
      inherit (committed.packages.${system}) crew;
      given = crew.withVersion "0.78.0";
      release = {
        commit = rev;
        version = "0.78.0";
      };
    in
    t.expect (
      given.version == "0.78.0"
    ) "packages.${system}.crew.withVersion \"0.78.0\" is at ${given.version}"
    ++ t.expect (
      given.pname == "crew"
    ) "packages.${system}.crew.withVersion \"0.78.0\" is named ${given.pname}"
    ++ t.expect (
      given.release == release
    ) "packages.${system}.crew.withVersion \"0.78.0\"'s release is ${builtins.toJSON given.release}"
    ++ t.expect (
      lib.hasInfix "plugin/release.json" given.installPhase
      && lib.hasInfix (builtins.toJSON release) given.installPhase
    ) "packages.${system}.crew.withVersion \"0.78.0\"'s install writes no ${builtins.toJSON release}"
    ++ t.expect (lib.hasInfix ''exec "$out/plugin/bin/crew"'' given.installPhase) "packages.${system}.crew.withVersion \"0.78.0\"'s bin/crew runs no plugin/bin/crew of its own";

  # A system's failures where withVersion takes a version that is not
  # x.y.z.
  refuses =
    system:
    let
      inherit (t.outputs.packages.${system}) crew;
      odd = builtins.tryEval (crew.withVersion "0.78").drvPath;
    in
    t.expect (!odd.success) "packages.${system}.crew.withVersion \"0.78\" evaluates, where it fails";

  # A system's failures where its package's source, the tree's plugin/,
  # does not hold crew's setup skill: the file stands in the tree the
  # source is cut from, and the source's filter keeps it.
  skill = "plugin/skills/setting-up-crew/SKILL.md";
  holdsSkill =
    system:
    let
      inherit (t.outputs.packages.${system}.crew) src;
      path = src.origSrc + "/${skill}";
    in
    t.expect (
      builtins.pathExists path && src.filter (toString path) "regular"
    ) "packages.${system}.crew's source holds no ${skill}";
in
{
  "The package names no version" = lib.concatMap unversioned systems;
  "The package holds the skill" = lib.concatMap holdsSkill systems;
  "A build from a commit" = lib.concatMap (carries committed rev) systems;
  "A build from a tree with no commit" = lib.concatMap (carries t.outputs null) systems;
  "withVersion: a version" = lib.concatMap versioned systems;
  "withVersion: not a version" = lib.concatMap refuses systems;
}

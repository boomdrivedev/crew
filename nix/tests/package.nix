# The crew-flake spec's package carrying its release (flake.1): the flake's
# outputs called with `self` given a commit, each system's crew.release
# that commit and the package's version, its install writing them over
# plugin/release.json; with the tests' own `self`, which has no commit, as
# a tree with uncommitted changes has none, no release and no file
# written, so the package holds the tree's release file as it is. On
# main's tree, whose file gives 0.0.0, the version is 0-unstable-<date>.
# And the host-setup spec's skill: each system's package's source holds
# crew's setup skill by its path, found with no file read.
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
  # none where `commit` is null, its install then writing nothing over the
  # tree's release file.
  carries =
    outputs: commit: system:
    let
      crew = outputs.packages.${system}.crew;
      writes = lib.hasInfix "plugin/release.json" crew.installPhase;
    in
    if commit == null then
      t.expect (
        crew.release == null
      ) "packages.${system}.crew.release is ${builtins.toJSON crew.release}, not null"
      ++ t.expect (!writes) "packages.${system}.crew's install writes plugin/release.json"
    else
      t.expect
        (
          crew.release == {
            inherit commit;
            inherit (crew) version;
          }
        )
        "packages.${system}.crew.release is ${builtins.toJSON crew.release}, not ${commit} at ${crew.version}"
      ++ t.expect writes "packages.${system}.crew's install writes no plugin/release.json"
      ++ t.expect (lib.hasInfix (builtins.toJSON crew.release) crew.installPhase) "packages.${system}.crew's install writes another release than its own";

  # A system's failures where its package's version on main's tree,
  # whose release file gives 0.0.0, is not nixpkgs' untagged form.
  unstable =
    system:
    let
      inherit (t.outputs.packages.${system}.crew) version;
    in
    t.expect (lib.hasPrefix "0-unstable-" version) "packages.${system}.crew.version is ${version}, not 0-unstable-<date>";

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
  "The flake's own package on main's tree" = lib.concatMap unstable systems;
  "The package holds the skill" = lib.concatMap holdsSkill systems;
  "A build from a commit" = lib.concatMap (carries committed rev) systems;
  "A build from a tree with no commit" = lib.concatMap (carries t.outputs null) systems;
}

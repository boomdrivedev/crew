# The flake's inputs as flake.lock locks them, for crew's devenv shell and
# the nix project's checks, which evaluate flake.nix's outputs without nix's
# flake machinery (record 0058, flake.3; Boomdrive's nix/inputs.nix, its
# record 0020). Each node of the lock is its locked source: fetched by
# builtins.fetchTree, as crew's devenv shell does, or, where `paths` names
# it, read where the shell fetched it to, as the checks do against no store
# (nix/check.sh). A flake's node is its outputs, called with its own inputs
# and `follows` followed from the root, as flake-compat does. An input that
# follows the root, a `follows` of `""` that the lock writes as `[]`, is the
# `self` the caller gives: the flake under check, which nix/tests/lib.nix
# gives. devenv's call reads `paths` alone and gives none, and such an
# input throws, naming itself, only where it is read.
{
  lock ? builtins.fromJSON (builtins.readFile ../flake.lock),
  paths ? { },
  self ? null,
}:
let
  inherit (builtins)
    head
    isList
    mapAttrs
    removeAttrs
    substring
    tail
    ;
  inherit (lock) nodes root;

  # A node's input: a node's name, or a `follows` path from the root.
  resolve = spec: if isList spec then follow root spec else spec;
  follow =
    from: path:
    if path == [ ] then from else follow (resolve nodes.${from}.inputs.${head path}) (tail path);

  # A node's source, as fetchTree gives it.
  sourceOf =
    name:
    let
      inherit (nodes.${name}) locked;
    in
    if paths ? ${name} then
      removeAttrs locked [ "dir" ]
      // {
        outPath = paths.${name};
      }
      // (if locked ? rev then { shortRev = substring 0 7 locked.rev; } else { })
    else
      builtins.fetchTree (removeAttrs locked [ "dir" ]);

  nodeOf =
    name:
    let
      node = nodes.${name};
      sourceInfo = sourceOf name;
      dir = if node.locked ? dir then "/${node.locked.dir}" else "";
      inputs = mapAttrs (
        input: spec:
        let
          to = resolve spec;
        in
        if to == root then rootOf name input else resolved.${to}
      ) (node.inputs or { });
      outputs = (import (sourceInfo.outPath + dir + "/flake.nix")).outputs (inputs // { self = flake; });
      flake =
        outputs
        // sourceInfo
        // {
          inherit inputs outputs sourceInfo;
          _type = "flake";
        };
    in
    if node.flake or true then flake else sourceInfo;

  # The root, where a node's input follows it: the caller's `self`.
  rootOf =
    name: input:
    if self == null then
      throw "nix/inputs.nix: ${name}'s input ${input} follows the root flake, and its caller gives no `self`"
    else
      self;

  resolved = mapAttrs (name: _: nodeOf name) (removeAttrs nodes [ root ]);
in
{
  # The root's inputs, as flake.nix's outputs takes them.
  inputs = mapAttrs (_: spec: resolved.${resolve spec}) nodes.${root}.inputs;

  # Each node's source by its store path, the JSON of CREW_FLAKE_INPUTS,
  # which devenv.nix sets.
  paths = mapAttrs (name: _: (sourceOf name).outPath) (removeAttrs nodes [ root ]);
}

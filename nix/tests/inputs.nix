# The crew-flake spec's cases on flake.lock (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake): the `boomdrive`
# input is Boomdrive's flake at its release tag v0.55.5, whose set holds no
# crew, so the lock gives it no `crew` input, and crew's `nixpkgs` and
# `nix-darwin` follow Boomdrive's; and the lock takes no input of a tool
# crew does not run, `llm-agents` or `herdr-annotate`, and holds no node
# its root does not reach, so a lock pruned by hand that left one fails.
t:
let
  lock = t.lib.importJSON ../../flake.lock;
  inherit (lock) nodes;
  root = nodes.${lock.root};
  boomdrive = nodes.${root.inputs.boomdrive};
  original = boomdrive.original or { };

  # A lock's failures: an input of a tool crew does not run its root takes,
  # and each node its root does not reach by following each node's inputs,
  # a `follows` path resolved from the root, as nix/inputs.nix resolves
  # them.
  strays =
    given:
    let
      resolve = spec: if builtins.isList spec then follow given.root spec else spec;
      follow =
        from: path:
        if path == [ ] then
          from
        else
          follow (resolve given.nodes.${from}.inputs.${builtins.head path}) (builtins.tail path);
      reached = map (item: item.key) (
        builtins.genericClosure {
          startSet = [ { key = given.root; } ];
          operator =
            item:
            map (spec: { key = resolve spec; }) (
              builtins.attrValues (given.nodes.${item.key}.inputs or { })
            );
        }
      );
      taken = given.nodes.${given.root}.inputs or { };
    in
    t.lib.concatMap (
      input: t.expect (!(taken ? ${input})) "the lock's root takes the input ${input}"
    ) [
      "llm-agents"
      "herdr-annotate"
    ]
    ++ t.lib.concatMap (
      name: t.expect (builtins.elem name reached) "the lock holds the node ${name}, which its root does not reach"
    ) (builtins.attrNames given.nodes);
in
{
  "Boomdrive's release" =
    t.expect (
      (original.type or null) == "github"
      && (original.owner or null) == "boomdrivedev"
      && (original.repo or null) == "boomdrive"
    ) "the lock's boomdrive input is ${builtins.toJSON original}, not github:boomdrivedev/boomdrive"
    ++
      t.expect ((original.ref or null) == "v0.55.5")
        "the lock's boomdrive input is at ${toString (original.ref or "no ref")}, not the tag v0.55.5"
    ++ t.expect (
      !(boomdrive.inputs or { } ? crew)
    ) "the lock's boomdrive input takes an input crew, which Boomdrive v0.55.5's set does not"
    ++ t.expect (
      root.inputs.nixpkgs == [
        "boomdrive"
        "nixpkgs"
      ]
    ) "crew's nixpkgs is ${builtins.toJSON root.inputs.nixpkgs}, not Boomdrive's"
    ++ t.expect (
      root.inputs.nix-darwin == [
        "boomdrive"
        "nix-darwin"
      ]
    ) "crew's nix-darwin is ${builtins.toJSON root.inputs.nix-darwin}, not Boomdrive's";

  "The lock takes no input crew does not run" =
    strays lock
    ++
      t.expect
        (
          strays {
            root = "root";
            nodes = {
              root.inputs = {
                a = "a";
                b = [ "a" ];
              };
              a = { };
              llm-agents = { };
            };
          } == [ "the lock holds the node llm-agents, which its root does not reach" ]
        )
        "a lock holding a node its root does not reach passes"
    ++ t.expect (
      strays {
        root = "root";
        nodes = {
          root.inputs.herdr-annotate = "herdr-annotate";
          herdr-annotate = { };
        };
      } == [ "the lock's root takes the input herdr-annotate" ]
    ) "a lock whose root takes herdr-annotate passes";
}

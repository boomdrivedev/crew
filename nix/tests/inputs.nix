# The crew-flake spec's case on Boomdrive's release in the lock (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake): read from
# flake.lock, the `boomdrive` input is Boomdrive's flake at its release
# tag v0.52.0, whose set holds no crew, so the lock gives it no `crew`
# input, and crew's `nixpkgs` and `nix-darwin` follow Boomdrive's.
t:
let
  lock = t.lib.importJSON ../../flake.lock;
  inherit (lock) nodes;
  root = nodes.${lock.root};
  boomdrive = nodes.${root.inputs.boomdrive};
  original = boomdrive.original or { };
in
{
  "Boomdrive's release" =
    t.expect (
      (original.type or null) == "github"
      && (original.owner or null) == "boomdrivedev"
      && (original.repo or null) == "boomdrive"
    ) "the lock's boomdrive input is ${builtins.toJSON original}, not github:boomdrivedev/boomdrive"
    ++
      t.expect ((original.ref or null) == "v0.52.0")
        "the lock's boomdrive input is at ${toString (original.ref or "no ref")}, not the tag v0.52.0"
    ++ t.expect (
      !(boomdrive.inputs or { } ? crew)
    ) "the lock's boomdrive input takes an input crew, which Boomdrive v0.52.0's set does not"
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
}

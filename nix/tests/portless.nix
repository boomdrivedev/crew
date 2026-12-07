# The host-companions spec's cases on portless as the flake gives it
# (Boom: a-host-that-runs-crew-takes-the-boomdrive-crew-flake), for each
# system the flake gives, carried from Boomdrive v0.49.2's
# nix/tests/packages.nix (its change portless-comes-with-the-flake,
# Decisions 1 to 3): built from its source at the lock's tag, one fetch
# for every system, and the host's own git.
t:
let
  inherit (t) inputs lib outputs;

  # A check's failures over each system's packages.
  each = check: lib.concatMap (system: check system outputs.packages.${system}) t.systems;

  # The release the lock names for an input of the root, its tag less
  # its `v`.
  lock = lib.importJSON ../../flake.lock;
  lockedVersion =
    name: lib.removePrefix "v" lock.nodes.${lock.nodes.${lock.root}.inputs.${name}}.original.ref;

  # The flake's portless against its tag: `version` is the package's, read
  # from its package.json.
  portlessHeld =
    system: version: locked:
    t.expect (version == locked) "packages.${system}.portless says ${version}, not its tag's ${locked}";

  # Each system's portless.
  portlessOf = system: outputs.packages.${system}.portless;
in
{
  "portless from its source" = each (
    system: packages:
    let
      inherit (packages) portless;
      source = inputs.portless.outPath;
    in
    t.expect (
      toString portless.src == source
    ) "packages.${system}.portless is of ${toString portless.src}, not ${source}"
    ++
      t.expect ((portless.meta.mainProgram or null) == "portless")
        "packages.${system}.portless's program is ${
          toString (portless.meta.mainProgram or "none")
        }, not portless"
    ++ portlessHeld system portless.version (lockedVersion "portless")
  );

  "portless other than its tag" =
    let
      found = portlessHeld "x86_64-linux" "0.17.1" "0.17.0";
    in
    t.expect (
      builtins.length found == 1
      && builtins.all (word: lib.hasInfix word (builtins.head found)) [
        "0.17.1"
        "0.17.0"
      ]
    ) "a portless 0.17.1 under the lock's tag v0.17.0 gives ${builtins.toJSON found}";

  # Under pnpm 11 the fetch holds every platform's optional packages, so
  # its one hash is every system's.
  "One fetch for every system" =
    let
      fetches = map (system: (portlessOf system).pnpmDeps) t.systems;
      hashes = lib.unique (map (deps: deps.outputHash) fetches);
    in
    t.expect (
      builtins.length hashes == 1
    ) "portless's fetches have the hashes ${toString hashes}, not one for every system"
    ++ lib.concatMap (
      system:
      let
        deps = (portlessOf system).pnpmDeps;
        major = lib.versions.major deps.pnpm.version;
      in
      t.expect (deps.pnpmWorkspaces == [ "portless" ])
        "packages.${system}.portless fetches ${builtins.toJSON deps.pnpmWorkspaces}, not the package portless alone"
      ++ t.expect (
        major == "11"
      ) "packages.${system}.portless is fetched with pnpm ${deps.pnpm.version}, not pnpm 11"
    ) t.systems;

  "portless's Node.js" = lib.concatMap (
    system:
    t.expect
      ((portlessOf system).node.drvPath == inputs.nixpkgs.legacyPackages.${system}.nodejs_24.drvPath)
      "packages.${system}.portless runs on ${(portlessOf system).node.name}, not the flake's nixpkgs' nodejs_24"
  ) t.systems;

  # git is the host's own: portless's PATH is given the flake's openssl,
  # procps, which and hostname alone.
  "portless runs the host's git" = lib.concatMap (
    system:
    let
      given = (portlessOf system).runtimeInputs;
      nixpkgs = inputs.nixpkgs.legacyPackages.${system};
      expected = [
        nixpkgs.openssl
        nixpkgs.procps
        nixpkgs.which
        nixpkgs.hostname
      ];
      names = map lib.getName given;
    in
    t.expect (map (p: p.drvPath) given == map (p: p.drvPath) expected)
      "packages.${system}.portless's PATH is given ${toString names}, not the flake's nixpkgs' openssl, procps, which and hostname"
    ++ t.expect (!builtins.elem "git" names) "packages.${system}.portless's PATH is given git"
  ) t.systems;
}

# The host-companions spec's module cases on portless: in systems of
# boomdrive-crew, its switch on with the set's and its package in the
# profile, with no proxy of its own, and none without the switch.
// (
  let
    inherit (t) lib;
    plain = builtins.unsafeDiscardStringContext;
    profileOf = evaluated: map (p: plain p.outPath) evaluated.config.environment.systemPackages;
  in
  {
    "portless with the set's switch" =
      let
        darwin = t.runnerDarwin [ ];
        nixos = t.runnerNixos [ ];
      in
      t.expect (builtins.elem (plain outputs.packages.aarch64-darwin.portless.outPath) (profileOf darwin)) "the nix-darwin system profile holds no portless"
      ++ t.expect (builtins.elem (plain outputs.packages.x86_64-linux.portless.outPath) (profileOf nixos)) "the NixOS system profile holds no portless"
      ++ t.expect (
        !lib.any (lib.hasInfix "portless") (builtins.attrNames darwin.config.launchd.user.agents)
      ) "the nix-darwin system declares an agent of portless's"
      ++ t.expect (
        !lib.any (lib.hasInfix "portless") (
          builtins.attrNames nixos.config.systemd.user.services
          ++ builtins.attrNames nixos.config.systemd.services
        )
      ) "the NixOS system declares a unit of portless's";

    "No portless without the switch" =
      let
        darwin = t.runnerDarwin [ { services.boomdrive.enable = lib.mkForce false; } ];
      in
      t.expect (
        !builtins.elem (plain outputs.packages.aarch64-darwin.portless.outPath) (profileOf darwin)
      ) "the nix-darwin system profile holds portless with the switch off";
  }
)

# nix:typecheck: everything the flake gives evaluates (record 0058,
# flake.1, flake.3), crew's companions, portless, their herdr plugins and
# crew's marketplace among its packages, and the host module,
# boomdrive-crew, among its modules.
t:
let
  inherit (t) lib outputs systems;

  # A package's failures: none where it is a derivation whose path
  # evaluates.
  evaluates =
    system: name: package:
    let
      drvPath = builtins.tryEval (builtins.seq package.drvPath true);
    in
    if !lib.isDerivation package then
      [ "packages.${system}.${name} is not a derivation" ]
    else
      t.expect drvPath.success "packages.${system}.${name} does not evaluate to a derivation";

  # The packages each system gives: crew and default, crew's companions,
  # portless, the companions' herdr plugins and crew's marketplace.
  expected = lib.sort lib.lessThan [
    "boomdrive-crew-claude-plugins"
    "crew"
    "default"
    "pendingyou"
    "pendingyou-herdr-plugin"
    "plannotator"
    "plannotator-herdr-plugin"
    "plannotator-tui"
    "portless"
  ];

  # A system's packages: those expected alone, each evaluating, default
  # crew itself, its main program crew.
  givesCrew =
    system:
    let
      packages = outputs.packages.${system};
      given = builtins.attrNames packages;
      evaluated = lib.concatLists (lib.mapAttrsToList (evaluates system) packages);
    in
    t.expect (given == expected) "packages.${system} gives ${toString given}, not ${toString expected}"
    ++ evaluated
    ++ lib.optionals (evaluated == [ ] && packages ? default && packages ? crew) (
      t.expect (
        packages.default.drvPath == packages.crew.drvPath
      ) "packages.${system}.default is not packages.${system}.crew"
      ++
        t.expect ((packages.crew.meta.mainProgram or null) == "crew")
          "packages.${system}.crew's main program is ${
            toString (packages.crew.meta.mainProgram or null)
          }, not crew"
    );
in
{
  "Every system's packages" =
    t.expect (
      builtins.attrNames outputs.packages == lib.sort lib.lessThan systems
    ) "packages gives ${toString (builtins.attrNames outputs.packages)}, not ${toString systems}"
    ++ lib.concatMap (
      system: if outputs.packages ? ${system} then givesCrew system else [ "packages gives no ${system}" ]
    ) systems;

  # The nix-darwin module in a minimal system of its platform, whose
  # derivation throws on a failed assertion.
  "The nix-darwin module" =
    t.expect (builtins.tryEval (t.darwinSystem { }).system.drvPath).success
      "a nix-darwin system with services.crew enabled does not evaluate";

  # The NixOS module in a minimal system of its platform, whose toplevel
  # throws on a failed assertion.
  "The NixOS module" =
    t.expect (builtins.tryEval (t.nixosSystem { }).config.system.build.toplevel.drvPath).success
      "a NixOS system with services.crew enabled does not evaluate";

  # The host module, boomdrive-crew, in the made-up developer's system of
  # each platform, Boomdrive's set with it.
  "The nix-darwin host module" =
    t.expect (builtins.tryEval (t.developerDarwin { }).system.drvPath).success
      "the made-up developer's nix-darwin system with services.boomdrive-crew enabled does not evaluate";

  "The NixOS host module" =
    t.expect (builtins.tryEval (t.developerNixos { }).config.system.build.toplevel.drvPath).success
      "the made-up developer's NixOS system with services.boomdrive-crew enabled does not evaluate";
}

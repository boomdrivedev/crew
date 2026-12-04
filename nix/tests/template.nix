# The host-setup spec's template: the flake's templates, darwin alone, and
# the Mac's flake it gives, nix/templates/darwin/flake.nix, imported as
# Nix: its inputs, crew's flake and crew's nix-darwin and nixpkgs.
t:
let
  inherit (t) lib;
  inherit (t.outputs) templates;
  folder = ../templates/darwin;

  template = import ../templates/darwin/flake.nix;
  inherit (template) inputs;
in
{
  "The flake's templates" =
    t.expect (
      builtins.attrNames templates == [ "darwin" ]
    ) "the flake's templates are ${toString (builtins.attrNames templates)}, not darwin alone"
    ++ lib.optionals (templates ? darwin) (
      t.expect (
        toString templates.darwin.path == toString folder
      ) "templates.darwin's path is ${toString templates.darwin.path}, not nix/templates/darwin"
      ++ t.expect (builtins.pathExists (
        templates.darwin.path + "/flake.nix"
      )) "templates.darwin's folder holds no flake.nix"
      ++ lib.concatMap (
        words:
        t.expect (lib.hasInfix words templates.darwin.description) "templates.darwin's description names no ${words}"
      ) [
        "nix-darwin"
        "boomdrive-crew"
      ]
    );

  "The template's inputs" =
    t.expect (
      builtins.attrNames inputs == [
        "crew"
        "nix-darwin"
        "nixpkgs"
      ]
    ) "the template's inputs are ${toString (builtins.attrNames inputs)}, not crew, nix-darwin and nixpkgs"
    ++ t.expect (lib.hasPrefix "github:boomdrivedev/crew" (
      inputs.crew.url or ""
    )) "the template's crew is ${inputs.crew.url or "no url"}, not on github:boomdrivedev/crew"
    ++ t.expect (
      (inputs.nix-darwin.follows or null) == "crew/nix-darwin"
    ) "the template's nix-darwin does not follow crew/nix-darwin"
    ++ t.expect (
      (inputs.nixpkgs.follows or null) == "crew/nixpkgs"
    ) "the template's nixpkgs does not follow crew/nixpkgs";
}

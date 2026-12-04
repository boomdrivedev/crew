# The host-setup spec's template: the flake's templates, darwin alone, and
# the Mac's flake it gives, nix/templates/darwin/flake.nix, imported as
# Nix: its inputs, crew's flake and crew's nix-darwin and nixpkgs; and its
# outputs called with this tree as its crew, as written: the made-up
# developer's Mac, host-a, whose teams file is
# nix/tests/files/developer.json byte for byte.
t:
let
  inherit (t) lib;
  inherit (t.outputs) templates;
  folder = ../templates/darwin;
  render = import ../modules/json.nix { inherit lib; };

  template = import ../templates/darwin/flake.nix;
  inherit (template) inputs;

  # The template's outputs, its crew this tree and its nix-darwin and
  # nixpkgs crew's, as its follows give them.
  written = template.outputs {
    self = written;
    crew = t.self;
    inherit (t.inputs) nix-darwin nixpkgs;
  };
  systems = written.darwinConfigurations or { };
  host = systems.host-a or null;
  evaluates = (builtins.tryEval host.system.drvPath).success;
  inherit (host) config;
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

  "The template as written" =
    t.expect (
      builtins.attrNames systems == [ "host-a" ]
    ) "the template's systems are ${toString (builtins.attrNames systems)}, not host-a alone"
    ++ lib.optionals (host != null) (
      t.expect evaluates "the template's system does not evaluate"
      ++ t.expect (t.failures host == [ ]) "the template's system fails: ${toString (t.failures host)}"
      ++ t.expect (
        config.system.primaryUser == "alice"
      ) "the template's primary user is ${toString config.system.primaryUser}, not alice"
      ++ t.expect (
        (config.users.users.alice.home or null) == "/Users/alice"
      ) "the template's alice has no home /Users/alice"
      ++ t.expect (
        config.services.crew.host == "host-a"
      ) "the template's services.crew.host is ${config.services.crew.host}, not host-a"
      ++ t.expect (
        render config.services.crew.settings == builtins.readFile ./files/developer.json
      ) "the template's teams file is not nix/tests/files/developer.json: ${render config.services.crew.settings}"
    );
}

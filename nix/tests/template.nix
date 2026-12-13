# The host-setup spec's template: the flake's templates, darwin alone, and
# the Mac's flake it gives, nix/templates/darwin/flake.nix, imported as
# Nix: its inputs, crew's flake and crew's nix-darwin and nixpkgs; and its
# outputs called with this tree as its crew, as written: the made-up
# developer's Mac, host-a, its services.boomdrive-crew giving `drives`
# with the one drive elm, the example's repositories with `cloud_id` and
# `blueprints` null, and no `drive`, whose teams file is
# nix/tests/files/developer.json byte for byte, with flakes on and the
# family's cache trusted as the Boomdrive flake's nixConfig names it, and
# git and gh installed; and the same system taking sluice's signing key,
# services.sluice.settings.signing with the signer `sessions` and the key
# ~/.config/sluice/signing, which it renders as sluice's [signing] into
# sluice's host file, its teams file still developer.json.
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

  # The template's system with sluice's signing key set in its system
  # module, the one edit crew's setup skill makes to give sluice the Mac's
  # key.
  signed = host.extendModules {
    modules = [
      {
        services.sluice.settings.signing = {
          signer = "sessions";
          key = "~/.config/sluice/signing";
        };
      }
    ];
  };
  sluiceText = signed.config.services.sluice.text;

  # The Boomdrive flake crew's lock holds, imported as Nix for its
  # nixConfig, the family's cache.
  family = (import "${t.inputs.boomdrive}/flake.nix").nixConfig;
  # nix-darwin keeps experimental-features as a list or as one string.
  features =
    let
      given = config.nix.settings.experimental-features or [ ];
    in
    if builtins.isList given then given else lib.splitString " " given;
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
      ++
        lib.concatMap
          (
            words:
            t.expect (lib.hasInfix words templates.darwin.description) "templates.darwin's description names no ${words}"
          )
          [
            "nix-darwin"
            "boomdrive-crew"
          ]
    );

  "The template's inputs" =
    t.expect
      (
        builtins.attrNames inputs == [
          "crew"
          "nix-darwin"
          "nixpkgs"
        ]
      )
      "the template's inputs are ${toString (builtins.attrNames inputs)}, not crew, nix-darwin and nixpkgs"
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
      ++
        t.expect (builtins.attrNames config.services.boomdrive-crew.drives == [ "elm" ])
          "the template's services.boomdrive-crew.drives names ${toString (builtins.attrNames config.services.boomdrive-crew.drives)}, not elm alone"
      ++
        t.expect
          (
            (config.services.boomdrive-crew.drives.elm.repositories or null) == [
              "alice/notes"
              "alice/app"
            ]
          )
          "the template's drive elm's repositories are ${
            builtins.toJSON (config.services.boomdrive-crew.drives.elm.repositories or null)
          }, not alice/notes and alice/app"
      ++ t.expect (
        (config.services.boomdrive-crew.drives.elm.cloud_id or "") == null
      ) "the template's drive elm's cloud_id is not null"
      ++ t.expect (
        (config.services.boomdrive-crew.drives.elm.blueprints or "") == null
      ) "the template's drive elm's blueprints is not null"
      ++ t.expect (
        !host.options.services.boomdrive-crew.drive.isDefined
      ) "the template gives services.boomdrive-crew.drive"
      ++
        t.expect (render config.services.crew.settings == builtins.readFile ./files/developer.json)
          "the template's teams file is not nix/tests/files/developer.json: ${render config.services.crew.settings}"
    );

  "The template with sluice's signing key" = lib.optionals (host != null) (
    t.expect (builtins.tryEval signed.system.drvPath).success "the template's system with sluice's signing key does not evaluate"
    ++ t.expect (
      t.failures signed == [ ]
    ) "the template's system with sluice's signing key fails: ${toString (t.failures signed)}"
    ++
      lib.concatMap
        (line: t.expect (lib.hasInfix line sluiceText) "sluice's host file holds no ${line}: ${sluiceText}")
        [
          "[signing]"
          ''key = "~/.config/sluice/signing"''
          ''signer = "sessions"''
        ]
    ++
      t.expect (render signed.config.services.crew.settings == builtins.readFile ./files/developer.json)
        "with sluice's signing key, the template's teams file is not nix/tests/files/developer.json: ${render signed.config.services.crew.settings}"
  );

  "The cache and flakes" = lib.optionals (host != null) (
    lib.concatMap
      (
        feature:
        t.expect (builtins.elem feature features) "the template's experimental-features hold no ${feature}"
      )
      [
        "nix-command"
        "flakes"
      ]
    ++
      lib.concatMap
        (
          setting:
          t.expect ((config.nix.settings.${setting} or null) == family.${setting})
            "the template's ${setting} are ${
              toString (config.nix.settings.${setting} or [ ])
            }, not the Boomdrive flake's ${toString family.${setting}}"
        )
        [
          "extra-substituters"
          "extra-trusted-public-keys"
        ]
  );

  "The host's own tools" = lib.optionals (host != null) (
    lib.concatMap
      (
        name:
        t.expect (lib.any (
          p: lib.getName p == name
        ) config.environment.systemPackages) "the template's system profile holds no ${name}"
      )
      [
        "git"
        "gh"
      ]
  );
}

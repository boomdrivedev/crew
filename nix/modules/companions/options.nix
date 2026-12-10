# crew's companions, which boomdrive-crew installs on both platforms
# (Boom: a-host-that-runs-crew-takes-the-boomdrive-crew-flake): Pending
# You, Plannotator and plannotator-tui, none of which gives a nix-darwin or
# NixOS module, at the option paths and defaults of Boomdrive v0.49.2's
# nix/modules/companions.nix, carried, since Boomdrive v0.55.3's set
# declares none of them. Each package is crew's flake's for the host's
# system by default, at the version Boomdrive v0.49.2's set gave; a host's
# own replaces it, and `null` installs none. Each is turned on by a switch
# of its own, `services.boomdrive.<companion>.enable`, on by default where
# the set's switch, `services.boomdrive.enable`, and `services.crew` both
# are, and goes in the system profile wherever its switch is on, with the
# set's switch or without, with `pendingyou-signin` beside a Pending You.
# herdr.nix adds their herdr plugins, and darwin.nix and nixos.nix write
# Pending You's folder where its switch is on, put its wake mod on each
# login's `CLAUDE_CODE_PLUGIN_DIRS`, and, with the set's switch and Flume,
# install crew's marketplace into every Claude Code home of Flume's
# accounts and the default home by Claude Code's own commands. Given
# `packages`, crew's flake's.
{ packages }:
{
  config,
  lib,
  pkgs,
  ...
}:
let
  inherit (lib) mkOption types;
  cfg = config.services.boomdrive;
  inherit (pkgs.stdenv.hostPlatform) system;

  # A companion the host installs where its switch is on: crew's flake's
  # `name` by default.
  installed =
    name: description:
    mkOption {
      type = types.nullOr types.package;
      default =
        packages.${system}.${name}
          or (throw "crew's flake gives no ${name} for ${system}: it gives packages for ${lib.concatStringsSep ", " (builtins.attrNames packages)}");
      defaultText = lib.literalExpression "crew.packages.\${pkgs.stdenv.hostPlatform.system}.${name}";
      inherit description;
    };

  # The one command the person runs, once for the computer, to sign
  # Claude Code's connection and herdr's popup in to Pending You: Claude
  # Code's with the folder's own Claude folder, `signin`, which names
  # Pending You's server with the folder's headers helper, and herdr's with
  # the same arguments but `--force`, which `app login` does not take. Each
  # approval is the person's, in the browser or by a code on the phone. No
  # step of the modules runs it.
  signinOf =
    package:
    pkgs.writeShellApplication {
      name = "pendingyou-signin";
      text = ''
        PENDINGYOU_CONFIG_DIR="$HOME/.config/pendingyou"
        export PENDINGYOU_CONFIG_DIR
        CLAUDE_CONFIG_DIR="$PENDINGYOU_CONFIG_DIR/signin" \
          ${lib.getExe' package "pendingyou"} login --app claude-code "$@"
        herdr=()
        for argument in "$@"; do
          if [ "$argument" != --force ]; then
            herdr+=("$argument")
          fi
        done
        ${lib.getExe' package "pendingyou"} app login herdr "''${herdr[@]}"
      '';
    };

  # A companion's switch, on by default with the set's switch and crew, a
  # host's own value winning, with the set's switch or without.
  switch =
    what:
    mkOption {
      type = types.bool;
      default = cfg.enable && config.services.crew.enable;
      defaultText = lib.literalExpression "config.services.boomdrive.enable && config.services.crew.enable";
      description = "Whether to install ${what}, its `package`, with the set's switch or without: on by default where `services.boomdrive.enable` and `services.crew.enable` both are, so a host without either turns it on here, and off installs none of it.";
    };

  # A companion's package in the system profile where its switch is on and
  # the package is not `null`, and `pendingyou-signin` beside a Pending You.
  installing =
    companion: extra:
    let
      inherit (cfg.${companion}) package;
    in
    lib.mkIf cfg.${companion}.enable {
      environment.systemPackages = lib.optionals (package != null) ([ package ] ++ extra package);
    };
in
{
  options.services.boomdrive = {
    pendingyou.enable = switch "Pending You, with `pendingyou-signin`, and write its folder";
    pendingyou.package = installed "pendingyou" "Pending You's command line, which posts the cards a crew session waits on a person for, installed where `services.boomdrive.pendingyou.enable` is on, with `pendingyou-signin`, and run by the launchers each activation writes into ~/.config/pendingyou; a host's own replaces it, and `null` installs none, writes no folder and installs no `pendingyou-signin`.";
    plannotator.enable = switch "Plannotator";
    plannotator.package = installed "plannotator" "Plannotator, which reviews a plan in the browser, installed where `services.boomdrive.plannotator.enable` is on; a host's own replaces it, and `null` installs none.";
    plannotator-tui.enable = switch "plannotator-tui";
    plannotator-tui.package = installed "plannotator-tui" "plannotator-tui, which reviews a document in a herdr pane beside the agent's, installed where `services.boomdrive.plannotator-tui.enable` is on; a host's own replaces it, and `null` installs none. Where its pane opens is the person's, in ~/.config/plannotator-tui/config.toml.";
  };

  # Each companion's install reads its own switch.
  config = lib.mkMerge [
    (installing "pendingyou" (package: [ (signinOf package) ]))
    (installing "plannotator" (_: [ ]))
    (installing "plannotator-tui" (_: [ ]))
  ];
}

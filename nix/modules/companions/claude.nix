# What darwin.nix and nixos.nix give host-activate.sh's `claude` step,
# which installs crew's marketplace, `boomdrive-crew`, into every Claude
# Code home of Flume's accounts and the default home by Claude Code's own
# commands (Boom: a-host-that-runs-crew-takes-the-boomdrive-crew-flake,
# the-set-installs-its-plugins-into-claude-code-only-by-claude-codes-own-commands):
# Boomdrive v0.49.2's nix/modules/sessions.nix, carried for crew's
# marketplace alone.
#
# - `runs`: whether a system runs the step: the set's switch and Flume,
#   with a package, on.
# - `pluginsOf`: the marketplace's plugins split into those the step
#   installs, each whose tool the host installs with a package, and those
#   it removes, the rest: `crew` by crew's module, `pendingyou` and
#   `plannotator` by their switches.
# - `argumentsOf`: the step's arguments after `claude`: the host's
#   `flume`, the system's `jq`, the marketplace's name and build, Pending
#   You's server's file where the modules write its folder and `-`
#   elsewhere, the plugins to install, then `--` and those to remove, then
#   `--old` and the three plugins Boomdrive's marketplace listed before,
#   which each home drops from there.
#
# This file writes nothing, and runs no `claude`.
{ lib, packages }:
let
  # A tool the host installs: its switch on, with a package.
  installs = tool: (tool.enable or false) && (tool.package or null) != null;
in
rec {
  inherit installs;

  runs = config: config.services.boomdrive.enable && installs config.services.flume;

  pluginsOf =
    config: market:
    let
      inherit (config) services;
      on = {
        crew = installs services.crew;
        pendingyou = installs services.boomdrive.pendingyou;
        plannotator = installs services.boomdrive.plannotator;
      };
      names = map (plugin: plugin.name) market.plugins;
    in
    {
      install = lib.filter (name: on.${name} or false) names;
      remove = lib.filter (name: !(on.${name} or false)) names;
    };

  argumentsOf =
    {
      config,
      pkgs,
      folder,
      writing,
    }:
    let
      market = packages.${pkgs.stdenv.hostPlatform.system}.boomdrive-crew-claude-plugins;
      plugins = pluginsOf config market;
      server =
        if writing then
          "${pkgs.writeText "pendingyou-server.json" (builtins.toJSON folder.server)}"
        else
          "-";
    in
    [
      (lib.getExe' config.services.flume.package "flume")
      (lib.getExe pkgs.jq)
      market.marketplace.name
      "${market}"
      server
    ]
    ++ plugins.install
    ++ [ "--" ]
    ++ plugins.remove
    ++ [
      "--old"
      "crew"
      "pendingyou"
      "plannotator"
    ];
}

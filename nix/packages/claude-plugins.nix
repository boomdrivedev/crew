# crew's marketplace of Claude Code plugins, named `boomdrive-crew`: crew's
# plugin and its companions', Pending You's and Plannotator's, which
# boomdrive-crew installs into every Claude Code home of Flume's accounts
# and the default home by Claude Code's own commands (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake and
# the-set-installs-its-plugins-into-claude-code-only-by-claude-codes-own-commands).
# Boomdrive v0.49.2's recipe of its set's marketplace, `boomdrive` (its
# record 0044, points 1, 2, 4 and 5; its change
# crews-companions-come-with-the-flake, Decision 5), reduced to these
# three plugins and named apart, since Boomdrive's own step installs and
# prunes its marketplace by `boomdrive`, and two marketplaces under one
# name would undo each other. One folder of regular files, never a link
# into the store, from which Claude Code's own commands install each
# plugin. Nothing is compiled. It holds:
#
# - `pendingyou`: Pending You's hooks and its skill, and no wake mod, which
#   is Pending You's folder's, loaded from there, and no MCP server, since
#   Claude Code renames a plugin's server and Pending You's hooks and words
#   call `mcp__pendingyou__*`. Each hook runs the launcher in Pending You's
#   folder by the session's `HOME`, so one marketplace serves every host.
# - `plannotator` and `crew`, `copied` below, each copied whole:
#   Plannotator's `apps/hook` of the source llm-agents.nix builds it from,
#   as Plannotator's own marketplace names it, and crew's `plugin/` of this
#   flake's package. The marketplace lists Plannotator at its package's
#   version and crew at the version its plugin's manifest in this tree
#   names, a release's x.y.z at its tag, which is its package's, and 0.0.0
#   on main, where the package is 0-unstable (code.10); the build fails
#   where a copied manifest says another.
#
# Pending You's skill, `skill`, is nix/packages/pendingyou-skill.md: the
# text https://www.pendingyou.com/skill-stub.md served on 2026-11-11,
# unchanged, since `init` fetches it from that address, which is not
# versioned.
#
# `plugins` gives the marketplace's list and `hooks` Pending You's hooks,
# each event's groups as hooks.json holds them; `marketplace`, `pendingyou`
# and `sources` give the rest of what is written, for the evaluated cases.
{
  lib,
  runCommand,
  writeText,
  jq,
  pendingyou,
  plannotator,
  crew,
  skill,
}:
let
  # Pending You's hooks: its `init`'s CLAUDE_HOOKS, then its
  # PERMISSION_HOOKS, in their order, as Pending You 0.41.0's
  # dist/claude.js gives them, which the test holds them to. Each has
  # `init`'s 10-second timeout, but SessionEnd's, which have none.
  specs = [
    {
      event = "SessionStart";
      sub = "pickup";
    }
    {
      event = "UserPromptSubmit";
      sub = "handoff";
    }
    {
      event = "Stop";
      sub = "stopcheck";
    }
    {
      event = "SessionEnd";
      sub = "presence";
      timeout = null;
    }
    {
      event = "PermissionRequest";
      sub = "permission";
    }
    {
      event = "PostToolUse";
      sub = "permission-done";
    }
    {
      event = "PostToolUseFailure";
      sub = "permission-done";
    }
    {
      event = "SessionEnd";
      sub = "permission-done";
      timeout = null;
    }
    {
      event = "Notification";
      sub = "notify";
      matcher = "permission_prompt";
    }
  ];

  # A hook's group, as `init` writes it: the launcher by the session's
  # HOME, as its `hookLine` quotes it.
  groupOf =
    spec:
    let
      timeout = spec.timeout or 10;
    in
    lib.optionalAttrs (spec ? matcher) { inherit (spec) matcher; }
    // {
      hooks = [
        (
          {
            type = "command";
            command = ''"$HOME/.config/pendingyou/bin/pendingyou-hook" ${spec.sub} --app claude-code || true'';
          }
          // lib.optionalAttrs (timeout != null) { inherit timeout; }
        )
      ];
    };
  hooks = lib.mapAttrs (_: map groupOf) (lib.groupBy (spec: spec.event) specs);

  # Each plugin copied whole: `from` the folder it is copied from, `tool`
  # the package it comes with, and `version` the version it is listed at,
  # which the build holds its manifest to.
  copied = [
    {
      name = "plannotator";
      tool = plannotator;
      inherit (plannotator) version;
      from = "${plannotator.src}/apps/hook";
      description = "Plannotator: review a plan in the browser, and annotate a document";
    }
    {
      name = "crew";
      tool = crew;
      inherit (lib.importJSON ../../plugin/.claude-plugin/plugin.json) version;
      from = "${crew}/plugin";
      description = "crew: role briefs, the crew command, and the skill for managing teams";
    }
  ];

  plugins = [
    {
      name = "pendingyou";
      source = "./plugins/pendingyou";
      inherit (pendingyou) version;
      description = "Pending You: ask your person on a card, and pick up their answer";
    }
  ]
  ++ map (plugin: {
    inherit (plugin) name description version;
    source = "./plugins/${plugin.name}";
  }) copied;

  # A copied plugin's copy, and the build's check of its manifest's
  # version against the one it is listed at.
  copyOf =
    plugin:
    let
      inherit (plugin) name version;
    in
    ''
      cp -RL ${plugin.from} "$out/plugins/${name}"
      said=$(jq -r '.version // "none"' "$out/plugins/${name}/.claude-plugin/plugin.json")
      if [ "$said" != ${lib.escapeShellArg version} ]; then
        echo "${name}'s plugin says $said, not ${plugin.tool.pname}'s ${version}" >&2
        exit 1
      fi
    '';

  json = name: value: writeText name (builtins.toJSON value);
  marketplace = {
    name = "boomdrive-crew";
    description = "crew's Claude Code plugins: crew's, and its companions', Pending You's and Plannotator's";
    owner.name = "boomdrivedev";
    inherit plugins;
  };

  # Pending You's plugin, file by file: its manifest names no MCP server,
  # it holds no .mcp.json, and its hooks name no module.
  manifest = {
    name = "pendingyou";
    inherit (pendingyou) version;
    description = "Pending You's hooks and skill, for crew's Pending You";
    author.name = "recordplane";
    homepage = "https://www.pendingyou.com";
  };
  hooksFile = {
    description = "Pending You's hooks, which run the launcher in Pending You's folder.";
    inherit hooks;
  };
  pendingyouFiles = {
    ".claude-plugin/plugin.json" = json "plugin.json" manifest;
    "hooks/hooks.json" = json "hooks.json" hooksFile;
    "skills/pendingyou/SKILL.md" = skill;
  };
in
runCommand "boomdrive-crew-claude-plugins"
  {
    nativeBuildInputs = [ jq ];
    passthru = {
      inherit hooks plugins marketplace;
      pendingyou = {
        inherit manifest hooksFile;
        files = builtins.attrNames pendingyouFiles;
      };
      sources = lib.listToAttrs (
        map (plugin: {
          inherit (plugin) name;
          value = plugin.from;
        }) copied
      );
    };
    meta = {
      description = "crew's Claude Code marketplace, boomdrive-crew";
      license = with lib.licenses; [
        asl20
        mit
      ];
    };
  }
  ''
    mkdir -p "$out/.claude-plugin" "$out/plugins/pendingyou"
    cp -L ${json "marketplace.json" marketplace} "$out/.claude-plugin/marketplace.json"
    ${lib.concatStrings (
      lib.mapAttrsToList (path: source: ''
        install -D -m 0644 ${source} "$out/plugins/pendingyou/${path}"
      '') pendingyouFiles
    )}
    ${lib.concatStrings (map copyOf copied)}
    chmod -R u+w "$out"
    links=$(find "$out" -type l)
    if [ -n "$links" ]; then
      echo "the marketplace holds links: $links" >&2
      exit 1
    fi
  ''

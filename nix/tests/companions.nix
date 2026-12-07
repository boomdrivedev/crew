# The host-companions spec's cases on crew's companions as the flake gives
# them (Boom: a-host-that-runs-crew-takes-the-boomdrive-crew-flake), for
# each system the flake gives, carried from Boomdrive v0.49.2's
# nix/tests/companions.nix (its record 0044, point 6; its change
# crews-companions-come-with-the-flake): Pending You as it publishes it on
# npm, held to the version its address names; Plannotator and
# plannotator-tui through numtide/llm-agents.nix, held to their release
# tags; their herdr plugins, each held to the version of the flake's
# companion it runs; and crew's marketplace, boomdrive-crew, of crew's,
# Pending You's and Plannotator's Claude Code plugins.
t:
let
  inherit (t) inputs lib outputs;

  # A check's failures over each system's packages.
  each = check: lib.concatMap (system: check system outputs.packages.${system}) t.systems;

  # Each failing case's failures, `found`, as one line naming each of
  # `words`.
  failsNaming =
    what: found: words:
    t.expect (
      builtins.length found == 1 && builtins.all (word: lib.hasInfix word (builtins.head found)) words
    ) "${what} gives ${builtins.toJSON found}";

  # Pending You's version as the input's address names it,
  # `.../pendingyou-<version>.tgz`, or null where it names none.
  addressed =
    let
      found = builtins.match ".*/pendingyou-([0-9]+\\.[0-9]+\\.[0-9]+)\\.tgz" t.flake.inputs.pendingyou.url;
    in
    if found == null then null else builtins.head found;

  # The flake's Pending You against its address:
  # `version` is the package's, read from its package.json.
  pendingyouHeld =
    system: version: address:
    t.expect (version == address)
      "packages.${system}.pendingyou says ${version}, not ${toString address}, the version its address names";

  # The releases the flake names of Plannotator and plannotator-tui, which
  # move with llm-agents.nix's commit in the lock, in the change that
  # moves it.
  releases = {
    plannotator = {
      version = "0.28.61";
      owner = "backnotprop";
      repo = "plannotator";
    };
    plannotator-tui = {
      version = "0.9.9";
      owner = "plannotator";
      repo = "plannotator-tui";
    };
  };

  # A package of llm-agents.nix's against its release: its version and its
  # source's tag.
  releaseHeld =
    system: name: package:
    let
      release = releases.${name};
      tag = package.src.tag or "no tag";
    in
    t.expect (package.version == release.version)
      "packages.${system}.${name} is ${name} ${package.version}, not ${release.version}, the release the flake names"
    ++ t.expect (
      tag == "v${package.version}"
    ) "packages.${system}.${name}'s source is at ${tag}, not v${package.version}"
    ++ t.expect (
      (package.src.owner or null) == release.owner && (package.src.repo or null) == release.repo
    ) "packages.${system}.${name}'s source is not ${release.owner}/${release.repo}";

  # Every version of Pending You a plugin's `bin/run.sh` names, as
  # `pendingyou@<version>`.
  namedIn =
    text:
    lib.concatMap (
      line:
      let
        found = builtins.match ".*pendingyou@([0-9]+\\.[0-9]+\\.[0-9]+).*" line;
      in
      lib.optional (found != null) (builtins.head found)
    ) (lib.splitString "\n" text);

  # Pending You for Herdr against the flake's Pending You: `text` is its
  # run.sh and `version` the flake's Pending You's.
  runsHeld =
    system: text: version:
    let
      named = lib.unique (namedIn text);
    in
    if named == [ ] then
      [ "packages.${system}.pendingyou-herdr-plugin's bin/run.sh names no pendingyou@<version>" ]
    else
      lib.concatMap (
        given:
        t.expect (given == version)
          "packages.${system}.pendingyou-herdr-plugin's bin/run.sh names pendingyou@${given}, not the flake's Pending You ${version}"
      ) named;

  # Annotate against the flake's plannotator-tui: `pinned` is its
  # plannotator-tui.version and `version` the flake's.
  annotateHeld =
    system: pinned: version:
    t.expect (pinned == version)
      "packages.${system}.plannotator-herdr-plugin pins plannotator-tui ${pinned}, not the flake's ${version}";

  # `needle` in `text`, as text: a regular expression may not hold a
  # store path.
  has =
    needle: text:
    lib.hasInfix (builtins.unsafeDiscardStringContext needle) (
      builtins.unsafeDiscardStringContext text
    );

  # The hooks Pending You's `init` gives Claude Code, `{ event, sub }` in
  # its order, as its dist/claude.js gives them as text:
  # each event of HOOKS, then each of PERMISSION_HOOKS.
  ownHooks =
    text:
    let
      lines = lib.splitString "\n" text;
      after =
        marker:
        lib.drop (1 + lib.lists.findFirstIndex (lib.hasPrefix marker) (builtins.length lines) lines) lines;
      upTo =
        list:
        lib.take (lib.lists.findFirstIndex (
          line: lib.hasPrefix "}" line || lib.hasPrefix "]" line
        ) (builtins.length list) list) list;
      sessions = lib.concatMap (
        line:
        let
          found = builtins.match " *([A-Za-z]+): '([a-z-]+)',?" line;
        in
        lib.optional (found != null) {
          event = builtins.elemAt found 0;
          sub = builtins.elemAt found 1;
        }
      ) (upTo (after "export const HOOKS = {"));
      permissions = lib.concatMap (
        line:
        let
          found = builtins.match ".*event: '([A-Za-z]+)', sub: '([a-z-]+)'.*" line;
        in
        lib.optional (found != null) {
          event = builtins.elemAt found 0;
          sub = builtins.elemAt found 1;
        }
      ) (upTo (after "export const PERMISSION_HOOKS = ["));
    in
    sessions ++ permissions;

  # Each `{ event, sub }` of `own` among `hooks`, the plugin's, each
  # missing one failing, naming its event and subcommand.
  hooksHeld =
    system: own: hooks:
    lib.concatMap (
      hook:
      t.expect
        (builtins.any (
          group: builtins.any (h: has " ${hook.sub} --app claude-code " h.command) group.hooks
        ) (hooks.${hook.event} or [ ]))
        "packages.${system}.boomdrive-crew-claude-plugins' pendingyou plugin holds no ${hook.event} hook running ${hook.sub}, which Pending You's init gives Claude Code"
    ) own;

  # The plugin's hooks, as the spec gives them: each event's groups, each
  # a subcommand and its matcher.
  expectedHooks = {
    SessionStart = [ { sub = "pickup"; } ];
    UserPromptSubmit = [ { sub = "handoff"; } ];
    Stop = [ { sub = "stopcheck"; } ];
    SessionEnd = [
      { sub = "presence"; }
      { sub = "permission-done"; }
    ];
    PermissionRequest = [ { sub = "permission"; } ];
    PostToolUse = [ { sub = "permission-done"; } ];
    PostToolUseFailure = [ { sub = "permission-done"; } ];
    Notification = [
      {
        sub = "notify";
        matcher = "permission_prompt";
      }
    ];
  };
  lineOf = sub: ''"$HOME/.config/pendingyou/bin/pendingyou-hook" ${sub} --app claude-code || true'';
  groupOf =
    event: expected:
    lib.optionalAttrs (expected ? matcher) { inherit (expected) matcher; }
    // {
      hooks = [
        (
          {
            type = "command";
            command = lineOf expected.sub;
          }
          // lib.optionalAttrs (event != "SessionEnd") { timeout = 10; }
        )
      ];
    };

  marketplaceOf = system: outputs.packages.${system}.boomdrive-crew-claude-plugins;

  readTrimmed = path: lib.trim (builtins.readFile path);
  nixpkgsOf = system: inputs.nixpkgs.legacyPackages.${system};
in
{
  "Pending You from its npm package" = each (
    system: packages:
    let
      inherit (packages) pendingyou;
      source = inputs.pendingyou.outPath;
      name = "packages.${system}.pendingyou";
      own = (lib.importJSON "${source}/package.json").version;
    in
    t.expect (
      toString pendingyou.src == source
    ) "${name} is of ${toString pendingyou.src}, not ${source}"
    ++ t.expect (has "cp -R dist mod package.json $out/lib/node_modules/pendingyou/" pendingyou.installPhase) "${name} copies no dist, mod and package.json"
    ++
      t.expect ((pendingyou.meta.mainProgram or null) == "pendingyou")
        "${name}'s program is ${toString (pendingyou.meta.mainProgram or "none")}, not pendingyou"
    ++ t.expect (
      pendingyou.version == own
    ) "${name} says ${pendingyou.version}, not its package.json's ${own}"
    ++ pendingyouHeld system pendingyou.version addressed
  );

  "Pending You other than its package" =
    failsNaming "a Pending You 0.41.1 under the address's 0.41.0"
      (pendingyouHeld "x86_64-linux" "0.41.1" "0.41.0")
      [
        "0.41.1"
        "0.41.0"
      ];

  "Pending You's Node.js" = each (
    system: packages:
    let
      inherit (packages) pendingyou;
      node = (nixpkgsOf system).nodejs_24;
    in
    t.expect (pendingyou.node.drvPath == node.drvPath)
      "packages.${system}.pendingyou runs on ${pendingyou.node.name}, not the flake's nixpkgs' nodejs_24"
    ++ t.expect (has "makeWrapper ${lib.getExe node} $out/bin/pendingyou" pendingyou.installPhase) "packages.${system}.pendingyou's program does not run the flake's nixpkgs' nodejs_24"
    ++ t.expect (has "--add-flags $out/lib/node_modules/pendingyou/dist/cli.js" pendingyou.installPhase) "packages.${system}.pendingyou's program does not run dist/cli.js"
  );

  "Plannotator and plannotator-tui through llm-agents.nix" = each (
    system: packages:
    lib.concatMap (
      name:
      let
        package = packages.${name};
        own = inputs.llm-agents.packages.${system}.${name};
      in
      t.expect (
        package.drvPath == own.drvPath
      ) "packages.${system}.${name} is not llm-agents.nix's packages.${system}.${name}"
      ++ releaseHeld system name package
    ) (builtins.attrNames releases)
  );

  "Plannotator other than its tag" =
    failsNaming "a Plannotator 0.28.62 at v0.28.62"
      (releaseHeld "x86_64-linux" "plannotator" {
        version = "0.28.62";
        src = {
          tag = "v0.28.62";
          owner = "backnotprop";
          repo = "plannotator";
        };
      })
      [
        "plannotator"
        "0.28.62"
        "0.28.61"
      ];

  "Pending You for Herdr names the flake's Pending You" = each (
    system: packages:
    let
      plugin = packages.pendingyou-herdr-plugin;
      source = inputs.herdr-pendingyou.outPath;
      manifest = builtins.fromTOML (builtins.readFile "${source}/herdr-plugin.toml");
    in
    t.expect (
      toString plugin.src == source
    ) "packages.${system}.pendingyou-herdr-plugin is of ${toString plugin.src}, not ${source}"
    ++
      t.expect (plugin.version == manifest.version)
        "packages.${system}.pendingyou-herdr-plugin says ${plugin.version}, not its manifest's ${manifest.version}"
    ++ t.expect (plugin.dontFixup or false
    ) "packages.${system}.pendingyou-herdr-plugin rewrites the plugin's files"
    ++ runsHeld system (builtins.readFile "${source}/bin/run.sh") packages.pendingyou.version
  );

  "Pending You for Herdr other than the flake's" =
    failsNaming "a run.sh naming pendingyou@0.40.0 beside a flake's 0.41.0"
      (runsHeld "x86_64-linux" "exec npx -y pendingyou@0.40.0 \"$@\"" "0.41.0")
      [
        "0.40.0"
        "0.41.0"
      ];

  "Annotate holds its runtime and the flake's plannotator-tui" = each (
    system: packages:
    let
      plugin = packages.plannotator-herdr-plugin;
      inherit (plugin) runtime tui;
      source = inputs.herdr-annotate.outPath;
      name = "packages.${system}.plannotator-herdr-plugin";
      manifest = builtins.fromTOML (builtins.readFile "${source}/herdr-plugin.toml");
      installs = plugin.installPhase;
    in
    t.expect (toString plugin.src == source) "${name} is of ${toString plugin.src}, not ${source}"
    ++ t.expect (
      plugin.version == manifest.version
    ) "${name} says ${plugin.version}, not its manifest's ${manifest.version}"
    ++ t.expect (
      toString runtime.src == "${source}/rust"
    ) "${name}'s runtime is built from ${toString runtime.src}, not ${source}/rust"
    ++
      t.expect (toString (runtime.cargoDeps.lockFile or "none") == "${source}/rust/Cargo.lock")
        "${name}'s runtime is locked by ${
          toString (runtime.cargoDeps.lockFile or "none")
        }, not ${source}/rust/Cargo.lock"
    ++ t.expect (
      tui.drvPath == packages.plannotator-tui.drvPath
    ) "${name} holds a plannotator-tui other than the flake's"
    ++ t.expect (has "cp ${lib.getExe runtime} \"$out/bin/herdr-annotate.exe\"" installs) "${name}'s bin holds no runtime"
    ++ t.expect (has "cp ${lib.getExe tui} \"$out/bin/plannotator-tui.exe\"" installs) "${name}'s bin holds no flake's plannotator-tui"
    ++ t.expect (has "\"$out/bin/herdr-annotate.version\"" installs) "${name}'s bin holds no herdr-annotate.version"
    ++ t.expect (has "\"$out/bin/plannotator-tui.version\"" installs) "${name}'s bin holds no plannotator-tui.version"
    ++
      annotateHeld system (readTrimmed "${source}/plannotator-tui.version")
        packages.plannotator-tui.version
  );

  # crew's plugin and its companions', Pending You's and Plannotator's,
  # each at its package's version, crew's at its manifest's in this tree,
  # its package's at a release's tag and 0.0.0 on main, under crew's own
  # marketplace name, which Boomdrive's step leaves alone.
  "The marketplace's plugins" = each (
    system: packages:
    let
      market = packages.boomdrive-crew-claude-plugins;
      given = map (plugin: {
        inherit (plugin) name version source;
      }) market.plugins;
      at = name: version: {
        inherit name version;
        source = "./plugins/${name}";
      };
      manifest = (lib.importJSON ../../plugin/.claude-plugin/plugin.json).version;
      expected = [
        (at "pendingyou" packages.pendingyou.version)
        (at "plannotator" packages.plannotator.version)
        (at "crew" manifest)
      ];
      released = builtins.match "[0-9]+\\.[0-9]+\\.[0-9]+" packages.crew.version != null;
    in
    t.expect (market.marketplace.name == "boomdrive-crew")
      "packages.${system}.boomdrive-crew-claude-plugins is the marketplace ${market.marketplace.name}, not boomdrive-crew"
    ++
      t.expect (market.marketplace.plugins == market.plugins)
        "packages.${system}.boomdrive-crew-claude-plugins' marketplace.json lists other plugins than it gives"
    ++
      t.expect (given == expected)
        "packages.${system}.boomdrive-crew-claude-plugins lists ${builtins.toJSON given}, not ${builtins.toJSON expected}"
    ++
      t.expect (if released then manifest == packages.crew.version else manifest == "0.0.0")
        "packages.${system}.crew is ${packages.crew.version}, and crew's plugin's manifest says ${manifest}"
  );

  # The versions Boomdrive v0.49.2's set gave, which a bump moves in a
  # change of its own.
  "The versions" = each (
    system: packages:
    lib.concatLists (
      lib.mapAttrsToList
        (
          name: version:
          t.expect (
            packages.${name}.version == version
          ) "packages.${system}.${name} is ${packages.${name}.version}, not ${version}"
        )
        {
          pendingyou = "0.41.0";
          plannotator = "0.28.61";
          plannotator-tui = "0.9.9";
          portless = "0.17.0";
        }
    )
  );

  "Pending You's hooks" = each (
    system: packages:
    let
      market = packages.boomdrive-crew-claude-plugins;
      expected = lib.mapAttrs (event: map (groupOf event)) expectedHooks;
    in
    t.expect (market.hooks == expected)
      "packages.${system}.boomdrive-crew-claude-plugins' pendingyou hooks are ${builtins.toJSON market.hooks}, not ${builtins.toJSON expected}"
    ++ t.expect (
      market.pendingyou.hooksFile.hooks == market.hooks
    ) "packages.${system}.boomdrive-crew-claude-plugins' hooks.json holds other hooks than it gives"
    ++ t.expect (builtins.elem "skills/pendingyou/SKILL.md" market.pendingyou.files) "packages.${system}.boomdrive-crew-claude-plugins' pendingyou plugin holds no skills/pendingyou/SKILL.md"
    ++ t.expect (has "${../packages/pendingyou-skill.md}" market.buildCommand) "packages.${system}.boomdrive-crew-claude-plugins' skill is not nix/packages/pendingyou-skill.md"
  );

  "Pending You's hooks against its own" =
    each (
      system: packages:
      let
        own = ownHooks (builtins.readFile "${packages.pendingyou.src}/dist/claude.js");
      in
      t.expect (builtins.length own == 9)
        "the flake's Pending You's dist/claude.js gives ${builtins.toJSON own}, not the nine hooks of HOOKS and PERMISSION_HOOKS"
      ++ hooksHeld system own packages.boomdrive-crew-claude-plugins.hooks
    )
    ++
      failsNaming "a Pending You whose init gives a PreCompact hook running compact"
        (hooksHeld "x86_64-linux" (ownHooks ''
          export const HOOKS = {
              SessionStart: 'pickup',
          };
          export const PERMISSION_HOOKS = [
              { event: 'PreCompact', sub: 'compact' },
          ];
        '') (marketplaceOf "x86_64-linux").hooks)
        [
          "PreCompact"
          "compact"
        ];

  # The wake mod is Pending You's folder's: the plugin holds none, and its
  # hooks name no module.
  "No wake mod in the plugin" = each (
    system: packages:
    let
      market = packages.boomdrive-crew-claude-plugins;
      mods = lib.filter (
        file: lib.hasSuffix "register.js" file || lib.hasSuffix "wake.js" file
      ) market.pendingyou.files;
    in
    t.expect (
      mods == [ ]
    ) "packages.${system}.boomdrive-crew-claude-plugins' pendingyou plugin holds ${toString mods}"
    ++
      t.expect (!(market.pendingyou.hooksFile ? modules))
        "packages.${system}.boomdrive-crew-claude-plugins' hooks.json names ${
          builtins.toJSON (market.pendingyou.hooksFile.modules or [ ])
        } as its modules"
    ++ t.expect (
      !has "${packages.pendingyou.mod}" market.buildCommand
    ) "packages.${system}.boomdrive-crew-claude-plugins copies the flake's Pending You's wake mod"
  );

  "No MCP server in the plugin" = each (
    system: packages:
    let
      market = packages.boomdrive-crew-claude-plugins;
    in
    t.expect (
      !builtins.elem ".mcp.json" market.pendingyou.files
    ) "packages.${system}.boomdrive-crew-claude-plugins' pendingyou plugin holds a .mcp.json"
    ++
      t.expect (!(market.pendingyou.manifest ? mcpServers))
        "packages.${system}.boomdrive-crew-claude-plugins' pendingyou plugin's manifest names an MCP server"
    ++ t.expect (
      !has ".mcp.json" market.buildCommand
    ) "packages.${system}.boomdrive-crew-claude-plugins' build writes a .mcp.json"
  );

  "Plannotator's plugin from its command's source" = each (
    system: packages:
    let
      market = packages.boomdrive-crew-claude-plugins;
      source = "${packages.plannotator.src}/apps/hook";
    in
    t.expect
      (
        builtins.unsafeDiscardStringContext market.sources.plannotator
        == builtins.unsafeDiscardStringContext source
      )
      "packages.${system}.boomdrive-crew-claude-plugins' plannotator plugin is of ${market.sources.plannotator}, not ${source}"
    ++ t.expect (has "cp -RL ${source} \"$out/plugins/plannotator\"" market.buildCommand) "packages.${system}.boomdrive-crew-claude-plugins does not copy ${source} whole"
  );

  "No link into the store" = each (
    system: packages:
    let
      inherit (packages.boomdrive-crew-claude-plugins) buildCommand;
      copies = lib.filter (line: builtins.match " *cp .*" line != null) (
        lib.splitString "\n" buildCommand
      );
    in
    lib.concatMap (
      line:
      t.expect (builtins.match " *cp -R?L .*" line != null)
        "packages.${system}.boomdrive-crew-claude-plugins copies without following links: ${builtins.unsafeDiscardStringContext line}"
    ) copies
    ++ t.expect (
      has "links=$(find \"$out\" -type l)" buildCommand && has "exit 1" buildCommand
    ) "packages.${system}.boomdrive-crew-claude-plugins' build does not fail on a link"
  );

  "Annotate other than the flake's plannotator-tui" =
    failsNaming "an Annotate pinning plannotator-tui 0.9.8 beside a flake's 0.9.9"
      (annotateHeld "x86_64-linux" "0.9.8" "0.9.9")
      [
        "0.9.8"
        "0.9.9"
      ];
}

# The host-companions spec's module cases (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake), carried from
# Boomdrive v0.49.2's nix/tests/apps.nix and sessions.nix: in systems of
# boomdrive-crew, the companions' switches with the set's switch and crew,
# their packages in the profile, pendingyou-signin, Pending You's folder
# written on each platform, a crew session's stop check, the herdr plugins
# after the set's, Annotate with the profile's plannotator-tui, and crew's
# marketplace's installs.
// (
  let
    inherit (t) lib;
    settings = import ./settings.nix;
    plain = builtins.unsafeDiscardStringContext;
    hostActivate = plain "${../modules/host-activate.sh}";
    flakeOf = system: t.outputs.packages.${system};

    # crew's module on, its drive birch set up with its machine and state.
    crewOn = {
      services.crew = {
        enable = true;
        settings = {
          inherit (settings.fleet) hosts;
          drives.birch = settings.fleet.drives.birch;
        };
      };
    };

    # Each platform's system of the modules `given`, its flake packages,
    # its home and the activation text its user's steps run in.
    platforms = {
      "nix-darwin" = {
        of = t.runnerDarwin;
        system = "aarch64-darwin";
        home = "/Users/alice";
        activationOf = evaluated: plain evaluated.config.system.activationScripts.postActivation.text;
      };
      NixOS = {
        of = t.runnerNixos;
        system = "x86_64-linux";
        home = "/home/alice";
        activationOf = evaluated: plain evaluated.config.system.userActivationScripts.script;
      };
    };
    onEach = check: lib.concatLists (lib.mapAttrsToList check platforms);

    profileOf = evaluated: map (p: plain p.outPath) evaluated.config.environment.systemPackages;
    holding = evaluated: package: builtins.elem (plain package.outPath) (profileOf evaluated);
    signinsOf =
      evaluated:
      lib.filter (p: (p.name or "") == "pendingyou-signin") evaluated.config.environment.systemPackages;
    companions = [
      "pendingyou"
      "plannotator"
      "plannotator-tui"
    ];

    # The claude step's words in an activation, after host-activate.sh
    # claude, or null where it runs none.
    claudeOf =
      text:
      let
        lines = lib.filter (lib.hasInfix "${hostActivate} claude ") (lib.splitString "\n" text);
      in
      if lines == [ ] then
        null
      else
        lib.splitString " " (
          lib.head (
            lib.splitString " || true" (lib.last (lib.splitString "${hostActivate} claude " (lib.head lines)))
          )
        );
    # The plugins it installs, removes and moves off Boomdrive's marketplace.
    split =
      words:
      let
        plugins = lib.drop 5 words;
        at = word: lib.lists.findFirstIndex (w: w == word) (builtins.length plugins) plugins;
      in
      {
        install = lib.take (at "--") plugins;
        remove = lib.sublist (at "--" + 1) (at "--old" - at "--" - 1) plugins;
        old = lib.drop (at "--old" + 1) plugins;
      };

    # A package of the host's own, laid out with a bin and a version.
    ownOf =
      pkgs: name:
      pkgs.runCommand "own-${name}-1.0.0" {
        version = "1.0.0";
        meta.mainProgram = name;
      } "mkdir -p $out/bin && touch $out/bin/${name} && chmod +x $out/bin/${name}";
  in
  {
    "The companions with the set's switch and crew" = onEach (
      platform:
      { of, system, ... }:
      let
        evaluated = of [ crewOn ];
      in
      t.expect (
        t.failures evaluated == [ ]
      ) "the ${platform} system fails: ${toString (t.failures evaluated)}"
      ++ lib.concatMap (
        name:
        t.expect (holding evaluated
          (flakeOf system).${name}
        ) "the ${platform} system profile holds no flake's ${name}"
      ) companions
      ++ t.expect (
        builtins.length (signinsOf evaluated) == 1
      ) "the ${platform} system profile holds no pendingyou-signin"
    );

    "No companions without crew" = onEach (
      platform:
      { of, system, ... }:
      let
        evaluated = of [ ];
      in
      lib.concatMap (
        name:
        t.expect (
          !holding evaluated (flakeOf system).${name}
        ) "the ${platform} system profile without crew holds the flake's ${name}"
      ) companions
      ++ t.expect (
        signinsOf evaluated == [ ]
      ) "the ${platform} system profile without crew holds pendingyou-signin"
    );

    "A companion turned on without the set's switch" = onEach (
      platform:
      { of, system, ... }:
      let
        evaluated = of [
          {
            services.boomdrive.enable = lib.mkForce false;
            services.boomdrive.plannotator.enable = true;
          }
        ];
      in
      t.expect (holding evaluated (flakeOf system).plannotator) "the ${platform} system profile with Plannotator turned on holds no Plannotator"
      ++ t.expect (
        !holding evaluated (flakeOf system).pendingyou
      ) "the ${platform} system profile with Plannotator alone turned on holds Pending You"
    );

    "A host's own Plannotator" = onEach (
      platform:
      { of, system, ... }:
      let
        evaluated = of [
          crewOn
          ({ pkgs, ... }: { services.boomdrive.plannotator.package = ownOf pkgs "plannotator"; })
        ];
      in
      t.expect (holding evaluated evaluated.config.services.boomdrive.plannotator.package) "the ${platform} system profile holds no host's own Plannotator"
      ++ t.expect (
        !holding evaluated (flakeOf system).plannotator
      ) "the ${platform} system profile holds the flake's Plannotator beside the host's own"
    );

    "No package" = onEach (
      platform:
      {
        of,
        system,
        activationOf,
        ...
      }:
      let
        evaluated = of [
          crewOn
          { services.boomdrive.pendingyou.package = null; }
        ];
      in
      t.expect (
        t.failures evaluated == [ ]
      ) "the ${platform} system with no Pending You fails: ${toString (t.failures evaluated)}"
      ++ t.expect (
        !holding evaluated (flakeOf system).pendingyou
      ) "the ${platform} system profile with no Pending You holds the flake's"
      ++ t.expect (
        signinsOf evaluated == [ ]
      ) "the ${platform} system profile with no Pending You holds pendingyou-signin"
      ++ t.expect (
        !lib.hasInfix "${hostActivate} pendingyou " (activationOf evaluated)
      ) "the ${platform} activation with no Pending You writes its folder"
    );

    "The sign-in's two commands" =
      let
        evaluated = t.runnerDarwin [ crewOn ];
        signins = signinsOf evaluated;
        pendingyou = lib.getExe' evaluated.config.services.boomdrive.pendingyou.package "pendingyou";
        text = plain (builtins.head signins).text;
        login = plain ''
          CLAUDE_CONFIG_DIR="$PENDINGYOU_CONFIG_DIR/signin" \
            ${pendingyou} login --app claude-code "$@"
        '';
        herdr = plain ''${pendingyou} app login herdr "''${herdr[@]}"'';
        parts = lib.splitString login text;
      in
      if signins == [ ] then
        [ "the system profile holds no pendingyou-signin" ]
      else
        t.expect (lib.hasInfix "PENDINGYOU_CONFIG_DIR=\"$HOME/.config/pendingyou\"\nexport PENDINGYOU_CONFIG_DIR\n" text) "pendingyou-signin exports no PENDINGYOU_CONFIG_DIR of $HOME/.config/pendingyou: ${text}"
        ++ t.expect (builtins.length parts == 2) "pendingyou-signin runs no ${login}: ${text}"
        ++ t.expect (
          builtins.length parts == 2 && lib.hasInfix herdr (builtins.elemAt parts 1)
        ) "pendingyou-signin runs no ${herdr} after its login: ${text}"
        ++ t.expect (lib.hasInfix "  if [ \"$argument\" != --force ]; then\n    herdr+=(\"$argument\")\n" text) "pendingyou-signin gives herdr's login --force: ${text}";

    "The folder written on nix-darwin" =
      let
        evaluated = t.runnerDarwin [ crewOn ];
        folder = evaluated.pkgs.callPackage ../modules/companions/pendingyou-folder.nix {
          home = "/Users/alice";
          inherit (evaluated.config.services.boomdrive.pendingyou) package;
        };
        step = plain "sudo --user=alice -- /usr/bin/env HOME=/Users/alice /bin/sh ${hostActivate} pendingyou ${folder} /Users/alice/.config/pendingyou || true";
        text = platforms."nix-darwin".activationOf evaluated;
      in
      t.expect (lib.hasInfix step text) "the nix-darwin activation runs no `${step}`: ${text}";

    "The folder written on NixOS" =
      let
        evaluated = t.runnerNixos [ crewOn ];
        folder = evaluated.pkgs.callPackage ../modules/companions/pendingyou-folder.nix {
          home = "/home/alice";
          inherit (evaluated.config.services.boomdrive.pendingyou) package;
        };
        step = plain "${evaluated.pkgs.runtimeShell} ${hostActivate} pendingyou ${folder} /home/alice/.config/pendingyou || true";
        text = platforms.NixOS.activationOf evaluated;
        guarded = lib.splitString "if [ \"$(id -un)\" = alice ]; then" text;
      in
      t.expect (lib.hasInfix step text) "the NixOS user activation runs no `${step}`: ${text}"
      ++ t.expect (lib.any (lib.hasInfix step) (lib.drop 1 guarded)) "the NixOS user activation writes Pending You's folder outside its test of alice";

    "A crew session's stop check" =
      let
        evaluated = t.runnerDarwin [ crewOn ];
        inherit (evaluated.config.services.boomdrive.pendingyou) package;
        folder = evaluated.pkgs.callPackage ../modules/companions/pendingyou-folder.nix {
          home = "/Users/alice";
          inherit package;
        };
        text = plain folder.texts."bin/pendingyou-hook";
        exe = plain (lib.getExe' package "pendingyou");
        expected = lib.concatStringsSep "\n" [
          "if [ \"$1\" = stopcheck ] && [ -n \"\${CREW_AGENT:-}\" ]; then"
          "  ${exe} \"$@\" >/dev/null"
          "  exit 0"
          "fi"
          "exec ${exe} \"$@\""
          ""
        ];
      in
      t.expect (lib.hasSuffix expected text) "the folder's bin/pendingyou-hook does not end in ${expected}: ${text}";

    "The companions' plugins" = onEach (
      platform:
      { of, system, ... }:
      let
        evaluated = of [ crewOn ];
        set = t.inputs.boomdrive.packages.${system};
        given = map (p: plain p.outPath) evaluated.config.services.boomdrive.herdr.plugins;
        expected = map (p: plain p.outPath) [
          set.flume-herdr-plugin
          set.sluice-herdr-plugin
          set.timber-herdr-plugin
          (flakeOf system).pendingyou-herdr-plugin
          (flakeOf system).plannotator-herdr-plugin
        ];
      in
      t.expect (given == expected)
        "the ${platform} system's herdr plugins are ${toString given}, not the set's, then Pending You for Herdr, then Annotate"
    );

    "Annotate holds the profile's plannotator-tui" =
      let
        evaluated = t.runnerDarwin [
          crewOn
          ({ pkgs, ... }: { services.boomdrive.plannotator-tui.package = ownOf pkgs "plannotator-tui"; })
        ];
        annotate = lib.last evaluated.config.services.boomdrive.herdr.plugins;
      in
      t.expect (
        (annotate.tui.drvPath or null)
        == evaluated.config.services.boomdrive.plannotator-tui.package.drvPath
      ) "Annotate holds a plannotator-tui other than the host's own";

    "Every plugin with the set's switch and crew" = onEach (
      platform:
      { of, activationOf, ... }:
      let
        words = claudeOf (activationOf (of [ crewOn ]));
        plugins = if words == null then null else split words;
      in
      if words == null then
        [ "the ${platform} activation runs no claude step" ]
      else
        t.expect (
          builtins.elemAt words 2 == "boomdrive-crew"
        ) "the ${platform} claude step names the marketplace ${builtins.elemAt words 2}, not boomdrive-crew"
        ++
          t.expect
            (
              plugins.install == [
                "pendingyou"
                "plannotator"
                "crew"
              ]
            )
            "the ${platform} claude step installs ${toString plugins.install}, not pendingyou, plannotator and crew"
        ++ t.expect (
          plugins.remove == [ ]
        ) "the ${platform} claude step uninstalls ${toString plugins.remove}"
        ++
          t.expect
            (
              plugins.old == [
                "crew"
                "pendingyou"
                "plannotator"
              ]
            )
            "the ${platform} claude step moves ${toString plugins.old} off Boomdrive's marketplace, not crew, pendingyou and plannotator"
    );

    "A companion turned off" = onEach (
      platform:
      { of, activationOf, ... }:
      let
        words = claudeOf (
          activationOf (of [
            crewOn
            { services.boomdrive.plannotator.enable = false; }
          ])
        );
        plugins = if words == null then null else split words;
      in
      if words == null then
        [ "the ${platform} activation runs no claude step" ]
      else
        t.expect
          (
            plugins.install == [
              "pendingyou"
              "crew"
            ]
            && plugins.remove == [ "plannotator" ]
          )
          "the ${platform} claude step installs ${toString plugins.install} and uninstalls ${toString plugins.remove}, not pendingyou and crew, and plannotator"
    );

    "Each companion's default package is the flake's" = onEach (
      platform:
      { of, system, ... }:
      let
        evaluated = of [ crewOn ];
      in
      lib.concatMap (
        name:
        t.expect (
          evaluated.config.services.boomdrive.${name}.package.drvPath == (flakeOf system).${name}.drvPath
        ) "the ${platform} system's services.boomdrive.${name}.package is not the flake's"
      ) (companions ++ [ "portless" ])
    );
  }
)

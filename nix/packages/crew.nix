# crew's package (record 0058, flake.1): crew is bash and Python the host
# runs, so nothing compiles. Its source is the tree's plugin/ alone, so no
# other file of the tree changes its path, copied to $out/plugin unpatched,
# as the fleet's is; and $out/bin/crew, a wrapper that puts jq, Python 3.13,
# the hosts' minor (code.1), and recutils (state.1) first on its PATH and
# runs the plugin's own bin/crew. A wrapper, never a link: plugin/bin/crew
# finds its root from its own path unresolved. git, herdr, wt and openspec
# stay the host's.
#
# The package is `crew`, with no version: a build names its revision and
# takes nothing from outside its tree (Boom:
# a-build-names-its-revision-and-takes-nothing-from-outside-its-tree), and
# crew's tree carries no version (crew-versioning). Where the flake knows
# the commit it is built from, the install writes that commit alone to
# plugin/release.json, which crew reads where it runs from a build
# (crew_read), and as the `version` of the plugin's manifest, so Claude
# Code installs each build anew; with no commit, as for a tree with
# uncommitted changes, it writes neither. `withVersion "<x.y.z>"` gives the
# same plugin at a version, for an installer that takes a version's tag:
# it copies this package's plugin/ whole, writes the commit and the
# version to its release file, keeps the manifest's revision, and writes
# its own bin/crew, building nothing again. A caller names `commit`
# itself, the flake as self.rev or null, since nixpkgs has a package of
# that name callPackage would otherwise pass.
{
  lib,
  stdenvNoCC,
  runtimeShell,
  jq,
  python313,
  recutils,
  platforms,
  commit ? null,
}:
let
  # What the install writes to plugin/release.json: null where the flake
  # knows no commit.
  release = if commit == null then null else { inherit commit; };

  # The release file's line for `release`, written into $out's plugin.
  writeRelease = given: ''
    printf '%s\n' ${lib.escapeShellArg (builtins.toJSON given)} >"$out/plugin/release.json"
  '';

  # $out/bin/crew, the wrapper that runs $out's own plugin/bin/crew.
  writeWrapper = ''
    mkdir -p "$out/bin"
    cat >"$out/bin/crew" <<EOF
    #!${runtimeShell}
    PATH=${
      lib.makeBinPath [
        jq
        python313
        recutils
      ]
    }:\$PATH
    exec "$out/plugin/bin/crew" "\$@"
    EOF
    chmod +x "$out/bin/crew"
  '';

  meta = {
    description = "crew: each drive's plan of bolts, its main level of Claude agents, and its bolts' work as Flume runs it";
    homepage = "https://github.com/boomdrivedev/crew";
    mainProgram = "crew";
    inherit platforms;
  };

  # The same plugin at `version`, x.y.z, or a failure naming it.
  withVersion =
    version:
    if !(lib.isString version && builtins.match "[0-9]+\\.[0-9]+\\.[0-9]+" version != null) then
      throw "crew: withVersion takes a version x.y.z, not ${builtins.toJSON version}"
    else
      let
        given = lib.optionalAttrs (commit != null) { inherit commit; } // {
          inherit version;
        };
      in
      stdenvNoCC.mkDerivation {
        pname = "crew";
        inherit version;
        dontUnpack = true;
        dontConfigure = true;
        dontBuild = true;
        installPhase = ''
          runHook preInstall
          mkdir -p "$out"
          cp -R ${package}/plugin "$out/plugin"
          chmod -R u+w "$out/plugin"
          ${writeRelease given}
          ${writeWrapper}
          runHook postInstall
        '';
        dontFixup = true;
        passthru = {
          release = given;
          revision = commit;
        };
        inherit meta;
      };

  package = stdenvNoCC.mkDerivation {
    name = "crew";
    src = lib.fileset.toSource {
      root = ../..;
      fileset = ../../plugin;
    };
    nativeBuildInputs = lib.optional (commit != null) jq;
    dontConfigure = true;
    dontBuild = true;
    installPhase = ''
      runHook preInstall
      mkdir -p "$out"
      cp -R plugin "$out/plugin"
      ${lib.optionalString (release != null) ''
        ${writeRelease release}
        manifest="$out/plugin/.claude-plugin/plugin.json"
        jq --arg revision ${lib.escapeShellArg commit} '.version = $revision' "$manifest" >"$manifest.new"
        mv "$manifest.new" "$manifest"
      ''}
      ${writeWrapper}
      runHook postInstall
    '';
    dontFixup = true;
    passthru = {
      inherit release withVersion;
      revision = commit;
    };
    inherit meta;
  };
in
package

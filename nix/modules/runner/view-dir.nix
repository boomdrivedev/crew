# The runner's view of one address from a home and a repository root, by
# the runner's own rule, `view_path` and `root_path` in Boomdrive's
# crates/boomdrive/src/config.rs: Boomdrive v0.49.2's
# nix/modules/view-dir.nix, unchanged, which crew's runner module carries
# (Boom: a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa; Boomdrive's change
# the-set-gives-crew-each-kept-repositorys-folders, Decision 3):
# `<repository_root>/<owner>/<name>`, the root `Code` under `home` where
# `root` is null, a root beginning with `~/` joined under `home`, and an
# absolute root as written. Each join is Rust's `PathBuf::push`: a name
# that is absolute replaces the base, and a `/` is added only where the
# base does not already end in one. The address's one `/` sits between its
# owner and its name, which hold none, so one join of it is the runner's
# two. A root the runner refuses, neither absolute nor beginning with
# `~/`, throws naming it. nix/tests/files/runner/view-dirs.json is the
# table Boomdrive v0.49.2's runner and module both read, which crew's
# cases hold this rule to. kept.nix takes it as `viewDirOf`.
#
# crew's flake runs no runner: crew carries each drive's requests into
# Flume itself (Boom: a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa).
{ lib }:
{
  home,
  root,
  address,
}:
let
  join =
    base: name:
    if lib.hasPrefix "/" name then
      name
    else if lib.hasSuffix "/" base then
      "${base}${name}"
    else
      "${base}/${name}";
  homeOf =
    if home == null then
      throw "the runner's view is under its user's home, and no home is given"
    else
      toString home;
  given = toString root;
  base =
    if root == null then
      join homeOf "Code"
    else if lib.hasPrefix "~/" given then
      join homeOf (lib.removePrefix "~/" given)
    else if lib.hasPrefix "/" given then
      given
    else
      throw "services.boomdrive.settings.repository_root is \"${given}\": the runner takes a repository root that is an absolute path or begins with ~/, and refuses this one";
in
join base address

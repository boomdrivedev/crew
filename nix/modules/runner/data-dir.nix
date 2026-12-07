# The runner's data folder from a home and an XDG_DATA_HOME, by the
# runner's own rule, `data_dir` and `xdg` in Boomdrive's
# crates/boomdrive/src/config.rs: Boomdrive v0.49.2's
# nix/modules/data-dir.nix, unchanged, which crew's runner module carries
# (Boom: a-host-that-runs-crew-takes-the-boomdrive-crew-flake; Boomdrive's change
# the-set-names-the-runners-data-folder, Decision 2):
# `$XDG_DATA_HOME/boomdrive` where `dataHome` is absolute, else
# `~/.local/share/boomdrive` under `home`, an empty or relative `dataHome`
# taken as unset. Each join is Rust's `PathBuf::push`: a `/` added only
# where the base does not already end in one.
# nix/tests/files/runner/data-dirs.json is the table Boomdrive v0.49.2's
# runner and module both read, which crew's cases hold this rule to.
# darwin.nix and nixos.nix take it as `dataDirOf`, each with its job's
# `XDG_DATA_HOME` or null.
{ lib }:
{ home, dataHome }:
let
  join = base: name: if lib.hasSuffix "/" base then "${base}${name}" else "${base}/${name}";
  given = if dataHome == null then "" else toString dataHome;
  base =
    if lib.hasPrefix "/" given then
      given
    else if home == null then
      throw "the runner's data folder is under its user's home, and no home is given"
    else
      join (toString home) ".local/share";
in
join base "boomdrive"

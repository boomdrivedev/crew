# The folder Boomdrive's runner kept its clones in, from a home:
# `.local/share/boomdrive` under it (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa; the
# runner's own rule, `data_dir` in Boomdrive's crates/boomdrive/src/config.rs,
# with no `XDG_DATA_HOME`, since crew's flake runs no runner and no job of
# the runner's has an environment to give one). The join is Rust's
# `PathBuf::push`: a `/` added only where the home does not already end in
# one. darwin.nix and nixos.nix take it as `dataDirOf`, each with its
# user's home.
{ lib }:
{ home }:
let
  join = base: name: if lib.hasSuffix "/" base then "${base}${name}" else "${base}/${name}";
in
if home == null then
  throw "the runner's data folder is under its user's home, and no home is given"
else
  join (join (toString home) ".local/share") "boomdrive"

# The runner's clone folder of one address from its data folder, by the
# runner's own rule, `container` in Boomdrive's crates/boomdrive/src/clone.rs:
# Boomdrive v0.49.2's nix/modules/clone-dir.nix, unchanged, which crew's
# runner module carries (Boom: a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa; Boomdrive's change
# the-set-states-the-runners-folders, Decision 2):
# `<dataDir>/repositories/<owner>/<name>`, the folder `flume launch
# --repository` names. The address is `<owner>/<name>` as written, its one
# `/` between the owner and the name, so the folder is `repositories`, the
# owner and the name under `dataDir`, as `container` joins them. `dataDir`
# is data-dir.nix's, which ends in `boomdrive` and never in `/`, so one `/`
# before `repositories` is the runner's own join.
# nix/tests/files/runner/clone-dirs.json is the table Boomdrive v0.49.2's
# runner and module both read, which crew's cases hold this rule to; a
# Boomdrive release that changes the runner's rule names it in its notes.
# clones.nix takes it as `cloneDirOf`.
#
# crew's flake runs no runner: crew carries each drive's requests into
# Flume itself (Boom: a-host-that-runs-crew-takes-the-boomdrive-crew-flake@468d6031a6fa).
{ dataDir, address }:
"${toString dataDir}/repositories/${address}"

## REMOVED Requirements

### Requirement: Main's tree names no release
**Reason**: No file of a tree carries a version, not even `0.0.0` (`no-file-of-a-tree-carries-a-version@05cb6ae7f0ac`). The release file leaves the tree, and the manifest names no version.
**Migration**: `crew-versioning`'s "No file of crew's tree carries a version". A build's release file is written by the package alone (`crew-flake`).

### Requirement: set-version.sh writes a release's version into every file that carries crew's version
**Reason**: No commit writes a version (`a-versions-tag-names-the-commit-that-main-landed@ade12a012b73`). `set-version.sh` is removed.
**Migration**: An installer that takes a version's tag uses the flake's `withVersion` (`crew-flake`). A host's flake names the tag of the release it runs itself.

### Requirement: A release's tag names a release commit cut from the pushed commit
**Reason**: A version's tag names a commit that `main` landed, which timber published (`a-versions-tag-names-the-commit-that-main-landed@ade12a012b73`). crew's CI makes no release commit and no tag.
**Migration**: `crew-versioning`'s "Main's publish job publishes and follows each landing". The tags made before this change, which name release commits off `main`, stay, and a checkout still reads them at the commit each was cut from (`host-holds-and-updates`).

### Requirement: CI reckons the next release from the newest tag by version
**Reason**: git-cliff names each version in timber's publish, under timber's version rule (`a-version-is-timbers-name-for-a-landing-and-beta-and-stable-share-it@d130dd4a3ec3`). `release.sh` is removed, and with it crew's own release of a maint line.
**Migration**: `crew-versioning`'s "crew is one component of timber's policy" and "timber's policy keeps crew's bump". The conventional check covers each push's commits.

### Requirement: The notes name each step a host takes by hand
**Reason**: The notes are rendered by timber's publish under `cliff.toml`, not by `release.sh notes`.
**Migration**: `crew-versioning`'s requirement of the same name, which `cliff.toml`'s template holds as before.

### Requirement: A commit naming a host's step is released whatever its type
**Reason**: timber's version rule makes a release only of a feature, a fix or a breaking change, and a prerelease of any other landing (`a-version-is-timbers-name-for-a-landing-and-beta-and-stable-share-it@d130dd4a3ec3`); crew's `cliff.toml` no longer decides the bump.
**Migration**: A step a chore names is in the notes of the next release, which holds every commit since the last release (`crew-versioning`'s "A chore with a step"). A change that asks a host's step is a fix or a feature.

### Requirement: The notes name the Boomdrive release crew's flake takes
**Reason**: Only a shell that set `extra.boomdrive` in git-cliff's context could end the notes with it, and timber's publish renders the notes from the version's commits under `cliff.toml` alone (`a-versions-notes-are-rendered-by-the-version-rules-tool@69f971311f1b`).
**Migration**: The Boomdrive release a version of crew takes is in `flake.lock` at its tag, and the commit that moved it is in the notes under its group.

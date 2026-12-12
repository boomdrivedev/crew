# How crew is versioned (crew-versioning): no file of crew's tree carries a version, so the tree holds no release file,
# plugin/release.json, and no set-version.sh, crew's manifest names no version, and the host template,
# nix/templates/darwin/flake.nix, names crew's flake with no tag, the host's flake setting the tag of the release it
# runs. A file that is not there is named on no # Reads: line, so its absence is read under the tree's root. CI's release
# job, read from its workflow, runs set-version.sh on
# the pushed commit, commits the three files by path as chore(release): <tag>, tags that commit, pushes the tag alone and
# publishes the release at it, with no --target; its version job reckons with release.sh version, its notes are
# release.sh notes, and its conventional job starts at release.sh newest, each given the branch the workflow runs on,
# whose line the release follows, never git describe, since the tag is off main's history. What release.sh reckons on a
# history is the contract tier's (tests/contract/test_release.py).
# Reads: plugin/.claude-plugin/plugin.json .github/workflows/release.yml nix/templates/darwin/flake.nix
. "${TESTS:?run crew tests through tests/run, which puts stub herdr, ssh and claude first}/lib.sh" || exit 2

root=$CREW
# crew <template>: the template's crew input lines
crew() { grep -E '^ *crew\.url = ' "$1" || true; }

for f in plugin/release.json set-version.sh; do
  [[ ! -e "$root/$f" ]] || fail "crew's tree holds $f"
done
eq "$(jq -c 'has("version")' "$CREW/plugin/.claude-plugin/plugin.json")" false
eq "$(crew "$CREW/nix/templates/darwin/flake.nix" | sed 's/^ *//')" 'crew.url = "github:boomdrivedev/crew";'
ok "crew's tree holds no release file and no set-version.sh, crew's manifest names no version, and the template names crew with no tag"

# job <name>: the lines of the workflow's job, from its key to the next job's, or the comment above it
workflow="$CREW/.github/workflows/release.yml"
job() { awk -v key="  $1:" '$0 == key { on = 1; next } on && /^  [^ ]/ { exit } on' "$workflow"; }
# line <text> <lines>: the number of the first of the lines that has the text, 0 where none does
line() { awk -v t="$1" 'index($0, t) { print NR; found = 1; exit } END { if (!found) print 0 }' <<< "$2"; }

release=$(job release)
steps=('sh set-version.sh "${TAG#v}"'
  'commit -q -m "chore(release): $TAG" -- plugin/release.json plugin/.claude-plugin/plugin.json nix/templates/darwin/flake.nix'
  'git tag "$TAG"'
  'git push origin "refs/tags/$TAG"'
  'gh release create "$TAG" --verify-tag')
last=0
for step in "${steps[@]}"; do
  n=$(line "$step" "$release")
  (( n > last )) || fail "the release job does not run, after what goes before it: $step"$'\n'"$release"
  last=$n
done
lacks "$release" "--target"
eq "$(grep -c 'git push' "$workflow")" 1
lacks "$(grep 'git push' "$workflow")" "+"
lacks "$(grep 'git push' "$workflow")" "--force"
ok "the release job writes the version, commits the three files by path as chore(release): <tag>, tags that commit, pushes the tag alone and publishes the release at it"

version=$(job version)
has "$version" 'nix shell "$nixpkgs#git-cliff" -c sh release.sh version "$GITHUB_REF_NAME" >> "$GITHUB_OUTPUT"'
has "$release" 'nix shell "$nixpkgs#git-cliff" -c sh release.sh notes "$GITHUB_REF_NAME" "$TAG" > notes.md'
conventional=$(job conventional)
has "$conventional" 'last="$(sh release.sh newest "$GITHUB_REF_NAME")"'
for j in "$version" "$release" "$conventional"; do
  lacks "$j" "--unreleased"
  lacks "$j" "git describe"
done
ok "the version job reckons with release.sh version, the release's notes are release.sh's, and the conventional job starts at release.sh's newest release, each for the branch the workflow runs on"

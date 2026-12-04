# How crew is released (crew-release): main's tree names no release, its release file, plugin/release.json, giving
# version 0.0.0 and no other key, crew's manifest 0.0.0, and the host template, nix/templates/darwin/flake.nix, naming
# crew's flake with no tag; set-version.sh, which the release job runs on the commit it releases, run on a scratch copy
# of those files with a version no release has, leaves each giving that version, the template's crew input its tag, and
# changes no line but the one that gives it, refuses a version that is not major.minor.patch before it touches a file,
# and refuses a file it finds no version in, and a template with no crew input, naming each. CI's release job, read from
# its workflow, runs set-version.sh on
# the pushed commit, commits the three files by path as chore(release): <tag>, tags that commit, pushes the tag alone and
# publishes the release at it, with no --target; its version job reckons with release.sh version, its notes are
# release.sh notes, and its conventional job starts at release.sh newest, each given the branch the workflow runs on,
# whose line the release follows, never git describe, since the tag is off main's history. What release.sh reckons on a
# history is the contract tier's (tests/contract/test_release.py).
# Reads: set-version.sh plugin/release.json .github/workflows/release.yml nix/templates/darwin/flake.nix
. "${TESTS:?run crew tests through tests/run, which puts stub herdr, ssh and claude first}/lib.sh" || exit 2

# The two JSON files that give crew's version, and the host template, whose crew input names crew's release.
json=(plugin/release.json plugin/.claude-plugin/plugin.json)
template=nix/templates/darwin/flake.nix
files=("${json[@]}" "$template")
# crew <template>: the template's crew input lines
crew() { grep -E '^ *crew\.url = ' "$1" || true; }

eq "$(jq -c 'keys' "$CREW/plugin/release.json")" '["version"]'
eq "$(jq -r '.version' "$CREW/plugin/release.json")" 0.0.0
eq "$(jq -r '.version' "$CREW/plugin/.claude-plugin/plugin.json")" 0.0.0
eq "$(crew "$CREW/nix/templates/darwin/flake.nix" | sed 's/^ *//')" 'crew.url = "github:boomdrivedev/crew";'
ok "main's release file gives version 0.0.0 and no other key, crew's manifest gives 0.0.0, and the template names crew with no tag"

# copy <folder>: main's three files under <folder>, at their paths in crew's tree; main's own are kept under $T/main
mkdir -p "$T/main/plugin/.claude-plugin" "$T/main/nix/templates/darwin"
cp "$CREW/plugin/release.json" "$T/main/plugin/release.json"
cp "$CREW/plugin/.claude-plugin/plugin.json" "$T/main/plugin/.claude-plugin/plugin.json"
cp "$CREW/nix/templates/darwin/flake.nix" "$T/main/nix/templates/darwin/flake.nix"
copy() { rm -rf "$1"; cp -R "$T/main" "$1"; }
# changed <file under the copy>: the lines diff finds changed from main's file, removed then added
changed() { diff "$T/main/$1" "$T/copy/$1" | grep '^[<>]' || true; }

copy "$T/copy"
expect_ok sh "$CREW/set-version.sh" 98.76.54 "$T/copy"
for f in "${json[@]}"; do
  eq "$(jq -r '.version' "$T/copy/$f")" 98.76.54
  d=$(changed "$f")
  eq "$(grep -c . <<< "$d")" 2
  eq "$(grep -c '^< .*"version": "0\.0\.0"' <<< "$d")" 1
  eq "$(grep -c '^> .*"version": "98\.76\.54"' <<< "$d")" 1
done
eq "$(crew "$T/copy/$template" | sed 's/^ *//')" 'crew.url = "github:boomdrivedev/crew/v98.76.54";'
d=$(changed "$template")
eq "$(grep -c . <<< "$d")" 2
eq "$(grep -c '^< *crew\.url = "github:boomdrivedev/crew";$' <<< "$d")" 1
eq "$(grep -c '^> *crew\.url = "github:boomdrivedev/crew/v98\.76\.54";$' <<< "$d")" 1
for f in "${files[@]}"; do
  [[ ! -e $T/copy/$f.set-version ]] || fail "set-version.sh left a scratch file beside $f"
done
ok "set-version.sh writes a release's version into the release file and crew's manifest, and its tag into the template's crew input, changing no other line"

copy "$T/copy"
expect_fail "0.56 is not a version major.minor.patch" sh "$CREW/set-version.sh" 0.56 "$T/copy"
for f in "${files[@]}"; do eq "$(changed "$f")" ""; done
ok "set-version.sh refuses a version that is not major.minor.patch and changes no file"

copy "$T/copy"
jq 'del(.version)' "$T/main/plugin/.claude-plugin/plugin.json" > "$T/copy/plugin/.claude-plugin/plugin.json"
expect_fail "plugin/.claude-plugin/plugin.json gives no version" sh "$CREW/set-version.sh" 98.76.54 "$T/copy"
[[ ! -e $T/copy/plugin/.claude-plugin/plugin.json.set-version ]] || fail "set-version.sh left a scratch file beside the manifest it refused"
ok "set-version.sh refuses a manifest that gives no version, naming it"

copy "$T/copy"
grep -Ev '^ *crew\.url = ' "$T/main/$template" > "$T/copy/$template"
expect_fail "$template names no crew input" sh "$CREW/set-version.sh" 98.76.54 "$T/copy"
[[ ! -e $T/copy/$template.set-version ]] || fail "set-version.sh left a scratch file beside the template it refused"
ok "set-version.sh refuses a template with no crew input, naming it"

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

# How crew is versioned (crew-versioning): no file of crew's tree carries a version, so the tree holds no release file,
# plugin/release.json, and no set-version.sh, crew's manifest names no version, and the host template,
# nix/templates/darwin/flake.nix, names crew's flake with no tag, the host's flake setting the tag of the release it
# runs. A file that is not there is named on no # Reads: line, so its absence is read under the tree's root. timber's
# policy, .config/timber.toml, read as TOML, declares crew as its one component, with no outputs, the prefix v and as
# its paths what a host takes, keeps crew's bump, which cliff.toml no longer holds, and counts a version only on the
# provenance main's workflow signs; and cliff.toml names no output, so crew takes no release commit. crew's CI, read from
# its workflow, makes no version, tag or release of its own: its jobs are conventional, which checks the commits each
# push brings, from github.event.before, and publish, which runs timber's publish of the commit each push to main
# brings and then timber follow, timber judging whether sluice landed it, so no step of the job reads a Sluice-Tested
# trailer and neither the job nor a step of it holds a condition, a copy that reads the trailer, holds one or runs on
# only some pushes failing the case, the only job granted an ID token, its runs one at a time with none cancelled, and
# which, where the publish fails, prints the answer timber wrote and ends with timber's exit code,
# and which, the only job granted packages: write, logs in to ghcr.io before the publish with its own GITHUB_TOKEN in a
# Docker configuration of its own, beside the drive's store it reaches by its forge identity, and which, before the
# publish, installs proto by moonrepo/setup-toolchain pinned by commit and then the moon .prototools pins by proto
# install moon, the workflow naming no version of moon of its own, a copy without them, with them after the publish or
# with a version of moon named failing the case; no line tags, pushes,
# commits, or runs gh release, set-version.sh or release.sh, and the tree holds no release.sh. What git-cliff renders under cliff.toml is the contract tier's (tests/contract/test_release.py).
# Reads: plugin/.claude-plugin/plugin.json .github/workflows/release.yml nix/templates/darwin/flake.nix .config/timber.toml
# Reads: cliff.toml
. "${TESTS:?run crew tests through tests/run, which puts stub herdr, ssh and claude first}/lib.sh" || exit 2

root=$CREW
# crew <template>: the template's crew input lines
crew() { grep -E '^ *crew\.url = ' "$1" || true; }

for f in plugin/release.json set-version.sh release.sh; do
  [[ ! -e "$root/$f" ]] || fail "crew's tree holds $f"
done
eq "$(jq -c 'has("version")' "$CREW/plugin/.claude-plugin/plugin.json")" false
eq "$(crew "$CREW/nix/templates/darwin/flake.nix" | sed 's/^ *//')" 'crew.url = "github:boomdrivedev/crew";'
ok "crew's tree holds no release file, no set-version.sh and no release.sh, crew's manifest names no version, and the template names crew with no tag"

# toml <file> <python expression over t, the file read as TOML>: the expression's value, as JSON
toml() { python3 -c 'import json, sys, tomllib; t = tomllib.load(open(sys.argv[1], "rb")); print(json.dumps(eval(sys.argv[2])))' "$1" "$2"; }
policy="$CREW/.config/timber.toml"

eq "$(toml "$policy" '[c["name"] for c in t["component"]]')" '["crew"]'
eq "$(toml "$policy" 't["component"][0]["outputs"]')" '[]'
eq "$(toml "$policy" 't["component"][0]["prefix"]')" '"v"'
eq "$(toml "$policy" 't["component"][0]["paths"]')" '["plugin/**", "flake.nix", "flake.lock", "nix/**"]'
ok "timber's policy holds one component, crew, with no outputs, the prefix v, and as its paths the plugin, the flake and its lock, and nix/"

eq "$(toml "$policy" '[t["version"]["features_always_bump_minor"], t["version"]["breaking_always_bump_major"]]')" '[true, false]'
eq "$(toml "$CREW/cliff.toml" '"bump" in t')" false
ok "timber's policy keeps crew's bump, a feature bumping the minor version and a breaking change not the major, and cliff.toml has no bump table"

eq "$(toml "$policy" 'sorted(t["signers"])')" '["main"]'
eq "$(toml "$policy" 't["signers"]["main"]["workflow"]')" '"https://github.com/boomdrivedev/crew/.github/workflows/release.yml@refs/heads/main"'
eq "$(toml "$policy" 't["signers"]["main"]["kinds"]')" '["provenance", "promotion"]'
eq "$(toml "$policy" 't["acceptance"]["require"]')" '[{"kind": "provenance", "signers": ["main"]}]'
ok "a version of crew counts on the provenance main's workflow signs, main claiming provenance and promotions alone"

eq "$(toml "$CREW/cliff.toml" '"output" in t.get("changelog", {})')" false
ok "cliff.toml names no output, so crew takes no release commit"

# job <name>: the lines of the workflow's job, from its key to the next job's, or the comment above it
workflow="$CREW/.github/workflows/release.yml"
job() { awk -v key="  $1:" '$0 == key { on = 1; next } on && /^  [^ ]/ { exit } on' "$workflow"; }
# line <text> <lines>: the number of the first of the lines that has the text, 0 where none does
line() { awk -v t="$1" 'index($0, t) { print NR; found = 1; exit } END { if (!found) print 0 }' <<< "$2"; }
# jobs: the workflow's jobs, by their keys under jobs:
jobs() { awk '/^jobs:/ { on = 1; next } on && /^[^ #]/ { exit } on && /^  [a-z][a-z0-9_-]*:$/ { sub(/^  /, ""); sub(/:$/, ""); print }' "$workflow"; }

eq "$(jobs | tr '\n' ' ')" "conventional publish "
for word in "git tag" "git push" "git commit" "gh release" "set-version.sh" "release.sh"; do
  lacks "$(grep -v '^ *#' "$workflow")" "$word"
done
ok "the workflow holds the jobs conventional and publish and no other, and no line tags, pushes, commits, or runs gh release, set-version.sh or release.sh"

conventional=$(job conventional)
has "$conventional" 'convco check -c .versionrc "$BEFORE..HEAD"'
has "$conventional" 'BEFORE: ${{ github.event.before }}'
for word in "tag" "release.sh"; do lacks "$(grep -v '^ *#' <<< "$conventional")" "$word"; done
ok "the conventional job checks the commits each push brings, from github.event.before, and reads no tag"

# The publish job's steps, its comments left out.
publish=$(job publish | grep -v '^ *#')
published=$(line 'timber publish "$GITHUB_SHA"' "$publish")
followed=$(line "timber follow" "$publish")
(( published > 0 )) || fail "the publish job runs no timber publish of the pushed commit"$'\n'"$publish"
(( followed > published )) || fail "the publish job runs no timber follow after timber publish"$'\n'"$publish"
has "$publish" "id-token: write"
has "$publish" "contents: write"
has "$publish" "cancel-in-progress: false"
for j in $(jobs); do
  [[ $j == publish ]] || lacks "$(job "$j")" "id-token"
done
lacks "$(sed -n '/^jobs:/q;p' "$workflow")" "id-token"
ok "the publish job runs timber publish on the pushed commit and then timber follow, is granted id-token and contents write, and runs one at a time with none cancelled; no other job is granted id-token"

# The publish job runs on every push to main and asks timber whether the head landed: timber's landing seam reads
# sluice's log, a landing beside the queue among its landings, and its publish refuses a head that is no landing (Boom:
# publish-refuses-a-revision-that-has-not-landed). So the workflow runs on each push to main with no filter, no step of
# the publish job reads the head's Sluice-Tested trailer, which a landing beside does not carry (Boom:
# a-landing-beside-names-its-own-verdict-passed-with-nothing-run), and neither the job nor a step of it holds a
# condition.
# gated <workflow>: a line for each way the workflow keeps its publish from a push to main, none where it publishes each
gated() {
  local workflow=$1 steps
  steps=$(awk -v key="  publish:" '$0 == key { on = 1; next } on && /^  [^ ]/ { exit } on' "$workflow" | grep -v '^ *#')
  [[ $(awk '/^on:/ { on = 1; next } on && /^[^ ]/ { exit } on' "$workflow") == $'  push:\n    branches: [main]' ]] ||
    echo "the workflow runs on something other than each push to main"
  grep -q 'Sluice-Tested' <<< "$steps" && echo "the publish job reads the head's Sluice-Tested trailer"
  grep -E '^ +(- )?if:' <<< "$steps" | sed 's/^ *\(- \)\{0,1\}/the publish job holds a condition: /'
  return 0
}

eq "$(gated "$workflow")" ""
ok "the workflow runs on each push to main, no step of the publish job reads the head's Sluice-Tested trailer, and neither the job nor a step of it holds a condition"

read_trailer='      - run: git log -1 --format="%(trailers:key=Sluice-Tested,valueonly)" "$GITHUB_SHA"'
awk -v step="$read_trailer" '$0 == "      - run: proto install moon" { print step } { print }' "$workflow" > "$T/trailer.yml"
has "$(gated "$T/trailer.yml")" "the publish job reads the head's Sluice-Tested trailer"
sed "s/^      - run: proto install moon\$/      - if: steps.landed.outputs.tested != ''\\n        run: proto install moon/" "$workflow" > "$T/step.yml"
has "$(gated "$T/step.yml")" "the publish job holds a condition: if: steps.landed.outputs.tested != ''"
awk '{ print } $0 == "  publish:" { print "    if: github.event.head_commit.message != '"''"'" }' "$workflow" > "$T/job.yml"
has "$(gated "$T/job.yml")" "the publish job holds a condition: if: github.event.head_commit.message != ''"
sed 's/^    branches: \[main\]$/    branches: [main]\n    paths: [plugin\/**]/' "$workflow" > "$T/paths.yml"
has "$(gated "$T/paths.yml")" "the workflow runs on something other than each push to main"
ok "a workflow whose publish job reads the head's Sluice-Tested trailer, holds a condition on a step or on the job, or runs on only some pushes to main fails the case"

# Where timber's publish fails, the step prints the JSON answer timber wrote, its refusal among them, and nothing of its
# own, and ends with timber's own exit code, before it reads a version (Boom:
# absent-refused-and-unreadable-are-three-answers).
failed='          if [ "$published" -ne 0 ]; then
            cat published.json
            exit "$published"
          fi'
eq "$(sed -n "${published}p" <<< "$publish")" '          timber publish "$GITHUB_SHA" --json > published.json || published=$?'
eq "$(sed -n "$((published - 1))p" <<< "$publish")" '          published=0'
eq "$(sed -n "$((published + 1)),$((published + 4))p" <<< "$publish")" "$failed"
ok "where timber's publish fails, the publish job prints the answer timber wrote, adds nothing, and ends with timber's exit code"

# The publish job reaches the registry by its own GITHUB_TOKEN, granted packages: write, which a step before timber's
# publish writes for ghcr.io alone into a Docker configuration of the job's own and names in DOCKER_CONFIG, where timber
# reads it at use; the drive's store stays the variable TIMBER_DRIVE's, reached by the job's forge identity (Boom:
# timber-keeps-no-credential, a-ci-job-reaches-its-drives-timber-store-by-its-forge-identity).
has "$publish" "packages: write"
for j in $(jobs); do
  [[ $j == publish ]] || lacks "$(job "$j")" "packages"
done
lacks "$(sed -n '/^jobs:/q;p' "$workflow")" "packages"
login='          docker="$RUNNER_TEMP/docker"
          mkdir -p "$docker"
          auth="$(printf '"'%s:%s'"' "$GITHUB_ACTOR" "$GITHUB_TOKEN" | base64 | tr -d '"'\n'"')"
          printf '"'{\"auths\":{\"ghcr.io\":{\"auth\":\"%s\"}}}\n'"' "$auth" > "$docker/config.json"
          echo "DOCKER_CONFIG=$docker" >> "$GITHUB_ENV"
        env:
          GITHUB_TOKEN: ${{ github.token }}'
logged=$(line 'docker="$RUNNER_TEMP/docker"' "$publish")
(( logged > 0 && published > logged )) || fail "the publish job writes no login before timber publish"$'\n'"$publish"
eq "$(sed -n "${logged},$((logged + 6))p" <<< "$publish")" "$login"
has "$publish" 'TIMBER_DRIVE: ${{ vars.TIMBER_DRIVE }}'
ok "the publish job, alone granted packages: write, writes its own GITHUB_TOKEN for ghcr.io alone into a Docker configuration that DOCKER_CONFIG names before timber publish, and still takes the drive's store from TIMBER_DRIVE"

# The publish job runs moon at the tree's pin: timber's build seam reads crew's build through moon, its one build
# profile, running moon in crew's checkout, so before timber's publish the job installs proto, by
# moonrepo/setup-toolchain pinned by commit, and then the moon that .prototools pins, by proto install moon, and no line
# of the workflow names a version of moon of its own (Boom: tools-at-their-pinned-versions).
# moonless <workflow>: a line for each way the workflow's publish job breaks that, none where it holds
moonless() {
  local workflow=$1 steps setup install published
  steps=$(job publish | grep -v '^ *#')
  setup=$(grep -n -E '^ +(- )?uses: moonrepo/setup-toolchain@[0-9a-f]{40}( |$)' <<< "$steps" | head -1 | cut -d: -f1)
  setup=${setup:-0}
  install=$(line 'run: proto install moon' "$steps")
  published=$(line 'timber publish "$GITHUB_SHA"' "$steps")
  (( setup > 0 )) || echo "the publish job installs no proto by moonrepo/setup-toolchain pinned by commit"
  (( install > 0 )) || echo "the publish job runs no proto install moon"
  (( setup == 0 || install == 0 || install > setup )) || echo "the publish job runs proto install moon before it installs proto"
  (( setup == 0 || setup < published )) || echo "the publish job installs proto after timber publish"
  (( install == 0 || install < published )) || echo "the publish job installs moon after timber publish"
  grep -E 'moon-version|moon(@| *[=:]? *)v?[0-9]+\.[0-9]+' "$workflow" | sed -E 's/^ *(- )?/the workflow names a version of moon: /'
}

grep -q -E '^moon = "[0-9]+\.[0-9]+\.[0-9]+"$' "$CREW/.prototools" || fail ".prototools pins no moon"$'\n'"$(cat "$CREW/.prototools")"
eq "$(moonless "$workflow")" ""
ok "before timber publish, the publish job installs proto by moonrepo/setup-toolchain pinned by commit and then the moon .prototools pins by proto install moon, and the workflow names no version of moon"

grep -v -e 'moonrepo/setup-toolchain' -e 'proto install moon' "$workflow" > "$T/moonless.yml"
has "$(moonless "$T/moonless.yml")" "the publish job installs no proto by moonrepo/setup-toolchain pinned by commit"
has "$(moonless "$T/moonless.yml")" "the publish job runs no proto install moon"
{ grep -v 'proto install moon' "$workflow"; echo '      - run: proto install moon'; } > "$T/late.yml"
has "$(moonless "$T/late.yml")" "the publish job installs moon after timber publish"
sed 's/run: proto install moon$/run: proto install moon 2.6.1/' "$workflow" > "$T/named.yml"
has "$(moonless "$T/named.yml")" "the workflow names a version of moon: run: proto install moon 2.6.1"
sed 's|uses: moonrepo/setup-toolchain@[0-9a-f]*|uses: moonrepo/setup-toolchain@v0|' "$workflow" > "$T/unpinned.yml"
has "$(moonless "$T/unpinned.yml")" "the publish job installs no proto by moonrepo/setup-toolchain pinned by commit"
ok "a publish job without moon, with moon after timber publish, naming a version of moon or taking setup-toolchain by tag fails the case"

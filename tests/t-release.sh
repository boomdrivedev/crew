# How crew is versioned (crew-versioning): no file of crew's tree carries a version, so the tree holds no release file,
# plugin/release.json, and no set-version.sh, crew's manifest names no version, and the host template,
# nix/templates/darwin/flake.nix, names crew's flake with no tag, the host's flake setting the tag of the release it
# runs. A file that is not there is named on no # Reads: line, so its absence is read under the tree's root. timber's
# policy, .config/timber.toml, read as TOML, declares crew as its one component, with no outputs, the prefix v and as
# its paths what a host takes, keeps crew's bump, which cliff.toml no longer holds, and counts a version only on the
# provenance main's workflow signs; and cliff.toml names no output, so crew takes no release commit. crew's CI, read
# from its workflow, makes no version, tag or release of its own: its one job is publish, which on each push to main
# uses boomdrivedev/timber-action@v1, its one step, the action publishing the pushed commit and following each version
# it named, so the job holds no other step and no run: and no line runs timber, a copy with a run: step, a second uses:
# step, the action at @main or a line that runs timber failing the case; no line installs Nix or a setup, naming
# install-nix-action, cachix, nix, devenv, setup-toolchain, proto or moon, a copy with a step that uses
# cachix/install-nix-action or moonrepo/setup-toolchain or runs proto install moon failing the case; timber judges
# whether sluice landed the pushed commit, so no step of the job reads a Sluice-Tested trailer and neither the job nor a
# step of it holds a condition, a copy that reads the trailer, holds one or runs on only some pushes failing the case;
# it is the only job granted an ID token and packages: write, its runs one at a time with none cancelled, and its step
# gives the action registry from the variable TIMBER_REGISTRY and drive from TIMBER_DRIVE and no other input, the action
# logging in with the job's own token, so no line writes a Docker configuration, a copy with another input, without
# drive or naming DOCKER_CONFIG failing the case; no line tags, pushes, commits, or runs gh release, set-version.sh or
# release.sh, and the tree holds no release.sh. What git-cliff renders under cliff.toml is the contract tier's
# (tests/contract/test_release.py).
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
# action: the publish job's one step
action='      - uses: boomdrivedev/timber-action@v1'
job() { awk -v key="  $1:" '$0 == key { on = 1; next } on && /^  [^ ]/ { exit } on' "$workflow"; }
# jobs: the workflow's jobs, by their keys under jobs:
jobs() { awk '/^jobs:/ { on = 1; next } on && /^[^ #]/ { exit } on && /^  [a-z][a-z0-9_-]*:$/ { sub(/^  /, ""); sub(/:$/, ""); print }' "$workflow"; }

eq "$(jobs | tr '\n' ' ')" "publish "
for word in "git tag" "git push" "git commit" "gh release" "set-version.sh" "release.sh"; do
  lacks "$(grep -v '^ *#' "$workflow")" "$word"
done
ok "the workflow holds the job publish and no other, and no line tags, pushes, commits, or runs gh release, set-version.sh or release.sh"

# The publish job's lines, its comments left out.
publish=$(job publish | grep -v '^ *#')
has "$publish" "uses: boomdrivedev/timber-action@v1"
has "$publish" "id-token: write"
has "$publish" "contents: write"
has "$publish" "cancel-in-progress: false"
for j in $(jobs); do
  [[ $j == publish ]] || lacks "$(job "$j")" "id-token"
done
lacks "$(sed -n '/^jobs:/q;p' "$workflow" | grep -v '^ *#')" "id-token"
ok "the publish job uses timber's action, is granted id-token and contents write, and runs one at a time with none cancelled; no other job is granted id-token"

# The publish job is one step of timber's own action, which installs timber, writes its settings and runs its publish
# and each follow, so the job holds no step of its own and no line of the workflow runs timber (Boom:
# a-tool-runs-in-a-workflow-only-as-one-step-of-its-own-action, mains-ci-job-runs-timber-follow-after-its-publish).
# onestep <workflow>: a line for each way the publish job breaks that, none where it holds
onestep() {
  local workflow=$1 steps count
  steps=$(awk -v key="  publish:" '$0 == key { on = 1; next } on && /^  [^ ]/ { exit } on' "$workflow" | grep -v '^ *#')
  count=$(grep -c '^      - ' <<< "$steps")
  (( count == 1 )) || echo "the publish job holds $count steps"
  grep '^      - ' <<< "$steps" | grep -v -x -F '      - uses: boomdrivedev/timber-action@v1' |
    sed "s/^      - /the publish job has a step other than timber's action at v1: /"
  grep -E '^ +(- )?run:' <<< "$steps" | sed -E 's/^ *(- )?/the publish job runs a command: /'
  grep -v '^ *#' "$workflow" | grep -E '(^|[^[:alnum:]_/-])timber[[:space:]]+[a-z-]' | sed -E 's/^ *(- )?/the workflow runs timber: /'
  return 0
}

eq "$(onestep "$workflow")" ""
ok "the publish job holds one step, which uses boomdrivedev/timber-action@v1, and no line of the workflow runs timber"

{ cat "$workflow"; echo '      - run: echo published'; } > "$T/run.yml"
has "$(onestep "$T/run.yml")" "the publish job holds 2 steps"
has "$(onestep "$T/run.yml")" "the publish job runs a command: run: echo published"
awk -v action="$action" '$0 == action { print "      - uses: actions/checkout@v5" } { print }' "$workflow" > "$T/checkout.yml"
has "$(onestep "$T/checkout.yml")" "the publish job holds 2 steps"
has "$(onestep "$T/checkout.yml")" "the publish job has a step other than timber's action at v1: uses: actions/checkout@v5"
sed 's|uses: boomdrivedev/timber-action@v1$|uses: boomdrivedev/timber-action@main|' "$workflow" > "$T/main.yml"
eq "$(onestep "$T/main.yml")" "the publish job has a step other than timber's action at v1: uses: boomdrivedev/timber-action@main"
{ cat "$workflow"; echo '      - run: timber follow "$version"'; } > "$T/follow.yml"
has "$(onestep "$T/follow.yml")" 'the workflow runs timber: run: timber follow "$version"'
ok "a publish job with a run: step added, a second uses: step, the action at @main or a line that runs timber fails the case"

# No job installs Nix or enters a shell Nix builds, since none builds a Nix package (Boom:
# nix-is-installed-on-a-github-hosted-runner-only-to-build-nix-packages), and none installs proto, moon or another tool
# by a setup step of its own (Boom: a-tool-runs-in-a-workflow-only-as-one-step-of-its-own-action): crew's component
# declares no outputs, so its publish runs no build tool (Boom: a-publish-runs-no-build-tool). nix, proto and moon are
# matched as whole words, so timber-action and TIMBER_ match none.
# setups <workflow>: a line for each line of the workflow, its comments left out, that names Nix or a setup
setups() {
  grep -v '^ *#' "$1" |
    grep -i -E 'install-nix-action|cachix|devenv|setup-toolchain|(^|[^[:alnum:]_])(nix|proto|moon)([^[:alnum:]_]|$)' |
    sed -E 's/^ *(- )?/the workflow installs Nix or a setup: /'
  return 0
}

eq "$(setups "$workflow")" ""
ok "no line of the workflow names install-nix-action, cachix, nix, devenv, setup-toolchain, proto or moon"

for step in 'uses: cachix/install-nix-action@v31' 'uses: moonrepo/setup-toolchain@966619d7b96f9e64b8b672ae3e1f70dc3aeb6dfc' 'run: proto install moon'; do
  { cat "$workflow"; echo "      - $step"; } > "$T/setup.yml"
  eq "$(setups "$T/setup.yml")" "the workflow installs Nix or a setup: $step"
done
ok "a workflow with a step that uses cachix/install-nix-action, uses moonrepo/setup-toolchain or runs proto install moon fails the case"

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
awk -v step="$read_trailer" -v action="$action" '$0 == action { print step } { print }' "$workflow" > "$T/trailer.yml"
has "$(gated "$T/trailer.yml")" "the publish job reads the head's Sluice-Tested trailer"
sed "s|^      - uses: boomdrivedev/timber-action@v1\$|      - if: steps.landed.outputs.tested != ''\\n        uses: boomdrivedev/timber-action@v1|" "$workflow" > "$T/step.yml"
has "$(gated "$T/step.yml")" "the publish job holds a condition: if: steps.landed.outputs.tested != ''"
awk '{ print } $0 == "  publish:" { print "    if: github.event.head_commit.message != '"''"'" }' "$workflow" > "$T/job.yml"
has "$(gated "$T/job.yml")" "the publish job holds a condition: if: github.event.head_commit.message != ''"
sed 's/^    branches: \[main\]$/    branches: [main]\n    paths: [plugin\/**]/' "$workflow" > "$T/paths.yml"
has "$(gated "$T/paths.yml")" "the workflow runs on something other than each push to main"
ok "a workflow whose publish job reads the head's Sluice-Tested trailer, holds a condition on a step or on the job, or runs on only some pushes to main fails the case"

# The publish job reaches the registry by its own GITHUB_TOKEN, granted packages: write, which timber's action logs in
# with by default, so its step gives the action the registry and the drive, from the repository's variables, and no
# other input, and no line of the workflow writes a Docker configuration of its own; the drive's store is reached by the
# job's forge identity (Boom: timber-keeps-no-credential, a-ci-job-reaches-its-drives-timber-store-by-its-forge-identity).
# registry <workflow>: a line for each way the publish job's inputs to the action break that, none where they hold
registry() {
  local workflow=$1 inputs want
  inputs=$(awk -v key="  publish:" '$0 == key { on = 1; next } on && /^  [^ ]/ { exit } on' "$workflow" | grep -v '^ *#' |
    awk '/^        with:$/ { on = 1; next } on && !/^          / { on = 0 } on && /^          [^ ]/')
  for want in 'registry: ${{ vars.TIMBER_REGISTRY }}' 'drive: ${{ vars.TIMBER_DRIVE }}'; do
    grep -q -x -F "          $want" <<< "$inputs" || echo "the publish job's step gives no $want"
  done
  grep -v -x -F -e '          registry: ${{ vars.TIMBER_REGISTRY }}' -e '          drive: ${{ vars.TIMBER_DRIVE }}' -e '' <<< "$inputs" |
    sed "s/^ */the publish job's step gives the input /"
  grep -v '^ *#' "$workflow" | grep -E 'DOCKER_CONFIG|config\.json' | sed -E 's/^ *(- )?/the workflow writes a Docker configuration: /'
  return 0
}

has "$publish" "packages: write"
for j in $(jobs); do
  [[ $j == publish ]] || lacks "$(job "$j")" "packages"
done
lacks "$(sed -n '/^jobs:/q;p' "$workflow" | grep -v '^ *#')" "packages"
eq "$(registry "$workflow")" ""
ok "the publish job, alone granted packages: write, gives timber's action the registry from TIMBER_REGISTRY and the drive from TIMBER_DRIVE and no other input, and no line writes a Docker configuration"

sed 's/^          drive: \${{ vars.TIMBER_DRIVE }}$/          drive: ${{ vars.TIMBER_DRIVE }}\n          registry-password: ${{ secrets.GHCR_TOKEN }}/' "$workflow" > "$T/password.yml"
has "$(registry "$T/password.yml")" 'the publish job'"'"'s step gives the input registry-password: ${{ secrets.GHCR_TOKEN }}'
grep -v -F 'drive: ${{ vars.TIMBER_DRIVE }}' "$workflow" > "$T/driveless.yml"
has "$(registry "$T/driveless.yml")" 'the publish job'"'"'s step gives no drive: ${{ vars.TIMBER_DRIVE }}'
{ cat "$workflow"; echo '        env:'; echo '          DOCKER_CONFIG: ${{ runner.temp }}/docker'; } > "$T/docker.yml"
has "$(registry "$T/docker.yml")" 'the workflow writes a Docker configuration: DOCKER_CONFIG: ${{ runner.temp }}/docker'
ok "a publish job that gives the action another input, gives it no drive, or names DOCKER_CONFIG fails the case"

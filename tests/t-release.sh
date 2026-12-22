# How crew is versioned (crew-versioning): no file of crew's tree carries a version, so the tree holds no release file,
# plugin/release.json, and no set-version.sh, crew's manifest names no version, and the host template,
# nix/templates/darwin/flake.nix, names crew's flake with no tag, the host's flake setting the tag of the release it
# runs. A file that is not there is named on no # Reads: line, so its absence is read under the tree's root. timber's
# policy, .config/timber.toml, read as TOML, declares crew as its one component, with no outputs, the prefix v and as
# its paths what a host takes, keeps crew's bump, which cliff.toml no longer holds, and counts a version only on the
# provenance that timber's workflow on main signs; and cliff.toml names no output, so crew takes no release commit.
# crew's workflows are sluice.yml and sluice-pr.yml, sluice's pool, and timber.yml, timber's one workflow, and no other
# file, a folder with a fourth or with one of the three left out failing the case. crew's CI makes no version, tag or
# release of its own: timber.yml's one job, timber, on each push to main and at the cloud's dispatch, uses
# boomdrivedev/timber-action at v1.1.0, by its commit's hash, its one step, the action publishing the pushed commit and
# following each version it named, so the job holds no other step and no run: and no line runs timber, a copy with a run: step, a second uses:
# step, the action at @main or @v1 or a line that runs timber failing the case; no line of any workflow installs Nix or a
# setup, naming install-nix-action, cachix, nix, devenv, setup-toolchain, proto or moon, a copy with a step that uses
# cachix/install-nix-action or moonrepo/setup-toolchain or runs proto install moon failing the case; timber judges
# whether sluice landed the pushed commit, so no step of the job reads a Sluice-Tested trailer and neither the job nor a
# step of it holds a condition, a copy that reads the trailer, holds one or runs on only some pushes failing the case;
# it is granted an ID token and packages: write, its runs one at a time in their group with none cancelled, and its step
# gives the action registry from the variable TIMBER_REGISTRY, drive from TIMBER_DRIVE and the credentials, and no other
# input, the action logging in with the job's own token, so no line writes a Docker configuration, a copy with another
# input, without drive or naming DOCKER_CONFIG failing the case; no line tags, pushes, commits, or runs gh release,
# set-version.sh or release.sh, and the tree holds no release.sh. `timber init actions` writes timber.yml and sluice's
# setup the pool's two, so the case reads no more of those two than their names and their setups. What git-cliff
# renders under cliff.toml is the contract tier's (tests/contract/test_release.py).
# Reads: plugin/.claude-plugin/plugin.json .github/workflows nix/templates/darwin/flake.nix .config/timber.toml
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
eq "$(toml "$policy" 't["signers"]["main"]["workflow"]')" '"https://github.com/boomdrivedev/crew/.github/workflows/timber.yml@refs/heads/main"'
eq "$(toml "$policy" 't["signers"]["main"]["kinds"]')" '["provenance", "promotion"]'
eq "$(toml "$policy" 't["acceptance"]["require"]')" '[{"kind": "provenance", "signers": ["main"]}]'
ok "a version of crew counts on the provenance timber's workflow on main signs, main claiming provenance and promotions alone"

eq "$(toml "$CREW/cliff.toml" '"output" in t.get("changelog", {})')" false
ok "cliff.toml names no output, so crew takes no release commit"

# crew's workflows are sluice's pool, sluice.yml and sluice-pr.yml, and timber's one workflow, timber.yml, and no other
# file (Boom: sluice-runs-in-a-workflow-by-its-own-action, every-merge-and-each-deploy-runs-one-timber-workflow).
workflows="$CREW/.github/workflows"
# folder <dir>: a line for each of the three workflows the folder lacks and for each other file it holds, none where it
# holds the three alone
folder() {
  local dir=$1 f
  for f in sluice.yml sluice-pr.yml timber.yml; do
    [[ -f $dir/$f ]] || echo "the folder holds no $f"
  done
  for f in "$dir"/* "$dir"/.[!.]*; do
    [[ -e $f || -L $f ]] || continue
    case ${f##*/} in
      sluice.yml | sluice-pr.yml | timber.yml) ;;
      *) echo "the folder holds ${f##*/}, which is no workflow of sluice's pool or of timber's" ;;
    esac
  done
  return 0
}

eq "$(folder "$workflows")" ""
ok "crew's workflows are sluice.yml, sluice-pr.yml and timber.yml, and the folder holds no other file"

mkdir "$T/fourth" "$T/poolless"
cp "$workflows"/*.yml "$T/fourth/"
echo 'name: release' > "$T/fourth/release.yml"
eq "$(folder "$T/fourth")" "the folder holds release.yml, which is no workflow of sluice's pool or of timber's"
cp "$workflows/timber.yml" "$workflows/sluice-pr.yml" "$T/poolless/"
eq "$(folder "$T/poolless")" "the folder holds no sluice.yml"
ok "a folder with a fourth workflow, or with sluice.yml left out, fails the case"

# job <name>: the lines of timber.yml's job, from its key to the next job's, or the comment above it
workflow="$workflows/timber.yml"
# action: the timber job's one step, timber's action at v1.1.0 by its commit's hash
uses='uses: boomdrivedev/timber-action@80a7b3ab2dbf9746b7fea6bd0ac36c1e24b8348b'
action="      - $uses"
job() { awk -v key="  $1:" '$0 == key { on = 1; next } on && /^  [^ ]/ { exit } on' "$workflow"; }
# jobs: the workflow's jobs, by their keys under jobs:
jobs() { awk '/^jobs:/ { on = 1; next } on && /^[^ #]/ { exit } on && /^  [a-z][a-z0-9_-]*:$/ { sub(/^  /, ""); sub(/:$/, ""); print }' "$workflow"; }

eq "$(jobs | tr '\n' ' ')" "timber "
for word in "git tag" "git push" "git commit" "gh release" "set-version.sh" "release.sh"; do
  lacks "$(grep -v '^ *#' "$workflow")" "$word"
done
ok "timber.yml holds the job timber and no other, and no line tags, pushes, commits, or runs gh release, set-version.sh or release.sh"

# The timber job's lines, its comments left out.
timber=$(job timber | grep -v '^ *#')
has "$timber" "$uses"
has "$timber" "id-token: write"
has "$timber" "contents: write"
has "$timber" "cancel-in-progress: false"
lacks "$(sed -n '/^jobs:/q;p' "$workflow" | grep -v '^ *#')" "id-token"
ok "the timber job uses timber's action, is granted id-token and contents write, and runs one at a time in its group with none cancelled; the workflow itself is granted no id-token"

# The timber job is one step of timber's own action, which installs timber, writes its settings and runs its publish
# and each follow, so the job holds no step of its own and no line of the workflow runs timber (Boom:
# a-tool-runs-in-a-workflow-only-as-one-step-of-its-own-action, every-merge-and-each-deploy-runs-one-timber-workflow).
# onestep <workflow>: a line for each way the timber job breaks that, none where it holds
onestep() {
  local workflow=$1 steps count
  steps=$(awk -v key="  timber:" '$0 == key { on = 1; next } on && /^  [^ ]/ { exit } on' "$workflow" | grep -v '^ *#')
  count=$(grep -c '^      - ' <<< "$steps")
  (( count == 1 )) || echo "the timber job holds $count steps"
  grep '^      - ' <<< "$steps" | grep -v -x -F "$action" |
    sed "s/^      - /the timber job has a step other than timber's action at v1.1.0: /"
  grep -E '^ +(- )?run:' <<< "$steps" | sed -E 's/^ *(- )?/the timber job runs a command: /'
  grep -v '^ *#' "$workflow" | grep -E '(^|[^[:alnum:]_/-])timber[[:space:]]+[a-z-]' | sed -E 's/^ *(- )?/the workflow runs timber: /'
  return 0
}

eq "$(onestep "$workflow")" ""
ok "the timber job holds one step, which uses boomdrivedev/timber-action at v1.1.0, and no line of the workflow runs timber"

{ cat "$workflow"; echo '      - run: echo published'; } > "$T/run.yml"
has "$(onestep "$T/run.yml")" "the timber job holds 2 steps"
has "$(onestep "$T/run.yml")" "the timber job runs a command: run: echo published"
awk -v action="$action" '$0 == action { print "      - uses: actions/checkout@v5" } { print }' "$workflow" > "$T/checkout.yml"
has "$(onestep "$T/checkout.yml")" "the timber job holds 2 steps"
has "$(onestep "$T/checkout.yml")" "the timber job has a step other than timber's action at v1.1.0: uses: actions/checkout@v5"
for ref in main v1; do
  sed "s|$uses\$|uses: boomdrivedev/timber-action@$ref|" "$workflow" > "$T/$ref.yml"
  eq "$(onestep "$T/$ref.yml")" "the timber job has a step other than timber's action at v1.1.0: uses: boomdrivedev/timber-action@$ref"
done
{ cat "$workflow"; echo '      - run: timber follow "$version"'; } > "$T/follow.yml"
has "$(onestep "$T/follow.yml")" 'the workflow runs timber: run: timber follow "$version"'
ok "a timber job with a run: step added, a second uses: step, the action at @main or @v1 or a line that runs timber fails the case"

# No job installs Nix or enters a shell Nix builds, since none builds a Nix package (Boom:
# nix-is-installed-on-a-github-hosted-runner-only-to-build-nix-packages), and none installs proto, moon or another tool
# by a setup step of its own (Boom: a-tool-runs-in-a-workflow-only-as-one-step-of-its-own-action): crew's component
# declares no outputs, so its publish runs no build tool (Boom: a-publish-runs-no-build-tool), and sluice's action
# installs what the pool's run needs. nix, proto and moon are matched as whole words, so timber-action and TIMBER_ match
# none.
# setups <workflow>: a line for each line of the workflow, its comments left out, that names Nix or a setup
setups() {
  grep -v '^ *#' "$1" |
    grep -i -E 'install-nix-action|cachix|devenv|setup-toolchain|(^|[^[:alnum:]_])(nix|proto|moon)([^[:alnum:]_]|$)' |
    sed -E 's/^ *(- )?/the workflow installs Nix or a setup: /'
  return 0
}

for w in "$workflows"/*.yml; do
  eq "$(setups "$w")" ""
done
ok "no line of sluice.yml, sluice-pr.yml or timber.yml names install-nix-action, cachix, nix, devenv, setup-toolchain, proto or moon"

for step in 'uses: cachix/install-nix-action@v31' 'uses: moonrepo/setup-toolchain@966619d7b96f9e64b8b672ae3e1f70dc3aeb6dfc' 'run: proto install moon'; do
  { cat "$workflow"; echo "      - $step"; } > "$T/setup.yml"
  eq "$(setups "$T/setup.yml")" "the workflow installs Nix or a setup: $step"
done
ok "a workflow with a step that uses cachix/install-nix-action, uses moonrepo/setup-toolchain or runs proto install moon fails the case"

# The timber job runs on every push to main and asks timber whether the head landed: timber's landing seam reads
# sluice's log, a landing beside the queue among its landings, and its publish refuses a head that is no landing (Boom:
# publish-refuses-a-revision-that-has-not-landed). So the workflow runs on each push to main with no filter, and at the
# cloud's dispatch, no step of the job reads the head's Sluice-Tested trailer, which a landing beside does not carry
# (Boom: a-landing-beside-names-its-own-verdict-passed-with-nothing-run), and neither the job nor a step of it holds a
# condition.
# gated <workflow>: a line for each way the workflow keeps its publish from a push to main, none where it publishes each
gated() {
  local workflow=$1 steps on
  steps=$(awk -v key="  timber:" '$0 == key { on = 1; next } on && /^  [^ ]/ { exit } on' "$workflow" | grep -v '^ *#')
  on=$(awk '/^on:/ { on = 1; next } on && /^[^ ]/ { exit } on' "$workflow")
  [[ $(awk '$0 == "  push:" { on = 1; next } on && /^  [^ ]/ { exit } on' <<< "$on") == '    branches: [main]' ]] ||
    echo "the workflow runs on something other than each push to main"
  grep -q -x '  workflow_dispatch:' <<< "$on" || echo "the workflow takes no dispatch of the cloud's"
  grep -q 'Sluice-Tested' <<< "$steps" && echo "the timber job reads the head's Sluice-Tested trailer"
  grep -E '^ +(- )?if:' <<< "$steps" | sed 's/^ *\(- \)\{0,1\}/the timber job holds a condition: /'
  return 0
}

eq "$(gated "$workflow")" ""
ok "the workflow runs on each push to main and at the cloud's dispatch, no step of the timber job reads the head's Sluice-Tested trailer, and neither the job nor a step of it holds a condition"

read_trailer='      - run: git log -1 --format="%(trailers:key=Sluice-Tested,valueonly)" "$GITHUB_SHA"'
awk -v step="$read_trailer" -v action="$action" '$0 == action { print step } { print }' "$workflow" > "$T/trailer.yml"
has "$(gated "$T/trailer.yml")" "the timber job reads the head's Sluice-Tested trailer"
sed "s|^$action\$|      - if: steps.landed.outputs.tested != ''\\n        $uses|" "$workflow" > "$T/step.yml"
has "$(gated "$T/step.yml")" "the timber job holds a condition: if: steps.landed.outputs.tested != ''"
awk '{ print } $0 == "  timber:" { print "    if: github.event.head_commit.message != '"''"'" }' "$workflow" > "$T/job.yml"
has "$(gated "$T/job.yml")" "the timber job holds a condition: if: github.event.head_commit.message != ''"
sed 's/^    branches: \[main\]$/    branches: [main]\n    paths: [plugin\/**]/' "$workflow" > "$T/paths.yml"
has "$(gated "$T/paths.yml")" "the workflow runs on something other than each push to main"
grep -v -x -F '  workflow_dispatch:' "$workflow" > "$T/undispatched.yml"
has "$(gated "$T/undispatched.yml")" "the workflow takes no dispatch of the cloud's"
ok "a workflow whose timber job reads the head's Sluice-Tested trailer, holds a condition on a step or on the job, runs on only some pushes to main or takes no dispatch fails the case"

# The timber job reaches the registry by its own GITHUB_TOKEN, granted packages: write, which timber's action logs in
# with by default, so its step gives the action the registry, the one line `timber init actions` does not write, the
# drive, from the repository's variables, and the credentials, and no other input, and no line of the workflow writes a
# Docker configuration of its own; the drive's store is reached by the job's forge identity (Boom:
# timber-keeps-no-credential, a-ci-job-reaches-its-drives-timber-store-by-its-forge-identity).
# registry <workflow>: a line for each way the timber job's inputs to the action break that, none where they hold
registry() {
  local workflow=$1 inputs want
  inputs=$(awk -v key="  timber:" '$0 == key { on = 1; next } on && /^  [^ ]/ { exit } on' "$workflow" | grep -v '^ *#' |
    awk '/^        with:$/ { on = 1; next } on && !/^          / { on = 0 } on && /^          [^ ]/')
  for want in 'registry: ${{ vars.TIMBER_REGISTRY }}' 'drive: ${{ vars.TIMBER_DRIVE }}' 'credentials: |'; do
    grep -q -x -F "          $want" <<< "$inputs" || echo "the timber job's step gives no $want"
  done
  grep -v -x -F -e '          registry: ${{ vars.TIMBER_REGISTRY }}' -e '          drive: ${{ vars.TIMBER_DRIVE }}' \
    -e '          credentials: |' -e '' <<< "$inputs" |
    sed "s/^ */the timber job's step gives the input /"
  grep -v '^ *#' "$workflow" | grep -E 'DOCKER_CONFIG|config\.json' | sed -E 's/^ *(- )?/the workflow writes a Docker configuration: /'
  return 0
}

has "$timber" "packages: write"
lacks "$(sed -n '/^jobs:/q;p' "$workflow" | grep -v '^ *#')" "packages"
eq "$(registry "$workflow")" ""
ok "the timber job, granted packages: write, gives timber's action the registry from TIMBER_REGISTRY, the drive from TIMBER_DRIVE and the credentials, and no other input, and no line writes a Docker configuration"

sed 's/^          drive: \${{ vars.TIMBER_DRIVE }}$/          drive: ${{ vars.TIMBER_DRIVE }}\n          registry-password: ${{ secrets.GHCR_TOKEN }}/' "$workflow" > "$T/password.yml"
has "$(registry "$T/password.yml")" 'the timber job'"'"'s step gives the input registry-password: ${{ secrets.GHCR_TOKEN }}'
grep -v -F 'drive: ${{ vars.TIMBER_DRIVE }}' "$workflow" > "$T/driveless.yml"
has "$(registry "$T/driveless.yml")" 'the timber job'"'"'s step gives no drive: ${{ vars.TIMBER_DRIVE }}'
{ cat "$workflow"; echo '        env:'; echo '          DOCKER_CONFIG: ${{ runner.temp }}/docker'; } > "$T/docker.yml"
has "$(registry "$T/docker.yml")" 'the workflow writes a Docker configuration: DOCKER_CONFIG: ${{ runner.temp }}/docker'
ok "a timber job that gives the action another input, gives it no drive, or names DOCKER_CONFIG fails the case"

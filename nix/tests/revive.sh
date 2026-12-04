#!/bin/sh
# The revive script's cases (the crew-flake spec, "Revive waits for each
# session's layout, within a bound"), which nix/check.sh test runs after the
# activation's: each runs nix/modules/revive.sh by sh in a scratch folder of
# its own, with a scratch HOME and XDG_CONFIG_HOME, the shell's jq, and
# stubs of herdr and crew first on PATH. The stub herdr answers
# `--session <s> api snapshot` with the case's live/<s>.json, and fails
# where the case wrote none, as a server that does not answer; the stub
# crew writes its arguments to crew.args, a line a run, and exits with the
# status in crew.status. It prints each failure as one line,
# nix: revive: <case>: <what>, and nothing where every case holds.
set -eu

revive=$(cd "$(dirname "$0")/../modules" && pwd)/revive.sh
jq=$(command -v jq) || {
  echo "nix: revive: jq: no jq on the PATH: crew's devenv shell carries it"
  exit 0
}
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
cases=0

# A case's folder: its home, its live layouts and the stubs.
fresh() {
  cases=$((cases + 1))
  dir=$scratch/$cases
  home=$dir/home
  mkdir -p "$home/.config/herdr/sessions" "$dir/live" "$dir/bin"
  echo 0 >"$dir/crew.status"
  cat >"$dir/bin/herdr" <<STUB
#!/bin/sh
[ "\$#" -eq 4 ] && [ "\$1" = --session ] && [ "\$3 \$4" = "api snapshot" ] || exit 1
cat "$dir/live/\$2.json" 2>/dev/null
STUB
  cat >"$dir/bin/crew" <<STUB
#!/bin/sh
echo "\$*" >>"$dir/crew.args"
exit "\$(cat "$dir/crew.status")"
STUB
  chmod +x "$dir/bin/herdr" "$dir/bin/crew"
}

# A saved layout of `$2` workspaces for the session `$1`.
saved() {
  mkdir -p "$home/.config/herdr/sessions/$1"
  printf '{"workspaces":[%s]}' "$(layout "$2")" >"$home/.config/herdr/sessions/$1/session.json"
}
# The session `$1`'s server answering with `$2` workspaces.
answers() {
  printf '{"result":{"snapshot":{"workspaces":[%s]}}}' "$(layout "$2")" >"$dir/live/$1.json"
}
layout() {
  i=0
  while [ "$i" -lt "$1" ]; do
    [ "$i" -eq 0 ] || printf ,
    printf '{"id":"w%s"}' "$i"
    i=$((i + 1))
  done
}

# revive.sh with the shell's jq and `$@` in the case's folder: its status,
# output and error, and crew's runs.
run() {
  status=0
  HOME=$home XDG_CONFIG_HOME=$home/.config PATH=$dir/bin:$PATH \
    CREW_REVIVE_WAIT=${bound:-300} CREW_REVIVE_POLL=1 \
    sh "$revive" "$jq" "$@" >"$dir/out" 2>"$dir/err" || status=$?
  out=$(cat "$dir/out")
  err=$(cat "$dir/err")
  runs=$(cat "$dir/crew.args" 2>/dev/null || true)
}

# A failure of the case `$1`, saying `$2`, where the test after them fails.
expect() {
  named=$1
  what=$2
  shift 2
  if ! "$@"; then
    echo "nix: revive: $named: $what"
  fi
}
# `$1` holds `$2`.
says() {
  case $1 in *"$2"*) ;; *) return 1 ;; esac
}

named="Every session restored"
fresh
saved elm 2
answers elm 2
bound=300 run elm
expect "$named" "revive exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "crew ran \"$runs\", not revive once" [ "$runs" = revive ]
expect "$named" "revive says \"$out\", not that every session restored" \
  says "$out" "crew-revive: every session restored its layout after"
expect "$named" "revive says \"$err\" on its error" [ -z "$err" ]

fresh
saved elm 1
answers elm 1
echo 3 >"$dir/crew.status"
bound=300 run elm
expect "$named" "revive exits $status, not crew's 3" [ "$status" -eq 3 ]
expect "$named" "crew ran \"$runs\" where it exits 3, not revive once" [ "$runs" = revive ]

named="A session never restored"
fresh
saved elm 2
bound=1 run elm
expect "$named" "revive exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "revive says \"$out\", not naming elm as not restored" \
  says "$out" "crew-revive: after 1 s these sessions had not restored their layout: elm;"
expect "$named" "crew ran \"$runs\", not revive once" [ "$runs" = revive ]

fresh
saved elm 2
answers elm 1
saved oak 1
answers oak 1
bound=1 run elm oak
expect "$named" "with elm at 1 of its 2 workspaces, revive says \"$out\", not naming elm alone" \
  says "$out" "had not restored their layout: elm;"
expect "$named" "with elm at 1 of its 2 workspaces, crew ran \"$runs\", not revive once" \
  [ "$runs" = revive ]

named="A crew without revive"
fresh
saved elm 1
answers elm 1
echo 2 >"$dir/crew.status"
bound=300 run elm
expect "$named" "revive exits $status, not 0" [ "$status" -eq 0 ]
expect "$named" "revive says \"$out\", not that this crew has no revive" \
  says "$out" "crew-revive: this crew has no \`crew revive\`; nothing revived"
expect "$named" "crew ran \"$runs\", not revive once" [ "$runs" = revive ]

named="No saved file"
fresh
answers elm 1
bound=300 run elm
expect "$named" "revive exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "revive says \"$out\", not that every session restored" \
  says "$out" "crew-revive: every session restored its layout after"
expect "$named" "crew ran \"$runs\", not revive once" [ "$runs" = revive ]

fresh
answers elm 0
bound=1 run elm
expect "$named" "with no workspace live, revive says \"$out\", not naming elm" \
  says "$out" "had not restored their layout: elm;"

named="revive's usage"
fresh
status=0
sh "$revive" >"$dir/out" 2>"$dir/err" || status=$?
expect "$named" "revive with no jq exits $status, not 2" [ "$status" -eq 2 ]

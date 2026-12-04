#!/bin/sh
# crew's revive, run once at each login or boot by the host module's
# crew-revive job, a launchd user agent on nix-darwin and a systemd user
# service on NixOS, never on a timer: an agent exited on purpose would
# otherwise come back (the crew-flake spec; teams.2).
#
#   sh revive.sh <jq> <session>...
#
# herdr resumes every agent that reported its Claude session; `crew revive`
# starts the rest, each standing role whose pane came back with no agent in
# it, and passes over a pane it cannot find, so it runs once the sessions
# have restored their panes. A session has restored once its server answers
# and its live layout holds at least one workspace and as many as its saved
# session file held when the wait began. The wait is bounded,
# CREW_REVIVE_WAIT seconds (300 unless given), looking every
# CREW_REVIVE_POLL seconds (2 unless given); a session not restored by then
# is named, and crew revives what it finds. herdr's snapshot and session
# file are read as swancloud's lib/crew-revive.nix reads them on the
# fleet's herdr (read.2). herdr and crew are found on the PATH, as crew
# calls them; jq is the store path the module gives. Each line it says
# starts `crew-revive:`.
set -u

if [ $# -lt 1 ]; then
  echo "crew-revive: usage: sh revive.sh <jq> <session>..." >&2
  exit 2
fi
jq=$1
shift

bound=${CREW_REVIVE_WAIT:-300}
poll=${CREW_REVIVE_POLL:-2}
saved=${XDG_CONFIG_HOME:-$HOME/.config}/herdr/sessions

# `$1` as a count: 0 where it is none.
count() {
  case $1 in
  '' | *[!0-9]*) echo 0 ;;
  *) echo "$1" ;;
  esac
}

# The workspaces a session's saved layout holds: 0 where it has no file.
held() {
  count "$("$jq" -r '.workspaces | length' "$saved/$1/session.json" 2>/dev/null)"
}

# The workspaces its live layout holds: 0 while its server does not answer.
live() {
  snapshot=$(herdr --session "$1" api snapshot 2>/dev/null) || {
    echo 0
    return
  }
  count "$(printf '%s' "$snapshot" | "$jq" -r '.result.snapshot.workspaces | length' 2>/dev/null)"
}

# Each session, one to a line, after the workspaces it held as the wait
# began.
waiting=
for session in "$@"; do
  waiting="$waiting$(held "$session") $session
"
done

start=$(date +%s)
while [ -n "$waiting" ]; do
  left=
  while read -r want session; do
    [ -n "$session" ] || continue
    n=$(live "$session")
    if [ "$n" -lt 1 ] || [ "$n" -lt "$want" ]; then
      left="$left$want $session
"
    fi
  done <<EOF
$waiting
EOF
  waiting=$left
  [ -n "$waiting" ] || break
  [ $(($(date +%s) - start)) -lt "$bound" ] || break
  sleep "$poll"
done

if [ -n "$waiting" ]; then
  names=$(printf '%s' "$waiting" | while read -r _ session; do printf '%s, ' "$session"; done)
  echo "crew-revive: after $bound s these sessions had not restored their layout: ${names%, }; reviving what crew finds"
elif [ $# -gt 0 ]; then
  echo "crew-revive: every session restored its layout after $(($(date +%s) - start)) s"
fi

if ! command -v crew >/dev/null 2>&1; then
  echo "crew-revive: no crew on the PATH; nothing revived"
  exit 127
fi
# crew answers a command it does not have with its usage and status 2.
status=0
crew revive || status=$?
if [ "$status" -eq 2 ]; then
  echo "crew-revive: this crew has no \`crew revive\`; nothing revived"
  exit 0
fi
exit "$status"

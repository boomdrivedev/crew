#!/bin/sh
# boomdrive-crew's activation steps for the runner and crew's companions,
# run as the user who runs them (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake): Boomdrive v0.49.2's
# `link`, `keep`, `pendingyou` and `claude` steps of its
# nix/modules/activate.sh, carried with their usage lines and nothing else,
# since Boomdrive v0.55.12's set runs neither the runner nor the companions.
# crew's own nix/modules/activate.sh, which links crew's teams file, is
# apart. Signing the runner's copy stays Boomdrive's step, which the
# nix-darwin module calls.
#
#   host-activate.sh link <file>
#   host-activate.sh keep <user> <program> <argument>...
#   host-activate.sh pendingyou <source> <folder>
#   host-activate.sh claude <flume> <jq> <name> <marketplace> <server> <plugin>... [-- <plugin>...] [--old <plugin>...]
#
# link links ~/.config/boomdrive/config.toml to the module's file, so
# `boomdrive enroll` and `boomdrive run --once` run by hand read what the
# runner reads. A link there is replaced. A file or folder there that is
# no link is moved once, to config.toml.before-nix, and both paths are
# named. Where config.toml.before-nix is there already, it changes neither,
# names both and fails: the runner reads its own --config either way. It
# says a line only where it moved or linked something.
#
# keep is NixOS's step, since NixOS restarts no changed user unit: run by
# <user>, it starts boomdrive.service where it is not running, restarts it
# where the running runner's command line, by ps, is not <program>
# <argument>..., the unit's own, and does nothing where they are one. Run
# by any other user, it does nothing. It waits for no job, since it runs
# inside the user's nixos-activation.service, and says a line only where
# it started or restarted the unit.
#
# pendingyou writes Pending You's folder, <folder>, from the store folder
# <source> the module gives (Boomdrive's record 0044, point 7): each file
# of <source>, by its path under it, whole, as a regular file with the
# source's mode writable by its owner, 0755 where the source runs and 0644
# where it does not, by a temporary file beside it renamed over its path,
# and only where no regular file there has the same bytes and mode. A link
# standing there is replaced. The wake mod's mod/hooks/wake.js,
# mod/hooks/register.js and mod/hooks/hooks.json go first, in that order,
# as Pending You's `init` writes them, so a session that reloads the mod
# finds the modules its hooks name; then the other files by their paths.
# It makes <folder> with mode 0700 where it is missing, and each folder
# under it with 0755. It reads, writes and removes nothing else under
# <folder>: the sign-ins, the computer's key, the cards and the state are
# the command line's. It says one line naming each file it wrote, and
# nothing where none differed; a file it cannot write is said in one line
# naming it and stops the files after it. It exits 0.
#
# claude installs crew's marketplace of Claude Code plugins, <marketplace>,
# named <name>, into every Claude Code home of Flume's accounts and Claude
# Code's default home, by Claude Code's own commands alone (Boom:
# the-set-installs-its-plugins-into-claude-code-only-by-claude-codes-own-commands).
# It finds `claude` on its PATH, and where it finds none it says so in one
# line and runs nothing. It reads the homes from `<flume> --json status`,
# with <jq>: the `home` of each account of
# `.status.host.pools[].accounts[]` whose `program` is `claude` and which
# gives one, each once, in the order status gives them, after the default
# home, with CLAUDE_CONFIG_DIR unset; where Flume's status cannot be read,
# it says so in one line and takes the default home alone. In each home,
# with CLAUDE_CONFIG_DIR set to it or unset, and standard input from
# /dev/null, it runs `claude plugin marketplace add <marketplace> --json`,
# which adds <name> or points it at this build, and `claude plugin list
# --json`. Then, each with `--json`, it runs `uninstall` of
# `<plugin>@boomdrive` for each plugin after `--old` the list holds from
# Boomdrive's marketplace, so no home loads one of them twice; and, each
# naming `<plugin>@<name>`, `install` for each plugin before `--` the list
# lacks, `update --scope user` for each the list holds at another version
# than the marketplace's, `uninstall` for each after `--` the list holds,
# and `uninstall` for each plugin the list holds from <name> that
# <marketplace>'s own list, its .claude-plugin/marketplace.json, does not
# name, so a home drops a plugin crew's marketplace no longer lists; where
# that list cannot be read, it uninstalls none of them (read.1). Where
# <server> is a file, not `-`, and the home's own
# .claude.json, `$CLAUDE_CONFIG_DIR/.claude.json` or else
# `$HOME/.claude.json`, names no `mcpServers.pendingyou`, it then runs
# `claude mcp add-json --scope user pendingyou` with the file's JSON. It
# names no other marketplace, plugin or server, and removes no marketplace
# or server. Each command Claude Code refuses or fails is said in one line,
# naming the home, the command and Claude Code's words, the `message` of
# its answer, and stops no other. It says nothing where every command held,
# and exits 0.
set -eu

usage() {
  echo "usage: host-activate.sh link <file>" >&2
  echo "       host-activate.sh keep <user> <program> <argument>..." >&2
  echo "       host-activate.sh pendingyou <source> <folder>" >&2
  echo "       host-activate.sh claude <flume> <jq> <name> <marketplace> <server> <plugin>... [-- <plugin>...] [--old <plugin>...]" >&2
  exit 2
}

# `$1`'s lines as one.
oneline() {
  words=$(printf '%s\n' "$1" | tr '\n' ' ')
  printf '%s' "${words% }"
}

link() {
  linked "$1" "$HOME/.config/boomdrive"
}

# `$1` linked at `$2`/config.toml, as link says.
linked() {
  file=$1
  folder=$2
  target=$folder/config.toml
  aside=$target.before-nix

  if [ -L "$target" ] && [ "$(readlink "$target")" = "$file" ]; then
    return
  fi
  if [ -e "$target" ] && [ ! -L "$target" ]; then
    if [ -e "$aside" ] || [ -L "$aside" ]; then
      echo "crew: $target is no link and $aside is there already: left both, linked nothing; move one aside to link $file" >&2
      exit 1
    fi
    mv "$target" "$aside"
    echo "crew: moved $target to $aside"
  fi
  mkdir -p "$folder"
  ln -sfn "$file" "$target"
  echo "crew: linked $target to $file"
}

keep() {
  user=$1
  shift
  unit=boomdrive.service

  if [ "$(id -un)" != "$user" ]; then
    return
  fi
  pid=$(systemctl --user show --property=MainPID --value "$unit")
  if [ -z "$pid" ] || [ "$pid" = 0 ]; then
    systemctl --user --no-block start "$unit"
    echo "crew: started $unit"
    return
  fi
  running=$(ps -ww -o args= -p "$pid")
  if [ "$running" != "$*" ]; then
    systemctl --user --no-block restart "$unit"
    echo "crew: restarted $unit, which ran $running"
  fi
}

# One file of Pending You's folder: <from> written to <to> with <mode>,
# its folders under <folder> made 0755 where they are missing.
place() {
  from=$1
  to=$2
  mode=$3
  rest=${to#"$folder"/}
  under=$folder
  while case $rest in */*) true ;; *) false ;; esac do
    under=$under/${rest%%/*}
    rest=${rest#*/}
    if [ ! -d "$under" ]; then
      mkdir -m 0755 "$under" || return 1
    fi
  done
  if [ -d "$to" ] && [ ! -L "$to" ]; then
    echo "a folder is there"
    return 1
  fi
  temporary=$(mktemp "$to.XXXXXX") || return 1
  if ! cat "$from" >"$temporary" || ! chmod "$mode" "$temporary"; then
    rm -f "$temporary"
    return 1
  fi
  if [ -L "$to" ]; then
    rm -f "$to" || {
      rm -f "$temporary"
      return 1
    }
  fi
  mv -f "$temporary" "$to" || {
    rm -f "$temporary"
    return 1
  }
}

pendingyou() {
  source=$1
  folder=$2
  if [ ! -d "$folder" ]; then
    if ! words=$(mkdir -p "$(dirname "$folder")" 2>&1 && mkdir -m 0700 "$folder" 2>&1); then
      words=$(printf '%s\n' "$words" | tr '\n' ' ')
      echo "crew: did not write Pending You's folder $folder: ${words% }" >&2
      return
    fi
  fi
  all=$(cd "$source" && find . -type f | sed 's|^\./||' | sort)
  paths=$(
    for first in mod/hooks/wake.js mod/hooks/register.js mod/hooks/hooks.json; do
      printf '%s\n' "$all" | grep -Fx -- "$first" || true
    done
    printf '%s\n' "$all" |
      grep -Fxv -e mod/hooks/wake.js -e mod/hooks/register.js -e mod/hooks/hooks.json || true
  )
  while IFS= read -r path; do
    [ -n "$path" ] || continue
    from=$source/$path
    to=$folder/$path
    if [ -x "$from" ]; then
      mode=0755
    else
      mode=0644
    fi
    if [ -f "$to" ] && [ ! -L "$to" ] && cmp -s "$from" "$to" &&
      [ -n "$(find "$to" -prune -perm "$mode")" ]; then
      continue
    fi
    if ! words=$(place "$from" "$to" "$mode" 2>&1); then
      words=$(printf '%s\n' "$words" | tr '\n' ' ')
      echo "crew: did not write $to: ${words% }" >&2
      return
    fi
    echo "crew: wrote $to"
  done <<PATHS
$paths
PATHS
}

# Claude Code's command `claude $@` in the home $home, its default where
# $home is empty: its answer in `answer`. Where Claude Code refuses or
# fails it, one line names $where, the command and the answer's `message`,
# or else Claude Code's words, and it returns 1.
ask() {
  if answer=$(
    if [ -n "$home" ]; then
      CLAUDE_CONFIG_DIR=$home
      export CLAUDE_CONFIG_DIR
    else
      unset CLAUDE_CONFIG_DIR
    fi
    "$claude" "$@" </dev/null 2>"$errors"
  ); then
    return 0
  fi
  message=$(printf '%s\n' "$answer" | "$jq" -r '.message // empty' 2>/dev/null) || message=
  if [ -z "$message" ]; then
    message=$(oneline "$(cat "$errors" 2>/dev/null)")
  fi
  if [ -z "$message" ]; then
    message=$(oneline "$answer")
  fi
  message=$(oneline "$message")
  echo "crew: Claude Code refused \`claude $*\` in $where: $message" >&2
  return 1
}

# The second word of the line of `$2` whose first word is `$1`.
versionOf() {
  printf '%s\n' "$2" | awk -v name="$1" '$1 == name { print $2; exit }'
}

# Whether the list `$2`, a plugin's name and version a line, holds `$1`.
holding() {
  printf '%s\n' "$2" | awk -v name="$1" '$1 == name { found = 1 } END { exit !found }'
}

# The plugins of the list's answer from the marketplace `$1`, a plugin's
# name and version a line.
heldFrom() {
  printf '%s\n' "$answer" | "$jq" -r --arg at "@$1" '
    .[]? | select((.id // "") | endswith($at))
    | "\(.id | rtrimstr($at)) \(.version // "")"
  ' 2>/dev/null
}

# crew's plugins in the home `$1`, Claude Code's default where empty.
inHome() {
  home=$1
  if [ -n "$home" ]; then
    where=$home
  else
    where="Claude Code's default home"
  fi
  ask plugin marketplace add "$marketplace" --json || true
  held=
  earlier=
  if ask plugin list --json; then
    held=$(heldFrom "$name") || held=
    earlier=$(heldFrom boomdrive) || earlier=
  fi
  for plugin in $old; do
    if holding "$plugin" "$earlier"; then
      ask plugin uninstall "$plugin@boomdrive" --json || true
    fi
  done
  for plugin in $installing; do
    if ! holding "$plugin" "$held"; then
      ask plugin install "$plugin@$name" --json || true
    elif [ "$(versionOf "$plugin" "$held")" != "$(versionOf "$plugin" "$offered")" ]; then
      ask plugin update "$plugin@$name" --scope user --json || true
    fi
  done
  for plugin in $removing; do
    if holding "$plugin" "$held"; then
      ask plugin uninstall "$plugin@$name" --json || true
    fi
  done
  if [ -n "$offered" ]; then
    while read -r plugin _; do
      if [ -n "$plugin" ] && ! holding "$plugin" "$offered"; then
        ask plugin uninstall "$plugin@$name" --json || true
      fi
    done <<HELD
$held
HELD
  fi
  if [ "$server" != - ] &&
    ! "$jq" -e '.mcpServers.pendingyou' "${home:-$HOME}/.claude.json" >/dev/null 2>&1; then
    ask mcp add-json --scope user pendingyou "$(cat "$server")" || true
  fi
}

sessions() {
  flume=$1
  jq=$2
  name=$3
  marketplace=$4
  server=$5
  shift 5
  installing=
  removing=
  old=
  side=installing
  for plugin in "$@"; do
    if [ "$plugin" = -- ]; then
      side=removing
    elif [ "$plugin" = --old ]; then
      side=old
    elif [ "$side" = installing ]; then
      installing="$installing $plugin"
    elif [ "$side" = removing ]; then
      removing="$removing $plugin"
    else
      old="$old $plugin"
    fi
  done

  if ! claude=$(command -v claude); then
    echo "crew: found no claude on PATH, so no Claude Code home has crew's plugins" >&2
    return
  fi
  errors=$(mktemp "${TMPDIR:-/tmp}/crew.XXXXXXXX") || errors=/dev/null
  if [ "$errors" != /dev/null ]; then
    trap 'rm -f "$errors"' EXIT
  fi
  offered=$("$jq" -r '.plugins[]? | "\(.name) \(.version // "")"' \
    "$marketplace/.claude-plugin/marketplace.json" 2>/dev/null) || offered=

  if status=$("$flume" --json status </dev/null 2>"$errors") &&
    homes=$(printf '%s\n' "$status" | "$jq" -r '
      .status.host.pools[]?.accounts[]?
      | select(.program == "claude") | .home
      | select(type == "string" and . != "")
    ' 2>/dev/null); then
    homes=$(printf '%s\n' "$homes" | awk 'NF && !seen[$0]++')
  else
    words=$(oneline "$(cat "$errors" 2>/dev/null)")
    if [ -z "$words" ]; then
      words=$(oneline "$status")
    fi
    echo "crew: could not read Flume's status, so crew's Claude Code plugins go into Claude Code's default home alone: $words" >&2
    homes=
  fi

  inHome ""
  while IFS= read -r each; do
    [ -n "$each" ] || continue
    inHome "$each"
  done <<HOMES
$homes
HOMES
}

case ${1:-} in
link)
  [ $# -eq 2 ] || usage
  link "$2"
  ;;
keep)
  [ $# -ge 3 ] || usage
  shift
  keep "$@"
  ;;
pendingyou)
  [ $# -eq 3 ] || usage
  pendingyou "$2" "$3"
  ;;
claude)
  [ $# -ge 7 ] || usage
  shift
  sessions "$@"
  ;;
*) usage ;;
esac

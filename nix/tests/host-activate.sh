#!/bin/sh
# The cases of boomdrive-crew's activation steps for the runner and crew's
# companions, nix/modules/host-activate.sh, which nix/check.sh test runs
# beside the evaluated ones (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake): Boomdrive
# v0.49.2's cases of its activate.sh's `link`, `keep`, `pendingyou` and
# `claude` steps and of its plugin-dirs.sh, now
# nix/modules/companions/plugin-dirs.sh, carried, and the cases of the
# move off Boomdrive's marketplace and of a plugin crew's marketplace no
# longer lists. Each runs the step by sh in a scratch
# folder of its own, with a scratch HOME, the module's file in a store of
# its own, and stubs of systemctl and ps first on PATH that record their
# calls, and of id. The stubs answer from the case's folder: id the user
# running it, alice unless `user` says another; systemctl's show the
# unit's MainPID, 0 unless `MainPID` says another; and ps the command line
# in `args`. The claude step's cases add stubs of flume and claude,
# described at freshClaude. Each case runs with a TMPDIR of its own. It
# prints each failure as one line, nix: <case>: <what>, and nothing where
# every case holds.
set -eu

activate=$(cd "$(dirname "$0")/../modules" && pwd)/host-activate.sh
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
cases=0

# A case's folder: its home, the module's file, the stubs and their calls.
fresh() {
  cases=$((cases + 1))
  dir=$scratch/$cases
  home=$dir/home
  file=$dir/store/boomdrive-config.toml
  target=$home/.config/boomdrive/config.toml
  aside=$target.before-nix
  calls=$dir/calls
  program=$dir/store/boomdrive/bin/boomdrive
  mkdir -p "$home" "$dir/store" "$dir/bin"
  echo 'repositories = []' >"$file"
  echo alice >"$dir/user"
  echo 0 >"$dir/MainPID"
  : >"$dir/args"
  cat >"$dir/bin/systemctl" <<STUB
#!/bin/sh
echo "systemctl \$*" >>"$calls"
case " \$* " in *" show "*) cat "$dir/MainPID" ;; esac
STUB
  cat >"$dir/bin/ps" <<STUB
#!/bin/sh
echo "ps \$*" >>"$calls"
cat "$dir/args"
STUB
  cat >"$dir/bin/id" <<STUB
#!/bin/sh
cat "$dir/user"
STUB
  chmod +x "$dir/bin/systemctl" "$dir/bin/ps" "$dir/bin/id"
}

# host-activate.sh with `$@` in the case's folder: its status, output and
# error.
run() {
  status=0
  mkdir -p "$dir/tmp"
  HOME=$home TMPDIR=$dir/tmp PATH=$dir/bin:$PATH sh "$activate" "$@" >"$dir/out" 2>"$dir/err" || status=$?
  out=$(cat "$dir/out")
  err=$(cat "$dir/err")
}

# A failure of the case `$1`, saying `$2`, where the test after them fails.
expect() {
  named=$1
  what=$2
  shift 2
  if ! "$@"; then
    echo "nix: $named: $what"
  fi
}

linked() {
  [ -L "$target" ] && [ "$(readlink "$target")" = "$file" ]
}
holds() {
  [ "$(cat "$1" 2>/dev/null)" = "$2" ]
}
missing() {
  [ ! -e "$1" ] && [ ! -L "$1" ]
}
# `$1` names `$2`, then `$3`.
names() {
  case $1 in *"$2"*"$3"*) ;; *) return 1 ;; esac
}

# The stubs' calls, on one line.
called() {
  if [ -e "$calls" ]; then
    paste -s -d ';' "$calls"
  fi
}

# What every link holds to: it calls neither systemctl nor ps.
quiet() {
  expect "$1" "the step called $(called)" missing "$calls"
}

# systemctl was asked to `$1` the unit, without waiting for the job.
asked() {
  grep -qx "systemctl --user --no-block $1 boomdrive.service" "$calls" 2>/dev/null
}
unasked() {
  ! asked "$1"
}

named="An empty home"
fresh
run link "$file"
expect "$named" "link exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "$target is no link to $file" linked
expect "$named" "link says \"$out\", not that it linked $target" \
  [ "$out" = "crew: linked $target to $file" ]
expect "$named" "link moved something aside" missing "$aside"
quiet "$named"

named="A person's own file"
fresh
mkdir -p "$(dirname "$target")"
echo 'repositories = ["example/own"]' >"$target"
run link "$file"
expect "$named" "link exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "$target is no link to $file" linked
expect "$named" "$aside does not hold the person's file" \
  holds "$aside" 'repositories = ["example/own"]'
expect "$named" "link says \"$out\", not both paths" \
  [ "$out" = "crew: moved $target to $aside
crew: linked $target to $file" ]
quiet "$named"

fresh
mkdir -p "$target"
echo 'kept' >"$target/inside"
run link "$file"
expect "$named" "link of a folder exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "$target is no link to $file, where a folder was" linked
expect "$named" "$aside does not hold the person's folder" holds "$aside/inside" kept
quiet "$named"

named="Already linked"
fresh
mkdir -p "$(dirname "$target")"
ln -s "$file" "$target"
run link "$file"
expect "$named" "link exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "$target is no link to $file" linked
expect "$named" "link says \"$out$err\"" [ -z "$out$err" ]
expect "$named" "link moved something aside" missing "$aside"
quiet "$named"

named="A link to another file"
fresh
mkdir -p "$(dirname "$target")"
ln -s "$dir/store/another.toml" "$target"
run link "$file"
expect "$named" "link exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "$target is no link to $file" linked
expect "$named" "link says \"$out\", not that it linked $target" \
  [ "$out" = "crew: linked $target to $file" ]
expect "$named" "link moved the other link aside" missing "$aside"
quiet "$named"

named="A file moved aside before"
fresh
mkdir -p "$(dirname "$target")"
echo 'repositories = ["example/own"]' >"$target"
echo 'repositories = ["example/older"]' >"$aside"
run link "$file"
expect "$named" "link exits $status, not 1" [ "$status" -eq 1 ]
expect "$named" "link changed $target" holds "$target" 'repositories = ["example/own"]'
expect "$named" "link changed $aside" holds "$aside" 'repositories = ["example/older"]'
expect "$named" "link's refusal \"$err\" names not both paths" \
  names "$err" "$target" "$aside"
expect "$named" "link says \"$out\"" [ -z "$out" ]
quiet "$named"

named="Not running"
fresh
run keep alice "$program" run --config "$file"
expect "$named" "keep exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "keep did not start the unit: $(called)" asked start
expect "$named" "keep restarted the unit" unasked restart
expect "$named" "keep says \"$out\", not that it started the unit" \
  [ "$out" = "crew: started boomdrive.service" ]

named="Nothing changed"
fresh
echo 4242 >"$dir/MainPID"
echo "$program run --config $file" >"$dir/args"
run keep alice "$program" run --config "$file"
expect "$named" "keep exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "keep read no command line of the unit's process 4242: $(called)" \
  grep -q '^ps .*-p 4242$' "$calls"
expect "$named" "keep started the unit" unasked start
expect "$named" "keep restarted the unit" unasked restart
expect "$named" "keep says \"$out$err\"" [ -z "$out$err" ]

named="A new file"
fresh
echo 4242 >"$dir/MainPID"
echo "$program run --config $dir/store/another.toml" >"$dir/args"
run keep alice "$program" run --config "$file"
expect "$named" "keep exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "keep did not restart the unit: $(called)" asked restart
expect "$named" "keep started the unit" unasked start
expect "$named" "keep says \"$out\", not that it restarted the unit and what it ran" \
  [ "$out" = "crew: restarted boomdrive.service, which ran $program run --config $dir/store/another.toml" ]

named="A new package"
fresh
echo 4242 >"$dir/MainPID"
echo "$dir/store/older/bin/boomdrive run --config $file" >"$dir/args"
run keep alice "$program" run --config "$file"
expect "$named" "keep exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "keep did not restart the unit: $(called)" asked restart
expect "$named" "keep started the unit" unasked start

named="Another user's activation"
fresh
echo bob >"$dir/user"
run keep alice "$program" run --config "$file"
expect "$named" "keep exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "keep called $(called)" missing "$calls"
expect "$named" "keep says \"$out$err\"" [ -z "$out$err" ]
expect "$named" "keep made something in the home" missing "$home/.config"

named="keep's usage"
fresh
run keep alice
expect "$named" "keep with no program exits $status, not 2" [ "$status" -eq 2 ]
expect "$named" "keep with no program called $(called)" missing "$calls"

# A case's Pending You folder's source, laid out as the module's store
# folder is, its files read-only as the store keeps them, and the folder
# the step writes in the case's home.
freshFolder() {
  fresh
  source=$dir/store/pendingyou-folder
  folder=$home/.config/pendingyou
  mkdir -p "$source/bin" "$source/signin" "$source/mod/hooks" "$source/mod/.claude-plugin"
  printf '#!/bin/sh\nexec pendingyou "$@"\n' >"$source/bin/pendingyou-hook"
  printf '#!/bin/sh\nexec pendingyou mcp-headers "$@"\n' >"$source/bin/pendingyou-mcp-headers"
  echo '{"version":1}' >"$source/claude-code.json"
  echo '{"mcpServers":{}}' >"$source/signin/.claude.json"
  chmod 0555 "$source/bin/pendingyou-hook" "$source/bin/pendingyou-mcp-headers"
  echo '{"name":"pendingyou-wake"}' >"$source/mod/.claude-plugin/plugin.json"
  echo 'The wake mod.' >"$source/mod/README.md"
  echo '{"modules":["./register.js"]}' >"$source/mod/hooks/hooks.json"
  echo 'import "./wake.js";' >"$source/mod/hooks/register.js"
  echo 'export const wake = 1;' >"$source/mod/hooks/wake.js"
  chmod 0444 "$source/claude-code.json" "$source/signin/.claude.json" \
    "$source/mod/.claude-plugin/plugin.json" "$source/mod/README.md" \
    "$source/mod/hooks/hooks.json" "$source/mod/hooks/register.js" "$source/mod/hooks/wake.js"
}
modFiles="mod/hooks/wake.js mod/hooks/register.js mod/hooks/hooks.json mod/.claude-plugin/plugin.json mod/README.md"
# Every file of the source, in the order the step writes them: the wake
# mod's modules, then its hooks, then the rest by their paths.
allFiles="mod/hooks/wake.js mod/hooks/register.js mod/hooks/hooks.json bin/pendingyou-hook bin/pendingyou-mcp-headers claude-code.json mod/.claude-plugin/plugin.json mod/README.md signin/.claude.json"

# `$1` has the mode `$2`, as find reads it.
moded() {
  [ -n "$(find "$1" -prune -perm "$2")" ]
}
# `$1` under the folder is a regular file holding its source's bytes.
written() {
  [ -f "$folder/$1" ] && [ ! -L "$folder/$1" ] && cmp -s "$source/$1" "$folder/$1"
}
# The line the step says for each file written, in order.
wroteAll() {
  for path in $allFiles; do
    echo "crew: wrote $folder/$path"
  done
}

named="A fresh home"
freshFolder
run pendingyou "$source" "$folder"
expect "$named" "pendingyou exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "$folder is not made with mode 0700" moded "$folder" 0700
for path in $allFiles; do
  expect "$named" "$folder/$path is not a regular file holding its source" written "$path"
done
for path in $modFiles; do
  expect "$named" "the wake mod's $path is not 0644" moded "$folder/$path" 0644
done
expect "$named" "the launchers are not 0755" moded "$folder/bin/pendingyou-hook" 0755
expect "$named" "the helper is not 0755" moded "$folder/bin/pendingyou-mcp-headers" 0755
expect "$named" "the manifest is not 0644" moded "$folder/claude-code.json" 0644
expect "$named" "the sign-in's Claude folder is not 0644" moded "$folder/signin/.claude.json" 0644
expect "$named" "$folder/bin is not 0755" moded "$folder/bin" 0755
expect "$named" "pendingyou says \"$out\", not one line naming each file" [ "$out" = "$(wroteAll)" ]
expect "$named" "pendingyou left a temporary file: $(find "$folder" -name '*.??????')" \
  [ -z "$(find "$folder" -name '*.??????')" ]
quiet "$named"

named="The wake mod's order"
freshFolder
run pendingyou "$source" "$folder"
first=$(printf '%s\n' "$out" | sed -n '1,3p')
expect "$named" "pendingyou wrote \"$first\" first, not the wake mod's wake.js, register.js and hooks.json in that order" \
  [ "$first" = "crew: wrote $folder/mod/hooks/wake.js
crew: wrote $folder/mod/hooks/register.js
crew: wrote $folder/mod/hooks/hooks.json" ]

named="Nothing differs"
freshFolder
run pendingyou "$source" "$folder"
before=$(ls -li "$folder/bin" "$folder/signin" "$folder/mod/hooks" "$folder")
run pendingyou "$source" "$folder"
expect "$named" "pendingyou exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "pendingyou says \"$out$err\" again" [ -z "$out$err" ]
expect "$named" "pendingyou wrote a file again" [ "$(ls -li "$folder/bin" "$folder/signin" "$folder/mod/hooks" "$folder")" = "$before" ]

named="A file that differs"
freshFolder
run pendingyou "$source" "$folder"
echo '{"version":0}' >"$folder/claude-code.json"
chmod 0600 "$folder/bin/pendingyou-mcp-headers"
run pendingyou "$source" "$folder"
expect "$named" "pendingyou exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "the manifest is not written again" written claude-code.json
expect "$named" "the helper's mode is not set again" moded "$folder/bin/pendingyou-mcp-headers" 0755
expect "$named" "pendingyou says \"$out\", not the two files it wrote" \
  [ "$out" = "crew: wrote $folder/bin/pendingyou-mcp-headers
crew: wrote $folder/claude-code.json" ]

named="A file it cannot write"
freshFolder
mkdir -p "$folder/bin"
chmod 0500 "$folder/bin"
run pendingyou "$source" "$folder"
chmod 0755 "$folder/bin"
expect "$named" "pendingyou exits $status, not 0" [ "$status" -eq 0 ]
expect "$named" "pendingyou said \"$err\", not one line naming $folder/bin/pendingyou-hook" \
  [ "$(printf '%s\n' "$err" | wc -l | tr -d ' ')" = 1 ]
expect "$named" "pendingyou said \"$err\", not one line naming $folder/bin/pendingyou-hook" \
  names "$err" "did not write" "$folder/bin/pendingyou-hook"
expect "$named" "pendingyou wrote \"$out\", not the wake mod's modules and hooks before the file it could not write and none after it" \
  [ "$out" = "crew: wrote $folder/mod/hooks/wake.js
crew: wrote $folder/mod/hooks/register.js
crew: wrote $folder/mod/hooks/hooks.json" ]

named="pendingyou's usage"
freshFolder
run pendingyou "$source"
expect "$named" "pendingyou with no folder exits $status, not 2" [ "$status" -eq 2 ]
expect "$named" "pendingyou with no folder made $folder" missing "$folder"

# A case of the install into Claude Code's homes: crew's marketplace in
# the case's store, named boomdrive-crew, listing pendingyou and crew,
# Pending You's server's file, `serverFile`, which the step is
# given only where a case sets `server` to it, `-` by default, and stubs
# of flume, run by its path, and of claude, first on PATH. flume records
# its calls with the others, and for `--json status` prints `status.json`,
# an empty pool by default. claude records each call, after the
# CLAUDE_CONFIG_DIR it sees or `unset`, in `claude-calls`; for `plugin list
# --json` it prints the home's `plugins.json`,
# `$CLAUDE_CONFIG_DIR/plugins.json` or else `$HOME/.claude/plugins.json`,
# or `[]` where there is none. jq is the shell's own.
if ! jq=$(command -v jq); then
  echo "nix: Claude Code's homes: found no jq on PATH for the step's cases"
  jq=jq
fi
freshClaude() {
  fresh
  flume=$dir/store/flume/bin/flume
  market=$dir/store/boomdrive-crew-claude-plugins
  serverFile=$dir/store/pendingyou-server.json
  server=-
  claudes=$dir/claude-calls
  mkdir -p "$(dirname "$flume")" "$market/.claude-plugin"
  cat >"$market/.claude-plugin/marketplace.json" <<'JSON'
{"name":"boomdrive-crew","plugins":[
{"name":"pendingyou","version":"0.41.0","source":"./plugins/pendingyou"},
{"name":"crew","version":"0.70.0","source":"./plugins/crew"}]}
JSON
  serverJSON='{"type":"http","url":"https://www.pendingyou.com/mcp","headersHelper":"/scratch/pendingyou-mcp-headers"}'
  echo "$serverJSON" >"$serverFile"
  statusOf ""
  cat >"$flume" <<STUB
#!/bin/sh
echo "flume \$*" >>"$calls"
if [ "\$*" = "--json status" ] && [ -e "$dir/status.json" ]; then
  cat "$dir/status.json"
  exit 0
fi
echo '{"refused":{"refusal":{"reason":"no host configuration"}}}'
exit 1
STUB
  cat >"$dir/bin/claude" <<STUB
#!/bin/sh
seen=\${CLAUDE_CONFIG_DIR-unset}
echo "\$seen claude \$*" >>"$claudes"
if [ "\$*" = "plugin list --json" ]; then
  cat "\${CLAUDE_CONFIG_DIR:-\$HOME/.claude}/plugins.json" 2>/dev/null || echo '[]'
  exit 0
fi
echo '{"outcome":"ok"}'
STUB
  chmod +x "$flume" "$dir/bin/claude"
  # The two calls every home gets first.
  firstTwo="claude plugin marketplace add $market --json;claude plugin list --json"
}

# Flume's status, its one pool holding the accounts `$1`.
statusOf() {
  printf '{"status":{"host":{"pools":[{"name":"work","accounts":[%s]}]}}}\n' "$1" >"$dir/status.json"
}
# An account named `$1` of the program `$2`, whose home is the JSON `$3`.
accountOf() {
  printf '{"name":"%s","program":"%s","running":0,"bound":null,"spent_until":null,"home":%s}' "$1" "$2" "$3"
}
# The home `$1` (the default home's .claude where empty) lists the
# plugins `$2`, each `<id> <version>`, as `claude plugin list --json`.
listing() {
  into=${1:-$home/.claude}
  mkdir -p "$into"
  printf '%s\n' "$2" | "$jq" -R -s '
    split("\n") | map(select(length > 0) | split(" ") | {id: .[0], version: .[1], scope: "user", enabled: true})
  ' >"$into/plugins.json"
}
# The step with the plugins `$@` to install, then `--` and those to
# remove, then `--old` and those to move off Boomdrive's marketplace.
runClaude() {
  run claude "$flume" "$jq" boomdrive-crew "$market" "$server" "$@"
}
# The calls in the home `$1`, `unset` for the default, on one line.
callsIn() {
  if [ -e "$claudes" ]; then
    awk -v home="$1" '$1 == home { $1 = ""; sub(/^ /, ""); print }' "$claudes" | paste -s -d ';' -
  fi
}

named="A home with no server"
freshClaude
statusOf "$(accountOf work-1 claude "\"$dir/a\"")"
mkdir -p "$dir/a"
echo '{"mcpServers":{"other":{"type":"http","url":"https://example.com/mcp"}}}' >"$dir/a/.claude.json"
server=$serverFile
runClaude crew
expect "$named" "claude exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "the default home got $(callsIn unset), not the server's add after the plugins" \
  [ "$(callsIn unset)" = "$firstTwo;claude plugin install crew@boomdrive-crew --json;claude mcp add-json --scope user pendingyou $serverJSON" ]
expect "$named" "$dir/a got $(callsIn "$dir/a"), not the server's add after the plugins" \
  [ "$(callsIn "$dir/a")" = "$firstTwo;claude plugin install crew@boomdrive-crew --json;claude mcp add-json --scope user pendingyou $serverJSON" ]

named="A home that names one"
freshClaude
statusOf "$(accountOf work-1 claude "\"$dir/a\"")"
mkdir -p "$dir/a"
echo '{"mcpServers":{"pendingyou":{"type":"http","url":"https://example.com/own"}}}' >"$dir/a/.claude.json"
echo '{"mcpServers":{"pendingyou":{"type":"http","url":"https://example.com/own"}}}' >"$home/.claude.json"
server=$serverFile
runClaude crew
expect "$named" "claude exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "claude ran $(grep ' mcp ' "$claudes")" [ -z "$(grep ' mcp ' "$claudes")" ]

named="No server given"
freshClaude
echo '{"mcpServers":{"pendingyou":{"type":"http","url":"https://example.com/own"}}}' >"$home/.claude.json"
runClaude crew
expect "$named" "claude exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "claude ran $(grep ' mcp ' "$claudes")" [ -z "$(grep ' mcp ' "$claudes")" ]
expect "$named" "the server changed" \
  holds "$home/.claude.json" '{"mcpServers":{"pendingyou":{"type":"http","url":"https://example.com/own"}}}'

named="A home of an earlier set"
freshClaude
statusOf "$(accountOf work-1 claude "\"$dir/a\"")"
listing "" "crew@boomdrive 0.69.8
pendingyou@boomdrive 0.41.0
flume@boomdrive 0.45.2"
listing "$dir/a" "crew@boomdrive 0.69.8"
runClaude crew pendingyou -- --old crew pendingyou
expect "$named" "claude exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "the default home got $(callsIn unset), not crew's and pendingyou's uninstalls from Boomdrive's marketplace, then their installs from crew's" \
  [ "$(callsIn unset)" = "$firstTwo;claude plugin uninstall crew@boomdrive --json;claude plugin uninstall pendingyou@boomdrive --json;claude plugin install crew@boomdrive-crew --json;claude plugin install pendingyou@boomdrive-crew --json" ]
expect "$named" "$dir/a got $(callsIn "$dir/a"), not crew's uninstall from Boomdrive's marketplace, then the installs from crew's" \
  [ "$(callsIn "$dir/a")" = "$firstTwo;claude plugin uninstall crew@boomdrive --json;claude plugin install crew@boomdrive-crew --json;claude plugin install pendingyou@boomdrive-crew --json" ]
expect "$named" "claude named Boomdrive's own plugin: $(callsIn unset)" \
  [ -z "$(grep 'flume@boomdrive' "$claudes")" ]
expect "$named" "claude says \"$out$err\"" [ -z "$out$err" ]

named="A home with none"
freshClaude
listing "" "crew@boomdrive-crew 0.70.0
pendingyou@boomdrive-crew 0.41.0"
runClaude crew pendingyou -- --old crew pendingyou
expect "$named" "claude exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "the default home got $(callsIn unset), not the marketplace and the list alone" \
  [ "$(callsIn unset)" = "$firstTwo" ]
expect "$named" "claude uninstalled from Boomdrive's marketplace: $(callsIn unset)" \
  [ -z "$(grep '@boomdrive ' "$claudes")" ]

named="A plugin the marketplace no longer lists"
freshClaude
listing "" "crew@boomdrive-crew 0.70.0
pendingyou@boomdrive-crew 0.41.0
plannotator@boomdrive-crew 0.28.61"
runClaude crew pendingyou -- --old crew pendingyou
expect "$named" "claude exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "the default home got $(callsIn unset), not plannotator's uninstall from crew's marketplace alone after the marketplace and the list" \
  [ "$(callsIn unset)" = "$firstTwo;claude plugin uninstall plannotator@boomdrive-crew --json" ]
expect "$named" "claude says \"$out$err\"" [ -z "$out$err" ]

named="A plugin of another marketplace"
freshClaude
listing "" "crew@boomdrive-crew 0.70.0
pendingyou@boomdrive-crew 0.41.0
plannotator@plannotator 0.28.61"
runClaude crew pendingyou -- --old crew pendingyou
expect "$named" "claude exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "the default home got $(callsIn unset), not the marketplace and the list alone" \
  [ "$(callsIn unset)" = "$firstTwo" ]
expect "$named" "claude named Plannotator's own plugin: $(callsIn unset)" \
  [ -z "$(grep 'plannotator' "$claudes")" ]

named="A marketplace whose list cannot be read"
freshClaude
echo 'not json' >"$market/.claude-plugin/marketplace.json"
listing "" "crew@boomdrive-crew 0.70.0
pendingyou@boomdrive-crew 0.41.0
plannotator@boomdrive-crew 0.28.61"
runClaude crew pendingyou -- --old crew pendingyou
expect "$named" "claude exits $status: $err" [ "$status" -eq 0 ]
expect "$named" "claude uninstalled from crew's marketplace with no list of its to read: $(callsIn unset)" \
  [ -z "$(grep 'uninstall' "$claudes")" ]

named="claude's usage"
freshClaude
run claude "$flume" "$jq" boomdrive-crew "$market" "$server"
expect "$named" "claude with no plugin exits $status, not 2" [ "$status" -eq 2 ]
expect "$named" "claude with no plugin ran claude" missing "$claudes"

# The login environment's lines, nix/modules/companions/plugin-dirs.sh:
# run by sh in the case's home, `$2` times, with CLAUDE_CODE_PLUGIN_DIRS
# exported as `$1`, or unset where `$1` is `unset`; what a process started
# after them sees of the variable, `unset` where it sees none.
pluginDirs=$(cd "$(dirname "$0")/../modules/companions" && pwd)/plugin-dirs.sh
dirsAfter() {
  HOME=$home given=$1 times=$2 lines=$pluginDirs sh -c '
    if [ "$given" = unset ]; then
      unset CLAUDE_CODE_PLUGIN_DIRS
    else
      CLAUDE_CODE_PLUGIN_DIRS=$given
      export CLAUDE_CODE_PLUGIN_DIRS
    fi
    n=0
    while [ "$n" -lt "$times" ]; do
      . "$lines"
      n=$((n + 1))
    done
    sh -c "printf %s \"\${CLAUDE_CODE_PLUGIN_DIRS-unset}\""
  '
}
# A case's home, with Pending You's folder's wake mod in it.
freshMod() {
  fresh
  mod=$home/.config/pendingyou/mod
  mkdir -p "$mod/.claude-plugin"
}

named="A fresh environment"
freshMod
seen=$(dirsAfter unset 1)
expect "$named" "the lines give CLAUDE_CODE_PLUGIN_DIRS $seen, not $mod, exported" [ "$seen" = "$mod" ]

named="A person's own value"
freshMod
seen=$(dirsAfter /p 1)
expect "$named" "the lines give CLAUDE_CODE_PLUGIN_DIRS $seen, not $mod:/p" [ "$seen" = "$mod:/p" ]

named="Run twice"
freshMod
seen=$(dirsAfter /p 2)
expect "$named" "the lines run twice give CLAUDE_CODE_PLUGIN_DIRS $seen, not $mod:/p" \
  [ "$seen" = "$mod:/p" ]
seen=$(dirsAfter "/p:$mod" 1)
expect "$named" "the lines give CLAUDE_CODE_PLUGIN_DIRS $seen where it names the mod already, not /p:$mod" \
  [ "$seen" = "/p:$mod" ]

named="No folder"
fresh
seen=$(dirsAfter unset 1)
expect "$named" "the lines with no folder give CLAUDE_CODE_PLUGIN_DIRS $seen, not none" [ "$seen" = unset ]
seen=$(dirsAfter /p 1)
expect "$named" "the lines with no folder give CLAUDE_CODE_PLUGIN_DIRS $seen, not /p" [ "$seen" = /p ]

# crew as a source of its host's Flume (record 0057, teams.25), through the crew command on the stubs (tests.11,
# record 0022): the host's follower, crew _follow --once, writes crew's roles file from the teams file at its read, with
# madswan's and swancloud's ten standing entries on mac-studio and none of wldn's, the box's, makes the kinds folder
# beside it holding crew's bolt kind byte for byte and nothing else, runs no flume command and leaves the teams file as it was; a second read with nothing moved writes nothing;
# a teams file rewritten has the file renamed over, the old file left whole for a link that holds it; a teams file crew
# refuses leaves the file as it was and is named; and a host whose main level moved away keeps no entry, making a file
# with no entry where it had none and the kinds folder with crew's bolt kind; and a main-level start leaves the bolt kind's package in its host's kinds folder, running no flume
# command but its read of the host's Flume configuration, `flume status --json`, for its roles' instructions
# (host-configuration; record 0071); and crew _source, the step crew's module runs at each activation, on the box with
# no main level and no source, makes the roles file with no entry and the kinds folder with crew's bolt kind, naming
# both, running no flume and leaving the teams file as it was, and says nothing when run again with nothing moved. What
# each entry says, the package's bytes and what crew _source says when it cannot read or write are logic cases
# (tests/py/test_source.py).
# Reads: plugin/flume/kinds/ plugin/hooks/ plugin/lib/board.py
. "${TESTS:?run crew tests through tests/run, which puts stub herdr, ssh and claude first}/lib.sh" || exit 2
world
box=chuck-herdr-alpha
# flume, logged: crew runs none for its roles file or its package, each failing; a main-level start reads the host's
# configuration, `flume status --json`, which the stub answers
mkdir -p "$T/shim"
cat > "$T/shim/flume" <<'EOF'
#!/usr/bin/env bash
printf '%s flume %s\n' "${CREW_TEST_HOST:-?}" "$*" >> "$CREW_TEST_LOG"
[ "$*" = "status --json" ] && exec "$TESTS/stubs/flume" "$@"
exit 1
EOF
chmod +x "$T/shim/flume"
export PATH="$T/shim:$PATH"
roles_file() { echo "$(home_of "$1")/.local/state/crew/flume/roles.toml"; }
kinds_dir() { echo "$(home_of "$1")/.local/share/flume/kinds/crew"; }
teams_file() { echo "$(home_of "$1")/.config/crew/teams.json"; }
# entries <host>: each entry of the host's roles file as Flume reads it, address|agent|session|answers|answerer
entries() {
  python3 -c 'import sys, tomllib
for a, e in tomllib.load(open(sys.argv[1], "rb")).get("roles", {}).items():
    print("|".join([a, e["agent"], e["session"], e.get("answers", ""), str(e.get("answerer", ""))]))' "$(roles_file "$1")"
}
inode() { python3 -c 'import os, sys; s = os.stat(sys.argv[1]); print(s.st_ino, s.st_mtime_ns)' "$1"; }

# The follower's first read on mac-studio, the machine of madswan and swancloud: their ten entries, none of wldn's
cp "$(teams_file mac-studio)" "$T/teams.before"
: > "$CREW_TEST_LOG"
expect_ok crew _follow --once
got=$(entries mac-studio)
eq "$(wc -l <<<"$got" | tr -d ' ')" 10
for r in design planner reviewer ops operator; do
  has "$got" "madswan/$r|madswan-$r|madswan-1|"
  has "$got" "swancloud/$r|swancloud-$r|swancloud-1|"
done
has "$got" "madswan/ops|madswan-ops|madswan-1|a live system, a deploy or a landing|"
has "$got" "swancloud/operator|swancloud-operator|swancloud-1||True"
lacks "$got" "wldn/"
# package <host>: the host's kinds folder holds crew's bolt kind as crew ships it, and nothing else
package() {
  cmp -s "$CREW/plugin/flume/kinds/bolt@1/kind.toml" "$(kinds_dir "$1")/bolt@1/kind.toml" || fail "crew's bolt kind is not in $1's kinds folder as crew ships it"
  eq "$(cd "$(kinds_dir "$1")" && find . -mindepth 1 | sort | tr '\n' ' ')" "./bolt@1 ./bolt@1/kind.toml "
}
package mac-studio
cmp -s "$T/teams.before" "$(teams_file mac-studio)" || fail "the follower changed the teams file"
lacks "$(calls)" " flume "
ok "the follower's first read writes madswan's and swancloud's entries, the kinds folder holding crew's bolt kind, and runs no flume"

# Nothing moved: the second read writes nothing
was=$(inode "$(roles_file mac-studio)"); kind=$(inode "$(kinds_dir mac-studio)/bolt@1/kind.toml")
expect_ok crew _follow --once
eq "$(inode "$(roles_file mac-studio)")" "$was"
eq "$(inode "$(kinds_dir mac-studio)/bolt@1/kind.toml")" "$kind"
ok "a read with the teams file unchanged leaves the roles file and the bolt kind alone"

# The teams file rewritten: the file renamed over, a link to the old one holding it whole
ln "$(roles_file mac-studio)" "$T/held.toml"
cp "$(roles_file mac-studio)" "$T/roles.before"
rewrite "$(teams_file mac-studio)" 's/"session": "madswan-1",/"session": "madswan-1", "roles": {"planner": {"session": "madswan-2"}},/'
expect_ok crew _follow --once
got=$(entries mac-studio)
has "$got" "madswan/planner|madswan-planner|madswan-2|the plan|"
has "$got" "madswan/reviewer|madswan-reviewer|madswan-2||"
has "$got" "madswan/ops|madswan-ops|madswan-1|"
cmp -s "$T/held.toml" "$T/roles.before" || fail "the roles file was edited in place"
ok "a rewritten teams file has the roles file renamed over the old one"

# A teams file crew refuses: the roles file as it was, the teams file named
cp "$(roles_file mac-studio)" "$T/roles.before"
was=$(inode "$(roles_file mac-studio)")
rewrite "$(teams_file mac-studio)" 's/"version": 6/"version": 5/'
expect_fail "$(teams_file mac-studio) is version 5" crew _follow --once
eq "$(inode "$(roles_file mac-studio)")" "$was"
cmp -s "$T/roles.before" "$(roles_file mac-studio)" || fail "a refused teams file changed the roles file"
ok "a teams file crew refuses leaves the roles file as it was, naming the teams file"

# The box: wldn's main level moved to mac-studio's wldn-5 makes a file with no entry where there was none, and the kinds
# folder with crew's bolt kind; back on the box, its five entries; moved again, a file with no entry
moved='s/"machine": "chuck-herdr-alpha", "session": "wldn-3"/"machine": "mac-studio", "session": "wldn-5"/'
rewrite "$(teams_file $box)" "$moved"
HOST=$box expect_ok crew _follow --once
[ -e "$(roles_file $box)" ] || fail "a host with no main level was given no roles file"
eq "$(entries $box)" ""
package $box
fixtures
HOST=$box expect_ok crew _follow --once
got=$(entries $box)
eq "$(wc -l <<<"$got" | tr -d ' ')" 5
has "$got" "wldn/planner|wldn-planner|wldn-3|the plan|"
rewrite "$(teams_file $box)" "$moved"
HOST=$box expect_ok crew _follow --once
[ -e "$(roles_file $box)" ] || fail "the roles file of a host whose main level moved away was removed"
eq "$(entries $box)" ""
lacks "$(calls)" " flume "
ok "a host whose main level moved away keeps a roles file with no entry, made where it had none, and the kinds folder with crew's bolt kind"

# A main-level start: crew main up wldn on the box, whose kinds folder is gone, leaves the bolt kind's package there
fixtures
blueprints WilldanGroup/willdan-blueprints >/dev/null
clone WilldanGroup/willdan-blueprints "$(space $box willdan)/willdan-blueprints/main"
crew state init wldn >/dev/null
rm -rf "$(kinds_dir $box)"
HOST=$box expect_ok crew main up wldn
package $box
eq "$(calls | grep ' flume ' | cut -d' ' -f2- | sort -u)" "flume status --json"
ok "a main-level start leaves crew's bolt kind in its host's kinds folder, running no flume but its status read"

# crew _source on the box, wldn's main level moved away and no source there: the roles file with no entry and the kinds
# folder with crew's bolt kind, both named, no flume run, the teams file as it was
rewrite "$(teams_file $box)" "$moved"
rm -rf "$(roles_file $box)" "$(kinds_dir $box)"
cp "$(teams_file $box)" "$T/teams.before"
: > "$CREW_TEST_LOG"
HOST=$box expect_ok crew _source
eq "$out" "crew: kept $(kinds_dir $box)/bolt@1/kind.toml"$'\n'"crew: kept $(roles_file $box)"
eq "$(entries $box)" ""
package $box
cmp -s "$T/teams.before" "$(teams_file $box)" || fail "crew _source changed the teams file"
lacks "$(calls)" " flume "
ok "crew _source on a host with no main level makes the roles file with no entry and the kinds folder, naming both and running no flume"

# Nothing moved: crew _source again says nothing
HOST=$box expect_ok crew _source
eq "$out" ""
ok "crew _source with nothing moved writes nothing and says nothing"

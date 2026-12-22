# A drive's main level and its console through the crew command on the stubs (tests.11, record 0022), in the
# journeys' world (tests/journeys.sh): crew main up starts the main level, its operator among it, and nothing else,
# no dispatcher on any host, each greeted once, its roles declared in crew's Flume roles file on its host (teams.25), one waiting on a question holding back no other; main status lists
# them, each standing; a tell records its length and never its text; crew send reaches the drive named by its label's operator,
# marked with whom it was for, and records its length, and a team's name from before teams left is refused; a send from
# the box to a Mac's drive its teams file names is typed there through ssh and herdr, runs no crew there, and its entry
# is the box's own, pushed from the box as its own commit, its text nowhere in the branch (record 0068); a command
# forwarded to the box and a send reach the crew the box installed, `crew` by its name on its login path, with crew's
# repository in no drive's repos, and a box whose login path finds no crew fails naming it, nothing run there and its
# checkout of crew not tried; a word from the board, piped to crew tell --board as the board's
# listener pipes it, reaches the agent its item's kind goes to marked as the user's from the board and naming the item,
# and records its length, and one for an agent its kind does not go to types nothing; the console opens its shell tab
# alone while the host's job follows, a tab named beside it and the rail tab of itself while no follower runs, keeps
# what is open, and starts no agent; a tell reaches an agent whose pane herdr names no session for, refused while the
# session crew recorded in its pane has a question open; crew revive brings back what a restart left empty, resumed or,
# with no conversation to pick up, fresh, leaving down what was taken down; crew revive and crew main up open again a
# pane herdr brought back dead; a role its drive names a session for comes up there (record 0035); and a role its
# drive runs as its kind is started by none of them, its role record written and a standing agent of it left from
# before ended, and main status says it is on-demand, whether a run of it stands and what waits.
# What each agent is greeted with, where it runs and whether a pane is dead are logic cases (tests/py/test_teams.py).
# Reads: plugin/hooks/ plugin/lib/board.py plugin/roles/ tests/journeys.sh
. "${TESTS:?run crew tests through tests/run, which puts stub herdr, ssh and claude first}/lib.sh" || exit 2
. "$TESTS/journeys.sh"

# The main level, with the planner stopped on a question as it starts: the others are greeted meanwhile.
: > "$CREW_TEST_LOG"; : > "$CREW_TEST_CLAUDE_LOG"
others_greeted() {
  grep -q "agent prompt wrnl-design '" "$CREW_TEST_LOG" && grep -q "agent prompt wrnl-ops '" "$CREW_TEST_LOG" &&
    grep -q "^$box wrnl-3 agent get wrnl-planner\$" "$CREW_TEST_LOG"
}
answer() { until_ok others_greeted || true; as $box herdr --session wrnl-3 stub status wrnl-planner idle; }
answer &
CREW_TEST_BLOCKED=wrnl-planner expect_ok crew main up wrnl
wait
for a in wrnl-design wrnl-planner wrnl-ops wrnl-operator; do has "$out" "$a started"; has "$out" "$a greeted"; done
lacks "$out" "dispatch"
has "$out" "wrnl-planner is waiting on a question in its pane; answer it there and it will be greeted"
eq "$(herdr_state $box wrnl-3 '[.workspaces[].label] | join(",")')" "wrnl"
eq "$(herdr_state $box wrnl-3 '[.tabs[] | select(.workspace == "w1") | .label] | join(",")')" "design,planner,ops,operator"
eq "$(herdr_state mac-studio wrnl-5 '[.agents[].name] | map(select(startswith("wrnl-"))) | join(",")' 2>/dev/null)" ""
eq "$(jq -r 'select(.agent == "wrnl-design") | "\(.host) \(.argv[1]) \(.argv[3])"' "$CREW_TEST_CLAUDE_LOG")" "$box claude-opus-5-5[1m] xhigh"
grep -q " ssh mac-studio " "$CREW_TEST_LOG" && fail "crew main up reached another host"
at() { grep -n "$1" "$CREW_TEST_LOG" | head -1 | cut -d: -f1; }
answered=$(at "stub status wrnl-planner idle")
(( $(at "agent prompt wrnl-design '") < answered && answered < $(at "agent prompt wrnl-planner '") )) ||
  fail "the planner's question held back the design agent, or the planner was greeted before it was answered"
eq "$(field $box main.up On agent/wrnl-design)" "agent/wrnl-design agent/wrnl-planner agent/wrnl-ops agent/wrnl-operator"
eq "$(as $box python3 -c 'import os, tomllib
print(" ".join(tomllib.load(open(os.path.expanduser("~/.local/state/crew/flume/roles.toml"), "rb"))["roles"]))')" \
  "wrnl/design wrnl/planner wrnl/reviewer wrnl/ops wrnl/operator"
expect_ok crew main up wrnl
has "$out" "wrnl-design is already up"; lacks "$out" "greeted"
eq "$(count $box main.up)" "1"
ok "crew main up starts the main level, its operator among it, on its host and no dispatcher on any host, its roles in crew's Flume roles file there, greeting each once, one waiting on a question once it is answered and holding back no other; a second starts and records nothing"

expect_ok crew main status wrnl
for a in wrnl-design wrnl-planner wrnl-ops wrnl-operator; do has "$(grep "^$a " <<<"$out")" "standing; idle"; done
lacks "$out" "as its kind"
lacks "$out" "dispatch"
crew tell wrnl-planner "Secret words ZQXR" >/dev/null
eq "$(field mac-studio tell Chars)" "17"
[[ $(as mac-studio bash -c 'cat "$HOME"/.local/state/crew/wrnl/runs/*/*.rec') != *ZQXR* ]] || fail "a tell's text is in the run record"
# crew send: another drive's agent and the user reach the drive's operator, the door, wherever it runs.
CREW_AGENT=swancloud-planner expect_ok crew send wrnl "Words QVXJ for the drive"
grep -q "^$box wrnl-3 agent prompt wrnl-operator '\[crew tell from swancloud-planner\] (sent to wrnl) Words QVXJ for the drive'" "$CREW_TEST_LOG" ||
  fail "crew send did not reach wrnl-operator marked with its sender and whom it was for"
eq "$(field mac-studio send On agent/wrnl-operator) $(field mac-studio send Chars agent/wrnl-operator) $(field mac-studio send Why agent/wrnl-operator)" "agent/wrnl-operator 24 send wrnl"
[[ $(as mac-studio bash -c 'cat "$HOME"/.local/state/crew/wrnl/runs/*/*.rec') != *QVXJ* ]] || fail "a send's text is in the run record"
expect_ok crew send wrnl "For the drive"
grep -q "^$box wrnl-3 agent prompt wrnl-operator '\[crew tell from [^]]*@mac-studio\] (sent to wrnl) For the drive'" "$CREW_TEST_LOG" ||
  fail "crew send from the user's shell did not reach wrnl-operator"
eq "$(count mac-studio send) $(field mac-studio tell Chars)" "2 17"
expect_fail "crew send sends to a drive by its label, not 'swb-2': drives madswan swancloud wrnl" crew send swb-2 "x"
expect_fail "crew send sends to a drive by its label, not 'nosuch'" crew send nosuch "x"
eq "$(count mac-studio send)" "2"
# A send from the box to a Mac's drive its teams file names, with no console for it (record 0068): the box's crew types
# it into the operator on mac-studio through ssh and herdr, runs no crew command there, and keeps and pushes the entry
# itself, as its own commit on the drive's branch, its text nowhere in the branch's record.
blueprints afterthought/blueprints >/dev/null; crew state init swancloud >/dev/null
sw=$(as mac-studio herdr --session swancloud-1 workspace create --cwd /tmp --label operator --no-focus | jq -r .result.root_pane.pane_id)
as mac-studio herdr --session swancloud-1 stub agent "$sw" swancloud-operator >/dev/null
as mac-studio herdr --session swancloud-1 stub status swancloud-operator idle >/dev/null
: > "$CREW_TEST_LOG"
HOST=$box CREW_AGENT=wrnl-planner expect_ok crew send swancloud "Words BXMQ for the drive"
grep -q "^mac-studio swancloud-1 agent prompt swancloud-operator '\[crew tell from wrnl-planner\] (sent to swancloud) Words BXMQ for the drive'\$" "$CREW_TEST_LOG" ||
  fail "crew send from the box did not reach swancloud-operator on mac-studio"
grep -q "^$box ssh mac-studio herdr --session swancloud-1 agent prompt swancloud-operator " "$CREW_TEST_LOG" ||
  fail "the box's send was not typed through ssh and herdr on mac-studio"
ran=$(sed -n "s/^$box ssh mac-studio \([^ ]*\).*/\1/p" "$CREW_TEST_LOG" | sort -u | tr '\n' ' ')
[[ " $ran" != *" crew "* && " $ran" != *"/crew "* ]] || fail "the box's send ran crew on mac-studio: $ran"
grep -q "^mac-studio ssh " "$CREW_TEST_LOG" && fail "the box's send reached back from mac-studio over ssh"
sends_of() {  # sends_of <host> <runs folder>: each send entry of that host's files of swancloud's record, as On By Chars
  as "$1" python3 -c 'import glob, os, sys; sys.path.insert(0, sys.argv[1]); import record
print("\n".join(" ".join(e.get("On", []) + [e.get("By", ""), e.get("Chars", "")]) for p in sorted(glob.glob(os.path.expanduser(sys.argv[2])))
                for e in record.parse(open(p).read()) if e["Act"] == "send"))' "$CREW/plugin/lib" "~/.local/state/crew/swancloud/runs/$2/*.rec"
}
eq "$(sends_of $box chuck-herdr-alpha)" "agent/swancloud-operator wrnl-planner 24"
eq "$(sends_of mac-studio '*')" ""
sr=$(remote afterthought/crew-state)
eq "$(git --git-dir "$sr" log -1 --format=%s swancloud/main)" "runs(chuck-herdr-alpha): send agent/swancloud-operator (wrnl-planner)"
git --git-dir "$sr" grep -q BXMQ swancloud/main -- runs && fail "a send's text is in the branch's record"
ok "a send from the box to a Mac's drive its teams file names is typed there by ssh and herdr with no crew run there, its entry the box's own, pushed from the box"
# crew on the box is the crew the box installed, `crew` by its name on its login path: a command forwarded there and a
# send reach it with crew's repository in no drive's repos of mac-studio's teams file, and a box whose login path finds
# no crew fails naming it, nothing run there and its checkout of crew not tried. The test's own PATH holds the host's
# real crew, so that case runs without it, as the box's login path then finds none.
teams=$(home_of mac-studio)/.config/crew/teams.json
cp "$teams" "$teams.kept"
jq '.drives |= map(.repos -= ["agentplot/crew"])' "$teams" > "$teams.new" && mv "$teams.new" "$teams"
eq "$(jq '[.drives[].repos[] | select(. == "agentplot/crew")] | length' "$teams")" "0"
: > "$CREW_TEST_LOG"
expect_ok crew main status wrnl
for a in wrnl-design wrnl-planner wrnl-ops wrnl-operator; do has "$(grep "^$a " <<<"$out")" "standing; idle"; done
forwarded=$(grep "^mac-studio ssh $box .* crew main status wrnl" "$CREW_TEST_LOG") || fail "crew main status was not forwarded to the box's crew"
lacks "$forwarded" "plugin/bin/crew"
CREW_AGENT=swancloud-planner expect_ok crew send wrnl "Words NOCK for the drive"
grep -q "^$box wrnl-3 agent prompt wrnl-operator '\[crew tell from swancloud-planner\] (sent to wrnl) Words NOCK for the drive'" "$CREW_TEST_LOG" ||
  fail "crew send did not reach wrnl-operator with crew in no drive's repos"
mv "$teams.kept" "$teams"
mv "$T/hosts/$box/bin/crew" "$T/hosts/$box/crew.aside"
nocrew=$(path_without crew)
: > "$CREW_TEST_LOG"
PATH=$nocrew expect_fail "chuck-herdr-alpha has no crew on its login path, so crew can't run there" crew main status wrnl
[[ -L $(space $box wrenley)/crew/main ]] || fail "the box's checkout of crew is gone"
grep -q "^mac-studio ssh $box " "$CREW_TEST_LOG" || fail "mac-studio did not ssh to the box"
grep "^$box " "$CREW_TEST_LOG" && fail "something ran on the box, which has no crew on its login path"
mv "$T/hosts/$box/crew.aside" "$T/hosts/$box/bin/crew"
ok "a command forwarded to the box and a send reach the crew the box installed with crew in no drive's repos, and a box whose login path finds no crew fails naming it, nothing run there and its checkout not tried"
# A word from a proposal's dock, as the board's listener pipes it: the planner is told it as the user's from the board,
# naming the item (record 0038 §3); one for another agent than the kind's types nothing.
board_word() { printf '%s' "$1" | crew tell --board; }
expect_ok board_word '{"label":"wrnl","key":"proposal:4","to":"wrnl-planner","text":"Words BRDW from the board"}'
eq "$out" "sent to wrnl-planner"
grep -q "^$box wrnl-3 agent prompt wrnl-planner '\[crew tell from [^]@ ]*@board\] (on proposal 4) Words BRDW from the board'\$" "$CREW_TEST_LOG" ||
  fail "crew tell --board did not reach wrnl-planner marked from the board and naming the item"
eq "$(field mac-studio tell Chars agent/wrnl-planner)" "41"
[[ $(as mac-studio bash -c 'cat "$HOME"/.local/state/crew/wrnl/runs/*/*.rec') != *BRDW* ]] || fail "a word from the board's text is in the run record"
expect_fail "a word on a proposal goes to wrnl-planner, not wrnl-ops" \
  board_word '{"label":"wrnl","key":"proposal:4","to":"wrnl-ops","text":"Words BRDX for ops"}'
grep -q BRDX "$CREW_TEST_LOG" && fail "a word for an agent its kind does not go to was typed"
# herdr drops the planner's name in its pane, its session there the one crew started (briefs.17): a tell from another
# host finds it in the pane crew keeps for it, and its host's crew gives the name back.
p=$(as $box herdr --session wrnl-3 agent get wrnl-planner | jq -r .result.agent.pane_id)
as $box herdr --session wrnl-3 stub agent "$p"
echo "CREW_AGENT=wrnl-planner" > "$(home_of $box)/.local/state/crew/sessions/sid-${p/:/-}"
expect_ok crew tell wrnl-planner "Words after the drop"
grep -q "^$box wrnl-3 agent prompt wrnl-planner '\[crew tell from [^]]*\] Words after the drop'" "$CREW_TEST_LOG" || fail "the tell did not reach the planner"
eq "$(as $box herdr --session wrnl-3 agent get "$p" | jq -r .result.agent.name)" "wrnl-planner"
ok "a tell reaches an agent whose name herdr dropped in its pane, its session the one crew started, and gives the name back"
# The operator agent mac-studio ran before record 0035, in an operator workspace beside a tab of the user's own: the
# console's up ends it and closes the panes crew recorded, leaving the user's tab.
as mac-studio herdr --session wrnl workspace create --cwd /tmp --label operator --no-focus >/dev/null
op=$(as mac-studio herdr --session wrnl pane list | jq -r '.result.panes[-1].pane_id')
as mac-studio herdr --session wrnl stub agent "$op" wrnl-operator-mac-studio >/dev/null
mine=$(as mac-studio herdr --session wrnl tab create --workspace "$(as mac-studio herdr --session wrnl workspace list | jq -r '.result.workspaces[-1].workspace_id')" --cwd /tmp --label mine --no-focus | jq -r .result.root_pane.pane_id)
as mac-studio bash -c "mkdir -p ~/.local/state/crew/wrnl-operator && printf 'operator $op\n' > ~/.local/state/crew/wrnl-operator/panes"
# mac-studio's follower runs as the host's job, swancloud's: a process holding its follower lock as the job until killed.
lock=$(home_of mac-studio)/.cache/crew/board/follower.lock
mkdir -p "$(dirname "$lock")"
python3 -c 'import fcntl, os, sys, time
f = open(sys.argv[1], "a+")
fcntl.flock(f, fcntl.LOCK_EX)
f.truncate(0)
f.write(f"job {os.getpid()} 2026-10-28T10:00:00Z\n")
f.flush()
open(sys.argv[2], "w").close()
while True:
    time.sleep(60)' "$lock" "$T/job-follows" &
job=$!
trap 'kill "$job" 2>/dev/null' EXIT
until_ok test -e "$T/job-follows" || fail "the job did not take mac-studio's follower lock"
tabs() { echo "$(herdr_state mac-studio wrnl '[.workspaces[].label] | join(",")') $(herdr_state mac-studio wrnl '[.tabs[].label] | join(",")')"; }
: > "$CREW_TEST_LOG"
expect_ok crew console up wrnl
has "$out" "wrnl-operator-mac-studio is ended and its operator tabs closed: the operator is wrnl-operator, at wrnl's main level"
eq "$(herdr_state mac-studio wrnl '[.agents[].name] | map(select(. == "wrnl-operator-mac-studio")) | length') $(herdr_state mac-studio wrnl "[.panes | keys[] | select(. == \"$mine\")] | length")" "0 1"
as mac-studio herdr --session wrnl pane close "$mine" >/dev/null
eq "$(tabs)" "console shell"
grep -q "^mac-studio wrnl pane run [^ ]* 'export PATH=.*/plugin/bin:\$PATH'" "$CREW_TEST_LOG" || fail "the shell tab was not given crew on its path"
grep -q "_rail wrnl" "$CREW_TEST_LOG" && fail "the console ran a rail tab while the host's job follows"
grep -q "crew-role\|agent prompt [^ ]* '\[crew\]" "$CREW_TEST_LOG" && fail "the console started or greeted an agent"
: > "$CREW_TEST_LOG"
expect_ok crew console up wrnl rail
eq "$(tabs)" "console shell,rail"
grep -q "^mac-studio wrnl pane run .*/crew _rail wrnl'" "$CREW_TEST_LOG" || fail "the rail tab does not run wrnl's rail"
expect_fail "crew console up opens the tabs flow, rail and board; there is no tab page" crew console up wrnl page
: > "$CREW_TEST_LOG"
expect_ok crew console up wrnl
grep -q "workspace create\|tab create\|pane run\|agent prompt" "$CREW_TEST_LOG" && fail "a second console up made, ran or greeted something"
eq "$(tabs)" "console shell,rail"
expect_ok crew operator up wrnl
has "$out" "crew operator up is crew console up now; the operator is <label>-operator, at the main level"
# With no follower running, the rail tab opens of itself, since its loop is then the host's follower.
kill "$job"; wait "$job" 2>/dev/null || true; trap - EXIT
expect_ok crew console down wrnl
: > "$CREW_TEST_LOG"
expect_ok crew console up wrnl
eq "$(tabs)" "console shell,rail"
grep -q "^mac-studio wrnl pane run .*/crew _rail wrnl'" "$CREW_TEST_LOG" || fail "the rail tab opened while no one follows does not run wrnl's rail"
ok "main status reaches every host, a tell and a send record their length and never their text, a send reaching the drive's operator, a word from the board its item's agent; the console comes up with no agent, its shell tab alone while the host's job follows, the rail tab beside it when named and kept by the next up, a word that is no tab refused, and the rail tab of itself while no one follows, crew operator up opening it too"

# herdr names no session for the planner's pane, as after its own restore: crew reads the session it recorded there.
as $box herdr --session wrnl-3 stub nosession wrnl-planner on
expect_ok crew tell wrnl-planner "No session KWPD"
grep -q "^$box wrnl-3 agent prompt wrnl-planner '\[crew tell from [^]]*@mac-studio\] No session KWPD'" "$CREW_TEST_LOG" ||
  fail "a tell did not reach the planner whose pane herdr names no session for"
planner_pane=$(herdr_state $box wrnl-3 '.agents | to_entries[] | select(.value.name == "wrnl-planner") | .key')
planner_record=$(grep -lx "CREW_PANE=$planner_pane" $(grep -lx "CREW_AGENT=wrnl-planner" "$(home_of $box)"/.local/state/crew/sessions/*))
sid=$(basename "$planner_record")
printf '{"session_id":"%s","transcript_path":"%s","tool_name":"AskUserQuestion","tool_use_id":"toolu_q1","tool_input":{}}' \
  "$sid" "$(ls "$(home_of $box)"/.claude/projects/*/"$sid.jsonl")" | as $box python3 "$CREW/plugin/hooks/questions"
expect_fail "wrnl-planner is waiting on a question in its pane: nothing was sent" crew tell wrnl-planner "Into a question JHTB"
grep -q "JHTB" "$CREW_TEST_LOG" && fail "a tell was typed into the question of the session crew recorded in the planner's pane"
rewrite "$planner_record" '/^CREW_HERDR_SESSION=/d; /^CREW_PANE=/d'
expect_ok crew tell wrnl-planner "No record VNMC"
grep -q "^$box wrnl-3 agent prompt wrnl-planner '\[crew tell from [^]]*@mac-studio\] No record VNMC'" "$CREW_TEST_LOG" ||
  fail "a tell to the planner with no session herdr or crew names was refused"
rm "$(home_of $box)/.local/state/crew/questions/$sid"
as $box herdr --session wrnl-3 stub nosession wrnl-planner off
ok "a tell reaches an agent whose pane herdr names no session for, is refused while the session crew recorded in its pane has a question open, and with no record of its pane is guarded by herdr's reading alone"

# A restart: herdr brings each tab back as its shell alone. console up, which the fleet runs every five minutes, runs
# each tab's command there again, and leaves a pane running something else.
pane() { awk -v r="$1" '$1 == r {print $2}' "$(home_of mac-studio)/.local/state/crew/wrnl-console/panes"; }
expect_ok crew console up wrnl flow rail board
eq "$(herdr_state mac-studio wrnl '[.tabs[].label] | sort | join(",")')" "board,flow,rail,shell"
for t in flow rail board; do as mac-studio herdr --session wrnl stub restore "$(pane $t)"; done
as mac-studio herdr --session wrnl pane run "$(pane board)" "less notes" >/dev/null
: > "$CREW_TEST_LOG"
expect_ok crew console up wrnl
grep -q "^mac-studio wrnl pane run $(pane flow) .*/crew events --follow --label wrnl'" "$CREW_TEST_LOG" || fail "the flow tab's follow was not run again"
grep -q "^mac-studio wrnl pane run $(pane rail) .*/crew _rail wrnl'" "$CREW_TEST_LOG" || fail "the rail tab's loop was not run again"
grep -q "pane run $(pane board) " "$CREW_TEST_LOG" && fail "crew typed into a board tab running something else"
grep -q "workspace create\|tab create\|agent prompt" "$CREW_TEST_LOG" && fail "a restored console was opened again or greeted"
has "$out" "wrnl's rail tab ($(pane rail)) held its shell alone; its rail runs there again"
has "$out" "wrnl's board tab ($(pane board)) runs less notes, not crew's board; crew left it"
: > "$CREW_TEST_LOG"
expect_ok crew console up wrnl
grep -q "pane run" "$CREW_TEST_LOG" && fail "console up ran a tab's command over one already running"
ok "after a restart, console up runs each tab's command again in the shell herdr brought back, once, and leaves a tab running something else"

# After a restart: panes back with no agent in them are revived, resumed or fresh; a main level taken down stays down.
gone() { local p; p=$(as $box herdr --session "$1" agent get "$2" | jq -r .result.agent.pane_id); as $box herdr --session "$1" agent prompt "$p" /exit >/dev/null; }
# wrnl-ops's last session holds no conversation, as Claude Code keeps none for a session never spoken to.
ops_sid=$(basename "$(ls -t $(grep -lx "CREW_AGENT=wrnl-ops" "$(home_of $box)"/.local/state/crew/sessions/*) | head -1)")
rm "$(home_of $box)"/.claude/projects/*/"$ops_sid.jsonl" || fail "wrnl-ops's last session kept no transcript to remove"
gone wrnl-3 wrnl-design; gone wrnl-3 wrnl-ops
: > "$CREW_TEST_CLAUDE_LOG"; : > "$CREW_TEST_LOG"
HOST=$box expect_ok crew revive
has "$out" "wrnl-design resumed"
has "$out" "wrnl-ops has no conversation to resume; starting it fresh"
for a in wrnl-planner wrnl-operator; do eq "$(jq -r --arg a $a 'select(.agent == $a)' "$CREW_TEST_CLAUDE_LOG" | wc -l | tr -d ' ')" "0"; done
eq "$(launched wrnl-design | cut -d' ' -f2) $(launched wrnl-ops | cut -d' ' -f2)" "resumed fresh"
eq "$(greetings $box wrnl-3 wrnl-design)" "1"; eq "$(greetings $box wrnl-3 wrnl-ops)" "1"
grep -q "agent prompt wrnl-planner '" "$CREW_TEST_LOG" && fail "an agent that came back by itself was greeted"
HOST=$box crew main down wrnl >/dev/null
eq "$(herdr_state $box wrnl-3 '.agents | length')" "0"
: > "$CREW_TEST_CLAUDE_LOG"
HOST=$box expect_ok crew revive
has "$out" "wrnl was taken down; it stays down"
eq "$(wc -l < "$CREW_TEST_CLAUDE_LOG" | tr -d ' ')" "0"
echo mac-studio > "$T/down"
HOST=$box expect_ok crew main up wrnl
lacks "$out" "dispatch"
rm "$T/down"
ok "crew revive brings back the agents whose panes came back empty and greets each it brought back once, one it had to start fresh among them; a main level taken down stays down; and main up reaches no other host, so one that does not answer fails nothing"

# herdr brings panes back dead, their folder gone at its restart, as it brought crw-2's back before test D (2026-10-18):
# crew revive closes each and opens it again in the main level's layout, and picks up its agent there; crew main up
# does the same and starts it.
mpane() { awk -v r="$1" '$1 == r {print $2}' "$(home_of $box)/.local/state/crew/wrnl-main/panes"; }
o=$(mpane ops); d=$(mpane design)
as $box herdr --session wrnl-3 stub dead "$o" "$T/trash/gone"
as $box herdr --session wrnl-3 stub dead "$d"
HOST=$box expect_ok crew revive
has "$out" "wrnl's ops pane $o is dead: herdr could not bring it back in $T/trash/gone (Saved directory is unavailable. Restore the directory and restart this session.); crew closes it and opens it again"
has "$out" "wrnl's design pane $d is dead"
has "$out" "wrnl-ops resumed"; has "$out" "wrnl-design resumed"
eq "$(herdr_state $box wrnl-3 '[.workspaces[].label] | join(",")')" "wrnl"
eq "$(herdr_state $box wrnl-3 '[.tabs[] | select(.workspace == "w1") | .label] | join(",")')" "planner,operator,design,ops"
eq "$(herdr_state $box wrnl-3 "[.panes | keys[] | select(. == \"$o\" or . == \"$d\")] | length")" "0"
HOST=$box crew main down wrnl >/dev/null
d=$(mpane design); as $box herdr --session wrnl-3 stub dead "$d"
HOST=$box expect_ok crew main up wrnl
has "$out" "wrnl's design pane $d is dead"; has "$out" "wrnl-design started"; has "$out" "wrnl-design greeted"
eq "$(herdr_state $box wrnl-3 '[.tabs[] | select(.workspace == "w1") | .label] | join(",")')" "planner,operator,ops,design"
eq "$(herdr_state $box wrnl-3 "[.panes | keys[] | select(. == \"$d\")] | length")" "0"
ok "crew revive closes the main level's panes herdr brought back dead, opens each again in its layout and picks up its agent there, and crew main up does the same and starts it, each saying so"

# A role its drive names a session for comes up there, in a <label> workspace of its own; up refuses while the
# role's agent still runs where it stood, and down ends it there (record 0035).
edit teams "$(part wrnl)['roles'] = {'planner': {'session': 'wrnl-1'}}"
HOST=$box expect_fail "wrnl-planner still runs in session wrnl-3" crew main up wrnl
has "$out" "crew main down wrnl ends it, then crew main up wrnl starts it there"
HOST=$box crew main down wrnl >/dev/null
eq "$(herdr_state $box wrnl-3 '[.agents[].name] | map(select(. == "wrnl-planner")) | length')" "0"
HOST=$box expect_ok crew main up wrnl
has "$out" "wrnl-planner started"; has "$out" "wrnl-planner greeted"
eq "$(herdr_state $box wrnl-1 '[.agents[].name] | map(select(startswith("wrnl-"))) | join(",")')" "wrnl-planner"
eq "$(herdr_state $box wrnl-1 '[.workspaces[].label] | map(select(. == "wrnl")) | length')" "1"
HOST=$box expect_ok crew main status wrnl
has "$(grep "^wrnl-planner " <<<"$out")" "wrnl-1"
ok "a role its drive names a session for comes up there, up refusing while it still runs where it stood and down ending it there"

# wrnl's planner and reviewer run as their kinds: main up opens no tab for either and starts and greets neither,
# writes their role records to the drive's branch, and ends the standing planner left from before, idle; a second
# up does nothing of them; crew revive brings neither back; main status says each is on-demand, in which stream,
# and how many asks wait (design Decision 14).
role_runs wrnl planner on-demand; role_runs wrnl reviewer on-demand
: > "$CREW_TEST_CLAUDE_LOG"
HOST=$box expect_ok crew main up wrnl
has "$out" "wrnl-planner's standing agent is ended: wrnl's planner runs as its kind"
lacks "$out" "wrnl-planner started"; lacks "$out" "wrnl-planner greeted"
eq "$(herdr_state $box wrnl-1 '[.agents[].name] | map(select(. == "wrnl-planner")) | length')" "0"
eq "$(git --git-dir "$ws" show wrnl/main:roles.rec | recsel -t Role -P Address,Stream,Kind | tr -s '\n' ' ')" "wrnl/planner wrnl crew-planner wrnl/reviewer wrnl crew-reviewer "
HOST=$box expect_ok crew main up wrnl
lacks "$out" "wrnl-planner"
HOST=$box expect_ok crew revive
lacks "$out" "wrnl-planner"
[[ $(launches) == *wrnl-planner* ]] && fail "a planner that runs as its kind was started"
HOST=$box expect_ok crew main status wrnl
has "$(grep "^wrnl-planner " <<<"$out")" "on-demand in stream wrnl; crew can't tell whether a run stands: no runner answers on $box: wrnl/runner/$box does not exist; no ask waits"
has "$(grep "^wrnl-reviewer " <<<"$out")" "on-demand in stream wrnl; crew can't tell whether a run stands"
# Once the box's runner answers with no run of the planner, and the design agent's tell is an ask of it, main status
# says no run stands and the ask waits.
runner_rec=$(printf '%%rec: Runner\n%%key: Host\n%%type: Since date\n%%mandatory: Host Version Since\n%%allowed: Host Version Since\n\nHost: %s\nVersion: 0.1.0\nSince: 2026-10-31T11:00:00Z\n' "$box")
tree=$(printf '100644 blob %s\trunner.rec\n' "$(printf '%s\n' "$runner_rec" | git --git-dir "$ws" hash-object -w --stdin)" | git --git-dir "$ws" mktree)
git --git-dir "$ws" update-ref "refs/heads/wrnl/runner/$box" "$(git --git-dir "$ws" -c user.name=runner -c user.email=runner@example.com commit-tree "$tree" -m "runner: serve wrnl on $box")"
CREW_AGENT=wrnl-design expect_ok crew tell wrnl-planner "Record 0012 is accepted"
has "$out" "asked wrnl-planner"
HOST=$box expect_ok crew main status wrnl
has "$(grep "^wrnl-planner " <<<"$out")" "on-demand in stream wrnl; no run stands; 1 ask waits, the oldest asked"
has "$(grep "^wrnl-reviewer " <<<"$out")" "on-demand in stream wrnl; no run stands; no ask waits"
lacks "$out" "as its kind"
ok "main up starts no role that runs as its kind, writes their role records and ends a standing agent of one left idle; revive passes them over and main status says each is on-demand, whether a run stands and what waits"

# crew carries a drive's requests into Flume itself (request-carry; Decisions 2, 3 and 8 of crew-drops-the-runner),
# through the crew command on the stubs (tests.11, tests.12): crew _carry wldn, run on mac-studio, runs its pass on the
# box, the drive's machine, over ssh, and its first pass there, with nothing to carry, makes wldn/runner/<box> naming
# the box, crew and the drive's target; once a start appends a bolt's launches, a pass carries each by stub flume in order, each looked for
# by its mark and launched in the kit's kept folder naming crew among its recipients and its mark, the dependent unit
# held, and pushes answers.rec and places.rec on the box's branch; a second pass carries nothing and pushes nothing;
# with Boomdrive's runner's lock held a pass carries nothing and says so; and a plan write that appends a request
# pushes nothing to the box's branch. Each request's command, its answer and the report are logic cases
# (tests/py/test_carry.py); the write against a bare remote and the locks, contract cases (tests/contract/test_carry.py).
# Reads: plugin/lib/carry.py
. "${TESTS:?run crew tests through tests/run, which puts stub herdr, ssh and claude first}/lib.sh" || exit 2
bolt_world
box=chuck-herdr-alpha
export CREW_LABEL=wldn
# The kit's kept folder on the box as a host keeps one: a container whose .git names its clone of GitHub, as the
# runner's did (repositories.rec), here the kit's remote itself.
printf 'gitdir: %s\n' "$(remote WilldanGroup/switchboard-kit)" > "$kd/.git"
tip() { git --git-dir "$ws" rev-parse -q --verify "refs/heads/wldn/runner/$box" || true; }
launches_on() { grep -c "^$box flume --json launch " "$T/flume.log" || true; }
: > "$T/flume.log"

expect_ok crew _carry wldn
has "$out" "wldn/runner/$box: runner"
git --git-dir "$ws" show "wldn/runner/$box:runner.rec" | grep -q "^Host: $box$" || fail "runner.rec names no $box"
git --git-dir "$ws" show "wldn/runner/$box:runner.rec" | grep -q "^Version: crew " || fail "runner.rec names no crew"
grep -q "^mac-studio flume" "$T/flume.log" && fail "the pass ran on mac-studio"
eq "$(git --git-dir "$ws" log -1 --format=%s "wldn/runner/$box")" "runner, repositories WilldanGroup/atlas-kit WilldanGroup/breadboard-kit WilldanGroup/switchboard-kit WilldanGroup/willdan-blueprints agentplot/crew, drive wldn (crew)"
ok "crew _carry runs its pass on the drive's machine, and the first makes the host's branch naming it and crew"

crew bolt new next "What comes next." --repo switchboard-kit >/dev/null
crew unit add a "Build a." --bolt next >/dev/null
crew unit add b "Build b on a." --bolt next --after a >/dev/null
crew bolt start next >/dev/null
expect_ok crew _carry wldn
eq "$(grep -o "^$box flume --json launch .*--kind [^ ]*" "$T/flume.log" | sed 's/.*--kind //' | paste -sd ' ' -)" "crew/bolt change"
grep "^$box flume --json launch " "$T/flume.log" | grep -q -- "--repository $(space $box willdan)/switchboard-kit --kind change --name a .*--recipient wldn/planner --recipient crew .*--mark crew:wldn/2$" \
  || fail "a's launch names no kept folder, no crew among its recipients or no mark: $(cat "$T/flume.log")"
eq "$(git --git-dir "$ws" show "wldn/runner/$box:answers.rec" | recsel -t Answer -P Request,Outcome | grep . | paste -sd ' ' -)" \
  "1 launched 2 launched 3 held"
git --git-dir "$ws" show "wldn/runner/$box:answers.rec" | recsel -t Answer -e "Request = 3" -P Words | grep -q "^waits on wldn/2 (launched at " \
  || fail "b is not held waiting on a"
eq "$(git --git-dir "$ws" show "wldn/runner/$box:places.rec" | recsel -t Place -P Request | grep . | paste -sd ' ' -)" "1 2"
ok "a pass carries a start's launches in order, each in the kit's kept folder naming crew and its mark, b held on a, and pushes its answers and places"

at=$(tip); n=$(launches_on)
expect_ok crew _carry wldn
eq "$(tip)" "$at"
eq "$(launches_on)" "$n"
ok "a second pass carries nothing and pushes nothing"

lock=$(home_of $box)/.local/share/boomdrive/lock
mkdir -p "$(dirname "$lock")"
python3 -c 'import fcntl, os, sys, time
f = open(sys.argv[1], "a"); fcntl.flock(f, fcntl.LOCK_EX); open(sys.argv[2], "w").close(); time.sleep(600)' "$lock" "$T/held" &
holder=$!
until_ok test -e "$T/held"
crew unit add c "Build c." --bolt next >/dev/null
expect_ok crew _carry wldn
kill "$holder"; wait "$holder" 2>/dev/null || true
has "$out" "a runner holds $lock and still carries wldn's requests, so crew carries nothing"
eq "$(tip)" "$at"
eq "$(launches_on)" "$n"
ok "with Boomdrive's runner's lock held a pass carries nothing and says so"

at=$(tip)
crew unit add d "Build d." --bolt next >/dev/null
git --git-dir "$ws" show wldn/main:requests.rec | recsel -t Request -e "Work = 'unit/d'" -P Act | grep -q launch || fail "no launch of d"
eq "$(tip)" "$at"
ok "a plan write that appends a request pushes nothing to the host's branch"

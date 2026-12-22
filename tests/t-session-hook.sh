# crew's SessionStart hook records a crew agent's session; when herdr resumes that session without crew's
# environment, the agent gets CREW_AGENT, CREW_LABEL and SLUICE_AGENT back through CLAUDE_ENV_FILE and its pane its name,
# with the BOOM_DRIVE crew-role started it with where its record holds one, and none from a record made before;
# a resume, and a compaction of a session crew-role started, give no brief back (t-roles has the one a compaction gives);
# a compaction of the resumed session gives its brief back with the host's own instructions after it, or why not.
# A start that loads crew's plugin records the commit and version of crew it loaded, and crew-role's launch digest; a
# compaction keeps them, and herdr's resume records what it loaded anew beside the launch it began with (teams.19); a
# start from a build, a plugin folder with no git, records the commit its release file names and the build's revision,
# its first seven characters, as its version, the file naming its commit alone as crew's package writes it, or neither
# where it has none, and crew _release prints what a checkout and a build are.
# The record names the herdr session and pane the session started in, at herdr's resume the pane it resumed in.
# Every agent crew starts is a main level's (Decision 10 of the-team-machinery-leaves), so the hook runs here on wrnl's
# main level's host. A session recorded as a team's agent before teams left gets nothing back, crew modelling no such
# agent (main-level). Any other session, a subagent's, or input the hook can't read is left alone, and the hook always
# exits 0.
# crew's PreToolUse hook marks a question or a plan a crew agent opens for the user, and a session's start clears it.
# Reads: plugin/hooks/
. "${TESTS:?run crew tests through tests/run, which puts stub herdr, ssh and claude first}/lib.sh" || exit 2
world
unset BOOM_DRIVE  # crew-role's, given here only where a case starts a session with it
cp -R "$(home_of chuck-herdr-alpha)/.config" "$HOME/"
export CREW_TEST_HOST=chuck-herdr-alpha
hook() { python3 "$CREW/plugin/hooks/session-start"; }
record="$HOME/.local/state/crew/sessions/sid-1"

hooks=$(jq -r '.hooks.SessionStart[0].hooks[0].command' "$CREW/plugin/hooks/hooks.json")
has "$hooks" '${CLAUDE_PLUGIN_ROOT}/hooks/session-start'
ok "the plugin's hooks.json runs the session-start hook"

# The commit and version a start records of crew's checkout are those crew _release prints for it, which the contract
# tier proves against git (tests/contract/test_release.py); the version empty where no release tag is before HEAD.
released=$(crew _release)
commit=$(jq -r .commit <<<"$released"); version=$(jq -r '.version // ""' <<<"$released")
eq "$commit" "$(git -C "$CREW" rev-parse HEAD)"
echo '{"session_id":"sid-1","source":"startup","cwd":"/work/blueprints"}' | CREW_AGENT=wrnl-planner CREW_LABEL=wrnl CREW_ROLE=planner CREW_LAUNCH=d1 SLUICE_BRANCH=bolt/b HERDR_SESSION=s HERDR_PANE_ID=w1:p2 hook
eq "$(cat "$record")" "CREW_AGENT=wrnl-planner
CREW_LABEL=wrnl
CREW_CWD=/work/blueprints
CREW_ROLE=planner
CREW_HERDR_SESSION=s
CREW_PANE=w1:p2
CREW_COMMIT=$commit
CREW_VERSION=$version
CREW_LAUNCH=d1"
ok "a crew agent's start records its session, the definition its brief comes from, the folder it began in, the herdr session and pane it started in, and the crew and launch it loaded, and no branch for sluice"

eq "$(jq -c '[.root, .from, .unread]' <<<"$released")" "$(jq -nc --arg r "$CREW" '[$r, "checkout", null]')"
ok "crew _release from a checkout prints its root and HEAD's commit, read from git"

# A build: crew's plugin folder, what its commands and hooks run of it, copied with no git, as crew's package holds it, its release file written as the
# package writes one where its flake knows its commit (nix/packages/crew.nix).
: > "$CREW_TEST_LOG"
build="$T/build"; mkdir -p "$build/plugin/.claude-plugin"
cp -R "$CREW/plugin/bin" "$CREW/plugin/lib" "$CREW/plugin/hooks" "$build/plugin/"
cp "$CREW/plugin/.claude-plugin/plugin.json" "$build/plugin/.claude-plugin/"
built=fcedc22e6df6380f1f640efac5f796416b1fb4c9
printf '{"commit":"%s"}\n' "$built" > "$build/plugin/release.json"
eq "$(as "$HOST" "$build/plugin/bin/crew" _release | jq -c '[.root, .commit, .version, .from, .unread]')" \
  "$(jq -nc --arg r "$build" --arg c "$built" '[$r, $c, "fcedc22", "release", null]')"
rm "$build/plugin/release.json"
out=$(as "$HOST" "$build/plugin/bin/crew" _release)
eq "$(jq -c '[.commit, .version, .from]' <<<"$out")" "[null,null,null]"
has "$(jq -r .unread <<<"$out")" "neither git nor a release file"
eq "$(calls)" ""
ok "crew _release from a build prints the commit its release file names and its revision as the version, read from the release, and from a build with none no commit, no version and from null, saying why; it calls no tool"

sid() { echo "{\"session_id\":\"$1\",\"source\":\"startup\",\"cwd\":\"/work\"}"; }
printf '{"commit":"%s"}\n' "$built" > "$build/plugin/release.json"
sid sid-7 | CREW_AGENT=wrnl-ops CREW_LABEL=wrnl CREW_LAUNCH=d7 python3 "$build/plugin/hooks/session-start"
has "$(cat "$HOME/.local/state/crew/sessions/sid-7")" $'CREW_COMMIT='"$built"$'\nCREW_VERSION=fcedc22\nCREW_LAUNCH=d7'
rm "$build/plugin/release.json"
sid sid-8 | CREW_AGENT=wrnl-ops CREW_LABEL=wrnl CREW_LAUNCH=d8 python3 "$build/plugin/hooks/session-start"
has "$(cat "$HOME/.local/state/crew/sessions/sid-8")" $'CREW_COMMIT=\nCREW_VERSION=\nCREW_LAUNCH=d8'
rm "$HOME/.local/state/crew/sessions/sid-7" "$HOME/.local/state/crew/sessions/sid-8"
ok "a start from a build records the commit its release file names and its revision as the version, and one from a build with none records neither"

rewrite "$record" "s/^CREW_COMMIT=.*/CREW_COMMIT=old/; s/^CREW_VERSION=.*/CREW_VERSION=v0.1.0/"
echo '{"session_id":"sid-1","source":"compact","cwd":"/work/blueprints"}' | CREW_AGENT=wrnl-planner CREW_LABEL=wrnl CREW_ROLE=planner CREW_LAUNCH=d1 HERDR_SESSION=s HERDR_PANE_ID=w1:p2 hook
has "$(cat "$record")" $'CREW_ROLE=planner\nCREW_HERDR_SESSION=s\nCREW_PANE=w1:p2\nCREW_COMMIT=old\nCREW_VERSION=v0.1.0\nCREW_LAUNCH=d1'
echo '{"session_id":"sid-1","source":"resume"}' | HERDR_SESSION=s2 HERDR_PANE_ID=w3:p1 hook
has "$(cat "$record")" "CREW_HERDR_SESSION=s2
CREW_PANE=w3:p1
CREW_COMMIT=$commit
CREW_VERSION=$version
CREW_LAUNCH=d1"
has "$(cat "$record")" "CREW_ROLE=planner"
lacks "$(cat "$record")" "w1:p2"; lacks "$(cat "$record")" "CREW_BRANCH"
eq "$(grep -c '^CREW_HERDR_SESSION=' "$record") $(grep -c '^CREW_PANE=' "$record")" "1 1"
ok "a compaction keeps the crew the session loaded, and herdr's bare resume records the crew it loads anew with the launch it began with, and the herdr session and pane it resumed in, not the old"

out=$(echo '{"session_id":"sid-1","source":"compact","cwd":"/work/blueprints"}' | CREW_AGENT=wrnl-planner CREW_LABEL=wrnl CREW_ROLE=planner hook)
eq "$out" ""
ok "a compaction of a session crew-role started, which carries its brief in its arguments, is given none"

p=$(herdr workspace create --cwd / --label wrnl | jq -r .result.root_pane.pane_id)
herdr stub agent "$p"
out=$(echo '{"session_id":"sid-1","source":"resume"}' | CLAUDE_ENV_FILE="$T/env" HERDR_ENV=1 HERDR_PANE_ID="$p" HERDR_BIN_PATH="$TESTS/stubs/herdr" hook)
eq "$out" ""
eq "$(cat "$T/env")" "export CREW_AGENT=wrnl-planner CREW_LABEL=wrnl SLUICE_AGENT=wrnl-planner"
for _ in $(seq 6000); do [[ $(herdr agent get "$p" | jq -r .result.agent.name) == wrnl-planner ]] && break; /bin/sleep 0.1; done
eq "$(herdr agent get "$p" | jq -r .result.agent.name)" "wrnl-planner"
eq "$(env -i HOME="$HOME" PATH="$PATH" bash -c ". '$T/env'; echo \$CREW_AGENT \$CREW_LABEL \$SLUICE_AGENT")" "wrnl-planner wrnl wrnl-planner"
calls | grep -q " hint \| report-metadata " && fail "the resume told the pane a branch for sluice"
ok "a session herdr resumed gets its crew identity back and its pane renamed, and no brief, which its transcript keeps"

# BOOM_DRIVE (main-level "herdr resumes the design agent"): a start through crew-role records it with the session, and
# herdr's resume without crew's environment gives it back beside the identity; a record that holds none, as sid-1's,
# made before crew gave one, gives none back (above).
cloud=32eaa027-ca86-8bc8-aaa8-f77481c0a7c1
echo '{"session_id":"sid-9","source":"startup","cwd":"/work/blueprints"}' | CREW_AGENT=wrnl-planner CREW_LABEL=wrnl CREW_ROLE=planner CREW_LAUNCH=d9 BOOM_DRIVE=$cloud hook
has "$(cat "$HOME/.local/state/crew/sessions/sid-9")" $'CREW_ROLE=planner\nBOOM_DRIVE='"$cloud"$'\n'
: > "$T/env9"
echo '{"session_id":"sid-9","source":"resume"}' | CLAUDE_ENV_FILE="$T/env9" hook >/dev/null
eq "$(cat "$T/env9")" "export CREW_AGENT=wrnl-planner CREW_LABEL=wrnl SLUICE_AGENT=wrnl-planner BOOM_DRIVE=$cloud"
eq "$(env -i HOME="$HOME" PATH="$PATH" bash -c ". '$T/env9'; echo \$CREW_AGENT \$CREW_LABEL \$SLUICE_AGENT \$BOOM_DRIVE")" "wrnl-planner wrnl wrnl-planner $cloud"
has "$(cat "$HOME/.local/state/crew/sessions/sid-9")" "BOOM_DRIVE=$cloud"
rm "$HOME/.local/state/crew/sessions/sid-9"
ok "a session started with BOOM_DRIVE records it, and herdr's resume gives it back beside CREW_AGENT, CREW_LABEL and SLUICE_AGENT, the record keeping it; a record with none gives none"

# A compaction of that session, which herdr resumed without crew's environment: its brief comes back with the host's
# own instructions for its kind after it, as crew-role gave them (record 0071); where Flume does not answer, the brief
# and a line saying the instructions could not be given back, and why.
mkdir -p "$HOME/.stub-flume"
jq -n '{status: {places: [], host: {configuration: {local: {state: "no-file"}, values: [
  {key: "kinds.crew-planner.agents.instructions", value: "\"Plan in the host flake.\"", layer: "managed"}]}}}}' > "$HOME/.stub-flume/status.json"
compact() { echo '{"session_id":"sid-1","source":"compact"}' | hook | jq -r '.hookSpecificOutput.additionalContext'; }
ctx=$(compact)
has "${ctx%%$'\n\n'*}" "[crew] This is your brief as wrnl-planner"
[[ $ctx == *$'\n\n'"[crew] This host's own instructions for your role, from its Flume configuration, follow your brief."$'\n\nPlan in the host flake.' ]] ||
  fail "the brief given back is not followed by the host's instructions:"$'\n'"${ctx: -300}"
echo "flume: no answer" > "$HOME/.stub-flume/status-fails"
ctx=$(compact)
has "${ctx%%$'\n\n'*}" "[crew] This is your brief as wrnl-planner"
[[ $ctx == *$'\n\n'"[crew] This host's own instructions for your role could not be given back: crew can't read this host's Flume configuration: flume status --json: flume: no answer." ]] ||
  fail "the brief given back does not say why the host's instructions could not be:"$'\n'"${ctx: -300}"
rm -r "$HOME/.stub-flume"
ok "a compaction of a session herdr resumed gives its brief back with the host's own instructions for its kind after it, and where Flume does not answer, the brief and why"

old=$'CREW_AGENT=swb-1-conductor\nCREW_LABEL=wrnl\nCREW_ROLE=conductor\nCREW_PANE=w9:p1\n'
printf '%s' "$old" > "$HOME/.local/state/crew/sessions/sid-6"
q=$(herdr workspace create --cwd / --label swb-1 | jq -r .result.root_pane.pane_id)
herdr stub agent "$q"
: > "$CREW_TEST_LOG"; : > "$T/env"
for source in resume startup compact; do
  expect_ok bash -c "echo '{\"session_id\":\"sid-6\",\"source\":\"$source\"}' | CLAUDE_ENV_FILE='$T/env' HERDR_ENV=1 HERDR_PANE_ID='$q' HERDR_BIN_PATH='$TESTS/stubs/herdr' python3 '$CREW/plugin/hooks/session-start'"
  eq "$out" ""
done
/bin/sleep 1
eq "$(cat "$T/env")" ""
calls | grep -q "agent rename" && fail "the hook renamed a team's conductor's pane"
[[ $(herdr agent get "$q" | jq -r .result.agent.name) != swb-1-conductor ]] || fail "the pane took a team's conductor's name"
eq "$(cat "$HOME/.local/state/crew/sessions/sid-6")" "${old%$'\n'}"
rm "$HOME/.local/state/crew/sessions/sid-6"
ok "a session herdr resumes, starts or compacts whose record names a team's conductor gets no name, identity or brief, crew modelling no such agent, and its record is left as it was"

: > "$CREW_TEST_LOG"; : > "$T/env"
echo '{"session_id":"sid-2","source":"startup"}' | CLAUDE_ENV_FILE="$T/env" HERDR_ENV=1 HERDR_PANE_ID="$p" HERDR_BIN_PATH="$TESTS/stubs/herdr" hook
echo '{"session_id":"sid-1","agent_id":"a1"}' | CLAUDE_ENV_FILE="$T/env" HERDR_ENV=1 HERDR_PANE_ID="$p" HERDR_BIN_PATH="$TESTS/stubs/herdr" hook
echo '{"session_id":"../../x"}' | CLAUDE_ENV_FILE="$T/env" hook
echo 'not json' | hook
eq "$(cat "$T/env")" ""
eq "$(calls)" ""
eq "$(ls "$HOME/.local/state/crew/sessions")" "sid-1"
ok "a session crew never started, a subagent, a bad session id and unreadable input are left alone"

chmod 000 "$record"
expect_ok bash -c "echo '{\"session_id\":\"sid-1\"}' | python3 '$CREW/plugin/hooks/session-start'"
has "$out" "crew session-start:"
chmod 644 "$record"
ok "a hook that fails says so and still exits 0"

echo '{"session_id":"sid-5","source":"startup","cwd":"/work"}' | CREW_AGENT=wrnl-ops CREW_LABEL=wrnl hook
has "$(cat "$HOME/.local/state/crew/sessions/sid-5")" $'CREW_ROLE=\nCREW_HERDR_SESSION=\nCREW_PANE=\n'
ok "a crew agent's start outside herdr records no herdr session and no pane"

qhook() { python3 "$CREW/plugin/hooks/questions"; }
marks="$HOME/.local/state/crew/questions"
asked() { printf '{"session_id":"%s","transcript_path":"/t/%s.jsonl","tool_name":"%s","tool_use_id":"%s","tool_input":{}%s}' "$@"; }

eq "$(jq -r '.hooks.PreToolUse[0].matcher' "$CREW/plugin/hooks/hooks.json")" "AskUserQuestion|ExitPlanMode"
has "$(jq -r '.hooks.PreToolUse[0].hooks[0].command' "$CREW/plugin/hooks/hooks.json")" '${CLAUDE_PLUGIN_ROOT}/hooks/questions'
ok "the plugin's hooks.json runs the questions hook before a question or a plan is opened"

out=$(asked sid-1 sid-1 AskUserQuestion toolu_01 "" | qhook)
eq "$out" ""
eq "$(jq -c . "$marks/sid-1")" '{"tool_use_id":"toolu_01","transcript_path":"/t/sid-1.jsonl"}'
asked sid-3 sid-3 ExitPlanMode toolu_02 "" | CREW_AGENT=wrnl-ops qhook
eq "$(jq -c . "$marks/sid-3")" '{"tool_use_id":"toolu_02","transcript_path":"/t/sid-3.jsonl"}'
asked sid-1 sid-1 AskUserQuestion toolu_03 "" | qhook
eq "$(jq -r .tool_use_id "$marks/sid-1")" "toolu_03"
ok "a crew agent's question or plan leaves a mark naming the call and its transcript, and a later one replaces it"

asked sid-2 sid-2 AskUserQuestion toolu_04 "" | qhook
asked sid-1 sid-1 AskUserQuestion toolu_05 ',"agent_id":"a1"' | qhook
asked ../../x x AskUserQuestion toolu_06 "" | CREW_AGENT=wrnl-ops qhook
echo '{"session_id":"sid-1","tool_name":"AskUserQuestion"}' | qhook
echo 'not json' | qhook
eq "$(jq -r .tool_use_id "$marks/sid-1")" "toolu_03"
eq "$(ls -A "$marks" | tr '\n' ' ')" "sid-1 sid-3 "
ok "a session crew never started, a subagent's call, a bad session id, input naming no call and unreadable input write nothing"

echo '{"session_id":"sid-1","source":"resume"}' | hook
[[ -e $marks/sid-1 ]] && fail "a session's start left its mark"
echo '{"session_id":"sid-4","source":"startup"}' | hook
eq "$(ls -A "$marks")" "sid-3"
ok "a session's start removes its own mark and no other"

chmod 500 "$marks"
expect_ok bash -c "$(declare -f asked); asked sid-3 sid-3 AskUserQuestion toolu_07 '' | CREW_AGENT=wrnl-ops python3 '$CREW/plugin/hooks/questions'"
chmod 700 "$marks"
has "$out" "crew questions:"
eq "$(jq -r .tool_use_id "$marks/sid-3")" "toolu_02"
ok "a questions hook that fails says so and still exits 0"

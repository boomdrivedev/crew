# The plan changed through proposals, and the writes that race on its branch, through the crew command on the stubs
# (tests.11, record 0022), every team's work running in Flume places (Decision 1 of the-team-machinery-leaves): a start
# asks the runner for the bolt's base place and launches its units; the planner proposes and crew raises its card, one
# touching a started bolt waiting on the user alone, the user approves, leaves units out on the card and answers
# it, each closing the card, a proposal is dropped and replaced, its card withdrawn or changed in place, one resting on
# a record its kit's main does not hold accepted, or on a Boom claim at a version Boom does not hold accepted, is
# refused, a unit from a signal is routed, a move of launched work is refused, an amendment of a launched unit,
# approved or the user's own, is told to its place by a message and drops nothing, two writes racing on one branch, or on two
# branches of one repository, both land, and a repository whose work is finished
# is renamed across its records by the user's crew kit rename, the planner's own run refused, or by a proposal the user
# approves (a-repository-is-renamed-by-one-explicit-command). Whether a proposal holds, whom it waits on, what its page
# and card say, who may write the plan, what a write asks of the runner and what a rename renames or refuses are logic
# cases (tests/py/test_proposals.py, test_proposal_life.py, test_proposal_card.py, test_plan_roles.py, test_cross.py,
# test_repository_rename.py); each step here checks a command's wiring once.
. "${TESTS:?run crew tests through tests/run, which puts stub herdr, ssh and claude first}/lib.sh" || exit 2
world
blueprints WilldanGroup/willdan-blueprints >/dev/null
ws=$(remote WilldanGroup/crew-state)
k=$(kit chuck-herdr-alpha willdan switchboard-kit)
crew state init wldn >/dev/null
flume_world
export CREW_LABEL=wldn
box=chuck-herdr-alpha
plan() { git --git-dir "$ws" show wldn/main:plan.rec > "$T/plan.rec"; recsel -C "$@" "$T/plan.rec"; }
props() { git --git-dir "$ws" show wldn/main:proposals.rec > "$T/p.rec"; recsel -C "$@" "$T/p.rec"; }
# requests <recsel args...>: requests.rec's records at wldn/main as recsel selects them
requests() { git --git-dir "$ws" show wldn/main:requests.rec | recsel -t Request "$@"; }
row() { grep . | paste -sd ' ' -; }
tip() { act_tip; }
last() { props -t Proposal -P Proposal | tail -1; }
told_planner() { grep -F "agent prompt wldn-planner '[crew] $1" "$CREW_TEST_LOG" || true; }
proposal() { printf '%s\n' "$@" > "$T/proposal.rec"; echo "$T/proposal.rec"; }
record_of() { as "$1" bash -c 'cat "$HOME"/.local/state/crew/wldn/runs/*/*.rec 2>/dev/null'; }
# field <host> <act> <field> <object>: a field of that host's last entry of the act naming the object
field() {
  as "$1" python3 -c 'import glob, json, os, sys; sys.path.insert(0, sys.argv[1]); import record
es = [e for f in sorted(glob.glob(os.path.expanduser("~/.local/state/crew/wldn/runs/*/*.rec"))) for e in record.parse(open(f).read())
      if e["Act"] == sys.argv[2] and sys.argv[3] in e["On"]]
print(json.dumps(es[-1] if es else {}))' "$CREW/plugin/lib" "$2" "$4" | jq -r --arg f "$3" 'if (.[$f] | type) == "array" then .[$f] | join(" ") else .[$f] // "" end'
}
# live <place> <stage>: Flume's status of a live place running that stage, as runner_writes takes it
live() { printf '{"status":{"places":[{"place":"%s","phase":"live","current":"%s","stages":[{"name":"%s","state":"begun"}]}]}}' "$1" "$2" "$2"; }
# The user's plan, written by hand in one commit: a bolt swb-1 will hold, a planned one, a bolt to clear units from,
# and a queued unit.
w=$T/hand; git clone -q -b wldn/main "$ws" "$w"
python3 - "$CREW/plugin/lib" "$w/plan.rec" <<'PY'
import sys
sys.path.insert(0, sys.argv[1])
import plan
f = sys.argv[2]; p = plan.Plan(open(f).read())
for b, goal in (("tenant-environments", "A tenant holds environments of its own."), ("console-pages", "The console lists them."),
                ("clears", "Units can be left out.")):
    p.insert(plan.Rec("Bolt", [("Bolt", b), ("Repo", "switchboard-kit"), ("Goal", goal)]))
for u, b, intent in (("the-deploy-names-its-host-tenant", "tenant-environments", "The deploy writes the host tenant."),
                     ("the-deploy-is-logged", "tenant-environments", "The deploy writes a log."), ("in-verify", "tenant-environments", "Unit in-verify."),
                     ("a-drop", "clears", "Dropped."), ("queued-one", None, "Later work.")):
    p.insert(plan.Rec("Unit", [("Unit", u), ("Repo", "switchboard-kit")] + ([("Bolt", b)] if b else []) + [("Intent", intent)]))
open(f, "w").write(p.text())
PY
commit_all "$w" "plan: by hand"; push_state "$w"
# The start asks the runner for the bolt's base place and launches its units, making no branch; the runner's launch of
# the base place has sluice make it on GitHub (crew-lands-each-bolt-through-flumes-base-place, Decision 3).
expect_ok crew bolt start tenant-environments
git --git-dir "$(remote WilldanGroup/switchboard-kit)" rev-parse -q --verify bolt/tenant-environments >/dev/null && fail "the start made bolt/tenant-environments"
has "$out" "tenant-environments's base place, bolt/tenant-environments, is asked of the runner (request 1)"
has "$out" "no agent starts: unit/the-deploy-names-its-host-tenant (request 2), unit/the-deploy-is-logged (request 3), unit/in-verify (request 4) is launched in switchboard-kit"
eq "$(plan -t Bolt -e "Bolt = 'tenant-environments'" -P Team,Path | row)" "flume"
base_made $box tenant-environments
eq "$(git -C "$k" rev-parse refs/remotes/origin/bolt/tenant-environments)" "$(git --git-dir "$(remote WilldanGroup/switchboard-kit)" rev-parse bolt/tenant-environments)"
ok "a start asks the runner for the bolt's base place, marks the bolt Path: flume and launches each of its units, making no branch"
# The runner on the box launched two of them: Flume's status of their places, carried on its branch, has one in code
# and the other in verify.
p1=/flume/places/change--the-deploy-names-its-host-tenant p3=/flume/places/change--in-verify
runner_writes $box 2 "$p1" "$(live "$p1" code)" 4 "$p3" "$(live "$p3" verify)"
p=$(as $box herdr --session wldn-3 workspace create --cwd / --label wldn | jq -r .result.root_pane.pane_id)
as $box herdr --session wldn-3 stub agent "$p" wldn-planner

export CREW_AGENT=wldn-planner
before=$(tip)
expect_ok crew plan propose "$(proposal \
  'Case: Two findings about the deploy belong together. They start a bolt of their own,' \
  '+ and the queued work joins it.' \
  'Do: bolt new deploy-checks "The deploy is checked before it runs." --repo switchboard-kit' \
  'Do: unit add a-plan-only-deploy-is-checked "A plan-only deploy is checked." --bolt deploy-checks' \
  'Do: unit move queued-one deploy-checks')"
has "$out" "proposal 1 is open, waiting on the user"
has "$out" "card proposal/1: req_stub-1 https://www.pendingyou.com/app/r/req_stub-1"
eq "$(tail -1 <<<"$out")" "call get_request (requestId req_stub-1, name wldn-planner)"
eq "$(git --git-dir "$ws" diff --name-only "$before" wldn/main | grep -v "^runs/")" "proposals.rec"
eq "$(props -t Proposal -P Proposal,State,By)" $'1\nopen\nwldn-planner'
eq "$(git --git-dir "$ws" log -1 --format=%s "$(act_tip)")" "plan(proposal 1): propose: new bolt deploy-checks, add a-plan-only-deploy-is-checked to deploy-checks, move queued-one to deploy-checks (wldn-planner)"
expect_ok crew plan proposed 1
has "$out" "# Proposal 1 — open, by wldn-planner"
has "$out" 'Runs: `crew unit move queued-one deploy-checks`'
expect_ok crew plan proposed
has "$out" "wldn 1"; has "$out" "waiting on the user"
ok "a proposal is written open, the plan unchanged, crew raises its card in the planner's name with the line that adopts it, and it reads as the user would read it"

# The planner on its own host, where its card is posted and changed, proposes work for a started bolt.
: > "$CREW_TEST_LOG"
HOST=$box expect_ok crew plan propose "$(proposal 'Case: The tenant bolt cannot land until its zone exists.' \
  'Do: unit add zone-first "The tenant'"'"'s zone exists." --bolt tenant-environments --unblocks tenant-environments')"
has "$out" "proposal 2 is open, waiting on the user"
grep -q "agent prompt swb-1-conductor" "$CREW_TEST_LOG" && fail "a proposal told a conductor"
expect_fail "invalid choice: 'agree'" crew plan agree 2
before=$(tip); : > "$CREW_TEST_LOG"
HOST=$box expect_ok crew plan approve 2
eq "$(tail -1 <<<"$out")" "card proposal/2: req_stub-1 withdrawn"
grep -q "agent prompt wldn-planner" "$CREW_TEST_LOG" && fail "the planner was told of its own approval"
eq "$(plan -t Unit -e "Bolt = 'tenant-environments'" -P Unit | head -1)" "zone-first"
eq "$(git --git-dir "$ws" diff --name-only "$before" wldn/main | grep -v '^runs/')" $'plan.rec\nproposals.rec\nrequests.rec'
eq "$(acts_since "$before")" "1"
eq "$(requests -e "Work = 'unit/zone-first'" -P Act,Base,Stream | row)" "launch bolt/tenant-environments"
ok "a proposal touching a started bolt waits on the user alone, tells no conductor, and is applied in one commit, which launches the unit it adds"

before=$(tip); : > "$CREW_TEST_LOG"
CREW_AGENT= expect_ok crew plan approve 1
has "$(told_planner "Proposal 1 was approved by $me@mac-studio.")" "Applied: added a-plan-only-deploy-is-checked and queued-one; 1 other change."
has "$out" "card proposal/1: req_stub-1 withdrawn"
eq "$(acts_since "$before")" "1"
eq "$(plan -t Unit -e "Bolt = 'deploy-checks'" -P Unit)" $'a-plan-only-deploy-is-checked\nqueued-one'
eq "$(field $box unit.add From unit/zone-first)" "proposal/2"
eq "$(field $box unit.add Commit unit/zone-first)" ""  # the approval's commit carries it, so it names none of its own
trace=$(crew trace unit/zone-first)
eq "$(awk '{print $3}' <<<"$trace" | head -5 | tr '\n' ' ')" "plan.propose card.post plan.approve unit.add card.close "
ok "the user's approval tells the planner what was applied and closes its card; each step is recorded, and a unit's trace shows the proposal and the approval, each with its card's act"

: > "$CREW_TEST_LOG"
crew plan propose "$(proposal 'Case: The console starts with a page.' 'Do: unit add a-page "The console has a page." --bolt console-pages')" >/dev/null
CREW_AGENT= expect_ok crew plan drop 3 "the console waits"
eq "$(props -t Proposal -e "Proposal = 3" -P State,Reason)" $'dropped\nthe console waits'
[[ -n $(told_planner "Proposal 3 was dropped by $me@mac-studio: the console waits.") ]] || fail "the planner was not told of the drop"
has "$out" "card proposal/3: req_stub-2 withdrawn"
crew plan propose "$(proposal 'Case: The zone goes later.' 'Do: unit order zone-first --last')" >/dev/null
expect_ok crew plan propose --replaces 4 "$(proposal 'Case: Order the queue instead.' 'Do: unit order a-drop --first')"
has "$out" "proposal 4 is dropped, replaced by proposal 5"
has "$out" "card proposal/4: req_stub-3 changed, now version 2"
eq "$(props -t Proposal -e "Proposal = 4" -P State,Reason)" $'dropped\nreplaced by proposal 5'
ok "a proposal is dropped with a reason, the planner told and its card withdrawn, or replaced by another, its card changed in place"

# An older crew's write in two steps, its commit naming an entry and the entry its next commit, the second not there
# yet: a proposal written after it is read at the tip, and nothing says the branch was read below it; once the entry's
# own commit lands, crew events prints it (drive-state "A decision reads the drive's branch at its tip").
w=$T/flight; git clone -q -b wldn/main "$ws" "$w"
eid=$(date -u +%Y%m%dT%H%M%SZ)-000000-$box-1-1
git -C "$w" commit -q --allow-empty -m "plan(clears): by hand (swb-1-conductor)"$'\n\n'"Crew-Entry: $eid"
push_state "$w"
crew plan propose "$(proposal 'Case: The cleared units go last.' 'Do: unit order a-drop --last')" >/dev/null 2>&1
n=$(last)
expect_ok crew plan proposed "$n"
has "$out" "# Proposal $n — open, by wldn-planner"
lacks "$out" "below its tip"; lacks "$out" "read at"
eq "$(crew events --json --since today | jq -r --arg id "$eid" '[.entries[] | select(.Id == $id)] | length')" "0"
# The entry arrives as its own commit, as the older crew pushes it.
git -C "$w" pull -q --rebase origin wldn/main
f=$w/runs/$box/$(date -u +%F).rec
[[ -e $f ]] || python3 -c 'import sys; sys.path.insert(0, sys.argv[1]); import record; print(record.DESCRIPTOR, end="")' "$CREW/plugin/lib" > "$f"
printf '\nId: %s\nAt: %s\nHost: %s\nBy: swb-1-conductor\nAct: unit.order\nOn: unit/a-drop\n' "$eid" "$(date -u +%FT%TZ)" "$box" >> "$f"
git -C "$w" add runs; git -C "$w" commit -qm "runs($box): unit.order unit/a-drop (swb-1-conductor)"$'\n\n'"Crew-Entry: $eid"; push_state "$w"
expect_ok crew events --json --since today
eq "$(jq -r --arg id "$eid" '.entries[] | select(.Id == $id) | [.Act, .By, (.On | join(" "))] | join(" ")' <<<"$out")" "unit.order swb-1-conductor unit/a-drop"
CREW_AGENT= crew plan drop "$n" "read at the tip" >/dev/null 2>&1
ok "an older crew's write in two steps is read at the tip, a proposal written after it read with nothing said of a read below the tip, and its entry printed once its own commit lands"

# A refused proposal is recorded naming its command, never the words typed in it. Each day's file is read on its own,
# as crew reads them: every one declares Entry, which one recsel over two days' files refuses as a duplicated set.
expect_fail '`unit add y "Typed ZQXA." --bolt nowhere`: no bolt nowhere in wldn/main' \
  crew plan propose "$(proposal 'Case: x' 'Do: unit add y "Typed ZQXA." --bolt nowhere')"
has "$(as mac-studio bash -c 'for f in "$HOME"/.local/state/crew/wldn/runs/*/*.rec; do recsel -t Entry -e "Act = '"'plan.propose'"'" -P Refused "$f"; done' | grep . | tail -1)" \
  '`unit add y`: no bolt nowhere in wldn/main'
[[ $(record_of mac-studio) != *ZQXA* ]] || fail "a refused proposal's entry holds typed text"
n=$(grep -c "^Refused:" <<<"$(record_of mac-studio)")
expect_fail "the planner changes the plan through a proposal: crew plan propose, not crew unit add" crew unit add d "Unit d." --repo switchboard-kit
eq "$(grep -c "^Refused:" <<<"$(record_of mac-studio)")" "$((n + 1))"
ok "a refused proposal and a refused direct write each leave a Refused entry holding nothing typed"

# A new unit resting on a record the kit's main on GitHub holds proposed is refused, nothing written and no card raised;
# once main holds it accepted, the same proposal is written.
wk=$T/kit-record; clone WilldanGroup/switchboard-kit "$wk"; mkdir -p "$wk/docs/adr"
printf -- '---\nstatus: proposed\n---\n# 1. A record\n\nThe kit decides something.\n' > "$wk/docs/adr/0001-a-record.md"
commit_all "$wk" "docs(adr): propose record 0001"; git -C "$wk" push -q origin HEAD:main
rests=$(proposal 'Case: The record decides it.' \
  'Do: unit add rests-on-a-record "A unit resting on a record." --repo switchboard-kit --source docs/adr/0001-a-record.md')
before=$(tip); : > "$CREW_TEST_LOG"
expect_fail "unit rests-on-a-record names record 0001 of switchboard-kit: switchboard-kit's main holds it proposed" crew plan propose "$rests"
has "$out" "crew refuses the proposal: it rests on records the user has not accepted."
eq "$(tip)" "$before"
lacks "$(calls)" "pendingyou post_request"
rewrite "$wk/docs/adr/0001-a-record.md" 's/^status: proposed$/status: accepted/'
commit_all "$wk" "docs(adr): accept record 0001"; git -C "$wk" push -q origin HEAD:main
expect_ok crew plan propose "$rests"
has "$out" "proposal $(last) is open"
CREW_AGENT= crew plan drop "$(last)" "the record's work waits" >/dev/null
ok "a proposal whose new unit rests on a proposed record is refused naming it, and is written once main holds it accepted"

# A new unit naming a Boom claim at a version Boom holds proposed is refused naming it, and one Boom can't answer for is
# refused in boom's words, nothing written and no card raised; once Boom holds it accepted, the same proposal is
# written. Boom is asked through its CLI in the kit's checkout on the drive's main-level host, where a stand-in boom
# answers each version with the status in $T/boom-status.
claim=a-bolt-meets-main-soon@a7ff7069f041
cat > "$T/hosts/$box/bin/boom" <<EOF
#!/usr/bin/env bash
printf '%s %s\n' "\$PWD" "\$*" >> "$T/boom-asked"
status=\$(cat "$T/boom-status")
[[ \$status != fail ]] || { echo "boom: refused: the claim \${2%@*} has no version \${2#*@}" >&2; exit 2; }
printf '{"format":"boom-show/2","claim":"%s","version":"%s","status":"%s"}\n' "\${2%@*}" "\${2#*@}" "\$status"
EOF
chmod +x "$T/hosts/$box/bin/boom"
echo proposed > "$T/boom-status"
claims=$(proposal 'Case: The claim decides it.' \
  "Do: unit add rests-on-a-claim \"A unit resting on a claim.\" --repo switchboard-kit --source $claim")
before=$(tip); : > "$CREW_TEST_LOG"
expect_fail "unit rests-on-a-claim names $claim: Boom holds it proposed" crew plan propose "$claims"
has "$out" "crew refuses the proposal: it rests on Boom claims that Boom does not hold accepted."
eq "$(tail -1 "$T/boom-asked")" "$k show $claim --json"
echo fail > "$T/boom-status"
expect_fail "unit rests-on-a-claim names $claim: Boom could not answer in switchboard-kit's checkout on $box: boom: refused: the claim a-bolt-meets-main-soon has no version a7ff7069f041" \
  crew plan propose "$claims"
eq "$(tip)" "$before"
lacks "$(calls)" "pendingyou post_request"
echo accepted > "$T/boom-status"
expect_ok crew plan propose "$claims"
has "$out" "proposal $(last) is open"
CREW_AGENT= crew plan drop "$(last)" "the claim's work waits" >/dev/null
ok "a proposal whose new unit names a Boom claim at a version Boom holds proposed, or can't answer for, is refused in its words, and is written once Boom holds it accepted"

# main-level "A unit queued in a Boom repository rests on a claim Boom holds accepted": switchboard-kit's main declares
# that it keeps its decisions in Boom, so the design agent's direct crew unit add there asks the stand-in boom each claim
# it names, refused before any write with no claim and with a version Boom holds proposed, and queued with one Boom holds
# accepted; a chore asks Boom nothing. The declaration leaves main again for the rest of the journey.
mkdir -p "$wk/.config"; printf 'repository = "switchboard-kit"\n' > "$wk/.config/boom.toml"
commit_all "$wk" "chore: keep its decisions in boom"; git -C "$wk" push -q origin HEAD:main; git -C "$k" fetch -q origin
echo proposed > "$T/boom-status"; : > "$T/boom-asked"
before=$(tip)
CREW_AGENT=wldn-design expect_fail "crew refuses the unit: switchboard-kit keeps its decisions in Boom, as its main's .config/boom.toml declares (repository switchboard-kit), so a unit of switchboard-kit names the accepted claim it comes from as <name>@<version>" \
  crew unit add boom-held "A unit of a Boom kit." --repo switchboard-kit --source "the person's words of 2026-12-14"
has "$out" "its sources name no claim at a version"
eq "$(cat "$T/boom-asked")" ""
CREW_AGENT=wldn-design expect_fail "  $claim: Boom holds it proposed" \
  crew unit add boom-held "A unit of a Boom kit." --repo switchboard-kit --source "$claim"
eq "$(cat "$T/boom-asked")" "$k show $claim --json"
eq "$(tip)" "$before"
echo accepted > "$T/boom-status"
CREW_AGENT=wldn-design expect_ok crew unit add boom-held "A unit of a Boom kit." --repo switchboard-kit --source "$claim"
eq "$(plan -t Unit -e "Unit = 'boom-held'" -P Source)" "$claim"
: > "$T/boom-asked"
CREW_AGENT=wldn-design expect_ok crew chore add boom-chore "A chore of a Boom kit." --repo switchboard-kit
eq "$(plan -t Unit -e "Unit = 'boom-chore'" -P Kind)" "chore"
eq "$(cat "$T/boom-asked")" ""
CREW_AGENT= crew unit drop boom-held "the Boom kit's work waits" >/dev/null
CREW_AGENT= crew chore drop boom-chore "the Boom kit's work waits" >/dev/null
git -C "$wk" rm -q .config/boom.toml; git -C "$wk" commit -qm "chore: keep its records again"; git -C "$wk" push -q origin HEAD:main
git -C "$k" fetch -q origin
ok "a direct crew unit add in a kit whose main declares it keeps its decisions in Boom asks Boom each claim it names and is refused before any write with none or one not accepted, and is queued with one accepted, while a chore asks Boom nothing"

# The user leaves a new unit out, approving directly and through the card's answers.
crew plan propose "$(proposal 'Case: Two units replace one.' 'Do: unit drop a-drop "Replaced."' \
  'Do: unit add b-keep "Kept." --bolt clears' 'Do: unit add c-clear "Cleared." --bolt clears' 'Do: unit order c-clear --first')" >/dev/null
n=$(last); before=$(tip)
expect_ok crew plan approve "$n" --clear c-clear
has "$out" "proposal $n is approved and applied, without c-clear"
eq "$(acts_since "$before")" "1"
eq "$(plan -t Unit -e "Bolt = 'clears'" -P Unit)" "b-keep"
eq "$(props -t Proposal -e "Proposal = $n" -P Cleared)" "c-clear"
has "$(git --git-dir "$ws" log -1 --format=%b "$(act_tip)")" "Left out: c-clear"
crew plan propose "$(proposal 'Case: Two more units.' 'Do: unit add f-1 "One." --bolt clears' 'Do: unit add f-2 "Two." --bolt clears')" >/dev/null
n=$(last)
expect_ok crew plan answer "$n" rows-1 add:f-1 --note "split f-1 in two later"
has "$out" "proposal $n is approved and applied, without f-2"
eq "$(tail -1 <<<"$out")" "The user's note beside the approval of proposal $n: \"split f-1 in two later\". Propose what it asks as a new proposal."
eq "$(plan -t Unit -e "Bolt = 'clears'" -P Unit | tail -1)" "f-1"
[[ ! -e $(home_of mac-studio)/.local/state/crew/cards/wldn/proposal/$n/answers.json ]] || fail "the answers stayed after the approval"
ok "an approval leaves the units the user cleared out, in one commit, and the card's answers apply it with its boxes as they stand"

# A unit from a signal: the route move is in the approval's commit.
sig=2026-10-06-standup/01-plans-are-checked
w=$T/wbc; clone WilldanGroup/willdan-blueprints "$w"; mkdir -p "$w/signals/${sig%/*}"
printf -- '---\nsignal: %s\nkind: ask\nwho: user\n---\n\nThe user wants plans checked before they run.\n\n> "check the plan first"\n' "$sig" > "$w/signals/$sig.md"
commit_all "$w" "signals: a capture"; git -C "$w" push -q origin main
crew plan propose "$(proposal 'Case: The user asked for it.' "Do: unit add plans-are-checked \"A plan is checked before it runs.\" --repo switchboard-kit --signal $sig")" >/dev/null
n=$(last); before=$(tip)
expect_ok crew plan approve "$n"
eq "$(git --git-dir "$ws" diff --name-only "$before" wldn/main | grep -v '^runs/')" $'moves.rec\nplan.rec\nproposals.rec'
git --git-dir "$ws" show wldn/main:moves.rec > "$T/moves.rec"
eq "$(recsel -t Move -e "Signal = '$sig'" -P Move,Target "$T/moves.rec")" $'route\nunit/plans-are-checked'
# The approval's one commit carries the entries of the acts it holds, each named in its trailers, and no entry's own
# commit follows it for them (an-act-carries-its-entry-in-its-own-commit, Decision 3).
act=$(act_tip)
added=$(git --git-dir "$ws" diff "$act^" "$act" -- runs/mac-studio/)
eq "$(sed -n 's/^+Act: //p' <<<"$added" | sort | paste -sd ' ' -)" "plan.approve signal.move unit.add"
named=$(git --git-dir "$ws" log -1 --format='%(trailers:key=Crew-Entry,valueonly)' "$act" | grep .)
eq "$(sed -n 's/^+Id: //p' <<<"$added" | sort)" "$(sort <<<"$named")"
lacks "$(git --git-dir "$ws" log --format=%B --grep='^runs(' "$act..wldn/main")" "$(head -1 <<<"$named")"
for id in $named; do
  [[ -z $(git --git-dir "$ws" log --format=%B --grep='^runs(' "$act..wldn/main" | grep -F "Crew-Entry: $id") ]] || fail "entry $id has a commit of its own after the approval's"
done
ok "a unit from a signal is added with its route move, in the approval's commit, which carries and names the approval's, the add's and the move's entries"

# A move of launched work out of its bolt is refused at the proposal, naming its place and the drop and add that would
# do it: nothing is written and no card raised.
before=$(tip); : > "$CREW_TEST_LOG"
expect_fail "unit zone-first is launched as Flume place zone-first on bolt/tenant-environments (request 5), whose base and order are fixed at its launch, so it is not moved to console-pages: drop it (crew unit drop zone-first) and add it again as it should be (crew unit add)" \
  crew plan propose "$(proposal 'Case: It belongs with the console.' 'Do: unit move zone-first console-pages')"
eq "$(tip)" "$before"
lacks "$(calls)" "pendingyou post_request"
ok "a proposal moving launched work out of its bolt is refused naming the drop and add, and writes nothing"

# The planner proposes amending a unit in code and one in verify, each launched in a place; the approval records each
# amendment with its unit and appends a message of each one's place with its new words and the planner's case, and
# drops, launches and retries nothing (an-amendment-never-drops-a-live-place).
crew plan propose "$(proposal 'Case: The deploy should fail on a warning as well.' \
  'Do: unit amend the-deploy-names-its-host-tenant "The deploy writes the host tenant, and fails on a warning."' \
  'Do: unit amend in-verify "in-verify reads its intent from the plan"')" >/dev/null
n=$(last)
expect_ok crew plan proposed "$n"
has "$out" "   Intent, as it stands: The deploy writes the host tenant."
has "$out" "**Amend unit \`in-verify\`** in bolt \`tenant-environments\` (started), now in verify"
was=$(plan -t Unit -e "Unit = 'in-verify'" -P Intent)
asked=$(requests -e "Act = 'drop' || Act = 'launch' || Act = 'retry'" -P Request | grep -c .)
before=$(tip)
expect_ok crew plan approve "$n"
eq "$(acts_since "$before")" "1"
eq "$(git --git-dir "$ws" diff --name-only "$before" wldn/main | grep -v '^runs/')" $'plan.rec\nproposals.rec\nrequests.rec'
eq "$(requests -e "Act = 'message'" -P Work,Of | row)" "unit/the-deploy-names-its-host-tenant 2 unit/in-verify 4"
eq "$(requests -e "Act = 'drop' || Act = 'launch' || Act = 'retry'" -P Request | grep -c .)" "$asked"
words=$(requests -e "Act = 'message' && Work = 'unit/in-verify'" -P Words)
has "$words" "[crew] This unit's words were amended by proposal $n. Its words are now: in-verify reads its intent from the plan. They were: $was"
has "$words" "The planner's case, as the user approved it: The deploy should fail on a warning as well."
eq "$(plan -t Unit -e "Unit = 'in-verify'" -P Intent,Was,Amended | row)" "in-verify reads its intent from the plan $was proposal/$n"
eq "$(launches)" ""
ok "an approved amendment of units launched in places records each with its unit and tells each one's place by a message with its new words and the planner's case, dropping nothing and starting no agent"

# The user amends a launched unit directly: its place is told the user's words.
unset CREW_AGENT
before=$(tip)
expect_ok crew unit amend in-verify "in-verify reads its intent from the plan, once."
eq "$(acts_since "$before")" "1"
eq "$(plan -t Unit -e "Unit = 'in-verify'" -P Intent)" "in-verify reads its intent from the plan, once."
has "$(requests -e "Act = 'message' && Work = 'unit/in-verify'" -P Words | tail -1)" \
  "[crew] This unit's words were amended by the user. Its words are now: in-verify reads its intent from the plan, once. They were: in-verify reads its intent from the plan."
eq "$(requests -e "Act = 'retry' && Work = 'unit/in-verify'" -P Request)" ""
ok "the user's own amendment of a launched unit tells its place the user's words"

# Two writes race on the branch: the user on mac-studio moves a unit while the user on the box splits another.
before=$(tip)
race WilldanGroup/crew-state chuck-herdr-alpha "" unit split queued-one "Later work, first." --into queued-rest "Later work, the rest."
expect_ok crew unit move a-plan-only-deploy-is-checked console-pages
[[ ! -f $T/race ]] || fail "the competing write never ran"
eq "$(git --git-dir "$ws" log --format='%s' "$before"..wldn/main | grep -v '^runs' | head -2)" \
  "plan(console-pages): move a-plan-only-deploy-is-checked from deploy-checks ($me@mac-studio)"$'\n'"plan(deploy-checks): split queued-one into queued-rest ($me@chuck-herdr-alpha)"
eq "$(git --git-dir "$ws" rev-list --merges wldn/main | wc -l | tr -d ' ')" "0"
race WilldanGroup/crew-state chuck-herdr-alpha "" unit drop b-keep "the portal does it"
expect_fail "no unit b-keep in wldn/main of WilldanGroup/crew-state" crew unit move b-keep console-pages
has "$out" "$(git --git-dir "$ws" log -1 --format='%h %s' "$(act_tip)") removed it"
eq "$(git -C "$(home_of mac-studio)/.cache/crew/git/WilldanGroup/crew-state.git" rev-parse --is-bare-repository)" "true"
ok "two racing writes both land, one after the other, never merged; a write whose unit was dropped meanwhile is refused, naming that commit"

# Two repositories renamed on their forge once their work is finished (record 0060's order): atlas-kit's bolt landed and
# its fix of main landed, breadboard-kit's bolt and fix dropped, and each removed from every drive's repos in every
# host's teams file; the user
# renames the first at a shell, the planner's own run is refused, and the planner proposes the second, which the user
# approves.
a=$(kit $box willdan atlas-kit)
expect_ok crew bolt new atlas-pages "The atlas has pages." --repo atlas-kit
expect_ok crew unit add an-atlas-page "The atlas has a page." --bolt atlas-pages
expect_ok crew main fix atlas-kit red-build "The build is red."
runner_writes $box "$(request_of fix/main/atlas-kit/red-build)" "$T/flume/main--red-build" "$(landed_status "$T/flume/main--red-build" "$(git -C "$a" rev-parse main)")"
mkdir -p "$a/openspec/changes/archive/2026-11-07-an-atlas-page"; echo "# an-atlas-page" > "$a/openspec/changes/archive/2026-11-07-an-atlas-page/proposal.md"
commit_all "$a" "chore(openspec): archive an-atlas-page"; push "$a"
expect_ok crew bolt land atlas-pages
expect_ok crew bolt new boards "Boards are listed." --repo breadboard-kit
expect_ok crew main fix breadboard-kit red-tests "The tests are red."
expect_ok crew main fix breadboard-kit red-tests --drop
expect_ok crew bolt drop boards "breadboard-kit is renamed first"
edit teams "for p in d['drives']:
    p['repos'] = [r for r in p['repos'] if r not in ('WilldanGroup/atlas-kit', 'WilldanGroup/breadboard-kit')]"
before=$(tip)
expect_ok crew kit rename atlas-kit atlas
eq "$(tail -1 <<<"$out")" "atlas-kit is atlas in wldn's records: 3 records renamed"
eq "$(acts_since "$before")" "1"
eq "$(git --git-dir "$ws" log -1 --format=%s "$(act_tip)")" "plan(kit): rename atlas-kit atlas ($me@mac-studio)"
eq "$(requests -e "Act = 'launch' && Work = 'fix/main/atlas/red-build'" -P Repo) $(requests -e "Work = 'fix/main/atlas-kit/red-build'" -c)" "atlas 0"
# Every day's file is read, each on its own: the land and the rename can fall either side of midnight UTC.
eq "$(for f in $(git --git-dir "$ws" ls-tree --name-only wldn/main runs/mac-studio/); do
  git --git-dir "$ws" show "wldn/main:$f" | recsel -t Entry -e "Act = 'bolt.land' && On = 'bolt/atlas-pages'" -P Repo; done)" "atlas"
eq "$(field mac-studio bolt.land Repo bolt/atlas-pages)" "atlas-kit"
eq "$(field mac-studio kit.rename From kit/atlas) $(field mac-studio kit.rename Repo kit/atlas) $(field mac-studio kit.rename Count kit/atlas)" \
  "kit/atlas-kit atlas 3"
CREW_AGENT=wldn-planner expect_fail "the planner changes the plan through a proposal: crew plan propose, not crew kit rename" \
  crew kit rename breadboard-kit breadboard
ok "the user's crew kit rename of a repository whose work is finished renames its request and landing on the branch in one commit with its kit.rename entry, the host's own run record as written, and the planner's own run is refused, naming crew plan propose"

export CREW_AGENT=wldn-planner
: > "$CREW_TEST_LOG"
expect_ok crew plan propose "$(proposal 'Case: breadboard-kit is breadboard on its forge, its work finished.' 'Do: kit rename breadboard-kit breadboard')"
n=$(last)
has "$out" "proposal $n is open, waiting on the user"
has "$out" "card proposal/$n: req_stub-"
has "$(calls)" "RENAME KIT"
eq "$(requests -e "Work = 'fix/main/breadboard-kit/red-tests'" -c)" "2"
before=$(tip)
CREW_AGENT= expect_ok crew plan approve "$n"
eq "$(acts_since "$before")" "1"
eq "$(requests -e "Work = 'fix/main/breadboard/red-tests'" -c) $(requests -e "Work = 'fix/main/breadboard-kit/red-tests'" -c)" "2 0"
eq "$(field mac-studio kit.rename From kit/breadboard)" "kit/breadboard-kit proposal/$n"
unset CREW_AGENT
ok "a proposal holding a rename is checked, its card drawing the rename, and the user's approval renames the repository's records in its one commit"

# madswan and swancloud share afterthought/crew-state, each on its own branch: neither is replayed for the other.
blueprints afterthought/blueprints >/dev/null; blueprints agentplot/blueprints >/dev/null; as=$(remote afterthought/crew-state)
crew state init madswan >/dev/null; HOST=$box crew state init swancloud >/dev/null
greeting=2026-10-06-standup/01-a-greeting
w=$T/abs; clone afterthought/blueprints "$w"; mkdir -p "$w/signals/${greeting%/*}"; printf -- '---\nsignal: %s\n---\n' "$greeting" > "$w/signals/$greeting.md"
commit_all "$w" "signals: a capture"; git -C "$w" push -q origin main
printf '#!/usr/bin/env bash\nwhile read -r old new ref; do echo "$ref" >> "$CREW_TEST_ROOT/pushes"; done\n' > "$as/hooks/post-receive"
chmod +x "$as/hooks/post-receive"; : > "$T/pushes"
race afterthought/crew-state chuck-herdr-alpha swancloud-design signal move "$greeting" drop --reason "a greeting" --label swancloud
expect_ok crew bolt new drive-loop "The loop runs." --repo flywheel-next --label madswan
[[ ! -f $T/race ]] || fail "swancloud's write never ran"
eq "$(sort "$T/pushes" | uniq -c | awk '{print $1, $2}')" $'1 refs/heads/madswan/main\n1 refs/heads/swancloud/main'
eq "$(git -C "$(home_of mac-studio)/.cache/crew/git/afterthought/crew-state.git" for-each-ref --format='%(refname)' refs/crew/)" "refs/crew/madswan/main"
ok "two drives in one repository write at the same moment, each pushing its write with its entry in one commit, neither replayed for the other nor fetching its branch"

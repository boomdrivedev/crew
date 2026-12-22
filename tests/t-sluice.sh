# A kit merges and lands only through sluice (teams.5, record 0026): crew starts a bolt reading neither the kit's
# policy nor the host's sluice, its base place's launch asked of the runner whatever the kit's .config/sluice.toml
# says, since the bolt's branch is Flume's to have sluice make (crew-lands-each-bolt-through-flumes-base-place,
# Decision 3); a unit's and a fix's place on a started bolt merge into it only as Flume's submissions to sluice, crew
# fix having no --merge since crew merges nothing, and crew reads each merged from the runner's records and the bolt's
# verification from the runner's report of its work's landing at its head (crew record 0056 points 1 and 4); and crew's
# own policy requires its check-static and check-fast tasks of every branch it names, a bolt, main and teamless/deneb,
# run open and taking no replay, so its fast tier runs in its gates and no slow tier does (the person's word
# of 2026-12-18, the user's of 2026-12-03), and counts on every branch the runs of deneb as sessions and of its pool as
# forge, and no other, check-fast kept on the hosts (tests.5, tests.10; sluice record 0125, D22). Each
# scenario of the bolt-teams spec on merging; which table and checks a policy names for a bolt branch is a logic case
# (tests/py/test_kit.py).
# Reads: .config/sluice.toml
. "${TESTS:?run crew tests through tests/run, which puts stub herdr, ssh and claude first}/lib.sh" || exit 2
bolt_world
box=chuck-herdr-alpha
export CREW_LABEL=wrnl
flume_world
crew bolt new tenant-environments "Tenants hold environments." --repo switchboard-kit >/dev/null
for u in a b; do crew unit add $u "Unit $u." --bolt tenant-environments >/dev/null; done
held() { git --git-dir "$(remote WrenleyGroup/crew-state)" show wrnl/main:plan.rec | recsel -t Bolt -e "Bolt = 'tenant-environments'" -P Path; }

git -C "$k" rm -q .config/sluice.toml; commit_all "$k" "chore: no policy"; push "$k"
: > "$CREW_TEST_LOG"
expect_ok crew bolt start tenant-environments
has "$out" "tenant-environments's base place, bolt/tenant-environments, is asked of the runner (request 1)"
eq "$(held)" "flume"
git --git-dir "$(remote WrenleyGroup/switchboard-kit)" rev-parse --verify -q bolt/tenant-environments >/dev/null && fail "the start made the bolt's branch"
! grep -qE " (sluice|ssh) " "$CREW_TEST_LOG" || fail "the start read a policy or a sluice: $(grep -E " (sluice|ssh) " "$CREW_TEST_LOG")"
ok "a bolt is started reading neither the kit's policy nor a sluice, its base place asked of the runner and no branch made"

# fix_lands <bolt> <name> <file>: what Flume does with a launched fix once its code has delivered, as flume_lands does
# with a unit or chore: its place, cut from the bolt on GitHub, commits the fix and submits it to the bolt through
# sluice, which lands it there as a merge commit carrying its verdict; then the runner on the box carries Flume's
# status of the place, landed at the bolt's new head
fix_lands() {
  local p=$T/flume/fix--$1--$2 head
  git -C "$k" fetch -q origin
  git -C "$k" worktree add -q -b "fix/$1/$2" "$p" "origin/bolt/$1"
  git -C "$p" branch -q --set-upstream-to "origin/bolt/$1"
  echo fixed > "$p/$3"; git -C "$p" add "$3"; git -C "$p" commit -qm "fix($2): $2"
  merge_as flume "$p" "bolt/$1" || fail "fix $2's submission to bolt/$1 failed"
  git -C "$k" fetch -q origin; head=$(git -C "$k" rev-parse "origin/bolt/$1")
  git -C "$k" worktree remove --force "$p"
  runner_writes $box "$(request_of "fix/$1/$2")" "$p" "$(landed_status "$p" "$head")"
}
landed() { git --git-dir "$(remote WrenleyGroup/switchboard-kit)" log -1 --format='%an %s%n%(trailers:key=Sluice-Result,valueonly)' bolt/tenant-environments | grep .; }
mkdir -p "$k/.config"; printf '[branches."bolt/*"]\nrequired = ["#check-full"]\nremote = "origin"\n' > "$k/.config/sluice.toml"
commit_all "$k" "chore: a policy for bolts"; push "$k"
base_made $box tenant-environments
flume_lands $box unit a tenant-environments
eq "$(landed)" $'sluice chore(land): #1 unit/a\npassed (stub)'
eq "$(stage a)" "merged"
expect_ok crew fix tenant-environments edge-sign-in "The edge sign-in answers an object."
expect_fail "unrecognized arguments: --merge" crew fix tenant-environments edge-sign-in --merge
fix_lands tenant-environments edge-sign-in sign-in
eq "$(landed)" $'sluice chore(land): #2 fix/tenant-environments/edge-sign-in\npassed (stub)'
expect_ok crew bolts tenant-environments --json
eq "$(jq -r '.drives[0].plans[0].bolts[0] | "\(.fixes[0].fix) \(.fixes[0].merged) \(.verification.state)"' <<<"$out")" \
  "fix/tenant-environments/edge-sign-in true green"
eq "$(jq -r '.drives[0].plans[0].bolts[0] | "\(.verification.state), \(.verification.said)"' <<<"$out")" \
  "green, its head $(git -C "$k" rev-parse origin/bolt/tenant-environments | cut -c1-7) is tenant-environments--edge-sign-in's landing, as the runner reports it"
ok "a unit's and a fix's merge into a started bolt is Flume's submission to sluice, crew merging nothing, and crew reads each merged and the bolt's verification from the runner's report of its work's landing at its head"

policy() { python3 -c 'import sys, tomllib; sys.path.insert(0, sys.argv[1]); import kit
text = open(sys.argv[2]).read(); b = tomllib.loads(text)["branches"]
p = tomllib.loads(text); s = p["signers"]
print(p["executor"]["kind"], kit.bolt_checks(text, "crew"), sorted(b), sorted(set(map(tuple, (t["required"] for t in b.values())))), sorted(s), s["sessions"]["ssh"].split()[0], sorted(set(map(tuple, (t["trust"] for t in b.values())))), s["forge"]["github"]["workflow"], s["forge"]["github"]["ref"], p["place"])' "$CREW/plugin/lib" "$CREW/.config/sluice.toml"; }
eq "$(policy)" "open ['#check-static', '#check-fast'] ['bolt/*', 'main', 'teamless/deneb'] [('#check-static', '#check-fast')] ['forge', 'sessions'] deneb [('sessions', 'forge')] .github/workflows/sluice.yml refs/heads/main {'#check-fast': ['hosts']}"
ok "crew's own policy requires its check-static and check-fast tasks of a bolt, of main and of teamless/deneb, run open, counting on every branch the runs deneb signs as sessions and its pool's workflow on main signs as forge, keeps check-fast on the hosts, and takes no replay"

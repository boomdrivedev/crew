# Every brief prints for its drive's main level with no token left unfilled, standing or on-demand, and none for a team,
# a dispatcher or a retired role (Decision 2 of the-team-machinery-leaves); what the teams file gives a drive reaches
# its briefs: each role's session and account, its main level's host's checkouts and folders, a runner host's kept
# repositories, whether the host is a Mac, and how the drive runs each role. What a brief says is kept by those who
# write and review it, and no case here pins its words (the family's principle 16, no check reads Markdown).
# Reads: plugin/roles/
. "${TESTS:?run crew tests through tests/run, which puts stub herdr, ssh and claude first}/lib.sh" || exit 2
world
# wrnl's plan names three kits, which its main level's host, the box, keeps (Decision 3 of the-team-machinery-leaves).
blueprints WrenleyGroup/wrenley-blueprints >/dev/null; crew state init wrnl >/dev/null
for k in atlas breadboard switchboard; do crew bolt new "$k-work" "Work in $k-kit." --repo "$k-kit" --label wrnl >/dev/null; done
for role in conductor ops construct coder verify dispatcher fable; do
  expect_fail "no definition '$role' for a main level. definitions: design planner main-ops operator reviewer" crewpy brief wrnl $role
done
expect_fail "no drive 'swb-1'. drives: wrnl madswan swancloud" crewpy brief swb-1 planner
for gone in fable explorer verifier conductor ops dispatcher construct coder verify; do
  [[ ! -e $CREW/plugin/roles/$gone.md ]] || fail "the retired role $gone is still there"
done
ok "no brief prints for a team, a dispatcher or a retired role"

unfilled() { [[ $out =~ \{\{[A-Z_]+\}\} ]] && fail "roles/$1.md left ${BASH_REMATCH[0]} unfilled${2:+ $2}"; return 0; }
for role in design planner main-ops operator reviewer; do
  expect_ok crewpy brief wrnl $role; unfilled $role
  echo "$role: $(wc -c <<<"$out" | tr -d ' ') characters"
done
ok "every main-level brief prints for wrnl with no unfilled token"

# Each role's session is named with the account the drive's `accounts` gives the role (record 0064), read from the
# teams file alone: wrnl's every role in wrnl-3 on credits; with its planner and reviewer on ia in wrnl-1, those two
# there on ia.
for r in design planner ops operator reviewer; do has "$out" "\`wrnl-$r\` in session wrnl-3 (account credits)"; done
edit teams "$(part wrnl)['roles'] = {'planner': {'session': 'wrnl-1'}}; $(part wrnl)['accounts'].update(planner='ia', reviewer='ia')"
expect_ok crewpy brief wrnl design
for r in planner reviewer; do has "$out" "\`wrnl-$r\` in session wrnl-1 (account ia)"; done
for r in design ops operator; do has "$out" "\`wrnl-$r\` in session wrnl-3 (account credits)"; done
fixtures
ok "a brief names each role's session with the account the drive's accounts gives it"

# A brief names the checkouts its main level's host keeps, with their folders (Decision 7 of
# a-kept-repositorys-folder-is-the-runners-container).
w=$(space chuck-herdr-alpha wrenley)
expect_ok crewpy brief wrnl design
for at in "$w/wrenley-blueprints/main" "$w/wrenley-blueprints" "$w/atlas-kit/main" "$w/atlas-kit"; do has "$out" "\`$at\`"; done
ok "a brief names its main level's host's checkouts and folders"

# No brief names a fleet's checkout (record 0071): the operator's, on a Mac that keeps swancloud and on a box, prints
# every token filled and names no swancloud checkout or folder and no fleet's domain.
for at in mac-studio:madswan chuck-herdr-alpha:wrnl; do
  HOST=${at%%:*} expect_ok crewpy brief "${at#*:}" operator; unfilled operator "built on ${at%%:*}"
  lacks "$out" "$(space mac-studio madswan)/swancloud"; lacks "$out" "crew-teams.nix"; lacks "$out" "dev.swancloud.net"
done
has "$out" "chuck-herdr-alpha is a box: give the user the site they pick as its whole URL, as \`crew sites\` shows it, in one line, and say it opens from their Mac."
ok "the operator's brief names no fleet's checkout, folder or domain, on a Mac or a box"

# Whether the host the brief is built on is a Mac is read from the teams file's hosts (teams.10): on a Mac the operator
# gives a site as its whole URL in one line, and on a box says too that it opens from the user's Mac.
link="Give the user the site they pick as its whole URL, as \`crew sites\` shows it, in one line."
expect_ok crewpy brief wrnl operator; has "$out" "$link"; lacks "$out" "opens from their Mac"; lacks "$out" "terminal-browser"
HOST=chuck-herdr-alpha expect_ok crewpy brief wrnl operator; lacks "$out" "$link"; has "$out" "and say it opens from their Mac."
ok "the operator gives a site as its whole URL in one line, and on a box says it opens from the user's Mac"

# How a main-level role's work reaches it follows its drive's `runs` (design Decision 9): an on-demand role's brief names
# crew role start and end, a standing one's neither, and every brief fills for a drive running all five on-demand.
for role in design planner reviewer main-ops operator; do
  expect_ok crewpy brief wrnl $role; lacks "$out" "$CREW/plugin/bin/crew role start"
done
for r in design planner reviewer ops operator; do role_runs wrnl $r on-demand; done
for role in design planner reviewer main-ops operator; do
  expect_ok crewpy brief wrnl $role; unfilled $role "for a drive running all five on-demand"
  has "$out" "$CREW/plugin/bin/crew role start"; has "$out" "$CREW/plugin/bin/crew role end"
done
for r in design planner reviewer ops operator; do role_runs wrnl $r standing; done
ok "a brief names crew role start and end where its drive runs the role on-demand, and not where it stands, every brief filled for a drive running all five on-demand"

expect_ok crewpy brief wrnl planner
has "$out" "Approval replaces the intent and reaches the unit's work, and never drops its place"
has "$out" "crew raises its card, \`cancel/<name>\`, in your name, asking the user to cancel its place or keep it"
ok "the planner's brief says an amendment never drops a live place and a drop of one waits on the user's cancel card"
has "$out" "told by plugin-openspec's \`change-or-fix\` skill"; lacks "$out" "does the work change what a spec says must be true"
ok "the planner's brief sends the planner to the change-or-fix skill for a unit, a fix or a chore, and keeps no copy of its rule"
has "$out" "A batch read with notes holds every bolt its changes are in from landing, on proof or on a send"
has "$out" "answer batch/<n> \"<what you did with them>\" --label wrnl"
ok "the planner's brief says a batch read with notes holds its bolts until the planner answers its notes"

expect_ok crewpy brief wrnl main-ops
has "$out" "run the row's \`done\` or \`decline\` command, \`crew ops settle\`"
has "$out" "has no card until the step is done"; has "$out" "One card asks a step however many hosts wait on it"
lacks "$out" "--ticked"
has "$out" "its row leaves once GitHub's main holds it"; has "$out" "comes back on the card in their words for the user's next send"
ok "main-level ops's brief says a deploy waiting on the user's step has no card until the step is done, one card asks a step however many hosts wait on it, and the user's answer on it is crew ops settle; and that a fix of main leaves its row only once GitHub's main holds it, a stopped land coming back on the card"

# A runner host's teams file names its kept repositories (record 0061; Decision 7 of
# a-kept-repositorys-folder-is-the-runners-container): built there, the design agent's brief names its blueprints
# checkout and each kit's at the runner's view with the runner's container as its folder, and names not the drive's own
# folder for them.
blueprints afterthought/blueprints >/dev/null; blueprints agentplot/blueprints >/dev/null; crew state init madswan >/dev/null
crew bolt new crew-work "Work in crew." --repo crew --label madswan >/dev/null
r=/Users/chuck/.local/share/flywheel/repositories; v=/Users/chuck/Code/boomdrive
tf=$(home_of mac-studio)/.config/crew/teams.json
jq --arg r "$r" --arg v "$v" '.repositories = ({} | reduce ("afterthought/blueprints", "agentplot/crew", "afterthought/swancloud") as $a
  (.; .[$a] = {dir: "\($r)/\($a)", checkout: "\($v)/\($a)"}))' "$tf" > "$tf.new" && mv "$tf.new" "$tf"
expect_ok crewpy brief madswan design; unfilled design "on a runner host"
for at in "$v/afterthought/blueprints" "$r/afterthought/blueprints" "$v/agentplot/crew" "$r/agentplot/crew"; do has "$out" "\`$at\`"; done
lacks "$out" "$(space mac-studio madswan)"
expect_ok crewpy brief madswan operator; unfilled operator "on a runner host"
lacks "$out" "afterthought/swancloud"
teams_json mac-studio > "$tf"
ok "on a runner host the design agent's brief names the teams file's checkouts with the folders it gives, and the operator's names no fleet's"

# The design agent's brief names the drive's repositories that keep their decisions in Boom (main-level "The design
# agent's brief names the repositories that keep their decisions in Boom", Decision 4 of
# crews-design-role-keeps-each-decision-in-boom), read in each kept kit's checkout on the box at origin/main as it last
# fetched it: none yet while no kit's declares it, and atlas-kit once its origin/main holds .config/boom.toml; and it
# says how a repository moves into Boom, and to put Boom's waiting batches on the claims card.
for k in atlas-kit breadboard-kit switchboard-kit; do kit chuck-herdr-alpha wrenley $k >/dev/null; done
expect_ok crewpy brief wrnl design; unfilled design
has "$out" "keep their decisions in Boom, as each one's main declares in its \`.config/boom.toml\`: none yet: no repository of the drive keeps its decisions in Boom yet"
for want in "boom import adr" "boom import rules" "boom-import-drafts/2" "crew claims" "claims/waiting" \
  "declares it in \`.config/boom.toml\` with the one line \`repository = \"<name>\"\`" "boom propose" "--amends <the version it amends>" \
  "--source <name>@<version>"; do
  has "$out" "$want"
done
a=$w/atlas-kit/main
mkdir -p "$a/.config"; printf 'repository = "atlas-kit"\n' > "$a/.config/boom.toml"
git -C "$a" add .config/boom.toml; git -C "$a" commit -qm "chore: keep its decisions in boom"; git -C "$a" push -q origin HEAD:main
expect_ok crewpy brief wrnl design; unfilled design
has "$out" "\`.config/boom.toml\`: \`atlas-kit\` (Boom's repository \`atlas-kit\`); every other keeps its decision records in \`docs/adr/\`"
expect_ok crewpy brief wrnl planner
lacks "$out" "Boom's repository"
ok "the design agent's brief names each kept kit whose origin/main declares it keeps its decisions in Boom, or none yet, and says how a repository moves into Boom and that Boom's waiting batches go on the claims card"

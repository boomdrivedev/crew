# crew's word for a body of work is drive (Boomdrive record 0028; the design of crews-partition-is-a-drive, Decision
# 8): crew's command, plugin and module hold "partition" in no case, but for a Python .partition( or .rpartition( call
# and a former key quoted as one, `partition` or `partitions`, and the runner's own key where the runner's module
# (nix/modules/runner/) writes it, bound (`partitions =`) or read (`.partitions`): that key is the runner's file's, and
# no key of that file changes. And crew names no fleet and no tool it does not run (record 0071, code.12): crew's
# command, plugin and module, but crew's mod's own cases under plugin/tests/, hold neither "swancloud" nor "devurl"
# nor "plannotator", in any case, crew's flake and module (flake.nix, nix/modules/ and nix/packages/) read as a case
# of their own before crew's command and plugin. Each check lists each offending file and line and fails once, having
# first found its words, and only them, in a scratch file of its own. It reads no Markdown file, a
# brief or a skill under plugin/ among them, and none of README, CLAUDE.md, openspec's configuration or its specs: what
# those say is kept by those who write and review them (the family's principle 16, no check reads Markdown). tests/,
# nix/tests/, the records, the rules, the explorations and openspec/changes/ are outside it: tests hold the former
# shapes and the fleet's names on purpose, and the rest is dated or the design agent's.
# Reads: plugin/ nix/modules/ nix/packages/ flake.nix
. "${TESTS:?run crew tests through tests/run, which puts stub herdr, ssh and claude first}/lib.sh" || exit 2

# said <word> <allowed> <path>...: how many files it read, on its first line, then each file:line holding the word,
# a regular expression read in any case, every use allowed (a regular expression, or nothing) taken out of the line
# first; a file that is not text, or is Markdown, is not read, nor one under a folder named in SKIPPED (by its path)
said() {
  python3 - "$@" <<'EOF'
import os, re, sys
WORD = re.compile(sys.argv[1], re.I)
ALLOWED = re.compile(sys.argv[2]) if sys.argv[2] else None
SKIP = {"__pycache__", "node_modules", ".venv"}
SKIPPED = [p.rstrip("/") for p in os.environ.get("SKIPPED", "").split() if p]

def files(top):
    if os.path.isfile(top):
        yield top
    for d, dirs, fs in os.walk(top):
        dirs[:] = sorted(x for x in dirs if x not in SKIP and os.path.join(d, x) not in SKIPPED)
        yield from (os.path.join(d, f) for f in sorted(fs))

read, hits = 0, []
for top in sys.argv[3:]:
    for f in files(top):
        if f.endswith(".md"):
            continue
        try:
            text = open(f, encoding="utf-8").read()
        except (UnicodeDecodeError, OSError):
            continue
        read += 1
        hits += [f"{f}:{n}: {line.strip()[:160]}" for n, line in enumerate(text.splitlines(), 1)
                 if WORD.search(ALLOWED.sub("", line) if ALLOWED else line)]
print(read)
print("\n".join(hits))
EOF
}
partition() { said partition '\.r?partition\(|`partitions?`' "$@"; }
runners() { said partition '\.r?partition\(|`partitions?`|\bpartitions =|\.partitions\b' "$@"; }
fleet() { SKIPPED=plugin/tests said 'swancloud|devurl|plannotator' '' "$@"; }

# The check finds the word and nothing it allows: a line naming a partition, a str.partition call, an rpartition
# call and a former key quoted as one, of which only the first is named; a Markdown file beside it is not read.
mkdir -p "$T/word"
printf '%s\n' 'A partition is a drive.' 'head, _, rest = line.partition(" ")' 'a, _, b = s.rpartition("/")' \
  'no `partitions` key and no `partition`' 'Partitions too.' > "$T/word/sample.txt"
echo 'A partition in a page.' > "$T/word/page.md"
out=$(partition "$T/word")
eq "$out" "1"$'\n'"$T/word/sample.txt:1: A partition is a drive."$'\n'"$T/word/sample.txt:5: Partitions too."
ok "the check names a line that holds the word in any case, and none that holds only a .partition( or .rpartition( call or a quoted former key, and reads no Markdown file"

# The runner's module may write the runner's own key, bound and read, and nothing else of the word; crew's other code
# may not write it at all.
mkdir -p "$T/runner"
printf '%s\n' 'partitions =' '&& written.partitions == [ ]' "A partition's key is made on the host." \
  > "$T/runner/options.nix"
out=$(runners "$T/runner")
eq "$out" "1"$'\n'"$T/runner/options.nix:3: A partition's key is made on the host."
out=$(partition "$T/runner")
eq "$out" "1"$'\n'"$T/runner/options.nix:1: partitions ="$'\n'"$T/runner/options.nix:2: && written.partitions == [ ]"$'\n'"$T/runner/options.nix:3: A partition's key is made on the host."
ok "in the runner's module the check names a line naming a partition and none binding or reading the runner's own key, which it names in crew's other code"

# host-configuration, "The check finds the words": a scratch file holding a fleet's name on one line and its tool's on
# another, beside a Markdown file holding the reading tool crew no longer runs, names both lines and not the Markdown.
mkdir -p "$T/fleet"
printf '%s\n' "Swancloud's timer moves it." 'the URL crew sites shows' 'devurl names it' > "$T/fleet/sample.txt"
echo 'Open it in plannotator.' > "$T/fleet/page.md"
out=$(fleet "$T/fleet")
eq "$out" "1"$'\n'"$T/fleet/sample.txt:1: Swancloud's timer moves it."$'\n'"$T/fleet/sample.txt:3: devurl names it"
ok "the fleet's check names each line holding swancloud, devurl or plannotator in any case, and reads no Markdown file"

cd "$CREW" || fail "no crew checkout at $CREW"
out=$(SKIPPED=nix/modules/runner partition plugin nix/modules nix/packages flake.nix)
n=$(head -n 1 <<<"$out"); hits=$(tail -n +2 <<<"$out")
(( n > 0 )) || fail "the check read no file of crew's"
[[ -z $hits ]] || fail "crew's text says partition where crew's word is drive (Boomdrive record 0028), at:"$'\n'"$hits"
ok "crew's command, plugin and module, $n files, say drive: no partition but a .partition( call and a former key quoted as one"

out=$(runners nix/modules/runner)
n=$(head -n 1 <<<"$out"); hits=$(tail -n +2 <<<"$out")
(( n > 0 )) || fail "the check read no file of the runner's module"
[[ -z $hits ]] || fail "the runner's module says partition where crew's word is drive (Boomdrive record 0028), at:"$'\n'"$hits"
ok "the runner's module, $n files, says drive: no partition but its own key bound or read and a former key quoted as one"

# host-configuration, "crew's own code": crew's flake and module, then crew's command and plugin, each name no fleet
# and no tool crew does not run, each case skipping no file but crew's mod's own cases and allowing no use of the words.
out=$(fleet flake.nix nix/modules nix/packages)
n=$(head -n 1 <<<"$out"); hits=$(tail -n +2 <<<"$out")
(( n > 0 )) || fail "the fleet's check read no file of crew's flake and module"
[[ -z $hits ]] || fail "crew's flake and module name a fleet or a tool crew does not run (record 0071, code.12), at:"$'\n'"$hits"
ok "crew's flake and module, $n files, name no swancloud, devurl or plannotator"

out=$(fleet plugin)
n=$(head -n 1 <<<"$out"); hits=$(tail -n +2 <<<"$out")
(( n > 0 )) || fail "the fleet's check read no file of crew's command and plugin"
[[ -z $hits ]] || fail "crew's command and plugin name a fleet or a tool crew does not run (record 0071, code.12), at:"$'\n'"$hits"
ok "crew's command and plugin, $n files, name no swancloud, devurl or plannotator"

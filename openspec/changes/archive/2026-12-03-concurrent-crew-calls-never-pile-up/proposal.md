# Concurrent crew calls never pile up

## Why

On chuck-herdr-alpha, crew 0.41.11 and 0.41.12, read by afterthought-ops on 2026-12-03 at 23:39Z: load 137 on 16 cores; 36 `crew tell`, 12 `crew fix`, 10 `crew unit` and 8 `crew chore` running, many for over an hour; 62 `recfix --check` children at 25 to 45% CPU each, fed by pipes from `crew.py` and `plan.py`. `crew tell`, `crew bolt land` and `crew record --proposed` never finished. Each new call was slower than the last, so the agents' retries fed the pile.

crew's main checks each file a write commits whole with `recfix --check` (`plan.checked`, called by `plan.land`), and checks it again on every replay. A write's commit holds the plan, the host's day of the run record and often `requests.rec`. Read on deneb on 2026-12-03 with recutils 1.9: wldn's day file of 2026-11-13, 3,676 entries and 1.6 MB, takes 2.7 s to check; agentplot's `requests.rec`, 2,897 requests and 700 KB, takes 55 s, since recfix's check of a record set grows far faster than the set. Every `crew tell` pushes an entry, and every launch appends a request. Writes on one host race each other with no lock, so each refuses its neighbours' pushes and makes them check everything again. Every read of a runner's branch also checks its files whole: boomdrive's `places.rec` on deneb is 19 MB and takes 6.5 s. The cost of a call grows with the drive's records and with the calls in flight.

wldn-design read the same host the same day: a `crew tell` whose message had already arrived went on running `recfix --check` one child at a time, each spawned within the last two minutes, for 4 to 92 minutes. Ending 13 such tells brought the load from about 140 to 99. crew's main does the same. After delivery a tell pushes its entry (`record.emit`, `record.reach`). That push carries every entry the host kept from refused pushes as a chain, one commit each, and `plan.land` checks each commit's whole day file. It makes and checks the whole chain again on each of up to seven tries. With forty kept entries beside a day of three thousand, a delivered tell on main took 64 s on an idle host, in this change's contract case.

## What Changes

- **A host's writes to one branch take their turns.** `plan.land` holds the branch's write lock (`plan.one_writer`, a `flock` beside crew's caches) from its first make to its push's answer. A write waits 60 s at most (`WRITE_WAIT`), then is refused with nothing written, naming the holder's process, its command's first words and since when it writes. A write that waited is made on the tip the one before it pushed (`plan.newest_here`), so its push is not refused. A run-record chain that a write before it already pushed pushes nothing. A read takes no turn.
- **A write checks only the records it adds or changes.** `plan.checked` takes each file's text at the commit's parent (`plan.AtParent`). `plan.file_check` gives recfix only the changed records, under every descriptor the file holds, and checks their `%key` across the file itself (`plan.key_clash`). A file whose descriptors only allow a field more keeps the records it passed. A new file, or one whose descriptors changed otherwise, is checked whole in parts of 200 records (`RECFIX_RECORDS`): agentplot's `requests.rec` takes 1.3 s that way. A descriptor that looks across records, such as `%size`, has its file checked whole in one recfix, as before.
- **A delivered tell ends at once.** An act's own entry (`record.reach` with its entry, or a write's leftovers) takes the branch's turn only where no other command of the host holds it. Otherwise the act ends at once, its entry in the host's file, and the holder carries it. A push of the host's entries looks again after its turn, three pushes at most (`REACH_ROUNDS`), for entries appended meanwhile. One push carries fifty entries at most (`REACH_MOST`). `plan.land` checks a chain whose commits each only add to a file once, by the file's last text (`plan.chained`), so the chain is one recfix however long it is.
- **A read checks each blob once per host, whoever reads it first.** afterthought-design read chuck-herdr-alpha the same day: about 37 recfix at once, load near 100, wldn's state holding a 3.4 MB `proposals.rec` and day files of 1.2 to 1.6 MB, 43 commits in two hours. Each write moved the tip, so the follower's kept blobs missed. Its refresh never finished under load, so every call read the plan (`plan.read`) and the runners' files (`plan.runners`) and checked them whole itself. Now `plan.read_checked` marks each blob that passes, beside crew's cache, and no read on the host checks it again. The first command to read a new blob checks it by the records changed since the newest of that branch's file that passed. Any other command reading the same blob meanwhile waits for that verdict (`plan.first_reader`). Marks are swept after two days.
- **No recfix runs unbounded.** Each `recfix --check` is ended at 30 s (`RECFIX_FOR`), and its file is refused as unread (`read.1`).
- **crew's cache of a repository is made once, whole,** in a folder of its own renamed into place. Twelve first calls on a fresh host no longer fail inside each other's `git init`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `drive-state`: a host's writes to one branch take their turns, an act's own entry waits for no turn, each write checks the records it adds or changes, a read takes no turn and checks each blob once per host, and no recfix runs past 30 seconds.

## Impact

- `plugin/lib/record.py`: `reach`, `reach_chain`, `REACH_MOST`, `REACH_ROUNDS`.
- `plugin/lib/plan.py`: `land`, `one_writer`, `newest_here`, `chained`, `AtParent`, `cache`, `checked`, `check_file`, `file_check`, `paras_of`, `changed_records`, `kept_descriptors`, `relaxed`, `key_clash`, `check_parts`, `recfix`, `relined`, `read_checked`, `first_reader`, `passed_swept`, `read`, `runners`, `check_ops`.
- `tests/py/test_writes_never_pile_up.py` (logic), `tests/contract/test_concurrent_writes.py` (contract). `tests/py/conftest.py` gives every logic case a scratch `plan.CACHE`, so no case takes a real branch's write lock or reads a real drive's tip.
- README's State and run record sections, `plan.py`'s usage and `record.py`'s say what a write, a read and an act's entry now do (`docs.2`).
- No brief, view or band changes (`code.8`). `docs/architecture/` and `docs/adr/` are not edited (`docs.7`). This change departs from `plan.1`, which has every write run `recfix --check` on each `.rec` file it changed: a write now runs it on the records it changed, under the file's descriptors, and checks their keys across the file itself. The rule's amendment is the design agent's after the landing.

# Design: concurrent crew calls never pile up

## Context

Every state write goes through `plan.land`. It makes the commit or chain (`make(tip)`), checks every file of each commit with `plan.checked`, commits in crew's bare cache and pushes. A refused push waits, fetches and makes everything again, up to six times (`state.1`). `record.reach` lands its entries the same way, one commit each, for every act that writes no branch: a tell, a send, a launch. Nothing orders two commands of one host, so on a busy branch each write's push is refused by its neighbours' and each replay checks again.

`plan.checked` ran `recfix --check` over each file whole, and `plan.read` and `plan.runners` did the same at every read. Read on deneb on 2026-12-03 (recutils 1.9):

| File | Size | Records | Whole | In parts of 200 |
|---|---|---|---|---|
| wldn day 2026-11-13 | 1.6 MB | 3,676 | 2.7 s | 2.2 s |
| agentplot `requests.rec` | 700 KB | 2,897 | 55 s | 1.3 s |
| boomdrive runner `places.rec` | 19 MB | | 6.5 s | |

recfix is linear on a day's file. It is not linear on `requests.rec`: 200 requests take 0.12 s, 1,000 take 5.6 s and 2,897 take 55 s. A record's check needs only its record set's descriptor, except `%key`, whose value must be unique across the set.

wldn-design's reading of chuck-herdr-alpha the same day: a `crew tell` whose message had arrived ran one recfix child after another for 4 to 92 minutes. `record.reach` hands `land` a chain of every entry the host kept, one commit each, and `land` checked each commit's whole day file and made the chain again on each refused push.

The brief: concurrent writes to one drive's state are taken one at a time, each write checks only the records it changes, a read never waits behind a write, and no call runs unbounded.

## Decisions

### 1. A host's writes to one branch take their turns on a lock beside crew's caches

`plan.one_writer(repo, ref)` is held from `land`'s first make to its push's answer, across its replays. It takes an exclusive `flock` on `~/.cache/crew/writes/<repo>--<ref>.lock`. It looks again at once, then at a doubling interval up to 0.25 s. In the process, an `RLock` for each branch makes a thread wait as another process does, and lets a write nested in a write of the same thread keep its turn. The holder writes its process, the time it began and its command's first two words, each kept only where it is a name (`code.4`), never what was typed after them. A write that has waited `WRITE_WAIT`, 60 s, is refused with those words and nothing written. 60 s and a write's own bounded tries stay inside the time an agent's shell gives a command (`code.9`). `record.reach` keeps a refused entry on the host for its next push (`record.2`).

`land` fetches its first tip before it takes the turn, so no write waits on another's fetch. With its turn, a write takes the cache's mark of the branch, `refs/crew/<ref>`, where that mark descends from the tip its command holds (`newest_here`). It asks git once, `merge-base --is-ancestor`, and only when the two differ. `land` sets that mark after each accepted push, so a write that waited is made on the commit the one before pushed, and its own push is accepted. Its change checks every precondition again at that tip, as on any replay (`plan.1`). A chain that `make` returns empty, because a write before it pushed those entries, pushes nothing.

Reads take no turn: `tip_of`, `read` and every view never touch the lock.

Not taken: a lock across hosts. Hosts meet only at GitHub, where a push without force already orders them (`state.1`), and the busy case is one host's agents. Not taken either: a lock held only around the push. Every waiter would still make and check its commit on a tip that is about to move.

### 2. An act's own entry waits for no turn, and a chain is one check

A delivered tell's work is done: what follows is its entry's push. `record.reach`, given the act's entry (`eid`) or a write's leftovers (`said`), calls `land` with `wait=False`. `one_writer` then takes the turn only where no command of the host holds it, and otherwise yields no turn at once. `land` returns `None`, and the tell ends with its entry in the host's file, having started no process: such a write fetches the branch only once it has the turn, where a waiting write fetches before it. The command holding the turn carries it: a push of the host's entries looks again once its turn ends, while the host holds entries its branch lacks, `REACH_ROUNDS` (3) pushes at most. A plan write's own `reach(said=True)` after its push is that look. An entry is lost to no race: a command that found the turn taken appended its entry before it looked, and the holder looks after its turn ends. What three pushes leave, or what a holder that failed leaves, goes with the host's next push (`record.2`). `crew events --push` still waits its turn, since the user asked for it.

One push carries `REACH_MOST` (50) entries at most, the oldest first (`reach_chain`), so a host that kept hundreds never makes one act carry them all. The mark of what the branch holds from here is then the newest entry pushed, so the next push starts from its day.

`land` checks a chain once: `chained` gives each file that more than one commit of the chain holds, where no commit's text is shorter than the one before, and `checked` gives it its last text against its text before the chain. Every chain crew makes, `record.reach`'s, only adds entries to its day's file, under the descriptor `record.with_entries` always writes. So the last text holds every record any commit added, and each commit's file holds records checked now or before. Fifty entries are one recfix. A file one commit holds, or one that shrinks along the chain, is still checked at each commit.

Not taken: pushing a tell's entry from a process of its own after the tell ends. That is a daemon in all but name (`roles.6`), and every such process would race the rest for the turn.

### 3. A write checks the records it adds or changes

`land` gives `checked` each file's text at the commit's parent through `AtParent`. `AtParent` reads a path at the parent only when asked, with `show`, and carries each commit's files on to the next in a chain. `file_check(path, text, was)` decides what recfix is given, on plain text (`code.7`):

- `paras_of` splits the file into paragraphs as recutils splits records: a blank or whitespace-only line ends one. Each record is under the last descriptor before it.
- `changed_records` finds the records `was` does not hold as they stand under the same set. A record moved within the file is not one of them. recfix is given only those records, under every descriptor of the file, when two things hold. First, every descriptor holds only lines whose check is a record's own: `%rec`, `%doc`, `%key`, `%type`, `%typedef`, `%mandatory`, `%allowed`, `%prohibit` and `%unique`. Second, the descriptors pass every record they passed before (`kept_descriptors`): each is the same, or `relaxed`, allowing a field more or asking one less.
- `key_clash` checks each such record's `%key` value against every other record of its set. It says it in recfix's words and names the record's line in the file.
- A new file, or one whose descriptors changed in another way, has every record checked, in parts of `RECFIX_RECORDS` (200), each part under every descriptor, and its keys across the whole file. A file whose descriptor looks across records (`%size`, `%singular`, `%constraint`, `%sort`) is checked whole in one recfix, as before.
- `relined` makes recfix's line numbers in a part the file's.
- A signal's or capture's markdown is checked by its frontmatter where it changed.

For every record the write touched, the verdict is the one the whole file gives. A record the write did not touch was checked when it was written, under a descriptor at least as strict. This departs from `plan.1`, which runs recfix on each changed `.rec` file whole. The brief asks for it, and the rule's amendment is the design agent's after the landing (`docs.7`). A record that broke before this write no longer blocks it. Before, every write was refused until a hand mended the file.

`check_ops`, a proposal's check against the tip, uses the same check.

### 4. A read checks each blob once per host, whoever reads it first

afterthought-design's reading of chuck-herdr-alpha the same day: about 37 recfix at once, load near 100, wldn's branch moving 43 times in two hours. `plan.read` checked `plan.rec` whole at every read, every write's make among them, wherever the host's follower had not kept that blob as passing. `plan.runners` checked each runner's files whole at every read. Every write moved the tip, so the follower missed, and its refresh did not finish under load, so every call checked the files itself.

`read_checked(repo, ref, path, text)` computes the text's git blob id in Python, with no process, and looks for its mark under `~/.cache/crew/passed/<repo>/`. A blob some command of the host found passing is never checked again, by any read, at any tip. The first command to read a new blob takes that blob's lock (`first_reader`). It checks the blob through `file_check` against the text of the newest blob of the same branch's path that passed here (`<ref>--<path>.last`), which crew's cache holds, so only the records changed since are given to recfix. Then it writes the mark and the newest pointer. Any other command reading the same blob meanwhile waits for the lock, `FIRST_WAIT` (30 s) at most, then finds the mark. One that waited the whole time checks the blob itself rather than wait on a check that does not end. Where no blob of that path passed, or its text is gone from the cache, the blob is checked whole in parts. `passed_swept` removes marks older than `PASSED_DAYS` (2) once a day. A tip that old is read again by the records changed since the newest that passed.

`read` and `runners` both read through it. The follower's in-process set of blobs it kept as passing stays as the first look. This is a derived cache: it is remade whenever it is missing, and the verdict it gives is the one a whole check gives (`state.4`, `plan.12`). Reads still check: a plan or a runner's file that recfix refuses is refused, naming the commit (bolt-plan "Two holds on one kit", drive-state's runner that can't be read), as `read.1` asks.

### 5. Every recfix is bounded

`plan.recfix` runs with `timeout=RECFIX_FOR`, 30 s. `subprocess.run` ends the child at the timeout. The file is refused as one crew could not check, naming it (`read.1`). `plan.recfix` stays the one place crew starts recfix, and the logic tier's cases still stand in for it there.

### 6. crew's cache is made whole

`plan.cache` ran `git init --bare` in place. Two first calls on a fresh host failed inside each other's init ("could not lock config file", "cannot copy … File exists"), as this change's contract case read. It now inits a temporary folder beside the cache and renames it into place. A command that finds the cache made by another takes that one.

## Risks

- A write can hold its turn past `WRITE_WAIT` when its push stalls to the family's 30 s limit and replays. The writes behind it are refused, not left waiting, and a refused entry stays on the host for its next push (`record.2`).
- The record-level check trusts `PER_RECORD`'s list. If recutils adds a descriptor line that looks across records, crew checks it one part at a time until the line is added to the list. A file holding any line outside the list is checked whole.
- The figure that proves the fix is the host's own: chuck-herdr-alpha's load and process counts once it runs a crew carrying this change. By the user's rule, a load fix counts only when a host's measured numbers move, and no check in the suite can be that reading.

## After deploy

- **chuck-herdr-alpha, afterthought-ops,** once the host runs a crew release that carries this change: read the host's load average and its count of `crew` and `recfix` processes, and compare them with 2026-12-03's load of 137 and 62 recfix children. No check can assert it: it is the host's own measured load under its agents' work.

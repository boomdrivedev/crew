# Tasks

Submit nothing; the place's merge is Flume's.

## 1. A write checks the records it adds or changes

- [x] 1.1 `plan.file_check` decides what recfix is given from a file's text and its text at the commit's parent: its changed records under its descriptors, their keys across the file (`key_clash`), and every record in parts of 200 where its descriptors changed other than by allowing a field more (design Decision 3). Verify `tests/suite logic` ends with "0 failed".
- [x] 1.2 `plan.land` checks each commit against its parent through `AtParent`, and `check_ops` checks a proposal against the tip the same way (design Decision 3). Verify `tests/suite contract` ends with "0 failed".

## 2. A host's writes to one branch take their turns

- [x] 2.1 `plan.one_writer` holds the branch's write lock from `land`'s first make to its push's answer and refuses a write that waited 60 s with the holder's words (`turn_refused`, `holder_line`, `turn_look`); `newest_here` makes a write that waited on the tip the one before pushed (design Decision 1). Verify `tests/suite logic` and `tests/suite contract` each end with "0 failed".
- [x] 2.2 `plan.cache` makes crew's cache of a repository whole, so first calls side by side on a fresh host never meet inside `git init` (design Decision 6). Verify `tests/suite contract` ends with "0 failed".
- [x] 2.3 An act's own entry takes the branch's turn only where it is free, the holder looking again after its turn (`record.reach`, `plan.land` without wait); one push carries fifty entries at most (`record.reach_chain`), its chain checked once (`plan.chained`) (design Decision 2). Verify `tests/suite logic` and `tests/suite contract` each end with "0 failed".

## 3. Reads and recfix are bounded

- [x] 3.1 `plan.read_checked` checks each blob once per host, whoever reads it first (`first_reader`), by the records changed since the newest of its file that passed there, its marks swept after two days (`passed_swept`); `read` and `runners` read through it (design Decision 4). Verify `tests/suite logic` and `tests/suite contract` each end with "0 failed".
- [x] 3.2 `plan.recfix` ends a check at 30 s and refuses its file as unread (design Decision 5). Verify `tests/suite contract` ends with "0 failed".

## 4. What the change proves and says

- [x] 4.1 The regression cases: twelve calls at once on one host each end within two minutes, every entry landed, no push refused, and no recfix given the day; a delivered tell carrying forty kept entries ends in moments with one recfix, and one whose turn another holds ends at once, the holder carrying its entry; and eight commands reading the plan at a new tip run one check between them (`tests/contract/test_concurrent_writes.py`). Verify `tests/suite contract` ends with "0 failed".
- [x] 4.2 README's State and run record sections, `plan.py`'s usage and `record.py`'s say what a write, a read and an act's entry now do (`docs.2`). Verify `tests/suite docs` ends with "0 failed".
- [x] 4.3 The tests the change affects pass. Verify `tests/suite --affected` ends with "0 failed".

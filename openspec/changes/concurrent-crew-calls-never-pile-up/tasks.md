# Tasks

Submit nothing; the place's merge is Flume's.

## 1. A write checks the records it adds or changes

- [x] 1.1 `plan.file_check` decides what recfix is given from a file's text and its text at the commit's parent: its changed records under its descriptors, their keys across the file (`key_clash`), and every record in parts of 200 where its descriptors changed other than by allowing a field more (design Decision 2). Verify `tests/suite logic` ends with "0 failed".
- [x] 1.2 `plan.land` checks each commit against its parent through `AtParent`, and `check_ops` checks a proposal against the tip the same way (design Decision 2). Verify `tests/suite contract` ends with "0 failed".

## 2. A host's writes to one branch take their turns

- [x] 2.1 `plan.one_writer` holds the branch's write lock from `land`'s first make to its push's answer and refuses a write that waited 60 s with the holder's words (`turn_refused`, `holder_line`, `turn_look`); `newest_here` makes a write that waited on the tip the one before pushed (design Decision 1). Verify `tests/suite logic` and `tests/suite contract` each end with "0 failed".
- [x] 2.2 `plan.cache` makes crew's cache of a repository whole, so first calls side by side on a fresh host never meet inside `git init` (design Decision 5). Verify `tests/suite contract` ends with "0 failed".

## 3. Reads and recfix are bounded

- [x] 3.1 `plan.read_checked` checks a runner's file by the records changed since its text last passed on the host, and `runners` reads through it (design Decision 3). Verify `tests/suite contract` ends with "0 failed".
- [x] 3.2 `plan.recfix` ends a check at 30 s and refuses its file as unread (design Decision 4). Verify `tests/suite contract` ends with "0 failed".

## 4. What the change proves and says

- [x] 4.1 The regression case: twelve calls at once on one host each end within two minutes, every entry landed, no push refused, and no recfix given the day (`tests/contract/test_concurrent_writes.py`). Verify `tests/suite contract` ends with "0 failed".
- [x] 4.2 README's State section and `plan.py`'s usage say what a write and a read now do (`docs.2`). Verify `tests/suite docs` ends with "0 failed".
- [ ] 4.3 The tests the change affects pass. Verify `tests/suite --affected` ends with "0 failed".

# Tasks

Submit nothing; the place's merge is Flume's.

## 1. Kept entries and decisions

- [x] 1.1 `record.on_branch` gives one `Gathered` list for each commit, kept by `plan.gathered_at` for the command and the follower, and `Kept.entries` parses a day's new records alone (design Decision 1). Verify `tests/suite logic` ends with "0 failed".
- [x] 1.2 `record.once_over` works each decision over a kept list out once; `landing_pending` and `landing_phase` read `bolt_submits`; `record_reading` is kept by `kept_reading` (design Decision 2). Verify `tests/suite logic` ends with "0 failed".

## 2. Runner files and this host's record

- [x] 2.1 `plan.runners` serves an unmoved host's reading and reads a moved one by `runner_read` and `runner_file`, checking against the text that last passed (`read_checked`'s `was`), parsing new records alone (`Plan`'s `held`) and decoding new statuses alone (`host_read`'s `decoded`) (design Decision 3). Verify `tests/suite logic` and `tests/suite contract` each end with "0 failed".
- [x] 2.2 `record.day_entries` and `record.host_days` read this host's day files by what was appended; `cards.host_entries`, `ops.entries` and `plan.local_entries` read through them; `with_host` keeps the branch's entries with this host's (design Decision 4). Verify `tests/suite logic` ends with "0 failed".

## 3. Sweeps and requests

- [x] 3.1 `survey` serves a sweep of the follower's read from its board survey, and `main_holds` keeps git's answers (design Decision 5). Verify `tests/suite logic` ends with "0 failed".
- [x] 3.2 `runner.indexed` indexes requests.rec once, `plan.requests_at` keeps its list by blob, and `do_args` uses `strict_parser` (design Decision 6). Verify `tests/suite logic` ends with "0 failed".

## 4. What the change proves

- [x] 4.1 The regression cases: a refresh whose branch and runners have not moved reads no file and checks nothing; a report that changes one place reads only its new blob and checks, parses and decodes that place alone; a place that fails its check leaves the last text that passed; a day that gained an entry parses that entry alone; a decision over a kept list is worked out once and over any other list each time; this host's unchanged day file is not opened and a grown one parses only what was appended (`tests/py/test_follower_reads.py`). Verify `tests/suite logic` ends with "0 failed".
- [x] 4.2 README's rail section says what a refresh reads after a change and with nothing moved. Verify `tests/suite docs` ends with "0 failed".
- [x] 4.3 The tests the change affects pass. Verify `tests/suite --affected` ends with "0 failed".
